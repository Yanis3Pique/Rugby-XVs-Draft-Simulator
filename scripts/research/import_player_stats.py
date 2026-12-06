r"""Import a single rugbypy player's raw match rows without modifying game content.

Run from the project root (PowerShell):
    .\.venv-data\Scripts\python.exe scripts/data/import_player_stats.py c2aaed99

The script preserves the entire fetched CSV and every source row. Duplicate
matches and questionable statistics are intentionally NOT removed or rated here.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
import sys
from pathlib import Path

from rugbypy.player import fetch_player_stats


ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "staging" / "rugby.sqlite"
RAW_DIR = ROOT / "data" / "raw"
SOURCE = "rugbypy"


def main() -> int:
    parser = argparse.ArgumentParser(description="Download and store one rugbypy player's raw match stats.")
    parser.add_argument("player_id", help="rugbypy ID from the source_players table (e.g. c2aaed99)")
    args = parser.parse_args()
    player_id = args.player_id.strip()

    if not player_id or not all(c in "0123456789abcdefABCDEF" for c in player_id):
        parser.error("player_id trebuie sa contina doar caractere hexazecimale (0-9, a-f).")

    source_file = f"player_{player_id.lower()}_rugbypy.csv"
    output = RAW_DIR / source_file

    if not DB_PATH.is_file():
        print(f"EROARE: nu gasesc baza de date: {DB_PATH}", file=sys.stderr)
        return 1
    if output.exists():
        print(f"EROARE: fisierul exista deja: {output}", file=sys.stderr)
        print("Nu suprascriu date brute sau marcaje de calitate; opreste-te si verifica.", file=sys.stderr)
        return 1

    with sqlite3.connect(DB_PATH) as db:
        existing = db.execute(
            "SELECT raw_name FROM source_players WHERE source = ? AND source_player_id = ?",
            (SOURCE, player_id),
        ).fetchone()
        if existing is None:
            print(f"EROARE: ID-ul {player_id} nu exista in registrul rugbypy din SQLite.", file=sys.stderr)
            return 1

    print(f"Jucator: {existing[0]} | rugbypy ID: {player_id}")
    print("Descarc statisticile... (poate dura putin)", flush=True)
    stats = fetch_player_stats(player_id=player_id)

    if stats is None or stats.empty:
        print("Nu s-au primit statistici; nu am modificat nimic.")
        return 1

    missing = {"player_id", "match_id"} - set(stats.columns)
    if missing:
        print(f"EROARE: lipsesc coloanele obligatorii: {sorted(missing)}", file=sys.stderr)
        return 1

    csv_text = stats.to_csv(index=False)
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if len(rows) != len(stats):
        print("EROARE: numarul de randuri CSV nu coincide cu rezultatul API.", file=sys.stderr)
        return 1
    if any(row["player_id"] != player_id for row in rows):
        print("EROARE: rezultatul contine un alt player_id; nu import.", file=sys.stderr)
        return 1

    data = [
        (
            SOURCE,
            source_file,
            csv_line,
            row["player_id"],
            row["match_id"] or None,
            json.dumps(row, ensure_ascii=False),
        )
        for csv_line, row in enumerate(rows, start=2)
    ]

    # Save the original batch before importing it. Avoid modifying previous files.
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8-sig", newline="") as file:
        file.write(csv_text)

    try:
        with sqlite3.connect(DB_PATH) as db:
            db.executemany(
                """
                INSERT INTO source_match_rows
                    (source, source_file, csv_line, source_player_id, match_id, raw_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                data,
            )
            count = db.execute(
                "SELECT COUNT(*) FROM source_match_rows WHERE source = ? AND source_file = ?",
                (SOURCE, source_file),
            ).fetchone()[0]
            if count != len(rows):
                raise ValueError(f"Verificarea a esuat: {count} randuri in SQLite, {len(rows)} in CSV")
    except Exception:
        # Keep the source file so a failed DB import cannot destroy raw data.
        print(f"Importul SQLite a esuat. CSV-ul ramane salvat la {output}.", file=sys.stderr)
        raise

    print(f"Randuri descarcate: {len(rows)}")
    print(f"Randuri stocate in SQLite: {count}")
    print(f"CSV brut: {output.relative_to(ROOT)}")
    print("Nota: datele sunt BRUTE; duplicatele si valorile suspecte nu au fost validate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
