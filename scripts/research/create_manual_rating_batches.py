from pathlib import Path
import csv
import math
import shutil

# ============================================================
# CONFIG
# ============================================================

INPUT_CSV = Path(
    "data/curated/master/players_master_2026-09-28.csv"
)

OUTPUT_DIR = Path(
    "data/manual_rating_batches"
)

BATCH_SIZE = 10

# ============================================================
# THE 41 FINAL RUGBY DRAFT ATTRIBUTES
# ============================================================

ATTRIBUTES = [
    # PAC
    "acceleration",
    "sprintSpeed",
    "agility",
    "evasion",

    # PAS
    "shortPassing",
    "longPassing",
    "ruckDelivery",
    "offloading",
    "ballHandling",
    "aerialContesting",

    # KIC
    "placeKicking",
    "dropKicking",
    "kickingDistance",
    "handKickAccuracy",
    "restartKicking",

    # ATK
    "contactCarrying",
    "finishing",
    "runningLines",
    "supportPlay",

    # DEF
    "tackleTechnique",
    "tacklePower",
    "defensivePositioning",
    "defensiveReading",

    # PHY
    "strength",
    "stamina",
    "balance",
    "repeatEffort",

    # SET
    "looseheadTechnique",
    "tightheadTechnique",
    "hookingTechnique",
    "lineoutJumping",
    "lineoutThrowing",
    "lineoutLifting",
    "maulTechnique",
    "jackaling",
    "cleanoutTechnique",
    "ballPresentation",

    # TAC
    "decisionMaking",
    "gameManagement",
    "composure",
    "discipline",
]

assert len(ATTRIBUTES) == 41


# ============================================================
# CONTEXT TO SEND TO CHATGPT
#
# Deliberately excludes:
#   current_ovr
#   rating
#   PAC/PAS/KIC/ATK/DEF/PHY/SET/TAC
#   existing 41 ratings
#
# That prevents the old ratings from anchoring the new review.
# ============================================================

CONTEXT_FIELDS = [
    "source_player_id",
    "name",

    "nationality",
    "nation_id",
    "nationality_confidence",

    "current_team",
    "team_canonical",
    "team_type",
    "team_confidence",

    "club_id",
    "league_id",
    "league_name",

    "format_guess",

    "primary_position",
    "alternate_positions",
    "eligible_positions_best_effort",
    "all_observed_positions",
    "position_evidence_confidence",

    "latest_observed_year",
    "numeric_match_rows_2022_2025",
    "held_2026_rows",

    "team_context_label",

    "external_player_data_url",
    "as_of_date",
]


# ============================================================
# EMPTY COLUMNS THAT CHATGPT WILL FILL
# ============================================================

REVIEW_FIELDS = [
    "reviewed_ovr",
    "review_confidence",
    "review_notes",
] + ATTRIBUTES


def safe(value):
    if value is None:
        return ""
    return str(value).strip()


