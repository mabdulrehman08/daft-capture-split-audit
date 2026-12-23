"""Flag capture sessions that cross dataset splits."""
import argparse
import json
from pathlib import Path

import daft


def audit(path: Path) -> list[dict]:
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array of frame records")
    if not rows:
        return []
    for row in rows:
        if (not isinstance(row, dict)
                or not isinstance(row.get("session"), str)
                or not row["session"].strip()
                or row.get("split") not in ("train", "validation", "test")):
            raise ValueError("Each row needs a nonempty session and a valid split")

    frames = daft.from_pydict({
        "session": [row["session"] for row in rows],
        "split": [row["split"] for row in rows],
    })
    return (
        frames.groupby("session").count_distinct("split")
        .where(daft.col("split") > 1)
        .with_column_renamed("split", "split_count")
        .sort("session").to_pylist()
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        leaks = audit(args.manifest)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({"cross_split_sessions": leaks}, indent=2))
    return int(bool(leaks))


if __name__ == "__main__":
    raise SystemExit(main())

