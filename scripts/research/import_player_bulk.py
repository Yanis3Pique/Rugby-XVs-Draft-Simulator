"""Resumable, cautious rugbypy ingestion orchestrator for Rugby Draft.

From project root (PowerShell):
    .\\.venv-data\\Scripts\\python.exe scripts/data/import_player_bulk.py --limit 25
    .\\.venv-data\\Scripts\\python.exe scripts/data/import_player_bulk.py --limit 25 --run

Dry-run by default. Reuses import_player_stats.py; it does not clean or rate data.
Existing imports are skipped. Failed attempts go into an append-only JSONL log and
are skipped in later default batches unless --retry-failed is explicitly passed.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "staging" / "rugby.sqlite"
RAW_DIR = ROOT / "data" / "raw"
LOG = ROOT / "data" / "staging" / "import_attempts.jsonl"
SINGLE_IMPORT = Path(__file__).with_name("import_player_stats.py")
SOURCE = "rugbypy"


def read_failed_ids() -> set[str]:
    """Last logged attempt per player decides whether to defer a known failure."""
    latest: dict[str, str] = {}
    if LOG.exists():
        for line_number, line in enumerate(LOG.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                player_id, status = entry["player_id"], entry["status"]
            except (ValueError, KeyError, TypeError) as exc:
                raise ValueError(f"Malformed {LOG.name} line {line_number}: {exc}") from exc
            latest[player_id] = status
    return {player_id for player_id, status in latest.items() if status == "failed"}


def record_attempt(player_id: str, name: str, status: str, count: int, returncode: int) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source": SOURCE,
        "player_id": player_id,
        "name": name,
        "status": status,
        "sqlite_rows": count,
        "returncode": returncode,
    }
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, default=25, help="New players per run, 1–100 (default: 25)")
    parser.add_argument("--run", action="store_true", help="Actually download; default is read-only preview")
    parser.add_argument("--delay", type=float, default=3.0, help="Pause between requests, seconds (default: 3)")
    parser.add_argument("--timeout", type=int, default=180, help="Max seconds per player fetch (default: 180)")
    parser.add_argument("--max-failures", type=int, default=3, help="Stop after N failed players (default: 3)")
    parser.add_argument("--retry-failed", action="store_true", help="Include prior failed IDs again")
    args = parser.parse_args()
    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")
    if args.delay < 0 or args.timeout < 1 or args.max_failures < 1:
        parser.error("--delay >= 0, --timeout >= 1, --max-failures >= 1 required")
    if not DB_PATH.is_file():
        parser.error(f"SQLite database not found: {DB_PATH}")
    if args.run and not SINGLE_IMPORT.is_file():
        parser.error(f"Existing single-player importer not found: {SINGLE_IMPORT}")

    try:
        failed_before = read_failed_ids()
        with sqlite3.connect(DB_PATH.resolve().as_uri() + "?mode=ro", uri=True) as db:
            registry = db.execute(
                "SELECT source_player_id, raw_name FROM source_players "
                "WHERE source = ? ORDER BY raw_name COLLATE NOCASE, source_player_id",
                (SOURCE,),
            ).fetchall()
            imported = dict(db.execute(
                "SELECT source_player_id, COUNT(*) FROM source_match_rows "
                "WHERE source = ? GROUP BY source_player_id", (SOURCE,)
            ).fetchall())
    except (sqlite3.Error, ValueError, OSError) as exc:
        parser.exit(1, f"Preflight failed: {exc}\n")

    selected: list[tuple[str, str]] = []
    conflicted: list[tuple[str, str]] = []
    deferred = 0
    for player_id, name in registry:
        # Names are source data; source_player_id is an opaque, source-local key.
        if not re.fullmatch(r"[0-9a-fA-F]+", player_id):
            conflicted.append((player_id, "invalid source-player ID"))
            continue
        raw = RAW_DIR / f"player_{player_id.lower()}_rugbypy.csv"
        has_raw, has_rows = raw.is_file(), player_id in imported
        # Earlier imports may use a different raw filename (e.g. Jac Morgan).
        # An existing SQLite import is always skipped, never re-downloaded.
        if has_rows:
            continue
        if has_raw:
            conflicted.append((player_id, "raw CSV exists but no SQLite rows; review partial import"))
            continue
        if player_id in failed_before and not args.retry_failed:
            deferred += 1
            continue
        if len(selected) < args.limit:
            selected.append((player_id, name))

    print(f"MODE: {'IMPORT' if args.run else 'PREVIEW (read only)'}")
    print(f"Registry: {len(registry)} | imported players: {len(imported)} | prior failures deferred: {deferred}")
    print(f"Selected: {len(selected)} / limit {args.limit}")
    for player_id, name in selected:
        print(f"  {player_id} | {name}")
    if conflicted:
        print(f"\nWARNING: {len(conflicted)} inconsistencies (raw vs SQLite or ID); STOP to review:", file=sys.stderr)
        for player_id, issue in conflicted[:15]:
            print(f"  {player_id}: {issue}", file=sys.stderr)
        return 1
    if not args.run:
        print("No downloads or changes. Repeat with --run only after checking the names.")
        return 0
    if not selected:
        print("Nothing new to import. Check earlier failures with --retry-failed if needed.")
        return 0

    successes = failures = 0
    for index, (player_id, name) in enumerate(selected, 1):
        print(f"\n[{index}/{len(selected)}] {name} ({player_id})", flush=True)
        try:
            result = subprocess.run(
                [sys.executable, str(SINGLE_IMPORT), player_id],
                cwd=ROOT, check=False, timeout=args.timeout,
            )
            returncode = result.returncode
        except subprocess.TimeoutExpired:
            print(f"TIMEOUT after {args.timeout}s: {player_id}", file=sys.stderr)
            returncode = 124
        with sqlite3.connect(DB_PATH) as db:
            count = db.execute(
                "SELECT COUNT(*) FROM source_match_rows WHERE source=? AND source_player_id=?",
                (SOURCE, player_id),
            ).fetchone()[0]
        raw = RAW_DIR / f"player_{player_id.lower()}_rugbypy.csv"
        success = returncode == 0 and count > 0 and raw.is_file()
        record_attempt(player_id, name, "imported" if success else "failed", count, returncode)
        if success:
            successes += 1
        else:
            failures += 1
            print(f"FAILED {player_id}: code={returncode}, SQLite rows={count}, CSV exists={raw.is_file()}", file=sys.stderr)
            if raw.is_file() != (count > 0):
                print("Partial import! Resolve CSV/SQLite mismatch before running another batch.", file=sys.stderr)
                break
            if failures >= args.max_failures:
                print("Failure limit reached; stopping safely.", file=sys.stderr)
                break
        if index < len(selected):
            time.sleep(args.delay)

    print(f"\nFinished: imported={successes}, failed={failures} | log: {LOG.relative_to(ROOT)}")
    print("Raw source data only. No match reconciliation, ratings, or card classifications are performed.")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