def main():
    if not INPUT_CSV.exists():
        raise FileNotFoundError(
            f"\nCould not find:\n{INPUT_CSV.resolve()}\n\n"
            "Change INPUT_CSV at the top of the script if your "
            "master CSV has another filename."
        )

    # Start fresh every time so old/outdated batches cannot survive.
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Reading player master...")

    with INPUT_CSV.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames or []

        missing = [
            field
            for field in CONTEXT_FIELDS
            if field not in fieldnames
        ]

        if missing:
            raise ValueError(
                "The master CSV is missing expected columns:\n"
                + "\n".join(f"  - {x}" for x in missing)
            )

        players = list(reader)

    total_players = len(players)

    if total_players == 0:
        raise ValueError("The master CSV contains no players.")

    batch_count = math.ceil(total_players / BATCH_SIZE)

    print(f"Players: {total_players}")
    print(f"Batch size: {BATCH_SIZE}")
    print(f"Batches: {batch_count}")
    print()

    batch_manifest = []

    output_fields = (
        ["batch_number", "player_number_global"]
        + CONTEXT_FIELDS
        + REVIEW_FIELDS
    )

    for batch_index in range(batch_count):

        start = batch_index * BATCH_SIZE
        end = min(start + BATCH_SIZE, total_players)

        batch_players = players[start:end]

        batch_number = batch_index + 1

        filename = (
            f"batch_{batch_number:04d}"
            f"_players_{start + 1:04d}-{end:04d}.csv"
        )

        output_path = OUTPUT_DIR / filename

        with output_path.open(
            "w",
            encoding="utf-8-sig",
            newline=""
        ) as f:

            writer = csv.DictWriter(
                f,
                fieldnames=output_fields,
                extrasaction="ignore",
            )

            writer.writeheader()

            for local_index, player in enumerate(
                batch_players,
                start=start + 1
            ):
                row = {
                    "batch_number": batch_number,
                    "player_number_global": local_index,
                }

                # Copy only neutral/context information.
                for field in CONTEXT_FIELDS:
                    row[field] = safe(player.get(field))

                # Leave all new rating fields EMPTY.
                for field in REVIEW_FIELDS:
                    row[field] = ""

                writer.writerow(row)

        batch_manifest.append({
            "batch_number": batch_number,
            "filename": filename,
            "first_player_number": start + 1,
            "last_player_number": end,
            "player_count": len(batch_players),
            "first_player": safe(batch_players[0].get("name")),
            "last_player": safe(batch_players[-1].get("name")),
            "status": "NOT_REVIEWED",
        })

        if batch_number % 100 == 0 or batch_number == batch_count:
            print(
                f"Created {batch_number}/{batch_count} batches..."
            )

    # ========================================================
    # MASTER MANIFEST
    # ========================================================

    manifest_path = OUTPUT_DIR / "batch_manifest.csv"

    with manifest_path.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as f:

        manifest_fields = [
            "batch_number",
            "filename",
            "first_player_number",
            "last_player_number",
            "player_count",
            "first_player",
            "last_player",
            "status",
        ]

        writer = csv.DictWriter(
            f,
            fieldnames=manifest_fields
        )

        writer.writeheader()
        writer.writerows(batch_manifest)

    # ========================================================
    # README
    # ========================================================

    readme_path = OUTPUT_DIR / "README.txt"

    readme_path.write_text(
        f"""RUGBY DRAFT — MANUAL PLAYER RATING BATCHES

Source:
{INPUT_CSV}

Players:
{total_players}

Batch size:
{BATCH_SIZE}

Total batches:
{batch_count}

PURPOSE
-------

Each CSV contains at most 10 players for individual research and
manual Rugby Draft rating.

The old OVR, face ratings and detailed 41 attributes have intentionally
NOT been copied into these files.

This prevents the previous ratings from influencing the new assessment.

Each reviewed batch should receive:

- reviewed_ovr
- review_confidence
- review_notes
- all 41 detailed attributes

IMPORTANT
---------

Ratings must describe the actual player's skills, rather than simply
assigning values from a positional template.

Examples:

A winger may rarely take place kicks but can still possess good
hand-kicking ability through chips, grubbers and kicks behind the
defensive line.

A forward may have unusually good passing/offloading.

A fly-half may be an elite tactical kicker without being an elite
place-kicker.

Front-row scrum techniques remain genuine specialist skills and should
not be inferred for unrelated positions.

Eligibility and ability are separate:
a player's theoretical ability in another position does not
automatically make that player eligible there.

FILES
-----

batch_0001_...
batch_0002_...
etc.

batch_manifest.csv tracks the review progress.
""",
        encoding="utf-8"
    )

    print()
    print("=" * 60)
    print("DONE")
    print("=" * 60)
    print(f"Players: {total_players}")
    print(f"Batches: {batch_count}")
    print(f"Output: {OUTPUT_DIR.resolve()}")
    print(f"Manifest: {manifest_path.resolve()}")

    if total_players == 9223:
        print()
        print(
            "NOTE: 9,223 players = 923 batches "
            "(922 x 10 players + final batch of 3)."
        )


if __name__ == "__main__":
    main()