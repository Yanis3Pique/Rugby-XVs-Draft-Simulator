#!/usr/bin/env python3
"""Build the canonical Rugby Draft content SQLite database.

Inputs (relative to project root):
  data/curated/master/players_master_2026-09-28.csv
  data/curated/master/coaches_master_2026-09-28.csv

Output:
  data/curated/rugby_draft_content.sqlite
  data/curated/rugby_draft_content_build_report.json

The script intentionally does NOT recalculate player OVRs. The frozen OVR in the
player master is authoritative. The 41 detailed attributes are imported exactly
as stored in the CSV.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

EXPECTED_PLAYER_ROWS = 9223
EXPECTED_COACH_ASSIGNMENTS = 510

ATTRIBUTE_COLUMNS = [
    "acceleration",
    "sprintSpeed",
    "agility",
    "evasion",
    "shortPassing",
    "longPassing",
    "ruckDelivery",
    "offloading",
    "ballHandling",
    "aerialContesting",
    "placeKicking",
    "dropKicking",
    "kickingDistance",
    "handKickAccuracy",
    "restartKicking",
    "contactCarrying",
    "finishing",
    "runningLines",
    "supportPlay",
    "tackleTechnique",
    "tacklePower",
    "defensivePositioning",
    "defensiveReading",
    "strength",
    "stamina",
    "balance",
    "repeatEffort",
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
    "decisionMaking",
    "gameManagement",
    "composure",
    "discipline",
]

HEADLINE_COLUMNS = ["PAC", "PAS", "KIC", "ATK", "DEF", "PHY", "SET", "TAC"]

PLAYER_REQUIRED_COLUMNS = {
    "as_of_date",
    "source_player_id",
    "name",
    "nationality",
    "nation_id",
    "team",
    "team_canonical",
    "team_type",
    "rating",
    "rating_version",
    "primary_position",
    "alternate_positions",
    "eligible_positions_best_effort",
    "all_observed_positions",
    "current_team",
    "club_id",
    "league_id",
    "league_name",
    "format_guess",
    "current_ovr",
    "confidence",
    "nationality_confidence",
    "team_confidence",
    "position_confidence",
    "review_required",
    "external_player_data_url",
    "model_ovrs_json",
    *HEADLINE_COLUMNS,
    *ATTRIBUTE_COLUMNS,
}

COACH_REQUIRED_COLUMNS = {
    "coach_id",
    "coach_name",
    "team",
    "team_id",
    "team_type",
    "competition",
    "rugby_format",
    "in_player_master",
    "team_active_as_of_2026_09_27",
    "coach_role",
    "coach_status",
    "confidence",
    "source_url",
    "notes",
    "as_of_date",
}


class BuildError(RuntimeError):
    pass


@dataclass(frozen=True)
class TeamSeed:
    team_id: str
    display_name: str
    team_type: str | None = None
    league_id: str | None = None
    league_name: str | None = None
    rugby_format_hint: str | None = None
    source_flag: str = ""


def project_root_from_script() -> Path:
    # scripts/content/build_content_db.py -> project root is parents[2]
    return Path(__file__).resolve().parents[2]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def normalize_person_name(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "")
    value = re.sub(r"\s+", " ", value.strip())
    return value.casefold()


def coach_person_id(name: str) -> str:
    normalized = normalize_person_name(name)
    digest = hashlib.sha1(normalized.encode("utf-8")).hexdigest()[:12]
    return f"coach-person-{digest}"


def parse_bool(value: str, *, field: str) -> int:
    v = (value or "").strip().casefold()
    if v in {"true", "1", "yes", "y"}:
        return 1
    if v in {"false", "0", "no", "n"}:
        return 0
    raise BuildError(f"Invalid boolean for {field}: {value!r}")


def parse_int(value: str, *, field: str, minimum: int | None = None, maximum: int | None = None) -> int:
    try:
        result = int(float((value or "").strip()))
    except ValueError as exc:
        raise BuildError(f"Invalid integer for {field}: {value!r}") from exc
    if minimum is not None and result < minimum:
        raise BuildError(f"{field}={result} is below minimum {minimum}")
    if maximum is not None and result > maximum:
        raise BuildError(f"{field}={result} is above maximum {maximum}")
    return result


def parse_float_or_none(value: str) -> float | None:
    v = (value or "").strip()
    if not v:
        return None
    try:
        return float(v)
    except ValueError as exc:
        raise BuildError(f"Invalid float: {value!r}") from exc


def normalize_format(value: str) -> str:
    v = (value or "").strip().casefold()
    if v in {"xv", "15", "15s", "fifteens"}:
        return "XV"
    if v in {"vii", "7", "7s", "sevens"}:
        return "Sevens"
    raise BuildError(f"Unknown rugby format: {value!r}")


def read_csv(path: Path, required_columns: set[str]) -> tuple[list[dict[str, str]], list[str]]:
    if not path.exists():
        raise BuildError(f"Missing input file: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise BuildError(f"CSV has no header: {path}")
        missing = sorted(required_columns - set(reader.fieldnames))
        if missing:
            raise BuildError(f"{path.name} is missing required columns: {missing}")
        rows = list(reader)
        return rows, list(reader.fieldnames)


def validate_player_rows(rows: list[dict[str, str]]) -> None:
    if len(rows) != EXPECTED_PLAYER_ROWS:
        raise BuildError(f"Expected {EXPECTED_PLAYER_ROWS} players, found {len(rows)}")

    ids = [r["source_player_id"].strip() for r in rows]
    if any(not x for x in ids):
        raise BuildError("At least one player has an empty source_player_id")
    duplicates = sorted(k for k, v in _counts(ids).items() if v > 1)
    if duplicates:
        raise BuildError(f"Duplicate player IDs: {duplicates[:10]}")

    for row_no, r in enumerate(rows, start=2):
        pid = r["source_player_id"].strip()
        if not r["name"].strip():
            raise BuildError(f"Player row {row_no} ({pid}) has empty name")
        if not r["club_id"].strip():
            raise BuildError(f"Player row {row_no} ({pid}) has empty club_id")
        if not r["primary_position"].strip():
            raise BuildError(f"Player row {row_no} ({pid}) has empty primary_position")

        rating = parse_int(r["rating"], field=f"{pid}.rating", minimum=1, maximum=99)
        current_ovr = parse_int(r["current_ovr"], field=f"{pid}.current_ovr", minimum=1, maximum=99)
        if rating != current_ovr:
            raise BuildError(
                f"Frozen rating mismatch for {pid}: rating={rating}, current_ovr={current_ovr}. "
                "The build will not choose between them automatically."
            )

        normalize_format(r["format_guess"])

        for attr in ATTRIBUTE_COLUMNS:
            parse_int(r[attr], field=f"{pid}.{attr}", minimum=1, maximum=99)
        for stat in HEADLINE_COLUMNS:
            parse_int(r[stat], field=f"{pid}.{stat}", minimum=1, maximum=99)

        # Validate JSON fields that the application may later inspect.
        try:
            json.loads(r["model_ovrs_json"])
        except json.JSONDecodeError as exc:
            raise BuildError(f"Invalid model_ovrs_json for {pid}") from exc

        positions = split_positions(r["eligible_positions_best_effort"])
        if not positions:
            raise BuildError(f"Player {pid} has no eligible positions")
        if r["primary_position"].strip() not in positions:
            raise BuildError(
                f"Player {pid} primary position {r['primary_position']!r} is not present in "
                f"eligible_positions_best_effort={positions!r}"
            )


def validate_coach_rows(rows: list[dict[str, str]]) -> None:
    if len(rows) != EXPECTED_COACH_ASSIGNMENTS:
        raise BuildError(f"Expected {EXPECTED_COACH_ASSIGNMENTS} coach assignments, found {len(rows)}")

    assignment_ids = [r["coach_id"].strip() for r in rows]
    duplicates = sorted(k for k, v in _counts(assignment_ids).items() if v > 1)
    if duplicates:
        raise BuildError(f"Duplicate coach assignment IDs: {duplicates[:10]}")

    team_names_by_id: dict[str, set[str]] = defaultdict(set)
    for row_no, r in enumerate(rows, start=2):
        assignment_id = r["coach_id"].strip()
        if not assignment_id:
            raise BuildError(f"Coach row {row_no} has empty coach_id")
        if not r["coach_name"].strip():
            raise BuildError(f"Coach row {row_no} ({assignment_id}) has empty coach_name")
        if not r["team_id"].strip() or not r["team"].strip():
            raise BuildError(f"Coach row {row_no} ({assignment_id}) has empty team/team_id")
        normalize_format(r["rugby_format"])
        parse_bool(r["in_player_master"], field=f"{assignment_id}.in_player_master")
        parse_bool(r["team_active_as_of_2026_09_27"], field=f"{assignment_id}.team_active")
        team_names_by_id[r["team_id"].strip()].add(r["team"].strip())

    conflicting = {k: sorted(v) for k, v in team_names_by_id.items() if len(v) > 1}
    if conflicting:
        first = next(iter(conflicting.items()))
        raise BuildError(f"Coach team_id maps to multiple team names: {first}")


def _counts(values: Iterable[str]) -> dict[str, int]:
    result: dict[str, int] = defaultdict(int)
    for value in values:
        result[value] += 1
    return dict(result)


def split_positions(raw: str) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for piece in (raw or "").split("|"):
        pos = piece.strip()
        if not pos or pos.upper() == "NONE" or pos in seen:
            continue
        seen.add(pos)
        result.append(pos)
    return result


def create_schema(conn: sqlite3.Connection) -> None:
    attr_defs = ",\n".join(
        f'    "{attr}" INTEGER NOT NULL CHECK("{attr}" BETWEEN 1 AND 99)' for attr in ATTRIBUTE_COLUMNS
    )

    conn.executescript(
        f"""
        PRAGMA foreign_keys = ON;

        CREATE TABLE content_metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE teams (
            team_id TEXT PRIMARY KEY,
            display_name TEXT NOT NULL,
            team_type TEXT,
            league_id TEXT,
            league_name TEXT,
            rugby_format_hint TEXT CHECK(rugby_format_hint IN ('XV', 'Sevens') OR rugby_format_hint IS NULL),
            source_flags_json TEXT NOT NULL
        );

        CREATE TABLE players (
            player_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            nationality TEXT NOT NULL,
            nation_id TEXT NOT NULL,
            current_team_id TEXT NOT NULL REFERENCES teams(team_id),
            current_team_name TEXT NOT NULL,
            team_type TEXT,
            league_id TEXT,
            league_name TEXT,
            current_ovr INTEGER NOT NULL CHECK(current_ovr BETWEEN 1 AND 99),
            source_rating INTEGER NOT NULL CHECK(source_rating BETWEEN 1 AND 99),
            rating_version TEXT NOT NULL,
            primary_position TEXT NOT NULL,
            rugby_format_hint TEXT NOT NULL CHECK(rugby_format_hint IN ('XV', 'Sevens')),
            as_of_date TEXT NOT NULL,
            confidence TEXT,
            nationality_confidence TEXT,
            team_confidence TEXT,
            position_confidence REAL,
            review_required TEXT,
            all_observed_positions TEXT,
            eligible_positions_raw TEXT NOT NULL,
            alternate_positions_raw TEXT,
            external_player_data_url TEXT,
            model_ovrs_json TEXT NOT NULL,
            pac INTEGER NOT NULL CHECK(pac BETWEEN 1 AND 99),
            pas INTEGER NOT NULL CHECK(pas BETWEEN 1 AND 99),
            kic INTEGER NOT NULL CHECK(kic BETWEEN 1 AND 99),
            atk INTEGER NOT NULL CHECK(atk BETWEEN 1 AND 99),
            def INTEGER NOT NULL CHECK(def BETWEEN 1 AND 99),
            phy INTEGER NOT NULL CHECK(phy BETWEEN 1 AND 99),
            set_stat INTEGER NOT NULL CHECK(set_stat BETWEEN 1 AND 99),
            tac INTEGER NOT NULL CHECK(tac BETWEEN 1 AND 99),
            source_row_json TEXT NOT NULL
        );

        CREATE TABLE player_attributes (
            player_id TEXT PRIMARY KEY REFERENCES players(player_id) ON DELETE CASCADE,
{attr_defs}
        );

        CREATE TABLE player_positions (
            player_id TEXT NOT NULL REFERENCES players(player_id) ON DELETE CASCADE,
            position TEXT NOT NULL,
            ordinal INTEGER NOT NULL CHECK(ordinal >= 0),
            is_primary INTEGER NOT NULL CHECK(is_primary IN (0, 1)),
            rugby_format TEXT NOT NULL CHECK(rugby_format IN ('XV', 'Sevens')),
            PRIMARY KEY (player_id, position)
        );

        CREATE TABLE coach_people (
            coach_person_id TEXT PRIMARY KEY,
            coach_name TEXT NOT NULL,
            normalized_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE coach_assignments (
            assignment_id TEXT PRIMARY KEY,
            coach_person_id TEXT NOT NULL REFERENCES coach_people(coach_person_id),
            team_id TEXT NOT NULL REFERENCES teams(team_id),
            competition TEXT,
            rugby_format TEXT NOT NULL CHECK(rugby_format IN ('XV', 'Sevens')),
            in_player_master INTEGER NOT NULL CHECK(in_player_master IN (0, 1)),
            team_active INTEGER NOT NULL CHECK(team_active IN (0, 1)),
            coach_role TEXT NOT NULL,
            coach_status TEXT NOT NULL,
            confidence TEXT NOT NULL,
            source_url TEXT,
            notes TEXT,
            as_of_date TEXT NOT NULL,
            source_row_json TEXT NOT NULL
        );

        CREATE INDEX idx_players_name ON players(name);
        CREATE INDEX idx_players_nation ON players(nation_id);
        CREATE INDEX idx_players_team ON players(current_team_id);
        CREATE INDEX idx_players_primary_position ON players(primary_position);
        CREATE INDEX idx_player_positions_position ON player_positions(position);
        CREATE INDEX idx_coach_people_name ON coach_people(coach_name);
        CREATE INDEX idx_coach_assignments_team ON coach_assignments(team_id);
        CREATE INDEX idx_coach_assignments_format ON coach_assignments(rugby_format);
        """
    )


def merge_team(target: dict[str, dict], seed: TeamSeed) -> None:
    if not seed.team_id:
        raise BuildError(f"Cannot insert team without team_id: {seed}")
    if not seed.display_name:
        raise BuildError(f"Cannot insert team without display_name: {seed}")

    existing = target.get(seed.team_id)
    if existing is None:
        target[seed.team_id] = {
            "team_id": seed.team_id,
            "display_name": seed.display_name,
            "team_type": seed.team_type or "",
            "league_id": seed.league_id or "",
            "league_name": seed.league_name or "",
            "rugby_format_hint": seed.rugby_format_hint,
            "source_flags": {seed.source_flag} if seed.source_flag else set(),
        }
        return

    if existing["display_name"] != seed.display_name:
        raise BuildError(
            f"Team ID collision: {seed.team_id!r} maps to both "
            f"{existing['display_name']!r} and {seed.display_name!r}"
        )

    for field, value in (
        ("team_type", seed.team_type),
        ("league_id", seed.league_id),
        ("league_name", seed.league_name),
    ):
        if value and not existing[field]:
            existing[field] = value

    if seed.rugby_format_hint:
        if existing["rugby_format_hint"] and existing["rugby_format_hint"] != seed.rugby_format_hint:
            # A club can theoretically be represented by multiple formats; leave the hint unknown rather than lie.
            existing["rugby_format_hint"] = None
        elif existing["rugby_format_hint"] is None:
            existing["rugby_format_hint"] = seed.rugby_format_hint

    if seed.source_flag:
        existing["source_flags"].add(seed.source_flag)


def build_database(
    players_csv: Path,
    coaches_csv: Path,
    output_db: Path,
    report_path: Path,
) -> dict:
    print("[1/7] Reading master CSV files...", flush=True)
    player_rows, player_fields = read_csv(players_csv, PLAYER_REQUIRED_COLUMNS)
    coach_rows, coach_fields = read_csv(coaches_csv, COACH_REQUIRED_COLUMNS)

    print(f"      players={len(player_rows)}, coach assignments={len(coach_rows)}", flush=True)
    print("[2/7] Validating source data...", flush=True)
    validate_player_rows(player_rows)
    validate_coach_rows(coach_rows)

    print("[3/7] Building team registry...", flush=True)
    teams: dict[str, dict] = {}
    for r in player_rows:
        merge_team(
            teams,
            TeamSeed(
                team_id=r["club_id"].strip(),
                display_name=r["team_canonical"].strip() or r["current_team"].strip(),
                team_type=r["team_type"].strip() or None,
                league_id=r["league_id"].strip() or None,
                league_name=r["league_name"].strip() or None,
                rugby_format_hint=normalize_format(r["format_guess"]),
                source_flag="player_master",
            ),
        )

    for r in coach_rows:
        merge_team(
            teams,
            TeamSeed(
                team_id=r["team_id"].strip(),
                display_name=r["team"].strip(),
                team_type=r["team_type"].strip() or None,
                rugby_format_hint=normalize_format(r["rugby_format"]),
                source_flag="coach_master",
            ),
        )

    output_db.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    # Clean up a previous interrupted build, including SQLite sidecars.
    for candidate in (
        output_db,
        Path(str(output_db) + "-wal"),
        Path(str(output_db) + "-shm"),
        Path(str(output_db) + "-journal"),
    ):
        if candidate.exists():
            candidate.unlink()

    print(f"[4/7] Creating SQLite database ({len(teams)} teams)...", flush=True)
    conn = sqlite3.connect(output_db)
    conn.row_factory = sqlite3.Row
    try:
        # This database is generated from canonical CSVs and can always be rebuilt.
        # Faster build-time pragmas avoid Windows/antivirus WAL overhead while the
        # single transaction still gives us an all-or-nothing database file.
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = MEMORY")
        conn.execute("PRAGMA synchronous = OFF")
        conn.execute("PRAGMA temp_store = MEMORY")
        create_schema(conn)

        team_values = []
        for team_id in sorted(teams):
            t = teams[team_id]
            team_values.append(
                (
                    t["team_id"],
                    t["display_name"],
                    t["team_type"] or None,
                    t["league_id"] or None,
                    t["league_name"] or None,
                    t["rugby_format_hint"],
                    json.dumps(sorted(t["source_flags"]), ensure_ascii=False),
                )
            )

        player_values = []
        attribute_values = []
        position_values = []

        print(f"[5/7] Preparing {len(player_rows)} players and 41 attributes each...", flush=True)
        for index, r in enumerate(player_rows, start=1):
            pid = r["source_player_id"].strip()
            current_ovr = parse_int(r["current_ovr"], field=f"{pid}.current_ovr", minimum=1, maximum=99)
            source_rating = parse_int(r["rating"], field=f"{pid}.rating", minimum=1, maximum=99)
            rugby_format = normalize_format(r["format_guess"])

            player_values.append(
                (
                    pid,
                    r["name"].strip(),
                    r["nationality"].strip(),
                    r["nation_id"].strip(),
                    r["club_id"].strip(),
                    r["current_team"].strip(),
                    r["team_type"].strip() or None,
                    r["league_id"].strip() or None,
                    r["league_name"].strip() or None,
                    current_ovr,
                    source_rating,
                    r["rating_version"].strip(),
                    r["primary_position"].strip(),
                    rugby_format,
                    r["as_of_date"].strip(),
                    r["confidence"].strip() or None,
                    r["nationality_confidence"].strip() or None,
                    r["team_confidence"].strip() or None,
                    parse_float_or_none(r["position_confidence"]),
                    r["review_required"].strip() or None,
                    r["all_observed_positions"].strip() or None,
                    r["eligible_positions_best_effort"].strip(),
                    r["alternate_positions"].strip() or None,
                    r["external_player_data_url"].strip() or None,
                    r["model_ovrs_json"].strip(),
                    parse_int(r["PAC"], field=f"{pid}.PAC", minimum=1, maximum=99),
                    parse_int(r["PAS"], field=f"{pid}.PAS", minimum=1, maximum=99),
                    parse_int(r["KIC"], field=f"{pid}.KIC", minimum=1, maximum=99),
                    parse_int(r["ATK"], field=f"{pid}.ATK", minimum=1, maximum=99),
                    parse_int(r["DEF"], field=f"{pid}.DEF", minimum=1, maximum=99),
                    parse_int(r["PHY"], field=f"{pid}.PHY", minimum=1, maximum=99),
                    parse_int(r["SET"], field=f"{pid}.SET", minimum=1, maximum=99),
                    parse_int(r["TAC"], field=f"{pid}.TAC", minimum=1, maximum=99),
                    json.dumps({field: r[field] for field in player_fields}, ensure_ascii=False, separators=(",", ":")),
                )
            )

            attribute_values.append(
                (
                    pid,
                    *[
                        parse_int(r[attr], field=f"{pid}.{attr}", minimum=1, maximum=99)
                        for attr in ATTRIBUTE_COLUMNS
                    ],
                )
            )

            positions = split_positions(r["eligible_positions_best_effort"])
            primary = r["primary_position"].strip()
            for ordinal, position in enumerate(positions):
                pos_format = "Sevens" if position.startswith("Sevens ") else rugby_format
                position_values.append((pid, position, ordinal, 1 if position == primary else 0, pos_format))

            if index % 2500 == 0:
                print(f"      prepared {index}/{len(player_rows)} players...", flush=True)

        coach_people_values = []
        coach_assignment_values = []
        seen_coach_people: dict[str, tuple[str, str]] = {}
        for r in coach_rows:
            normalized = normalize_person_name(r["coach_name"])
            person_id = coach_person_id(r["coach_name"])
            exact_name = re.sub(r"\s+", " ", r["coach_name"].strip())
            previous = seen_coach_people.get(normalized)
            if previous is None:
                seen_coach_people[normalized] = (person_id, exact_name)
                coach_people_values.append((person_id, exact_name, normalized))
            else:
                person_id = previous[0]

            coach_assignment_values.append(
                (
                    r["coach_id"].strip(),
                    person_id,
                    r["team_id"].strip(),
                    r["competition"].strip() or None,
                    normalize_format(r["rugby_format"]),
                    parse_bool(r["in_player_master"], field=f"{r['coach_id']}.in_player_master"),
                    parse_bool(r["team_active_as_of_2026_09_27"], field=f"{r['coach_id']}.team_active"),
                    r["coach_role"].strip(),
                    r["coach_status"].strip(),
                    r["confidence"].strip(),
                    r["source_url"].strip() or None,
                    r["notes"].strip() or None,
                    r["as_of_date"].strip(),
                    json.dumps({field: r[field] for field in coach_fields}, ensure_ascii=False, separators=(",", ":")),
                )
            )

        print(
            f"      position rows={len(position_values)}, coach people={len(coach_people_values)}",
            flush=True,
        )
        print("[6/7] Bulk inserting canonical content...", flush=True)

        player_sql = """
            INSERT INTO players(
                player_id, name, nationality, nation_id, current_team_id, current_team_name,
                team_type, league_id, league_name, current_ovr, source_rating, rating_version,
                primary_position, rugby_format_hint, as_of_date, confidence,
                nationality_confidence, team_confidence, position_confidence, review_required,
                all_observed_positions, eligible_positions_raw, alternate_positions_raw,
                external_player_data_url, model_ovrs_json,
                pac, pas, kic, atk, def, phy, set_stat, tac, source_row_json
            ) VALUES (
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?,
                ?, ?, ?, ?,
                ?, ?, ?,
                ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """
        attr_insert_columns = ", ".join(["player_id", *[f'"{a}"' for a in ATTRIBUTE_COLUMNS]])
        attr_placeholders = ", ".join(["?"] * (1 + len(ATTRIBUTE_COLUMNS)))
        attr_sql = f"INSERT INTO player_attributes({attr_insert_columns}) VALUES ({attr_placeholders})"

        metadata = {
            "schema_version": "1",
            "content_version": "2026-09-28",
            "built_at_utc": datetime.now(timezone.utc).isoformat(),
            "players_source_file": players_csv.name,
            "players_source_sha256": sha256_file(players_csv),
            "coaches_source_file": coaches_csv.name,
            "coaches_source_sha256": sha256_file(coaches_csv),
            "frozen_ovr_policy": "current_ovr imported verbatim; never derived during ingestion",
            "attribute_count": str(len(ATTRIBUTE_COLUMNS)),
        }

        with conn:
            conn.executemany(
                """
                INSERT INTO teams(
                    team_id, display_name, team_type, league_id, league_name,
                    rugby_format_hint, source_flags_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                team_values,
            )
            conn.executemany(player_sql, player_values)
            conn.executemany(attr_sql, attribute_values)
            conn.executemany(
                """
                INSERT INTO player_positions(player_id, position, ordinal, is_primary, rugby_format)
                VALUES (?, ?, ?, ?, ?)
                """,
                position_values,
            )
            conn.executemany(
                "INSERT INTO coach_people(coach_person_id, coach_name, normalized_name) VALUES (?, ?, ?)",
                coach_people_values,
            )
            conn.executemany(
                """
                INSERT INTO coach_assignments(
                    assignment_id, coach_person_id, team_id, competition, rugby_format,
                    in_player_master, team_active, coach_role, coach_status, confidence,
                    source_url, notes, as_of_date, source_row_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                coach_assignment_values,
            )
            conn.executemany(
                "INSERT INTO content_metadata(key, value) VALUES (?, ?)",
                sorted(metadata.items()),
            )

        # Avoid VACUUM here. On Windows it can look frozen and is unnecessary for a
        # freshly-created database. optimize is lightweight and sufficient.
        conn.execute("PRAGMA optimize")

        print("[7/7] Verifying exact OVRs, all 41 attributes and foreign keys...", flush=True)
        report = verify_database(conn, player_rows, coach_rows, players_csv, coaches_csv, output_db)
    finally:
        conn.close()

    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report

def scalar(conn: sqlite3.Connection, sql: str, params: tuple = ()) -> int | str | None:
    row = conn.execute(sql, params).fetchone()
    return row[0] if row else None


def verify_database(
    conn: sqlite3.Connection,
    player_rows: list[dict[str, str]],
    coach_rows: list[dict[str, str]],
    players_csv: Path,
    coaches_csv: Path,
    output_db: Path,
) -> dict:
    conn.execute("PRAGMA foreign_keys = ON")
    fk_errors = [dict(row) for row in conn.execute("PRAGMA foreign_key_check").fetchall()]
    if fk_errors:
        raise BuildError(f"Foreign-key errors detected: {fk_errors[:5]}")

    player_count = int(scalar(conn, "SELECT COUNT(*) FROM players") or 0)
    attribute_count = int(scalar(conn, "SELECT COUNT(*) FROM player_attributes") or 0)
    position_count = int(scalar(conn, "SELECT COUNT(*) FROM player_positions") or 0)
    team_count = int(scalar(conn, "SELECT COUNT(*) FROM teams") or 0)
    coach_people_count = int(scalar(conn, "SELECT COUNT(*) FROM coach_people") or 0)
    coach_assignment_count = int(scalar(conn, "SELECT COUNT(*) FROM coach_assignments") or 0)

    if player_count != len(player_rows) or attribute_count != len(player_rows):
        raise BuildError(
            f"Player import mismatch: source={len(player_rows)}, players={player_count}, attributes={attribute_count}"
        )
    if coach_assignment_count != len(coach_rows):
        raise BuildError(
            f"Coach import mismatch: source={len(coach_rows)}, assignments={coach_assignment_count}"
        )

    # Frozen OVR must be byte-for-byte equivalent numerically to source current_ovr.
    source_ovrs = {
        r["source_player_id"].strip(): parse_int(r["current_ovr"], field="current_ovr") for r in player_rows
    }
    db_ovrs = {row["player_id"]: row["current_ovr"] for row in conn.execute("SELECT player_id, current_ovr FROM players")}
    if source_ovrs != db_ovrs:
        raise BuildError("Frozen OVR verification failed: database differs from CSV")

    # All 41 detailed attributes must be reproduced exactly.
    select_attrs = ", ".join(["player_id", *[f'"{a}"' for a in ATTRIBUTE_COLUMNS]])
    db_attrs = {
        row["player_id"]: tuple(row[a] for a in ATTRIBUTE_COLUMNS)
        for row in conn.execute(f"SELECT {select_attrs} FROM player_attributes")
    }
    for r in player_rows:
        pid = r["source_player_id"].strip()
        expected = tuple(parse_int(r[a], field=f"{pid}.{a}") for a in ATTRIBUTE_COLUMNS)
        if db_attrs.get(pid) != expected:
            raise BuildError(f"Attribute import mismatch for player {pid}")

    player_format_counts = {
        row["rugby_format_hint"]: row["n"]
        for row in conn.execute("SELECT rugby_format_hint, COUNT(*) AS n FROM players GROUP BY rugby_format_hint")
    }
    coach_format_counts = {
        row["rugby_format"]: row["n"]
        for row in conn.execute("SELECT rugby_format, COUNT(*) AS n FROM coach_assignments GROUP BY rugby_format")
    }

    low_attr = int(scalar(conn, "SELECT MIN(" + 'MIN(' + ','.join('"'+a+'"' for a in ATTRIBUTE_COLUMNS) + ')' + ") FROM player_attributes") or 0)
    # SQLite scalar MIN(a,b,...) works per row; the outer MIN gets the dataset minimum.
    high_expr = 'MAX(' + ','.join('"'+a+'"' for a in ATTRIBUTE_COLUMNS) + ')'
    high_attr = int(scalar(conn, f"SELECT MAX({high_expr}) FROM player_attributes") or 0)

    return {
        "status": "PASS",
        "schema_version": 1,
        "content_version": "2026-09-28",
        "inputs": {
            "players_csv": str(players_csv),
            "players_sha256": sha256_file(players_csv),
            "coaches_csv": str(coaches_csv),
            "coaches_sha256": sha256_file(coaches_csv),
        },
        "output_database": str(output_db),
        "counts": {
            "players": player_count,
            "player_attribute_rows": attribute_count,
            "player_position_rows": position_count,
            "teams": team_count,
            "coach_people": coach_people_count,
            "coach_assignments": coach_assignment_count,
        },
        "formats": {
            "players": player_format_counts,
            "coach_assignments": coach_format_counts,
        },
        "attribute_range": {"min": low_attr, "max": high_attr},
        "frozen_ovr": {
            "verified_unchanged": True,
            "min": int(scalar(conn, "SELECT MIN(current_ovr) FROM players") or 0),
            "max": int(scalar(conn, "SELECT MAX(current_ovr) FROM players") or 0),
        },
        "foreign_key_errors": 0,
    }


def parse_args() -> argparse.Namespace:
    root = project_root_from_script()
    parser = argparse.ArgumentParser(description="Build Rugby Draft canonical content SQLite database")
    parser.add_argument(
        "--players",
        type=Path,
        default=root / "data" / "curated" / "master" / "players_master_2026-09-28.csv",
        help="Path to final player master CSV",
    )
    parser.add_argument(
        "--coaches",
        type=Path,
        default=root / "data" / "curated" / "master" / "coaches_master_2026-09-28.csv",
        help="Path to final coach master CSV",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=root / "data" / "curated" / "rugby_draft_content.sqlite",
        help="Output SQLite database path",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=root / "data" / "curated" / "rugby_draft_content_build_report.json",
        help="Output build-report JSON path",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        report = build_database(args.players.resolve(), args.coaches.resolve(), args.output.resolve(), args.report.resolve())
    except (BuildError, sqlite3.Error) as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        return 1

    print("Rugby Draft content database build: PASS")
    print(f"  Players:          {report['counts']['players']}")
    print(f"  Attributes rows:  {report['counts']['player_attribute_rows']}")
    print(f"  Position rows:    {report['counts']['player_position_rows']}")
    print(f"  Teams:            {report['counts']['teams']}")
    print(f"  Coach people:     {report['counts']['coach_people']}")
    print(f"  Coach assignments:{report['counts']['coach_assignments']}")
    print(f"  Player formats:   {report['formats']['players']}")
    print(f"  Coach formats:    {report['formats']['coach_assignments']}")
    print(f"  Attributes range: {report['attribute_range']['min']}..{report['attribute_range']['max']}")
    print(f"  Frozen OVR:       VERIFIED ({report['frozen_ovr']['min']}..{report['frozen_ovr']['max']})")
    print(f"  Database:         {args.output.resolve()}")
    print(f"  Report:           {args.report.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
