from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

ATTRIBUTE_GROUPS = {
    "PAC": ["acceleration", "sprintSpeed", "agility", "evasion"],
    "PAS": ["shortPassing", "longPassing", "ruckDelivery", "offloading", "ballHandling", "aerialContesting"],
    "KIC": ["placeKicking", "dropKicking", "kickingDistance", "handKickAccuracy", "restartKicking"],
    "ATK": ["contactCarrying", "finishing", "runningLines", "supportPlay"],
    "DEF": ["tackleTechnique", "tacklePower", "defensivePositioning", "defensiveReading"],
    "PHY": ["strength", "stamina", "balance", "repeatEffort"],
    "SET": ["looseheadTechnique", "tightheadTechnique", "hookingTechnique", "lineoutJumping", "lineoutThrowing", "lineoutLifting", "maulTechnique", "jackaling", "cleanoutTechnique", "ballPresentation"],
    "TAC": ["decisionMaking", "gameManagement", "composure", "discipline"],
}
ATTRIBUTE_COLUMNS = [x for xs in ATTRIBUTE_GROUPS.values() for x in xs]

POSITION_TO_MODEL = {
    "Loosehead Prop": "XV-LH",
    "Hooker": "XV-HK",
    "Tighthead Prop": "XV-TH",
    "Lock": "XV-LOCK",
    "Blindside Flanker": "XV-BF",
    "Openside Flanker": "XV-OF",
    "Number Eight": "XV-N8",
    "Scrum-half": "XV-SH",
    "Fly-half": "XV-FH",
    "Inside Centre": "XV-IC",
    "Outside Centre": "XV-OC",
    "Wing": "XV-WING",
    "Fullback": "XV-FB",
    "Sevens Prop": "VII-PROP",
    "Sevens Hooker": "VII-HK",
    "Sevens Scrum-half": "VII-SH",
    "Sevens Fly-half": "VII-FH",
    "Sevens Centre": "VII-C",
    "Sevens Wing": "VII-WING",
}

FORMAT_MAP = {"XV": "xv", "Sevens": "vii"}


def round_half_up_mean(values: list[int]) -> int:
    # All values are positive integers. +0.5 then truncation gives conventional half-up.
    return int(sum(values) / len(values) + 0.5)


def compact_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )


def pretty_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def player_population(calibration_pool: str | None) -> tuple[str, str]:
    pool = str(calibration_pool or "").strip().lower()
    if pool == "women":
        return "women", "calibration_pool=women"
    if pool == "open":
        # Preserves the project's existing development split policy. This remains
        # metadata, not a biological inference from a name.
        return "men", "calibration_pool=open (development mapping)"
    return "unresolved", f"calibration_pool={pool or 'missing'}"


def coach_population(team_name: str) -> tuple[str, str]:
    if "women" in team_name.lower():
        return "women", "team name explicitly contains Women"
    return "men", "non-Women team record (development mapping)"


