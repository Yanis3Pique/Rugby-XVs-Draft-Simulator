"""Analyse the curated rugbypy evidence before designing Rugby Draft ratings.

Run from the Rugby Draft Simulator project root:
    .\.venv-data\Scripts\python.exe scripts/data/analyze_rating_coverage.py

Reads:
    data/curated/player_year_evidence.csv

Writes:
    data/curated/rating_coverage_report.json
    data/curated/raw_position_frequency.csv
    data/curated/metric_coverage.csv
    data/curated/player_evidence_volume.csv

This is descriptive only. It does NOT create 1-99 attributes, OVRs, cards,
identity merges, Icons/Heroes, or modify SQLite/raw data.
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import json
import math

ROOT = Path(__file__).resolve().parents[2]


def safe_json(text: str, default):
    try:
        value = json.loads(text or "")
    except (json.JSONDecodeError, TypeError):
        return default
    return value if isinstance(value, type(default)) else default


def integer(value: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def finite_number(value):
    if value is None:
        return None
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--input",
        type=Path,
        default=ROOT / "data/curated/player_year_evidence.csv",
    )
    ap.add_argument(
        "--out",
        type=Path,
        default=ROOT / "data/curated",
    )
    args = ap.parse_args()

    if not args.input.is_file():
        ap.error(f"Cannot find evidence file: {args.input}")

    args.out.mkdir(parents=True, exist_ok=True)

    rows = []
    with args.input.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        required = {
            "source_player_id",
            "raw_name",
            "calendar_year",
            "provisional_candidate_rows",
            "numeric_stats_policy",
            "observed_position_counts_json",
            "metric_totals_and_coverage_json",
        }
        missing = required - set(reader.fieldnames or ())
        if missing:
            ap.error(f"Missing expected columns: {sorted(missing)}")
        rows = list(reader)

    year_counts = Counter()
    policy_counts = Counter()
    position_counts = Counter()

    # Metric aggregation over numerical-policy rows only.
    metric_player_years = Counter()
    metric_observed_match_rows = Counter()
    metric_candidate_match_rows = Counter()
    metric_total_values = defaultdict(float)

    per_player = defaultdict(lambda: {
        "name": "",
        "years": set(),
        "candidate_rows": 0,
        "numeric_candidate_rows": 0,
        "positions": Counter(),
    })

    eligible_player_years = 0
    numeric_candidate_rows_total = 0

    for row in rows:
        pid = row["source_player_id"]
        name = row["raw_name"]
        year = row["calendar_year"]
        policy = row["numeric_stats_policy"]
        candidate_rows = integer(row["provisional_candidate_rows"])

        year_counts[year] += 1
        policy_counts[policy] += 1

        p = per_player[pid]
        p["name"] = name
        p["years"].add(year)
        p["candidate_rows"] += candidate_rows

        positions = safe_json(row["observed_position_counts_json"], {})
        for raw_position, count in positions.items():
            count_i = integer(count)
            if count_i <= 0:
                continue
            position_counts[str(raw_position)] += count_i
            p["positions"][str(raw_position)] += count_i

        if policy != "provisional":
            continue

        eligible_player_years += 1
        numeric_candidate_rows_total += candidate_rows
        p["numeric_candidate_rows"] += candidate_rows

        metrics = safe_json(row["metric_totals_and_coverage_json"], {})
        for metric, payload in metrics.items():
            if not isinstance(payload, dict):
                continue
            observed = integer(payload.get("observed"))
            total = finite_number(payload.get("total"))
            metric_candidate_match_rows[metric] += candidate_rows
            if observed > 0:
                metric_player_years[metric] += 1
                metric_observed_match_rows[metric] += observed
            if total is not None:
                metric_total_values[metric] += total

    # Raw position frequencies.
    position_path = args.out / "raw_position_frequency.csv"
    with position_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(("raw_position", "observed_candidate_rows"))
        for position, count in position_counts.most_common():
            writer.writerow((position, count))

    # Metric coverage.
    metric_path = args.out / "metric_coverage.csv"
    metric_rows = []
    all_metrics = sorted(set(metric_candidate_match_rows) | set(metric_player_years))
    for metric in all_metrics:
        denom = metric_candidate_match_rows[metric]
        observed = metric_observed_match_rows[metric]
        coverage = observed / denom if denom else None
        metric_rows.append((
            metric,
            metric_player_years[metric],
            observed,
            denom,
            round(coverage, 6) if coverage is not None else "",
            round(metric_total_values[metric], 4),
        ))

    metric_rows.sort(
        key=lambda r: (
            -(r[4] if isinstance(r[4], float) else -1),
            r[0],
        )
    )

    with metric_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow((
            "metric",
            "player_years_with_value",
            "match_rows_with_value",
            "candidate_match_rows",
            "match_row_coverage",
            "sum_of_reported_values",
        ))
        writer.writerows(metric_rows)

    # Per-player evidence volume, intentionally descriptive rather than a rating confidence.
    player_path = args.out / "player_evidence_volume.csv"
    player_rows = []
    for pid, p in per_player.items():
        primary_observed = (
            p["positions"].most_common(1)[0][0]
            if p["positions"]
            else ""
        )
        player_rows.append((
            pid,
            p["name"],
            len(p["years"]),
            p["candidate_rows"],
            p["numeric_candidate_rows"],
            primary_observed,
            json.dumps(dict(p["positions"].most_common()), ensure_ascii=False),
        ))
    player_rows.sort(key=lambda r: (-r[4], r[1].casefold(), r[0]))

    with player_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow((
            "source_player_id",
            "raw_name",
            "calendar_years_with_rows",
            "all_provisional_candidate_rows",
            "2022_2025_numeric_candidate_rows",
            "most_observed_raw_position",
            "raw_position_counts_json",
        ))
        writer.writerows(player_rows)

    # Purely descriptive volume bands to understand dataset sparsity.
    volume_bands = Counter()
    for _, _, _, _, numeric_rows, _, _ in player_rows:
        if numeric_rows == 0:
            volume_bands["0"] += 1
        elif numeric_rows <= 2:
            volume_bands["1-2"] += 1
        elif numeric_rows <= 5:
            volume_bands["3-5"] += 1
        elif numeric_rows <= 10:
            volume_bands["6-10"] += 1
        elif numeric_rows <= 20:
            volume_bands["11-20"] += 1
        elif numeric_rows <= 40:
            volume_bands["21-40"] += 1
        else:
            volume_bands["41+"] += 1

    report = {
        "input_player_year_profiles": len(rows),
        "distinct_source_player_ids": len(per_player),
        "player_years_by_calendar_year": dict(sorted(year_counts.items())),
        "player_years_by_numeric_policy": dict(sorted(policy_counts.items())),
        "eligible_2022_2025_player_years": eligible_player_years,
        "eligible_2022_2025_candidate_match_rows": numeric_candidate_rows_total,
        "distinct_raw_position_labels": len(position_counts),
        "top_raw_positions": position_counts.most_common(30),
        "numeric_evidence_volume_bands_per_player": dict(volume_bands),
        "metric_coverage": [
            {
                "metric": r[0],
                "player_years_with_value": r[1],
                "match_rows_with_value": r[2],
                "candidate_match_rows": r[3],
                "match_row_coverage": r[4],
            }
            for r in metric_rows
        ],
        "notes": [
            "Coverage is descriptive source coverage, not ability or rating confidence.",
            "2026 numerical data remain held out by the previous evidence build.",
            "Raw source position labels are not yet Rugby Draft eligibility mappings.",
            "Per-appearance/position normalization and 1-99 ratings are intentionally not computed here.",
            "No source IDs are merged into canonical real-world identities.",
        ],
    }

    report_path = args.out / "rating_coverage_report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Player-year profiles analysed: {len(rows)}")
    print(f"Distinct source player IDs: {len(per_player)}")
    print(f"2022-2025 numerical player-years: {eligible_player_years}")
    print(f"2022-2025 candidate match rows: {numeric_candidate_rows_total}")
    print(f"Distinct raw position labels: {len(position_counts)}")
    print("\nTop 15 raw position labels:")
    for position, count in position_counts.most_common(15):
        print(f"  {position}: {count}")
    print("\nTop metric coverage:")
    for metric, py, observed, denom, coverage, _ in metric_rows[:12]:
        pct = f"{coverage * 100:.1f}%" if isinstance(coverage, float) else "n/a"
        print(f"  {metric}: {pct} ({observed}/{denom} match rows; {py} player-years)")
    print("\nEvidence row-volume bands (2022-2025, per source player ID):")
    for band in ("0", "1-2", "3-5", "6-10", "11-20", "21-40", "41+"):
        print(f"  {band}: {volume_bands.get(band, 0)}")
    print(f"\nReport: {report_path}")
    print(f"Positions: {position_path}")
    print(f"Metrics: {metric_path}")
    print(f"Player volumes: {player_path}")
    print("No ratings, OVRs, cards, identity merges, SQLite changes, or raw-data changes.")


if __name__ == "__main__":
    main()
