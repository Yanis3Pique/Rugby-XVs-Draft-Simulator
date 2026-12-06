r"""Create a read-only candidate-quality report from the local rugbypy staging DB.

Run from the repository root:
    .\.venv-data\Scripts\python.exe scripts/data/quality_report.py

Never flags/removes records or treats candidate issues as confirmed errors.
The only output it writes is data/staging/quality_candidates.csv.
"""
from __future__ import annotations

import csv
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "data" / "staging" / "rugby.sqlite"
OUTPUT = ROOT / "data" / "staging" / "quality_candidates.csv"
SOURCE = "rugbypy"
FIELDS = ("carries", "line_breaks", "tackles_completed", "turnovers_lost")
HEADERS = (
    "reason", "already_flagged", "source_player_id", "player_name", "game_date",
    "team", "opponent", "match_id", "source_file", "csv_line", "related_match_ids",
)


def normalized(value: object) -> str:
    return "" if value is None else str(value).strip()


def main() -> None:
    if not DB.is_file():
        raise SystemExit(f"Nu gasesc baza de date: {DB}")

    # Read-only: never change manually reviewed flags or raw records.
    with sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True) as db:
        raw_rows = db.execute("""
            SELECT r.source, r.source_file, r.csv_line, r.source_player_id,
                   r.match_id, r.raw_json, p.raw_name
            FROM source_match_rows AS r
            LEFT JOIN source_players AS p
              ON p.source = r.source AND p.source_player_id = r.source_player_id
            WHERE r.source = ?
            ORDER BY r.source_player_id, r.source_file, r.csv_line
        """, (SOURCE,)).fetchall()
        flagged = set(db.execute("""
            SELECT source, source_file, csv_line
            FROM source_quality_flags WHERE source = ?
        """, (SOURCE,)).fetchall())

    entries = []
    by_id = defaultdict(list)
    by_date_opponent = defaultdict(list)
    for source, filename, line, player_id, match_id, raw, fallback_name in raw_rows:
        record = json.loads(raw)
        item = {
            "key": (source, filename, line),
            "player_id": player_id,
            "player_name": normalized(record.get("name")) or fallback_name or "",
            "date": normalized(record.get("game_date")),
            "team": normalized(record.get("team")),
            "opponent": normalized(record.get("team_vs")),
            "opponent_id": normalized(record.get("team_vs_id")),
            "match_id": normalized(match_id),
            "stats": record,
        }
        entries.append(item)
        if item["match_id"]:
            by_id[(source, player_id, item["match_id"])].append(item)
        if item["date"] and item["opponent_id"]:
            by_date_opponent[(source, player_id, item["date"], item["opponent_id"])].append(item)

    found = {}  # (source, file, csv line, issue) -> one report row

    def add(item: dict, reason: str, related_match_ids: str = "") -> None:
        source, filename, line = item["key"]
        found[(source, filename, line, reason)] = {
            "reason": reason,
            "already_flagged": "yes" if item["key"] in flagged else "no",
            "source_player_id": item["player_id"],
            "player_name": item["player_name"],
            "game_date": item["date"],
            "team": item["team"],
            "opponent": item["opponent"],
            "match_id": item["match_id"],
            "source_file": filename,
            "csv_line": line,
            "related_match_ids": related_match_ids,
        }

    for group in by_id.values():
        if len(group) > 1:
            for item in group:
                add(item, "same_player_match_id")

    for group in by_date_opponent.values():
        distinct_ids = sorted({item["match_id"] for item in group if item["match_id"]})
        if len(distinct_ids) > 1:
            for item in group:
                add(item, "same_player_date_opponent_different_match_id", " | ".join(distinct_ids))

    for item in entries:
        values = [normalized(item["stats"].get(k)) for k in FIELDS]
        if not all(values):
            continue
        try:
            numbers = [float(v) for v in values]
        except ValueError:
            continue
        if len(set(numbers)) == 1 and numbers[0] >= 3:
            add(item, "four_unrelated_stats_identical")

    output_rows = sorted(
        found.values(),
        key=lambda row: (row["source_player_id"], row["game_date"], row["source_file"], row["csv_line"], row["reason"]),
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(output_rows)

    print("RAPORT CANDIDATI (SQLite numai citire)")
    print("Randuri brute:", len(entries))
    print("Linii deja marcate in SQLite:", len(flagged))
    print("Linii distincte de verificat:", len({(r["source_file"], r["csv_line"]) for r in output_rows}))
    for reason in ("same_player_match_id", "same_player_date_opponent_different_match_id", "four_unrelated_stats_identical"):
        print(f"  {reason}: {sum(r['reason'] == reason for r in output_rows)}")
    print("Raport:", OUTPUT.relative_to(ROOT))
    print("Nu s-au modificat SQLite, CSV-urile brute sau marcajele existente.")


if __name__ == "__main__":
    main()
