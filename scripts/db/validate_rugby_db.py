#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path

EXPECTED_ATTRIBUTES = 41


def args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Validate the Rugby Draft content database.")
    p.add_argument("--db", required=True, type=Path)
    p.add_argument("--players-csv", type=Path)
    p.add_argument("--expect-players", type=int, default=9223)
    return p.parse_args()


def fail(msg: str) -> None:
    raise SystemExit(f"FAIL: {msg}")


def main() -> None:
    a = args()
    if not a.db.exists():
        fail(f"DB not found: {a.db}")

    conn = sqlite3.connect(a.db)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    if integrity != "ok":
        fail(f"integrity_check: {integrity}")
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    if fk:
        fail(f"foreign_key_check returned {len(fk)} rows")

    players = conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]
    if players != a.expect_players:
        fail(f"players={players}, expected={a.expect_players}")

    editions = conn.execute("SELECT COUNT(*) FROM player_editions WHERE is_current=1").fetchone()[0]
    profiles = conn.execute("SELECT COUNT(*) FROM rating_profiles").fetchone()[0]
    attrs = conn.execute("SELECT COUNT(*) FROM rating_attribute_values").fetchone()[0]
    if editions != players or profiles != players:
        fail(f"current editions={editions}, profiles={profiles}, players={players}")
    if attrs != players * EXPECTED_ATTRIBUTES:
        fail(f"attribute rows={attrs}, expected={players * EXPECTED_ATTRIBUTES}")

    wrong_attr_profiles = conn.execute("""
        SELECT rating_profile_id, COUNT(*) AS n
        FROM rating_attribute_values
        GROUP BY rating_profile_id
        HAVING COUNT(*) <> ?
        LIMIT 10
    """, (EXPECTED_ATTRIBUTES,)).fetchall()
    if wrong_attr_profiles:
        fail(f"profiles without exactly {EXPECTED_ATTRIBUTES} attributes: {wrong_attr_profiles}")

    bad_attr = conn.execute("SELECT COUNT(*) FROM rating_attribute_values WHERE value NOT BETWEEN 1 AND 99").fetchone()[0]
    bad_ovr = conn.execute("SELECT COUNT(*) FROM rating_profiles WHERE overall_rating IS NOT NULL AND overall_rating NOT BETWEEN 1 AND 99").fetchone()[0]
    if bad_attr or bad_ovr:
        fail(f"out-of-range: attributes={bad_attr}, OVR={bad_ovr}")

    retired_with_ovr = conn.execute("""
        SELECT COUNT(*)
        FROM players p
        JOIN player_editions e ON e.player_id=p.id AND e.is_current=1
        JOIN rating_profiles r ON r.edition_id=e.id
        WHERE p.status_category='RETIRED' AND r.overall_rating IS NOT NULL
    """).fetchone()[0]
    if retired_with_ovr:
        fail(f"retired players with numeric OVR={retired_with_ovr}")

    draft_bad = conn.execute("""
        SELECT COUNT(*)
        FROM v_draft_pool
        WHERE overall_rating IS NULL OR status_category='RETIRED'
    """).fetchone()[0]
    if draft_bad:
        fail(f"invalid rows in draft pool={draft_bad}")

    multi_current_team = conn.execute("""
        SELECT COUNT(*) FROM (
            SELECT player_id FROM player_team_memberships
            WHERE is_current=1 GROUP BY player_id HAVING COUNT(*) > 1
        )
    """).fetchone()[0]
    if multi_current_team:
        fail(f"players with multiple current teams={multi_current_team}")

    if a.players_csv:
        with a.players_csv.open("r", encoding="utf-8-sig", newline="") as f:
            csv_rows = list(csv.DictReader(f))
        if len(csv_rows) != players:
            fail(f"CSV rows={len(csv_rows)} but DB players={players}")
        csv_ids = {r["source_player_id"] for r in csv_rows}
        db_ids = {r[0] for r in conn.execute("SELECT source_player_id FROM players")}
        if csv_ids != db_ids:
            fail(f"CSV/DB player ID mismatch: csv-only={len(csv_ids-db_ids)}, db-only={len(db_ids-csv_ids)}")

    null_ovr = conn.execute("SELECT COUNT(*) FROM rating_profiles WHERE overall_rating IS NULL").fetchone()[0]
    draft_count = conn.execute("SELECT COUNT(*) FROM v_draft_pool").fetchone()[0]
    teams = conn.execute("SELECT COUNT(*) FROM teams").fetchone()[0]
    comps = conn.execute("SELECT COUNT(*) FROM competitions").fetchone()[0]
    positions = conn.execute("SELECT COUNT(*) FROM positions").fetchone()[0]

    top = conn.execute("""
        SELECT name, overall_rating, current_team, primary_position
        FROM v_current_players
        WHERE overall_rating IS NOT NULL
        ORDER BY overall_rating DESC, name
        LIMIT 10
    """).fetchall()

    print("PASS: database validation succeeded")
    print(f"  players            = {players:,}")
    print(f"  teams              = {teams:,}")
    print(f"  competitions       = {comps:,}")
    print(f"  positions          = {positions:,}")
    print(f"  attribute values   = {attrs:,}")
    print(f"  draft pool         = {draft_count:,}")
    print(f"  NULL OVR           = {null_ovr:,}")
    print("  top current ratings:")
    for r in top:
        print(f"    {r['overall_rating']:>2}  {r['name']} — {r['current_team'] or '-'} — {r['primary_position'] or '-'}")

    conn.close()


if __name__ == "__main__":
    main()
