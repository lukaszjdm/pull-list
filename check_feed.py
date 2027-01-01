#!/usr/bin/env python3
"""Fail the workflow when any yard has gone too long without a good scan."""
import datetime as dt
import json
import pathlib
import sys

MAX_HOURS = 36
YARDS = ('north', 'south', 'island', 'summit')


def overdue(feed, now):
    problems = []
    for yard in YARDS:
        entry = feed.get('yards', {}).get(yard, {})
        try:
            checked = dt.datetime.fromisoformat(entry['checkedAt'].replace('Z', '+00:00'))
        except (KeyError, ValueError):
            problems.append(f'{yard}: no successful scan on record')
            continue
        hours = (now - checked).total_seconds() / 3600
        if hours > MAX_HOURS:
            problems.append(f"{yard}: last good scan was {hours:.0f} hours ago. {entry.get('message', '')}")
    return problems


if __name__ == '__main__':
    path = pathlib.Path(__file__).resolve().parent / 'yard-inventory.json'
    found = overdue(json.loads(path.read_text()), dt.datetime.now(dt.timezone.utc))
    for problem in found:
        print(f'::error title=Yard inventory is out of date::{problem}')
    sys.exit(1 if found else 0)
