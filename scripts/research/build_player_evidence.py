"""Build *provisional* yearly player evidence from the complete rugbypy staging DB.

Run from the Rugby Draft Simulator project root:
    .\\.venv-data\\Scripts\\python.exe scripts/data/build_player_evidence.py

This reads SQLite in read-only mode. It does not infer nationalities, clubs, leagues,
position eligibility, 41 attributes, OVR or card classifications. Calendar years
are NOT club/competition seasons. The 2026 numerical stats are held out pending review.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "rugbypy"
# Raw source columns, not the 41 game attributes. No percentage/rate fields,
# and no mixing of ambiguous alternatives such as 'tackles' vs 'tackles_made'.
COUNTING_FIELDS = (
    "carries", "tackles_made", "tackles_missed", "turnovers_won",
    "turnovers_lost", "passes", "kicks", "metres_carried",
    "offloads", "defenders_beaten", "try_assists", "tries",
    "dominant_tackles", "lineouts_won", "penalties_conceded",
    "yellow_cards", "red_cards", "kicks_from_hand", "clean_breaks",
    "conversion_goals", "drop_goals_converted", "penalty_goals", "points",
)


def number(value: object) -> float | None:
    if value is None or str(value).strip() == "":
        return None
    try:
        n = float(value)
    except (ValueError, TypeError):
        return None
    return n if math.isfinite(n) and n >= 0 else None


def date_year(r: dict) -> str:
    date = str(r.get("game_date") or "").strip()
    if len(date) != 8 or not date.isdigit():
        return "UNKNOWN"
    try:
        datetime.strptime(date, "%Y%m%d")
    except ValueError:
        return "UNKNOWN"
    return date[:4]


def opponent_key(r: dict) -> str:
    return str(r.get("team_vs_id") or r.get("team_vs") or "").strip().casefold()


def process_player(
    player_id: str, name: str, records: list[tuple[str, int, dict]], flags: set[tuple[str, int]],
    output: csv.writer, global_counts: Counter,
) -> None:
    match_counts = Counter(str(r.get("match_id") or "").strip() for _, _, r in records if str(r.get("match_id") or "").strip())
    fixture_groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i, (_, _, r) in enumerate(records):
        d = str(r.get("game_date") or "")
        opponent = opponent_key(r)
        mid = str(r.get("match_id") or "").strip()
        if date_year(r) != "UNKNOWN" and opponent and mid:
            fixture_groups[(d, opponent)].append(i)

    # Same player, date and opponent, exactly two distinct match IDs and matching
    # *observed* carries & tackles. This is a review candidate, not a canonical merge.
    cross_id_candidates: set[int] = set()
    for indices in fixture_groups.values():
        if len(indices) != 2:
            continue
        a, b = (records[i][2] for i in indices)
        if str(a.get("match_id") or "").strip() == str(b.get("match_id") or "").strip():
            continue
        aa, ab = number(a.get("carries")), number(b.get("carries"))
        ta, tb = number(a.get("tackles_made")), number(b.get("tackles_made"))
        if None not in (aa, ab, ta, tb) and aa == ab and ta == tb:
            cross_id_candidates.update(indices)

    by_year: dict[str, dict] = {}
    for i, (source_file, csv_line, r) in enumerate(records):
        year = date_year(r)
        if year not in by_year:
            by_year[year] = {
                "raw": 0, "candidate": 0, "source_flag": 0,
                "duplicate_match_id": 0, "duplicate_fixture": 0,
                "teams": Counter(), "positions": Counter(),
                "metrics": {f: [0.0, 0] for f in COUNTING_FIELDS},
            }
        out = by_year[year]
        out["raw"] += 1
        global_counts["raw_rows"] += 1
        mid = str(r.get("match_id") or "").strip()
        is_flagged = (source_file, csv_line) in flags
        is_mid_dupe = bool(mid and match_counts[mid] > 1)
        is_fixture = i in cross_id_candidates
        if is_flagged:
            out["source_flag"] += 1
            global_counts["source_flag_rows"] += 1
        if is_mid_dupe:
            out["duplicate_match_id"] += 1
            global_counts["duplicate_match_id_rows"] += 1
        if is_fixture:
            out["duplicate_fixture"] += 1
            global_counts["possible_duplicate_fixture_rows"] += 1
        # Conservatively exclude unresolved duplicate appearances, even where
        # one record carries additional information. Do not choose a winner.
        if is_flagged or is_mid_dupe or is_fixture:
            continue
        out["candidate"] += 1
        global_counts["provisional_candidate_rows"] += 1
        out["teams"][str(r.get("team") or "UNKNOWN")] += 1
        out["positions"][str(r.get("position") or "UNKNOWN")] += 1
        # 2026 records are kept for presence/position evidence, not used as
        # numeric inputs until systemic four-field anomalies are investigated.
        if year in ("UNKNOWN", "2026"):
            continue
        for field, pair in out["metrics"].items():
            v = number(r.get(field))
            if v is not None:
                pair[0] += v
                pair[1] += 1

    for year, values in sorted(by_year.items()):
        eligible_stats = year not in ("UNKNOWN", "2026")
        metrics = {
            field: {"total": round(total, 4), "observed": count}
            if count else {"total": None, "observed": 0}
            for field, (total, count) in values["metrics"].items()
        } if eligible_stats else {}
        output.writerow((
            SOURCE, player_id, name, year, values["raw"], values["candidate"],
            values["source_flag"], values["duplicate_match_id"],
            values["duplicate_fixture"],
            "provisional" if eligible_stats else "hold_2026" if year == "2026" else "unknown_date",
            json.dumps(dict(sorted(values["teams"].items())), ensure_ascii=False),
            json.dumps(dict(sorted(values["positions"].items())), ensure_ascii=False),
            json.dumps(metrics, ensure_ascii=False, separators=(",", ":")),
        ))
        global_counts["year_profiles"] += 1
        if year == "2026":
            global_counts["held_2026_candidate_rows"] += values["candidate"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--db", type=Path, default=ROOT / "data/staging/rugby.sqlite")
    ap.add_argument("--out", type=Path, default=ROOT / "data/curated")
    args = ap.parse_args()
    if not args.db.is_file():
        ap.error(f"Cannot find staging database: {args.db}")
    args.out.mkdir(parents=True, exist_ok=True)
    profiles = args.out / "player_year_evidence.csv"
    registry_file = args.out / "source_player_registry.csv"
    report = args.out / "evidence_build_report.json"
    counts: Counter = Counter()

    db_uri = args.db.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(db_uri, uri=True) as db:
        registry = dict(db.execute(
            "SELECT source_player_id, raw_name FROM source_players WHERE source=?",
            (SOURCE,),
        ))
        flags = set(db.execute(
            "SELECT source_file, csv_line FROM source_quality_flags WHERE source=?",
            (SOURCE,),
        ))
        with registry_file.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.writer(fh)
            writer.writerow(("source", "source_player_id", "raw_name"))
            for pid, name in sorted(registry.items(), key=lambda kv: kv[1].casefold()):
                writer.writerow((SOURCE, pid, name))
        with profiles.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.writer(fh)
            writer.writerow((
                "source", "source_player_id", "raw_name", "calendar_year",
                "raw_rows", "provisional_candidate_rows", "source_flag_rows",
                "repeated_match_id_rows", "possible_duplicate_fixture_rows",
                "numeric_stats_policy", "observed_team_counts_json",
                "observed_position_counts_json", "metric_totals_and_coverage_json",
            ))
            cursor = db.execute(
                "SELECT source_player_id, source_file, csv_line, raw_json "
                "FROM source_match_rows WHERE source=? "
                "ORDER BY source_player_id, source_file, csv_line",
                (SOURCE,),
            )
            current_id: str | None = None
            records: list[tuple[str, int, dict]] = []
            for pid, filename, line, raw in cursor:
                if current_id is not None and pid != current_id:
                    process_player(current_id, registry.get(current_id, ""), records, flags, writer, counts)
                    counts["players_with_raw_rows"] += 1
                    records = []
                current_id = pid
                records.append((filename, line, json.loads(raw)))
            if current_id is not None:
                process_player(current_id, registry.get(current_id, ""), records, flags, writer, counts)
                counts["players_with_raw_rows"] += 1

    summary = {
        "source": SOURCE,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "registered_source_ids": len(registry),
        **dict(counts),
        "not_a_game_card": True,
        "notes": [
            "Source-local player IDs are not verified unique real-world people.",
            "Year means calendar year, NOT competition season or card edition.",
            "2026 numerical statistics are held out; 2026 appearance/team/position counts remain provisional.",
            "Duplicate candidates are excluded from aggregation, NOT reconciled.",
            "Metrics are raw totals with nonmissing coverage, NOT 41 game attributes or OVR.",
            "Source team names do not establish nationality, club or league for chemistry.",
            "No upstream data reuse rights are asserted by this export.",
        ],
    }
    report.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Registered source IDs: {len(registry)}")
    print(f"Players with match rows: {counts['players_with_raw_rows']}")
    print(f"Raw match-stat rows processed: {counts['raw_rows']}")
    print(f"Player-year evidence profiles: {counts['year_profiles']}")
    print(f"Potential repeated-match-ID rows: {counts['duplicate_match_id_rows']}")
    print(f"Potential same-fixture/different-ID rows: {counts['possible_duplicate_fixture_rows']}")
    print(f"Held 2026 numerical data: {counts['held_2026_candidate_rows']} candidate rows")
    print(f"Output: {profiles}")
    print(f"Output: {registry_file}")
    print(f"Report: {report}")
    print("SQLite/raw CSVs unchanged. No ratings, card editions or identity merges.")


if __name__ == "__main__":
    main()