def derive_summaries(attrs: dict[str, int]) -> dict[str, int]:
    return {
        group: round_half_up_mean([attrs[a] for a in members])
        for group, members in ATTRIBUTE_GROUPS.items()
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Export browser runtime content from canonical Rugby Draft SQLite database.")
    parser.add_argument("--db", type=Path, default=Path("data/curated/rugby_draft_content.sqlite"))
    parser.add_argument("--out", type=Path, default=Path("public/data/runtime"))
    parser.add_argument("--report", type=Path, default=Path("data/curated/runtime_export_report.json"))
    args = parser.parse_args()

    db = args.db.resolve()
    out = args.out.resolve()
    report_path = args.report.resolve()

    if not db.exists():
        raise SystemExit(f"Canonical database not found: {db}")

    print("[1/6] Opening canonical content database...", flush=True)
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row

    try:
        meta = {r["key"]: r["value"] for r in conn.execute("SELECT key,value FROM content_metadata")}
        if meta.get("schema_version") != "1":
            raise RuntimeError(f"Unsupported content DB schema: {meta.get('schema_version')!r}")

        print("[2/6] Exporting teams...", flush=True)
        teams = []
        team_by_id: dict[str, dict[str, Any]] = {}
        for r in conn.execute("SELECT * FROM teams ORDER BY team_id"):
            item = {
                "id": r["team_id"],
                "name": r["display_name"],
                "type": r["team_type"] or None,
                "leagueId": r["league_id"] or None,
                "leagueName": r["league_name"] or None,
                "formatHint": FORMAT_MAP.get(r["rugby_format_hint"]) if r["rugby_format_hint"] else None,
            }
            teams.append(item)
            team_by_id[item["id"]] = item

        print("[3/6] Exporting players and deriving display summaries...", flush=True)
        pos_by_player: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for r in conn.execute(
            "SELECT player_id,position,ordinal,is_primary,rugby_format FROM player_positions ORDER BY player_id,ordinal"
        ):
            pos_by_player[r["player_id"]].append(dict(r))

        attr_select = ",".join([f'a."{a}" AS "{a}"' for a in ATTRIBUTE_COLUMNS])
        player_sql = f"""
            SELECT p.*,
                   json_extract(p.source_row_json, '$.calibration_pool') AS calibration_pool,
                   {attr_select}
            FROM players p
            JOIN player_attributes a ON a.player_id=p.player_id
            ORDER BY p.player_id
        """

        player_shards: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        player_counts = Counter()
        playable_counts = Counter()
        generic_position_counts = Counter()
        headline_delta_abs = Counter()
        headline_delta_max = Counter()

        for index, r in enumerate(conn.execute(player_sql), start=1):
            # Do not json.loads() the full 112-field source_row_json in Python for every
            # player. SQLite extracts the one field we need in C, which is dramatically
            # faster on Windows for this 9,223-player catalogue.
            population, population_basis = player_population(r["calibration_pool"])
            if population == "unresolved":
                raise RuntimeError(f"Unresolved player population for {r['player_id']}")

            fmt = FORMAT_MAP[r["rugby_format_hint"]]
            attrs = {a: int(r[a]) for a in ATTRIBUTE_COLUMNS}
            # The recalibrated master contains reviewed face/headline stats. These are
            # now authoritative for card display and must not be silently replaced by
            # a plain arithmetic mean of the 41 detailed attributes.
            source_summaries = {
                "PAC": int(r["pac"]), "PAS": int(r["pas"]), "KIC": int(r["kic"]),
                "ATK": int(r["atk"]), "DEF": int(r["def"]), "PHY": int(r["phy"]),
                "SET": int(r["set_stat"]), "TAC": int(r["tac"]),
            }
            derived_summaries = derive_summaries(attrs)
            summaries = source_summaries
            for key in ATTRIBUTE_GROUPS:
                d = abs(derived_summaries[key] - source_summaries[key])
                headline_delta_abs[key] += d
                headline_delta_max[key] = max(headline_delta_max[key], d)

            position_rows = pos_by_player[r["player_id"]]
            positions = [x["position"] for x in position_rows]
            models = [POSITION_TO_MODEL[p] for p in positions if p in POSITION_TO_MODEL]
            primary_model = POSITION_TO_MODEL.get(r["primary_position"])

            if primary_model is None:
                generic_position_counts[r["primary_position"]] += 1

            # Playability means the primary position itself has an explicit model,
            # and at least one model belongs to the same format. It does NOT infer
            # a specialist slot from a generic label such as Front Row or Back Row.
            expected_prefix = "XV-" if fmt == "xv" else "VII-"
            draft_eligible = bool(primary_model and primary_model.startswith(expected_prefix))

            item = {
                "id": r["player_id"],
                "name": r["name"],
                "population": population,
                "populationBasis": population_basis,
                "format": fmt,
                "baseOvr": int(r["current_ovr"]),
                "ratingVersion": r["rating_version"],
                "primaryPosition": r["primary_position"],
                "primaryModel": primary_model,
                "positions": positions,
                "models": models,
                "draftEligible": draft_eligible,
                "nationality": {"name": r["nationality"], "id": r["nation_id"]},
                "team": {
                    "id": r["current_team_id"],
                    "name": r["current_team_name"],
                    "type": r["team_type"],
                    "leagueId": r["league_id"],
                    "leagueName": r["league_name"],
                },
                "summaries": summaries,
                "attributes": attrs,
                "confidence": (r["confidence"] or "").lower() or None,
                "positionConfidence": r["position_confidence"],
                "reviewRequired": r["review_required"],
                "asOfDate": r["as_of_date"],
            }
            player_shards[(fmt, population)].append(item)
            player_counts[(fmt, population)] += 1
            if draft_eligible:
                playable_counts[(fmt, population)] += 1

            if index % 2500 == 0:
                print(f"      exported {index}/9223 players...", flush=True)

        print("[4/6] Exporting coaches...", flush=True)
        coach_shards: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        coach_counts = Counter()
        playable_coach_counts = Counter()
        coach_sql = """
            SELECT ca.*, cp.coach_name, t.display_name AS team_name, t.team_type
            FROM coach_assignments ca
            JOIN coach_people cp ON cp.coach_person_id=ca.coach_person_id
            JOIN teams t ON t.team_id=ca.team_id
            ORDER BY ca.assignment_id
        """
        for r in conn.execute(coach_sql):
            fmt = FORMAT_MAP[r["rugby_format"]]
            population, population_basis = coach_population(r["team_name"])
            status = (r["coach_status"] or "").strip().lower()
            name = r["coach_name"].strip()
            draft_eligible = name.upper() != "VACANT" and status not in {"vacant", "departed", "former"}
            item = {
                "id": r["assignment_id"],
                "personId": r["coach_person_id"],
                "name": name,
                "population": population,
                "populationBasis": population_basis,
                "format": fmt,
                "teamId": r["team_id"],
                "teamName": r["team_name"],
                "teamType": r["team_type"],
                "competition": r["competition"],
                "role": r["coach_role"],
                "status": r["coach_status"],
                "confidence": r["confidence"],
                "sourceUrl": r["source_url"],
                "notes": r["notes"],
                "asOfDate": r["as_of_date"],
                "draftEligible": draft_eligible,
            }
            coach_shards[(fmt, population)].append(item)
            coach_counts[(fmt, population)] += 1
            if draft_eligible:
                playable_coach_counts[(fmt, population)] += 1

        print("[5/6] Writing runtime shards...", flush=True)
        if out.exists():
            # Only delete generated JSON files in our owned runtime directory.
            for p in out.glob("*.json"):
                p.unlink()
        out.mkdir(parents=True, exist_ok=True)

        written: dict[str, dict[str, Any]] = {}

        def write_runtime(name: str, payload: Any) -> None:
            path = out / name
            compact_write(path, payload)
            written[name] = {"sha256": sha256(path), "bytes": path.stat().st_size}

        write_runtime("teams.json", {
            "schemaVersion": "rugby-draft-runtime-teams-v1",
            "contentVersion": meta.get("content_version", "unknown"),
            "teams": teams,
        })

        for fmt in ("xv", "vii"):
            for population in ("men", "women"):
                records = player_shards[(fmt, population)]
                write_runtime(f"players-{fmt}-{population}.json", {
                    "schemaVersion": "rugby-draft-runtime-players-v1",
                    "contentVersion": meta.get("content_version", "unknown"),
                    "format": fmt,
                    "population": population,
                    "players": records,
                })
                records_c = coach_shards[(fmt, population)]
                write_runtime(f"coaches-{fmt}-{population}.json", {
                    "schemaVersion": "rugby-draft-runtime-coaches-v1",
                    "contentVersion": meta.get("content_version", "unknown"),
                    "format": fmt,
                    "population": population,
                    "coaches": records_c,
                })

        report = {
            "status": "PASS",
            "db": str(db),
            "outputDirectory": str(out),
            "contentVersion": meta.get("content_version"),
            "players": {
                f"{fmt}-{pop}": {
                    "total": player_counts[(fmt, pop)],
                    "draftEligible": playable_counts[(fmt, pop)],
                }
                for fmt in ("xv", "vii") for pop in ("men", "women")
            },
            "coaches": {
                f"{fmt}-{pop}": {
                    "total": coach_counts[(fmt, pop)],
                    "draftEligible": playable_coach_counts[(fmt, pop)],
                }
                for fmt in ("xv", "vii") for pop in ("men", "women")
            },
            "genericPrimaryPositionsExcludedFromDraft": dict(generic_position_counts),
            "headlineVsArithmeticMeanAudit": {
                group: {
                    "meanAbsoluteDeltaVsLegacyCsv": round(headline_delta_abs[group] / 9223, 3),
                    "maxAbsoluteDeltaVsLegacyCsv": headline_delta_max[group],
                }
                for group in ATTRIBUTE_GROUPS
            },
            "files": written,
            "sourceHashes": {
                "players": meta.get("players_source_sha256"),
                "coaches": meta.get("coaches_source_sha256"),
            },
            "notes": [
                "baseOvr is copied verbatim from canonical current_ovr and is never recalculated here.",
                "Headline PAC/PAS/KIC/ATK/DEF/PHY/SET/TAC are copied from the reviewed master face ratings; the arithmetic means of the 41 attributes are retained only as an audit comparison.",
                "Generic primary positions (Front Row, Back Row, Centre, Back, Forward) are exported but not made draft-eligible without a specific slot model.",
                "Player population preserves the project's prior development mapping: calibration_pool=women -> women; calibration_pool=open -> men.",
                "Women's Sevens player content remains empty in the current canonical master; no roles are fabricated.",
            ],
        }

        # Manifest is deliberately written last so its file table refers to complete shards.
        manifest = {
            "schemaVersion": "rugby-draft-runtime-manifest-v1",
            "contentVersion": meta.get("content_version", "unknown"),
            "rulesVersion": "fc-chemistry-v1",
            "files": {
                "teams": "teams.json",
                "players": {
                    "xv": {"men": "players-xv-men.json", "women": "players-xv-women.json"},
                    "vii": {"men": "players-vii-men.json", "women": "players-vii-women.json"},
                },
                "coaches": {
                    "xv": {"men": "coaches-xv-men.json", "women": "coaches-xv-women.json"},
                    "vii": {"men": "coaches-vii-men.json", "women": "coaches-vii-women.json"},
                },
            },
            "counts": {"players": report["players"], "coaches": report["coaches"]},
            "sourceHashes": report["sourceHashes"],
        }
        write_runtime("manifest.json", manifest)
        report["files"] = written
        pretty_write(report_path, report)

        print("[6/6] Verifying runtime export...", flush=True)
        total_players = sum(v["total"] for v in report["players"].values())
        total_coaches = sum(v["total"] for v in report["coaches"].values())
        if total_players != 9223:
            raise RuntimeError(f"Runtime player count mismatch: {total_players}")
        if total_coaches != 510:
            raise RuntimeError(f"Runtime coach count mismatch: {total_coaches}")
        if player_counts[("vii", "women")] != 0:
            raise RuntimeError("Unexpected women's Sevens players appeared without explicit source data.")

        print("Rugby Draft runtime export: PASS")
        print(f"  XV men players:        {player_counts[('xv','men')]} ({playable_counts[('xv','men')]} draft-eligible)")
        print(f"  XV women players:      {player_counts[('xv','women')]} ({playable_counts[('xv','women')]} draft-eligible)")
        print(f"  Sevens men players:    {player_counts[('vii','men')]} ({playable_counts[('vii','men')]} draft-eligible)")
        print(f"  Sevens women players:  {player_counts[('vii','women')]} ({playable_counts[('vii','women')]} draft-eligible)")
        print(f"  XV coaches:            {coach_counts[('xv','men')] + coach_counts[('xv','women')]}")
        print(f"  Sevens coaches:        {coach_counts[('vii','men')] + coach_counts[('vii','women')]}")
        print(f"  Runtime directory:     {out}")
        print(f"  Report:                {report_path}")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
