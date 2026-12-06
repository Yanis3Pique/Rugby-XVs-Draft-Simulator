#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ATTRIBUTE_SPECS = [
    ("acceleration", "Acceleration", "PACE"),
    ("sprintSpeed", "Sprint Speed", "PACE"),
    ("agility", "Agility", "PACE"),
    ("evasion", "Evasion", "PACE"),
    ("shortPassing", "Short Passing", "PASSING_HANDLING"),
    ("longPassing", "Long Passing", "PASSING_HANDLING"),
    ("ruckDelivery", "Ruck Delivery", "PASSING_HANDLING"),
    ("offloading", "Offloading", "PASSING_HANDLING"),
    ("ballHandling", "Ball Handling", "PASSING_HANDLING"),
    ("aerialContesting", "Aerial Contesting", "PASSING_HANDLING"),
    ("placeKicking", "Place Kicking", "KICKING"),
    ("dropKicking", "Drop Kicking", "KICKING"),
    ("kickingDistance", "Kicking Distance", "KICKING"),
    ("handKickAccuracy", "Hand Kick Accuracy", "KICKING"),
    ("restartKicking", "Restart Kicking", "KICKING"),
    ("contactCarrying", "Contact Carrying", "ATTACK"),
    ("finishing", "Finishing", "ATTACK"),
    ("runningLines", "Running Lines", "ATTACK"),
    ("supportPlay", "Support Play", "ATTACK"),
    ("tackleTechnique", "Tackle Technique", "DEFENCE"),
    ("tacklePower", "Tackle Power", "DEFENCE"),
    ("defensivePositioning", "Defensive Positioning", "DEFENCE"),
    ("defensiveReading", "Defensive Reading", "DEFENCE"),
    ("strength", "Strength", "PHYSICAL"),
    ("stamina", "Stamina", "PHYSICAL"),
    ("balance", "Balance", "PHYSICAL"),
    ("repeatEffort", "Repeat Effort", "PHYSICAL"),
    ("looseheadTechnique", "Loosehead Technique", "SET_PIECE_BREAKDOWN"),
    ("tightheadTechnique", "Tighthead Technique", "SET_PIECE_BREAKDOWN"),
    ("hookingTechnique", "Hooking Technique", "SET_PIECE_BREAKDOWN"),
    ("lineoutJumping", "Lineout Jumping", "SET_PIECE_BREAKDOWN"),
    ("lineoutThrowing", "Lineout Throwing", "SET_PIECE_BREAKDOWN"),
    ("lineoutLifting", "Lineout Lifting", "SET_PIECE_BREAKDOWN"),
    ("maulTechnique", "Maul Technique", "SET_PIECE_BREAKDOWN"),
    ("jackaling", "Jackaling", "SET_PIECE_BREAKDOWN"),
    ("cleanoutTechnique", "Cleanout Technique", "SET_PIECE_BREAKDOWN"),
    ("ballPresentation", "Ball Presentation", "SET_PIECE_BREAKDOWN"),
    ("decisionMaking", "Decision Making", "TACTICAL"),
    ("gameManagement", "Game Management", "TACTICAL"),
    ("composure", "Composure", "TACTICAL"),
    ("discipline", "Discipline", "TACTICAL"),
]

POSITION_ORDER = {
    "Loosehead Prop": 1, "Hooker": 2, "Tighthead Prop": 3,
    "Lock": 4, "Blindside Flanker": 6, "Openside Flanker": 7,
    "Number Eight": 8, "Scrum-half": 9, "Fly-half": 10,
    "Wing": 11, "Inside Centre": 12, "Outside Centre": 13, "Fullback": 15,
    "Front Row": 20, "Back Row": 21, "Centre": 22, "Back": 23, "Forward": 24,
    "Sevens Prop": 101, "Sevens Hooker": 102, "Sevens Scrum-half": 103,
    "Sevens Fly-half": 104, "Sevens Centre": 105, "Sevens Wing": 106,
}

REQUIRED_COLUMNS = {
    "batch_number", "player_number_global", "source_player_id", "name",
    "reviewed_nationality", "reviewed_nation_id", "career_status",
    "format_guess", "primary_position", "current_team", "team_canonical",
    "team_type", "club_id", "league_id", "league_name", "reviewed_ovr",
    "as_of_date", "review_confidence", "review_notes",
    *(x[0] for x in ATTRIBUTE_SPECS),
}


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build the normalized Rugby Draft content database.")
    p.add_argument("--players", required=True, type=Path, help="Reviewed master player CSV")
    p.add_argument("--db", required=True, type=Path, help="Output SQLite database")
    p.add_argument("--migrations", type=Path, default=Path(__file__).with_name("migrations"))
    p.add_argument("--rating-date", default="2026-10-04")
    p.add_argument("--rating-version", default="current-form-v1")
    p.add_argument("--reset", action="store_true", help="Delete the target DB and rebuild from zero")
    return p.parse_args()


