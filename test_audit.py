import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class AuditTests(unittest.TestCase):
    def run_audit(self, rows):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            manifest.write_text(json.dumps(rows), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(Path(__file__).with_name("audit.py")), str(manifest)],
                capture_output=True, text=True, check=False,
            )

    def test_cross_split_sessions_are_sorted_and_duplicates_count_once(self):
        result = self.run_audit([
            {"session": session, "split": split}
            for session, split in [
                ("b", "train"), ("b", "train"), ("b", "test"),
                ("a", "train"), ("a", "validation"), ("a", "test"),
                ("clean", "train"),
            ]
        ])
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["cross_split_sessions"], [
            {"session": "a", "split_count": 3},
            {"session": "b", "split_count": 2},
        ])

    def test_clean_manifest(self):
        for rows in ([], [{"session": "a", "split": "train"}] * 2):
            with self.subTest(rows=rows):
                result = self.run_audit(rows)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout)["cross_split_sessions"], [])

    def test_invalid_manifest(self):
        result = self.run_audit([{"session": "a", "split": "other"}])
        self.assertEqual(result.returncode, 2)
        self.assertIn("valid split", result.stderr)

