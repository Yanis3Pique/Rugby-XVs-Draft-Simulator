r"""Read-only preliminary quality audit of imported rugbypy match rows.

Run from the Rugby Draft project root:
    .\.venv-data\Scripts\python.exe scripts/data/audit_import.py

The report is a *candidate* list for review, not a source of verified facts.
No tables, views, or source CSVs are modified.
"""

import json
import sqlite3
from collections import defaultdict
from pathlib import Path

DB = Path('data/staging/rugby.sqlite')
SOURCE = 'rugbypy'


def record(value: str) -> dict:
    return json.loads(value)


def nonempty(value: object) -> str:
    return str(value).strip() if value is not None else ''


def main() -> None:
    if not DB.is_file():
        raise SystemExit(f'Nu gasesc {DB}. Ruleaza comanda din radacina proiectului.')

    with sqlite3.connect(f'file:{DB.resolve().as_posix()}?mode=ro', uri=True) as db:
        rows = db.execute('''
            SELECT source, source_file, csv_line, source_player_id, match_id, raw_json
            FROM source_match_rows
            WHERE source = ?
            ORDER BY source_player_id, source_file, csv_line
        ''', (SOURCE,)).fetchall()
        flags = set(db.execute('''
            SELECT source, source_file, csv_line
            FROM source_quality_flags
            WHERE source = ?
        ''', (SOURCE,)).fetchall())

    by_match = defaultdict(list)
    by_opponent = defaultdict(list)
    suspects = []

    for source, filename, line, player_id, match_id, raw in rows:
        d = record(raw)
        key = (source, filename, line)
        entry = (key, nonempty(match_id), nonempty(d.get('game_date')),
                 nonempty(d.get('team')), nonempty(d.get('team_vs')))
        if nonempty(match_id):
            by_match[(source, player_id, nonempty(match_id))].append(entry)
        date = nonempty(d.get('game_date'))
        opponent_id = nonempty(d.get('team_vs_id'))
        if date and opponent_id:
            by_opponent[(source, player_id, date, opponent_id)].append(entry)

        # Candidate flag only: four unrelated non-zero fields match exactly.
        fields = ('carries', 'line_breaks', 'tackles_completed', 'turnovers_lost')
        values = [nonempty(d.get(k)) for k in fields]
        if all(values) and len(set(values)) == 1:
            try:
                if float(values[0]) >= 3:
                    suspects.append(entry)
            except ValueError:
                pass

    same_id = [items for items in by_match.values() if len(items) > 1]
    different_ids = [items for items in by_opponent.values()
                     if len({item[1] for item in items}) > 1]

    print('AUDIT PROVIZORIU RUGBYPY (doar citire)')
    print('Randuri brute:', len(rows))
    print('Linii marcate pentru verificare:', len(flags))
    print('Grupuri cu acelasi player_id + match_id:', len(same_id))
    print('Grupuri cu aceeasi data + adversar, dar match_id diferit:', len(different_ids))
    print('Candidati cu patru statistici identice >= 3:', len(suspects))

    for title, groups in (
        ('MATCH_ID REPETAT', same_id),
        ('POSIBIL ACELASI MECI, ID-URI DIFERITE', different_ids),
    ):
        for group in groups:
            print('\n' + title)
            for entry in group:
                key, match_id, date, team, opponent = entry
                print(f'  {key[1]} linia {key[2]} | {date} | {match_id} | '
                      f'{team} vs {opponent} | ' + ('MARCAT' if key in flags else 'NEMARCAT'))

    print('\nNu s-a modificat baza de date.')


if __name__ == '__main__':
    main()