def norm_text(v: str | None) -> str:
    return (v or "").strip()


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "unknown"


def safe_int(v: str | None) -> int | None:
    v = norm_text(v)
    if not v:
        return None
    try:
        return int(float(v))
    except ValueError:
        return None


def safe_float(v: str | None) -> float | None:
    v = norm_text(v)
    if not v:
        return None
    try:
        return float(v)
    except ValueError:
        return None


def mode_nonempty(values) -> str:
    xs = [norm_text(x) for x in values if norm_text(x)]
    return Counter(xs).most_common(1)[0][0] if xs else ""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def status_category(raw_status: str, ovr_raw: str) -> tuple[str, int]:
    s = raw_status.upper().strip()
    if ovr_raw.strip() == "-" or s == "RETIRED" or s.startswith("RETIRED_") and "INTERNATIONAL" not in s:
        return "RETIRED", 1
    if "RUGBY_LEAGUE" in s or "OTHER_CODE" in s or "SWITCHED_TO" in s:
        return "OTHER_CODE", 0
    if s.startswith("ACTIVE") or s in {"RETIRED_INTERNATIONAL", "RETIRED_INTERNATIONAL_COACHING"}:
        return "ACTIVE", 1
    return "UNKNOWN", 1


def parse_ovr(v: str) -> int | None:
    v = norm_text(v)
    if not v or v == "-":
        return None
    x = int(float(v))
    if not 1 <= x <= 99:
        raise ValueError(f"Invalid OVR: {v}")
    return x


def infer_gender(team_name: str, league_id: str) -> str:
    s = f"{team_name} {league_id}".lower()
    if "women" in s or "womens" in s or "female" in s:
        return "WOMEN"
    return "UNKNOWN"


def position_unit(name: str) -> str:
    n = name.lower()
    if any(x in n for x in ["loosehead", "tighthead", "hooker", "front row", "prop"]):
        return "FRONT_ROW"
    if "lock" in n or "second row" in n:
        return "SECOND_ROW"
    if any(x in n for x in ["flanker", "number eight", "back row"]):
        return "BACK_ROW"
    if "scrum-half" in n or "fly-half" in n:
        return "HALF_BACK"
    if "centre" in n:
        return "MIDFIELD"
    if "wing" in n or "fullback" in n or "outside back" in n:
        return "OUTSIDE_BACK"
    if "forward" in n:
        return "FORWARD_GENERIC"
    return "BACK_GENERIC" if "back" in n else "GENERIC"


def position_id(format_id: str, name: str) -> str:
    return f"{format_id.lower()}:{slugify(name)}"


def parse_alt_positions(value: str) -> list[str]:
    out = []
    for token in (value or "").split("|"):
        token = token.strip()
        if token and token.upper() not in {"NONE", "N/A", "NA", "-"}:
            out.append(token)
    return list(dict.fromkeys(out))


def apply_migrations(conn: sqlite3.Connection, migrations_dir: Path) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    for path in sorted(migrations_dir.glob("*.sql")):
        m = re.match(r"(\d+)_", path.name)
        if not m:
            continue
        version = int(m.group(1))
        exists = conn.execute("SELECT 1 FROM schema_migrations WHERE version = ?", (version,)).fetchone()
        if exists:
            continue
        sql = path.read_text(encoding="utf-8")
        conn.executescript(sql)
        conn.execute("INSERT INTO schema_migrations(version, name) VALUES (?, ?)", (version, path.name))
        conn.commit()


def validate_csv(rows: list[dict[str, str]], fieldnames: list[str]) -> None:
    missing = sorted(REQUIRED_COLUMNS - set(fieldnames))
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")
    if not rows:
        raise ValueError("CSV has no player rows")

    ids = [norm_text(r["source_player_id"]) for r in rows]
    nums = [safe_int(r["player_number_global"]) for r in rows]
    if any(not x for x in ids) or len(ids) != len(set(ids)):
        raise ValueError("source_player_id must be non-empty and unique")
    if any(x is None for x in nums) or len(nums) != len(set(nums)):
        raise ValueError("player_number_global must be numeric and unique")

    for idx, r in enumerate(rows, start=2):
        parse_ovr(r["reviewed_ovr"])
        for key, _, _ in ATTRIBUTE_SPECS:
            v = safe_int(r[key])
            if v is None or not 1 <= v <= 99:
                raise ValueError(f"Row {idx}: {key}={r[key]!r} is not in 1..99")


