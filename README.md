# Capture Split Audit

Adjacent frames from a robotics capture session can look nearly identical. A frame-level random split can put one session on both sides of an evaluation. This preflight uses [Daft's grouped distinct counts](https://docs.daft.ai/en/stable/api/aggregations/) over a local frame manifest to flag those sessions before training.

```sh
python -m pip install -r requirements.txt
python audit.py example.json
python -m unittest -v
```

The synthetic example reports `capture-01` with a split count of 2. The input is a UTF-8 JSON array with one record per frame. Each record has a nonempty `session` and a `split` of `train`, `validation`, or `test`. Use a stable capture identifier across all modalities. Output is JSON with session IDs in sorted order. Exit status is 0 for a clean manifest, 1 for cross-split sessions, and 2 for unreadable or invalid input. Move every frame from an affected session into a single split, then rerun the check.

The audit checks session IDs as recorded in the manifest. Detecting visual similarity across different session IDs requires a separate check. No cloud account, images, or credentials are needed.

