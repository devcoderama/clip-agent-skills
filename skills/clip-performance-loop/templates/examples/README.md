# Export File Examples — SYNTHETIC (EXAMPLES)

All CSV files in this folder are **SYNTHETIC EXAMPLES** — fictitious numbers,
generic titles, fictitious video IDs (`dQw4w9WgXcQ` here is NOT a real video).
Their purpose: (1) show the export file shapes accepted by
`scripts/import_metrics.py` / `scripts/retention_curve.py` without
opening anyone's account dashboard; (2) serve as fixtures in
`tests/test_analyze_metrics.py`.

Do NOT use these files as real performance data. For real data,
download an export from your own account (procedure in
`../references/import-formats.md`), then run the importer on that file.

## Folder contents

| File | Importer format | Notes |
|---|---|---|
| `youtube-studio-table-data-contoh.csv` | `youtube-studio` | Table data.csv Advanced Mode; the `Total` row is included to test that the importer skips it. `Average view duration` is written as a time `0:28` (the original export format). |
| `youtube-analytics-retention-contoh.csv` | API curve (`retention_curve.py`) | `elapsedVideoTimeRatio` + `audienceWatchRatio` + `relativeRetentionPerformance`; use `--duration 45`. |
| `retention-seconds-contoh.csv` | per-second curve (`retention_curve.py`) | `second` + `retention_pct`; there is an 8-point drop at second 14 and a hook decline at seconds 0–2. |
| `tiktok-studio-content-contoh.csv` | `tiktok-studio` | TikTok Studio content file; the header here uses the `Video title` variant (the `Video name` variant is also accepted — see the aliases in `import_metrics.py`). |
| `instagram-business-suite-contoh.csv` | `instagram-business-suite` | Meta Business Suite content file; fictitious `Post ID`. |

## Quick test commands

```bash
python3 scripts/import_metrics.py templates/examples/youtube-studio-table-data-contoh.csv --format youtube-studio --age 48h
python3 scripts/import_metrics.py templates/examples/tiktok-studio-content-contoh.csv --format tiktok-studio --age 48h
python3 scripts/import_metrics.py templates/examples/instagram-business-suite-contoh.csv --format instagram-business-suite --age 48h
python3 scripts/retention_curve.py templates/examples/retention-seconds-contoh.csv --duration 45
python3 scripts/retention_curve.py templates/examples/youtube-analytics-retention-contoh.csv --duration 45
```
