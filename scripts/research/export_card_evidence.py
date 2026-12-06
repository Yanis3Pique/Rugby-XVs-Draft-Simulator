"""Export *provisional* match evidence for a real-player card preview.

This does NOT assign a rating, decide eligibility, or change SQLite.
Run from the Rugby Draft Simulator project root, using .venv-data.
"""

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import sqlite3

DB = Path('data/staging/rugby.sqlite')
FIELDS = (
    'carries',
    'tackles_made',
    'turnovers_won',
    'passes',
    'kicks',
    'metres_carried',
    'tries',
)


def number(value):
    """Treat empty values as unknown. Preserve explicit 0 as a known zero."""
    if value is None or str(value).strip() == '':
        return None
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    if not (n == n and abs(n) != float('inf')):
        return None
    return n


def export(player_id, years, out, connection):
    person = connection.execute(
        'SELECT raw_name FROM source_players WHERE source = ? AND source_player_id = ?',
        ('rugbypy', player_id),
    ).fetchone()
    if not person:
        raise ValueError(f'Unknown rugbypy player ID: {player_id}')

    raw_count = connection.execute(
        'SELECT COUNT(*) FROM source_match_rows WHERE source = ? AND source_player_id = ?',
        ('rugbypy', player_id),
    ).fetchone()[0]
    flagged_count = connection.execute('''
        SELECT COUNT(*) FROM source_match_rows r
        JOIN source_quality_flags f
          ON f.source = r.source AND f.source_file = r.source_file
         AND f.csv_line = r.csv_line
        WHERE r.source = ? AND r.source_player_id = ?
    ''', ('rugbypy', player_id)).fetchone()[0]
    rows = connection.execute('''
        SELECT source_file, csv_line, raw_json
        FROM usable_source_match_rows
        WHERE source = ? AND source_player_id = ?
        ORDER BY source_file, csv_line
    ''', ('rugbypy', player_id)).fetchall()

    records = []
    for source_file, csv_line, raw_json in rows:
        r = json.loads(raw_json)
        date = str(r.get('game_date') or '')
        if len(date) < 8 or not date[:8].isdigit() or int(date[:4]) not in years:
            continue
        try:
            datetime.strptime(date[:8], '%Y%m%d')
        except ValueError:
            continue
        records.append((source_file, csv_line, r))

    if not records:
        raise ValueError(f'No provisional usable matches for {person[0]} in {years}')

    by_team = Counter(r.get('team') or 'Unknown' for _, _, r in records)
    by_position = Counter(r.get('position') or 'Unknown' for _, _, r in records)
    by_year = Counter(str(r['game_date'])[:4] for _, _, r in records)
    metrics = {}
    for field in FIELDS:
        observed = [number(r.get(field)) for _, _, r in records]
        observed = [n for n in observed if n is not None]
        total = sum(observed) if observed else None
        metrics[field] = {
            'total': round(total, 2) if total is not None else None,
            'matchesWithData': len(observed),
            'matchesInPeriod': len(records),
        }

    data = {
        'status': 'provisional_evidence_not_a_game_card',
        'source': 'rugbypy',
        'sourcePlayerId': player_id,
        'playerName': person[0],
        'format': 'xv',
        'calendarYears': sorted(years),
        'rawMatchesAllYears': raw_count,
        'flaggedRowsAllYears': flagged_count,
        'usableMatchesInPeriod': len(records),
        'gamesByYear': dict(sorted(by_year.items())),
        'observedTeams': dict(sorted(by_team.items())),
        'observedPositions': dict(sorted(by_position.items())),
        'metrics': metrics,
        'provenance': 'SQLite usable_source_match_rows; each appearance retains original CSV line.',
        'limitations': [
            'Provisional source values: not independently verified.',
            'Calendar years are not rugby seasons or a definitive edition period.',
            'Observed position is not verified game-position eligibility.',
            'Observed team is not a selected edition club/nationality/league.',
            'Missing stats are null, not zero; no inferred per-80 rates.',
            'No 41-attribute ratings, OVR, rarity or chemistry supplied.',
            'Check upstream statistical-data rights before public release.',
        ],
        'matches': [
            {
                'date': str(r['game_date'])[:8],
                'matchId': r.get('match_id') or None,
                'team': r.get('team') or None,
                'opponent': r.get('team_vs') or None,
                'competition': r.get('competition') or None,
                'observedPosition': r.get('position') or None,
                'sourceFile': source_file,
                'csvLine': csv_line,
            }
            for source_file, csv_line, r in sorted(
                records, key=lambda item: (str(item[2].get('game_date', '')), item[0], item[1])
            )
        ],
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Player: {person[0]} ({player_id})')
    print(f'Years: {", ".join(map(str, sorted(years)))}')
    print(f'Raw matches, all years: {raw_count}')
    print(f'Flagged rows, all years: {flagged_count}')
    print(f'Provisional usable matches in selected years: {len(records)}')
    print(f'Output: {out}')
    print('No ratings assigned; SQLite was not modified.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('player_id', help='Source-local ID from source_players')
    parser.add_argument('--years', type=int, nargs='+', default=[2024, 2025])
    parser.add_argument(
        '--output', type=Path,
        default=None,
        help='JSON output path (default: data/staging/card_evidence_<ID>.json)',
    )
    args = parser.parse_args()
    if not DB.is_file():
        parser.error(f'SQLite database not found at {DB}; run from the project root.')
    out = args.output or Path(f'data/staging/card_evidence_{args.player_id}.json')
    try:
        # Read-only SQLite URI prevents accidental database modifications.
        with sqlite3.connect(DB.resolve().as_uri() + '?mode=ro', uri=True) as db:
            export(args.player_id, set(args.years), out, db)
    except (sqlite3.Error, ValueError) as e:
        parser.exit(1, f'Export failed: {e}\n')


if __name__ == '__main__':
    main()
