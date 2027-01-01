"""Fixed-basket calendar-month index (v2). No price import or publication."""
import calendar
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from zoneinfo import ZoneInfo
import argparse
import json
from pathlib import Path

METHOD = 'calendar-month-v2'
BASKET_SIZE = 117
BASELINE = Path(__file__).resolve().parent.parent / 'docs' / 'kontaktlinseindeks-2026-12-data.json'


def extract_month(history, ids, month, as_of):
    start = date.fromisoformat(month + '-01')
    if start >= as_of.replace(day=1):
        raise ValueError('Month must be closed in Oslo')
    days = calendar.monthrange(start.year, start.month)[1]
    expected = {start.replace(day=d).isoformat() for d in range(1, days + 1)}
    if len(ids) != len(set(ids)) or not ids:
        raise ValueError('Duplicate or empty basket')
    sums, missing = {}, {}
    for pid in ids:
        observed = {}
        for row in history.get(pid, []):
            day = row['date']
            if day not in expected:
                continue
            if day in observed:
                raise ValueError(f'Duplicate observation: {pid} {day}')
            try:
                cents = Decimal(str(row['price'])) * 100
                if not cents.is_finite() or cents <= 0 or cents != cents.to_integral_value() or not row.get('store'):
                    raise ValueError(f'Invalid observation: {pid} {day}')
            except InvalidOperation as exc:
                raise ValueError(f'Invalid observation: {pid} {day}') from exc
            observed[day] = int(cents)
        gap = sorted(expected - observed.keys())
        if gap:
            missing[pid] = gap
        else:
            sums[pid] = sum(observed.values())
    return {'month': month, 'days': days, 'sums_ore': sums, 'missing': missing}


def basket_value(period, ids):
    if not ids or len(ids) != len(set(ids)):
        raise ValueError('Duplicate or empty basket')
    if any(pid not in period['sums_ore'] or pid in period['missing'] for pid in ids):
        raise ValueError('Incomplete comparison basket')
    return Fraction(sum(period['sums_ore'][pid] for pid in ids), period['days'] * 100)


def full_change(period, comparison, ids):
    """Exact percentage; both must use precisely the entire fixed basket."""
    if len(ids) != BASKET_SIZE or len(set(ids)) != BASKET_SIZE:
        raise ValueError('Full index requires 117 unique packages')
    for data in (period, comparison):
        if data['missing'] or set(data['sums_ore']) != set(ids):
            raise ValueError('Incomplete or different comparison basket')
    return 100 * (basket_value(period, ids) / basket_value(comparison, ids) - 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('month', help='YYYY-MM, completed month in Oslo')
    parser.add_argument('--history', type=Path, default=Path(__file__).with_name('price_history.json'))
    args = parser.parse_args()
    baseline = json.loads(BASELINE.read_text())
    ids = [row['id'] for row in baseline['basket']]
    period = extract_month(json.loads(args.history.read_text()), ids, args.month, datetime.now(ZoneInfo('Europe/Oslo')).date())
    print(json.dumps(period, ensure_ascii=False, indent=2))
    if period['missing']:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
