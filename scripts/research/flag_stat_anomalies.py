r"""Preview or provisionally flag a conservative rugbypy data-quality pattern.

From the repository root (Windows PowerShell):
    .\.venv-data\Scripts\python.exe scripts/data/flag_stat_anomalies.py
    .\.venv-data\Scripts\python.exe scripts/data/flag_stat_anomalies.py --run

Default is read-only. --run inserts provisional row-level flags only; never
changes raw match rows or CSVs. Existing flags are not overwritten. This rule
reproduces the 2026-only four-identical-statistics check already reviewed.
Duplicate-match detection remains the job of quality_report.py / SQL views.
"""
from __future__ import annotations

import argparse
import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "staging" / "rugby.sqlite"
SOURCE = "rugbypy"
STATS = ("carries", "line_breaks", "tackles_completed", "turnovers_lost")
REASON = "Suspicious identical values across unrelated statistics"


def is_candidate(raw_json: str) -> bool:
    record = json.loads(raw_json)
    if not str(record.get("game_date") or "").startswith("2026"):
        return False
    values = [record.get(field) for field in STATS]
    if any(value is None or str(value).strip() == "" for value in values):
        return False
    try:
        numbers = [float(value) for value in values]
    except (ValueError, TypeError):
        return False
    return all(math.isfinite(number) for number in numbers) and len(set(numbers)) == 1 and numbers[0] >= 3


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Preview or provisionally flag the reviewed four-stat 2026 pattern."
    )
    parser.add_argument("--run", action="store_true", help="Insert missing flags (default: preview only)")
    args = parser.parse_args()

    if not DB_PATH.is_file():
        print(f"EROARE: baza SQLite lipseste: {DB_PATH}", file=sys.stderr)
        return 1

    mode = "rw" if args.run else "ro"
    db = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode={mode}", uri=True)
    try:
        raw_rows = db.execute("""
            SELECT source, source_file, csv_line, raw_json
            FROM source_match_rows
            WHERE source = ?
            ORDER BY source_file, csv_line
        """, (SOURCE,)).fetchall()
        flagged_before = set(db.execute("""
            SELECT source, source_file, csv_line
            FROM source_quality_flags
            WHERE source = ?
        """, (SOURCE,)).fetchall())

        candidates = [
            (source, source_file, csv_line, REASON)
            for source, source_file, csv_line, raw in raw_rows
            if is_candidate(raw)
        ]
        pending = [row for row in candidates if row[:3] not in flagged_before]

        print(f"MOD: {'MARCARE PROVIZORIE' if args.run else 'PREVIZUALIZARE (numai citire)'}")
        print("Randuri brute rugbypy:", len(raw_rows))
        print("Candidati cu patru statistici identice (2026):", len(candidates))
        print("Dintre acestia, deja marcati:", len(candidates) - len(pending))
        print("Marcaje noi necesare:", len(pending))
        for source, filename, line, _ in pending[:10]:
            print(f"  DE MARCAT: {filename}, linia {line}")
        if len(pending) > 10:
            print(f"  ... si inca {len(pending) - 10} linii")

        if args.run:
            with db:
                db.executemany("""
                    INSERT OR IGNORE INTO source_quality_flags
                        (source, source_file, csv_line, reason)
                    VALUES (?, ?, ?, ?)
                """, pending)
            total_flags = db.execute("""
                SELECT COUNT(*) FROM source_quality_flags WHERE source = ?
            """, (SOURCE,)).fetchone()[0]
            usable = db.execute("""
                SELECT COUNT(*) FROM usable_source_match_rows WHERE source = ?
            """, (SOURCE,)).fetchone()[0]
            print("Total marcaje rugbypy:", total_flags)
            print("Randuri utilizabile provizoriu:", usable)
            print("Nu s-au modificat randurile brute sau CSV-urile.")
        else:
            print("Nu s-a modificat baza de date.")
            print("Pentru marcajele lipsa, repeta comanda cu --run.")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