def main() -> None:
    args = parse_args()
    players_csv = args.players.resolve()
    db_path = args.db.resolve()
    migrations = args.migrations.resolve()

    if not players_csv.exists():
        raise SystemExit(f"Players CSV not found: {players_csv}")
    if not migrations.exists():
        raise SystemExit(f"Migrations directory not found: {migrations}")

    if args.reset:
        for p in [db_path, Path(str(db_path) + "-wal"), Path(str(db_path) + "-shm")]:
            if p.exists():
                p.unlink()
    elif db_path.exists():
        raise SystemExit("DB already exists. Use --reset for a deterministic full rebuild.")

    db_path.parent.mkdir(parents=True, exist_ok=True)

    with players_csv.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames or []
    validate_csv(rows, fieldnames)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA synchronous = NORMAL")
    conn.execute("PRAGMA temp_store = MEMORY")
    conn.execute("PRAGMA cache_size = -64000")

    try:
        apply_migrations(conn, migrations)

        csv_hash = sha256_file(players_csv)
        imported_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        import_run_id = conn.execute(
            """INSERT INTO import_runs(import_type, source_path, source_sha256, imported_at, as_of_date, row_count, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("PLAYERS_MASTER", str(players_csv), csv_hash, imported_at, args.rating_date, len(rows),
             "Normalized import from reviewed Rugby Draft master CSV"),
        ).lastrowid
        conn.commit()
        conn.execute("BEGIN")

        conn.executemany(
            "INSERT OR REPLACE INTO rugby_formats(id, name, players_on_field) VALUES (?, ?, ?)",
            [("XV", "Rugby Union XV", 15), ("VII", "Rugby Sevens", 7)],
        )

        # Rating scheme is versioned; future rerates become new schemes, not destructive overwrites.
        scheme_id = f"current-form:{args.rating_date}"
        conn.execute(
            """INSERT INTO rating_schemes(id, name, version, as_of_date, description, is_current)
               VALUES (?, ?, ?, ?, ?, 1)""",
            (scheme_id, "Current Form / Current Value", args.rating_version, args.rating_date,
             "Current-form/current-value editorial ratings; retired players are unrated (NULL OVR)."),
        )

        # Attributes are data, not hard-coded columns in player identity tables.
        conn.executemany(
            """INSERT INTO attribute_definitions(id, name, display_name, category, sort_order)
               VALUES (?, ?, ?, ?, ?)""",
            [(key, key, display, cat, i) for i, (key, display, cat) in enumerate(ATTRIBUTE_SPECS, start=1)],
        )

        conn.executemany(
            "INSERT INTO card_families(id, name, description) VALUES (?, ?, ?)",
            [
                ("standard", "Standard", "Base/current cards"),
                ("icon", "Icon", "Historic all-time greats"),
                ("prime", "Prime", "Peak-career editions"),
                ("world-cup", "World Cup", "World Cup-specific editions"),
                ("special-event", "Special Event", "Event-specific cards"),
            ],
        )
        conn.executemany(
            "INSERT INTO rarities(id, name, sort_order) VALUES (?, ?, ?)",
            [("bronze", "Bronze", 1), ("silver", "Silver", 2), ("gold", "Gold", 3)],
        )

        # Canonical countries by code: choose the most frequent label, never guess from team location.
        country_names: dict[str, list[str]] = defaultdict(list)
        for r in rows:
            code = norm_text(r.get("reviewed_nation_id"))
            name = norm_text(r.get("reviewed_nationality"))
            if code and name:
                country_names[code].append(name)
            rep_code = norm_text(r.get("represented_nation_id"))
            rep_name = norm_text(r.get("represented_nation"))
            if rep_code and rep_name:
                country_names[rep_code].append(rep_name.replace(" U20", "").replace(" Sevens", ""))
        for code, names in sorted(country_names.items()):
            name = mode_nonempty(names) or code
            conn.execute(
                "INSERT INTO countries(id, name, name_normalized) VALUES (?, ?, ?)",
                (code, name, name.casefold()),
            )

        # Canonical competition rows.
        comp_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
        for r in rows:
            cid = norm_text(r.get("league_id"))
            if cid:
                comp_groups[cid].append(r)
        for cid, group in sorted(comp_groups.items()):
            name = mode_nonempty(r.get("league_name") for r in group) or cid
            fmt = mode_nonempty(r.get("format_guess") for r in group) or "XV"
            gender = "WOMEN" if "women" in f"{cid} {name}".lower() or "womens" in f"{cid} {name}".lower() else "UNKNOWN"
            conn.execute(
                "INSERT INTO competitions(id, name, format_id, gender) VALUES (?, ?, ?, ?)",
                (cid, name, fmt if fmt in {"XV", "VII"} else "XV", gender),
            )

        # Canonical teams by stable club_id. Retired sentinel is not a team.
        team_groups: dict[str, list[dict[str, str]]] = defaultdict(list)
        for r in rows:
            tid = norm_text(r.get("club_id"))
            team_name = norm_text(r.get("team_canonical") or r.get("current_team"))
            ttype = norm_text(r.get("team_type")).lower()
            if not tid or tid.lower() == "retired" or team_name.lower() == "retired" or ttype.startswith("retired"):
                continue
            team_groups[tid].append(r)
        for tid, group in sorted(team_groups.items()):
            canonical = mode_nonempty(r.get("team_canonical") for r in group) or mode_nonempty(r.get("current_team") for r in group) or tid
            display = mode_nonempty(r.get("current_team") for r in group) or canonical
            ttype = mode_nonempty(r.get("team_type") for r in group) or "unknown"
            gender = infer_gender(canonical, mode_nonempty(r.get("league_id") for r in group))
            conn.execute(
                "INSERT INTO teams(id, name, canonical_name, team_type, gender) VALUES (?, ?, ?, ?, ?)",
                (tid, display, canonical, ttype, gender),
            )

        # Team -> competition is many-to-many by design.
        team_comp_pairs = set()
        for r in rows:
            tid = norm_text(r.get("club_id"))
            cid = norm_text(r.get("league_id"))
            if tid in team_groups and cid in comp_groups:
                team_comp_pairs.add((tid, cid))
        conn.executemany(
            "INSERT OR IGNORE INTO team_competitions(team_id, competition_id, is_current) VALUES (?, ?, 1)",
            sorted(team_comp_pairs),
        )

        # Discover every position token in the source and normalize by rugby format.
        discovered_positions: dict[tuple[str, str], None] = {}
        for r in rows:
            fmt = norm_text(r.get("format_guess")) or "XV"
            fmt = fmt if fmt in {"XV", "VII"} else "XV"
            primary = norm_text(r.get("primary_position"))
            if primary:
                discovered_positions[(fmt, primary)] = None
            for alt in parse_alt_positions(r.get("alternate_positions", "")):
                discovered_positions[(fmt, alt)] = None
        for fmt, name in sorted(discovered_positions):
            conn.execute(
                "INSERT INTO positions(id, format_id, name, unit, sort_order) VALUES (?, ?, ?, ?, ?)",
                (position_id(fmt, name), fmt, name, position_unit(name), POSITION_ORDER.get(name, 999)),
            )

        persons = []
        players = []
        nationalities = []
        memberships = []
        player_positions = []
        editions = []
        profiles = []
        attr_values = []
        pos_ratings = []
        snapshots = []
        source_links_pending: list[tuple[str, str, str]] = []

        for r in rows:
            pid = norm_text(r["source_player_id"])
            person_id = int(r["player_number_global"])
            global_no = person_id
            fmt = norm_text(r.get("format_guess")) or "XV"
            fmt = fmt if fmt in {"XV", "VII"} else "XV"
            ovr = parse_ovr(r["reviewed_ovr"])
            raw_status = norm_text(r.get("career_status")) or "UNKNOWN"
            stat_cat, is_union = status_category(raw_status, r["reviewed_ovr"])

            persons.append((
                person_id,
                norm_text(r.get("name")) or pid,
                norm_text(r.get("date_of_birth")) or None,
                norm_text(r.get("birth_country")) or None,
                safe_float(r.get("height_cm")),
                safe_float(r.get("weight_kg")),
                norm_text(r.get("biographical_confidence")) or None,
                norm_text(r.get("biographical_notes")) or None,
            ))

            players.append((
                pid, person_id, pid, global_no, safe_int(r.get("batch_number")), fmt,
                raw_status, stat_cat, is_union, safe_int(r.get("latest_observed_year")),
                norm_text(r.get("as_of_date")) or args.rating_date,
                norm_text(r.get("external_player_data_url")) or None,
                norm_text(r.get("team_context_label")) or None,
                norm_text(r.get("position_evidence_confidence")) or None,
                norm_text(r.get("nationality_confidence")) or None,
                norm_text(r.get("team_confidence")) or None,
                norm_text(r.get("review_confidence")) or None,
                norm_text(r.get("review_notes")) or None,
            ))

            nation_id = norm_text(r.get("reviewed_nation_id"))
            if nation_id in country_names:
                nationalities.append((
                    pid, nation_id, "PRIMARY", 1,
                    norm_text(r.get("nationality_confidence")) or None,
                    norm_text(r.get("nationality_basis")) or None,
                ))
            rep_id = norm_text(r.get("represented_nation_id"))
            if rep_id in country_names:
                nationalities.append((
                    pid, rep_id, "REPRESENTED", 0,
                    norm_text(r.get("biographical_confidence")) or None,
                    norm_text(r.get("nationality_basis")) or None,
                ))

            tid = norm_text(r.get("club_id"))
            if tid in team_groups:
                is_current = 1 if stat_cat == "ACTIVE" else 0
                membership_status = "CURRENT" if is_current else "LAST_KNOWN"
                cid = norm_text(r.get("league_id"))
                memberships.append((
                    pid, tid, cid if cid in comp_groups else None,
                    membership_status, is_current,
                    norm_text(r.get("team_confidence")) or None,
                    "Imported from reviewed current/last-known team snapshot",
                ))

            primary = norm_text(r.get("primary_position"))
            primary_pos_id = None
            if primary:
                primary_pos_id = position_id(fmt, primary)
                player_positions.append((
                    pid, primary_pos_id, "PRIMARY",
                    norm_text(r.get("position_evidence_confidence")) or None,
                    norm_text(r.get("all_observed_positions")) or None, 0,
                ))
            for i, alt in enumerate(parse_alt_positions(r.get("alternate_positions", "")), start=1):
                alt_id = position_id(fmt, alt)
                if alt_id == primary_pos_id:
                    continue
                player_positions.append((
                    pid, alt_id, "ALTERNATE",
                    norm_text(r.get("position_evidence_confidence")) or None,
                    norm_text(r.get("eligible_positions_best_effort")) or None, i,
                ))

            edition_id = f"{pid}:current:{args.rating_date}"
            draft_eligible = 1 if ovr is not None and stat_cat != "RETIRED" and is_union == 1 else 0
            editions.append((
                edition_id, pid, "CURRENT", f"Current — {args.rating_date}",
                int(args.rating_date[:4]), args.rating_date, fmt, 1, draft_eligible,
            ))

            profile_id = global_no
            profiles.append((
                profile_id, edition_id, scheme_id, ovr,
                norm_text(r.get("review_confidence")) or None,
                norm_text(r.get("review_notes")) or None,
            ))
            for key, _, _ in ATTRIBUTE_SPECS:
                attr_values.append((profile_id, key, int(float(r[key]))))
            if primary_pos_id:
                pos_ratings.append((profile_id, primary_pos_id, ovr, 1.0 if ovr is not None else None, 1))

            external_url = norm_text(r.get("external_player_data_url"))
            if external_url.startswith("http"):
                source_links_pending.append((pid, external_url, "EXTERNAL_PLAYER_DATA"))
            for raw_url in (r.get("research_sources") or "").split("|"):
                url = raw_url.strip()
                if url.startswith("http"):
                    source_links_pending.append((pid, url, "RESEARCH"))

            snapshots.append((pid, import_run_id, json.dumps(r, ensure_ascii=False, separators=(",", ":"))))

        conn.executemany(
            """INSERT INTO persons(id, canonical_name, date_of_birth, birth_country_text, height_cm, weight_kg,
                                   biographical_confidence, biographical_notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""", persons)
        conn.executemany(
            """INSERT INTO players(id, person_id, source_player_id, player_number_global, batch_number, format_id,
                                   career_status_raw, status_category, is_union_player, latest_observed_year, as_of_date,
                                   external_player_data_url, team_context_label, position_evidence_confidence,
                                   nationality_confidence, team_confidence, review_confidence, review_notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", players)
        conn.executemany(
            """INSERT OR IGNORE INTO player_nationalities(player_id, country_id, nationality_type, is_primary, confidence, basis)
               VALUES (?, ?, ?, ?, ?, ?)""", nationalities)
        conn.executemany(
            """INSERT INTO player_team_memberships(player_id, team_id, competition_id, membership_status, is_current, confidence, source_note)
               VALUES (?, ?, ?, ?, ?, ?, ?)""", memberships)
        conn.executemany(
            """INSERT OR IGNORE INTO player_positions(player_id, position_id, eligibility_type, confidence, evidence, sort_order)
               VALUES (?, ?, ?, ?, ?, ?)""", player_positions)
        conn.executemany(
            """INSERT INTO player_editions(id, player_id, edition_type, label, season_year, as_of_date, format_id, is_current, is_draft_eligible)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", editions)
        conn.executemany(
            """INSERT INTO rating_profiles(id, edition_id, scheme_id, overall_rating, confidence, notes)
               VALUES (?, ?, ?, ?, ?, ?)""", profiles)
        conn.executemany(
            "INSERT INTO rating_attribute_values(rating_profile_id, attribute_id, value) VALUES (?, ?, ?)",
            attr_values)
        conn.executemany(
            """INSERT INTO position_ratings(rating_profile_id, position_id, overall_rating, suitability, is_primary)
               VALUES (?, ?, ?, ?, ?)""", pos_ratings)
        conn.executemany(
            "INSERT INTO player_source_snapshots(player_id, import_run_id, raw_json) VALUES (?, ?, ?)",
            snapshots)

        # De-duplicated provenance URLs.
        source_id_cache: dict[str, int] = {}
        for pid, url, purpose in source_links_pending:
            sid = source_id_cache.get(url)
            if sid is None:
                conn.execute("INSERT OR IGNORE INTO data_sources(url, source_type, accessed_at) VALUES (?, 'WEB', ?)", (url, imported_at))
                sid = conn.execute("SELECT id FROM data_sources WHERE url = ?", (url,)).fetchone()[0]
                source_id_cache[url] = sid
            conn.execute(
                "INSERT OR IGNORE INTO player_source_links(player_id, source_id, purpose) VALUES (?, ?, ?)",
                (pid, sid, purpose),
            )

        metadata = {
            "schema_version": "1",
            "player_source_sha256": csv_hash,
            "player_source_file": players_csv.name,
            "player_count": str(len(rows)),
            "rating_scheme_id": scheme_id,
            "rating_as_of_date": args.rating_date,
            "built_at_utc": imported_at,
        }
        conn.executemany(
            "INSERT OR REPLACE INTO build_metadata(key, value) VALUES (?, ?)",
            sorted(metadata.items()),
        )

        conn.commit()

        # Integrity gates before declaring success.
        fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
        if fk_errors:
            raise RuntimeError(f"Foreign-key violations: {fk_errors[:5]}")
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"SQLite integrity_check failed: {integrity}")

        player_count = conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]
        profile_count = conn.execute("SELECT COUNT(*) FROM rating_profiles").fetchone()[0]
        attr_count = conn.execute("SELECT COUNT(*) FROM rating_attribute_values").fetchone()[0]
        if player_count != len(rows) or profile_count != len(rows) or attr_count != len(rows) * len(ATTRIBUTE_SPECS):
            raise RuntimeError(
                f"Count mismatch: players={player_count}, profiles={profile_count}, attrs={attr_count}"
            )

        conn.execute("ANALYZE")
        conn.execute("PRAGMA optimize")
        conn.commit()

        draft_count = conn.execute("SELECT COUNT(*) FROM v_draft_pool").fetchone()[0]
        null_ovr = conn.execute("SELECT COUNT(*) FROM rating_profiles WHERE overall_rating IS NULL").fetchone()[0]
        print(f"PASS: built {db_path}")
        print(f"  players              = {player_count:,}")
        print(f"  current editions     = {profile_count:,}")
        print(f"  attribute values     = {attr_count:,}")
        print(f"  teams                = {conn.execute('SELECT COUNT(*) FROM teams').fetchone()[0]:,}")
        print(f"  competitions         = {conn.execute('SELECT COUNT(*) FROM competitions').fetchone()[0]:,}")
        print(f"  positions            = {conn.execute('SELECT COUNT(*) FROM positions').fetchone()[0]:,}")
        print(f"  draft-eligible       = {draft_count:,}")
        print(f"  NULL OVR (unrated)   = {null_ovr:,}")
        print(f"  source SHA-256       = {csv_hash}")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
