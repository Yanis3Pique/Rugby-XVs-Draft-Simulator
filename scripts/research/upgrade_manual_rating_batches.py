from pathlib import Path
import csv
import shutil
import sys

BATCH_DIR = Path("data/manual_rating_batches")

# These fields are added to every existing batch file.
# Existing information is never overwritten.
NEW_FIELDS = [
    "reviewed_nationality",
    "reviewed_nation_id",
    "birth_country",
    "represented_nation",
    "represented_nation_id",
    "nationality_basis",
    "date_of_birth",
    "age",
    "height_cm",
    "weight_kg",
    "career_status",
    "biographical_confidence",
    "biographical_notes",
    "research_sources",
]

README_APPEND = r"""

============================================================
BIOGRAPHICAL / NATIONALITY REVIEW — ADDED FIELDS
============================================================

For every player, research and fill:

reviewed_nationality
    The nationality/flag that Rugby Draft should display.
    If the player has represented a senior national team, use that nation.

reviewed_nation_id
    Rugby Draft nation ID corresponding to reviewed_nationality.

birth_country
    Country of birth. Keep this separate from represented nationality.

represented_nation
    Senior national rugby team actually represented, if any.
    Leave blank only if the player has not represented a senior national team.

represented_nation_id
    Nation ID for represented_nation.

nationality_basis
    One of:
      SENIOR_TEST
      SENIOR_SQUAD_UNCAPPED
      A_TEAM
      AGE_GRADE
      ELIGIBILITY_ONLY
      BIRTH_OR_CITIZENSHIP
      UNKNOWN

date_of_birth
    ISO date: YYYY-MM-DD where known.

age
    Age as of the batch/player as_of_date.
    Calculate from date_of_birth; do not guess from a rounded profile age.

height_cm
    Latest reliable official height in centimetres.

weight_kg
    Latest reliable official listed playing weight in kilograms.

career_status
    ACTIVE or RETIRED.

biographical_confidence
    HIGH, MEDIUM, or LOW.

biographical_notes
    Concise explanation of ambiguities, nationality changes, conflicting
    height/weight listings, retirement evidence, etc.

research_sources
    Pipe-separated source URLs, prioritising national-union and official
    club/team profiles.

NATIONALITY POLICY
------------------

1. A senior Test nation takes precedence for the Rugby Draft nationality flag.
2. Country of birth is stored separately and must not automatically determine
   the displayed nationality.
3. A-team, age-grade, eligibility and citizenship are evidence, but do not equal
   senior Test representation.
4. If a player has represented more than one union in different contexts, note
   the history in biographical_notes and use the current/legally binding senior
   representative nation for reviewed_nationality.
5. Never infer represented nationality solely from club location.
6. Do not overwrite the original nationality field inside the batch. Fill
   reviewed_nationality/reviewed_nation_id. The later merge step will promote
   the reviewed values into the canonical master after validation.

PHYSICAL-DATA POLICY
--------------------

- Prefer official national-union profiles first, then official club/team pages,
  then reputable competition/player databases.
- Height is relatively stable; weight is time-sensitive. Prefer the newest
  official roster/profile available near the evidence cutoff.
- If sources disagree materially, use the most recent authoritative source and
  record the disagreement in biographical_notes.
- Do not invent measurements.
"""


def upgrade_csv(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        original_fields = list(reader.fieldnames or [])
        rows = list(reader)

    if not original_fields:
        raise ValueError(f"{path} has no header.")

    # Put biography fields before reviewed_ovr if that column exists,
    # otherwise append them.
    fields_to_add = [x for x in NEW_FIELDS if x not in original_fields]

    if not fields_to_add:
        return False, len(rows)

    if "reviewed_ovr" in original_fields:
        idx = original_fields.index("reviewed_ovr")
        new_fieldnames = original_fields[:idx] + fields_to_add + original_fields[idx:]
    else:
        new_fieldnames = original_fields + fields_to_add

    for row in rows:
        for field in fields_to_add:
            row[field] = ""

    tmp = path.with_suffix(path.suffix + ".tmp")

    with tmp.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=new_fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    shutil.move(str(tmp), str(path))
    return True, len(rows)


def main():
    if not BATCH_DIR.exists():
        print(f"ERROR: batch directory not found:\n{BATCH_DIR.resolve()}")
        sys.exit(1)

    files = sorted(BATCH_DIR.glob("batch_*.csv"))
    files = [p for p in files if p.name != "batch_manifest.csv"]

    if not files:
        print(f"ERROR: no batch_*.csv files found in {BATCH_DIR.resolve()}")
        sys.exit(1)

    changed = 0
    total_rows = 0

    for i, path in enumerate(files, start=1):
        did_change, rows = upgrade_csv(path)
        total_rows += rows
        changed += int(did_change)

        if i % 100 == 0 or i == len(files):
            print(f"Processed {i}/{len(files)} batch files...")

    readme = BATCH_DIR / "README.txt"
    existing = readme.read_text(encoding="utf-8") if readme.exists() else ""

    if "BIOGRAPHICAL / NATIONALITY REVIEW — ADDED FIELDS" not in existing:
        with readme.open("a", encoding="utf-8") as f:
            f.write(README_APPEND)

    print()
    print("=" * 60)
    print("BATCH SCHEMA UPGRADE COMPLETE")
    print("=" * 60)
    print(f"Batch files found:   {len(files)}")
    print(f"Batch files changed: {changed}")
    print(f"Player rows checked: {total_rows}")
    print(f"Directory:           {BATCH_DIR.resolve()}")
    print()
    print("No existing values were overwritten.")


if __name__ == "__main__":
    main()
