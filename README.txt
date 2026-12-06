Rugby Draft Simulator - Content Database V2

Copy this pack into the PROJECT ROOT so that these paths exist:
  database/migrations/001_initial.sql
  scripts/db/build_rugby_db.py
  scripts/db/validate_rugby_db.py

Put the final reviewed CSV here:
  data/curated/players_master_9223_CURRENT_FORM_UPDATED_RETIRED_FIXED.csv

Then run from the project root in PowerShell:

python .\scripts\db\build_rugby_db.py --players ".\data\curated\players_master_9223_CURRENT_FORM_UPDATED_RETIRED_FIXED.csv" --db ".\data\curated\rugby_draft_content_v2.sqlite" --migrations ".\database\migrations" --rating-date 2026-10-04 --reset

python .\scripts\db\validate_rugby_db.py --db ".\data\curated\rugby_draft_content_v2.sqlite" --players-csv ".\data\curated\players_master_9223_CURRENT_FORM_UPDATED_RETIRED_FIXED.csv" --expect-players 9223
