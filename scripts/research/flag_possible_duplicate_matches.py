r"""Preview or provisionally flag strong same-day, same-opponent match duplicates.

Run from the Rugby Draft Simulator project root (PowerShell):
    .\.venv-data\Scripts\python.exe scripts/data/flag_possible_duplicate_matches.py
    .\.venv-data\Scripts\python.exe scripts/data/flag_possible_duplicate_matches.py --run

Conservative heuristic: exactly two rows for a rugbypy player, 8-digit game
 date and nonblank opponent ID, different nonblank match IDs, and equal,
 nonmissing, finite carries AND tackles_made. This is a possible duplicate,
 not a confirmed data error. Raw CSVs and rows are never modified.

Repeated identical match IDs are handled separately by the SQL view
unique_source_match_rows; this script does NOT flag those cases.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "staging" / "rugby.sqlite"
SOURCE = "rugbypy"
REASON = "Possible duplicate: same player/date/opponent and identical carries/tackles; different match IDs"


def text(value: object) -> str:
    return "" if value is None else str(value).strip()


def number(value: object) -> float | None:
    value = text(value)
    if not value:
        return None
    try:
        parsed = float(value)
    except (ValueError, TypeError):
        return None
    return parsed if math.isfinite(parsed) else None


def collect_candidates(raw_rows: list[tuple]) -> tuple[list[tuple], list[dict]]:
    groups = defaultdict(list)
    for source, filename, line, player_id, match_id, raw_json in raw_rows:
        record = json.loads(raw_json)
        date = text(record.get("game_date"))
        opponent_id = text(record.get("team_vs_id"))
        match_id = text(match_id)
        if not (re.fullmatch(r"\d{8}", date) and opponent_id and match_id):
            continue
        groups[(source, player_id, date, opponent_id)].append({
            "key": (source, filename, line),
            "player_id": player_id,
            "date": date,
            "opponent": text(record.get("team_vs")),
            "match_id": match_id,
            "carries": number(record.get("carries")),
            "tackles": number(record.get("tackles_made")),
        })

    candidates = []
    matches = []
    for (source, player_id, date, opponent_id), group in sorted(groups.items()):
        # Larger or ambiguous groups are for manual review, not auto-exclusion.
        if len(group) != 2 or len({r["match_id"] for r in group}) != 2:
            continue
        first, second = group
        if (first["carries"] is None or first["tackles"] is None or
                second["carries"] is None or second["tackles"] is None):
            continue
        if (first["carries"], first["tackles"]) != (second["carries"], second["tackles"]):
            continue
        matches.append({"player_id": player_id, "date": date,
                        "opponent": first["opponent"] or opponent_id,
                        "ids": (first["match_id"], second["match_id"])})
        candidates.extend((*r["key"], REASON) for r in group)
    return sorted(candidates), matches


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview or mark conservative possible match duplicates.")
    parser.add_argument("--run", action="store_true", help="Insert missing provisional flags (default: read-only)")
    args = parser.parse_args()

    if not DB_PATH.is_file():
        print(f"EROARE: baza SQLite lipseste: {DB_PATH}", file=sys.stderr)
        return 1

    mode = "rw" if args.run else "ro"
    db = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode={mode}", uri=True)
    try:
        raw_rows = db.execute("""
            SELECT source, source_file, csv_line, source_player_id, match_id, raw_json
            FROM source_match_rows
            WHERE source = ?
            ORDER BY source_player_id, source_file, csv_line
        """, (SOURCE,)).fetchall()
        flagged_before = set(db.execute("""
            SELECT source, source_file, csv_line FROM source_quality_flags
            WHERE source = ?
        """, (SOURCE,)).fetchall())
        candidates, matches = collect_candidates(raw_rows)
        pending = [row for row in candidates if row[:3] not in flagged_before]

        print(f"MOD: {'MARCARE PROVIZORIE' if args.run else 'PREVIZUALIZARE (numai citire)'}")
        print("Randuri brute rugbypy:", len(raw_rows))
        print("Grupuri candidate (2 randuri, statistici concordante):", len(matches))
        print("Linii candidate:", len(candidates))
        print("Dintre acestea, deja marcate:", len(candidates) - len(pending))
        print("Marcaje noi necesare:", len(pending))
        for m in matches[:10]:
            print(f"  {m['player_id']} | {m['date']} vs {m['opponent']} | {m['ids'][0]} / {m['ids'][1]}")
        if len(matches) > 10:
            print(f"  ... si inca {len(matches) - 10} grupuri")

        if args.run:
            with db:
                db.executemany("""
                    INSERT OR IGNORE INTO source_quality_flags
                    (source, source_file, csv_line, reason)
                    VALUES (?, ?, ?, ?)
                """, pending)
            print("Total marcaje rugbypy:", db.execute("""
                SELECT COUNT(*) FROM source_quality_flags WHERE source = ?
            """, (SOURCE,)).fetchone()[0])
            print("Randuri utilizabile provizoriu:", db.execute("""
                SELECT COUNT(*) FROM usable_source_match_rows WHERE source = ?
            """, (SOURCE,)).fetchone()[0])
            print("Nu s-au modificat randurile brute sau CSV-urile.")
        else:
            print("Nu s-a modificat baza de date.")
            print("Pentru marcajele lipsa, repeta comanda cu --run.")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
