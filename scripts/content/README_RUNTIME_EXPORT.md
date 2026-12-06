# Runtime content export

Run from the Rugby Draft Simulator project root after `build_content_db.py` has passed:

```powershell
.\.venv-data\Scripts\python.exe .\scripts\content\export_runtime_content.py
```

Generated browser files are written to `public/data/runtime/`.

The exporter deliberately:

- preserves canonical `current_ovr` as `baseOvr`; it never recomputes overall ratings;
- derives PAC/PAS/KIC/ATK/DEF/PHY/SET/TAC from the final 41 attributes;
- exports separate XV/Sevens and men/women shards;
- does not invent women's Sevens players;
- does not map generic positions such as `Front Row`, `Back Row`, `Centre`, `Back`, or `Forward` to specialist draft slots;
- includes coach source/confidence/status metadata and marks vacant/non-current records as not draft-eligible.

It also writes `data/curated/runtime_export_report.json`.
