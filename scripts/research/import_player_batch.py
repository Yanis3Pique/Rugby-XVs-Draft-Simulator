r"""Preflight and sequentially import a small, explicit batch of rugbypy players.

PowerShell from the project root:
    .\.venv-data\Scripts\python.exe scripts/data/import_player_batch.py 0979bd9d f98ec408
    .\.venv-data\Scripts\python.exe scripts/data/import_player_batch.py 0979bd9d f98ec408 --run

Without --run this is a read-only preview. Delegates each real import to the
existing import_player_stats.py; never overwrites raw CSVs or existing rows.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "staging" / "rugby.sqlite"
RAW_DIR = ROOT / "data" / "raw"
SINGLE_IMPORT = Path(__file__).with_name("import_player_stats.py")
SOURCE = "rugbypy"
MAX_BATCH_SIZE = 3  # Deliberately small until ingestion and quality review are established.


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Preview or safely import a small, explicit batch of rugbypy players."
    )
    parser.add_argument("player_ids", nargs="+", help="rugbypy player IDs from source_players")
    parser.add_argument(
        "--run", action="store_true", help="Actually download/import (default: preview only)"
    )
    args = parser.parse_args()

    ids = [player_id.strip().lower() for player_id in args.player_ids]
    if not 1 <= len(ids) <= MAX_BATCH_SIZE:
        parser.error(f"Alege intre 1 si {MAX_BATCH_SIZE} jucatori per lot.")
    if len(ids) != len(set(ids)):
        parser.error("Acelasi player_id apare de mai multe ori in lot.")
    for player_id in ids:
        if not re.fullmatch(r"[0-9a-f]+", player_id):
            parser.error(f"ID invalid: {player_id!r}")

    if not DB_PATH.is_file():
        print(f"EROARE: nu gasesc SQLite: {DB_PATH}", file=sys.stderr)
        return 1
    if args.run and not SINGLE_IMPORT.is_file():
        print(f"EROARE: lipseste importerul existent: {SINGLE_IMPORT}", file=sys.stderr)
        return 1

    conflicts = []
    to_import = []
    with sqlite3.connect(DB_PATH) as db:
        for player_id in ids:
            player = db.execute(
                "SELECT raw_name FROM source_players WHERE source = ? AND source_player_id = ?",
                (SOURCE, player_id),
            ).fetchone()
            source_file = f"player_{player_id}_rugbypy.csv"
            raw_exists = (RAW_DIR / source_file).exists()
            imported = db.execute(
                "SELECT COUNT(*) FROM source_match_rows WHERE source = ? AND source_player_id = ?",
                (SOURCE, player_id),
            ).fetchone()[0]
            if player is None:
                conflicts.append(f"{player_id}: ID-ul lipseste din source_players")
            elif raw_exists or imported:
                conflicts.append(
                    f"{player_id} ({player[0]}): fisier existent={raw_exists}, "
                    f"randuri SQLite existente={imported}"
                )
            else:
                to_import.append((player_id, player[0]))

    if conflicts:
        print("LOT OPRIT: exista probleme de verificat inainte de orice import:", file=sys.stderr)
        for problem in conflicts:
            print(f"  - {problem}", file=sys.stderr)
        print("Nu s-au descarcat date si nu s-a modificat SQLite.", file=sys.stderr)
        return 1

    print(f"MOD: {'IMPORT REAL' if args.run else 'PREVIZUALIZARE (numai citire)'}")
    print(f"Jucatori in lot: {len(to_import)}")
    for player_id, name in to_import:
        print(f"  {player_id} | {name}")

    if not args.run:
        print("Nu s-au descarcat date si nu s-a modificat SQLite.")
        print("Pentru import, repeta comanda cu --run.")
        return 0

    for i, (player_id, name) in enumerate(to_import, start=1):
        print(f"\n[{i}/{len(to_import)}] {name} ({player_id})", flush=True)
        result = subprocess.run(
            [sys.executable, str(SINGLE_IMPORT), player_id], cwd=ROOT, check=False
        )
        if result.returncode != 0:
            print(f"LOT OPRIT la {player_id}. Jucatorii deja importati raman salvati.", file=sys.stderr)
            return result.returncode
        if i < len(to_import):
            time.sleep(1)

    print(f"\nLOT FINALIZAT: {len(to_import)} jucatori importati. Datele sunt BRUTE, nu validate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
