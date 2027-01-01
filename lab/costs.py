"""Compare paired task records offline. Print aggregate values only."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
import sys

ROUTES = ('cloud', 'local')
FIELDS = 'case_id route first_ms elapsed_ms review_s edits fix_s usage_usd outcome'.split()


def number(value):
    """Accept nonnegative plain decimals. A blank cost is unknown, never zero."""
    if not value or len(value) > 16 or any(c not in '0123456789.' for c in value):
        raise ValueError('Supply a nonnegative decimal for every cost and time.')
    try:
        return Decimal(value)
    except InvalidOperation:
        raise ValueError('Expected a nonnegative decimal.') from None


def paired(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, []) != FIELDS:
        raise ValueError('Use the exact header in costs.example.csv.')
    runs = {route: {} for route in ROUTES}
    for i, values in enumerate(rows, 2):
        if len(values) != len(FIELDS) or i > 20001:
            raise ValueError('Expected nine fields and at most 10,000 pairs.')
        case, route, first, elapsed, review, edits, fix, fee, outcome = values
        if route not in runs or not case.isascii() or not case.isalnum() or len(case) > 24:
            raise ValueError(f'Check the anonymous ID or route on row {i}.')
        if case in runs[route]:
            raise ValueError(f'Duplicate task and route on row {i}. Include retries in one row.')
        if outcome not in ('accepted', 'rejected', 'timeout'):
            raise ValueError(f'Check the outcome on row {i}.')
        elapsed, review, edits, fix, fee = map(number, (elapsed, review, edits, fix, fee))
        first = number(first) if first else None
        if first is None and outcome != 'timeout' or first is not None and first > elapsed:
            raise ValueError(f'Check first-token and elapsed times on row {i}.')
        if edits != int(edits) or bool(edits) != bool(fix):
            raise ValueError(f'Check edit count and correction time on row {i}.')
        runs[route][case] = (first, elapsed, review, int(edits), fix, fee, outcome)
    if not runs['cloud'] or runs['cloud'].keys() != runs['local'].keys():
        raise ValueError('Every case needs one cloud row and one local row.')
    return runs


def summary(rows, volume, fixed, hourly):
    first, elapsed, review, edits, fix, fees, outcomes = zip(*rows.values())
    starts = [v for v in first if v is not None]
    n = len(rows)
    accepted = outcomes.count('accepted')
    cash = fixed + volume * sum(fees) / n
    labor = volume * (sum(review) + sum(fix)) * hourly / (3600 * n)
    return dict(tasks=n, accepted=accepted, timeouts=outcomes.count('timeout'),
                starts=len(starts), first_ms=median(starts) if starts else None,
                elapsed_ms=median(elapsed), review_s=sum(review), edits=sum(edits),
                fix_s=sum(fix), cash=cash, labor=labor, total=cash + labor,
                per_accepted=(cash + labor) * n / (volume * accepted) if accepted else None)


def report(runs, volume, fixed, hourly):
    if volume < 1 or volume > 10000000:
        raise ValueError('Supply 1 to 10,000,000 assigned tasks per month.')
    print(f'Monthly projection for {volume} assigned tasks, active work at ${hourly}/hour')
    for route, subscription in zip(ROUTES, fixed):
        result = summary(runs[route], volume, subscription, hourly)
        unit = result['per_accepted']
        print(route, '•', result['accepted'], 'accepted of', result['tasks'],
              '•', result['timeouts'], 'timed out')
        start = result['first_ms']
        print('  Median first token', 'unavailable' if start is None else f'{start} ms',
              f"({result['starts']} starts) • median elapsed {result['elapsed_ms']} ms")
        print(f"  Sample review {result['review_s']} s • {result['edits']} edits in {result['fix_s']} s")
        print(f"  Monthly cash ${result['cash']:.2f} • review and edits ${result['labor']:.2f} • total ${result['total']:.2f}")
        print('  Cost per accepted task', 'undefined' if unit is None else f'${unit:.4f}')
    for winner, other in (ROUTES, ROUTES[::-1]):
        count = sum(r[-1] == 'accepted' and runs[other][k][-1] != 'accepted'
                    for k, r in runs[winner].items())
        print('Accepted only on', winner, count)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--example', action='store_true', help='Use fictional inputs and prices')
    parser.add_argument('--monthly-tasks', type=int)
    for name in ('cloud-fixed', 'local-fixed', 'hourly'):
        parser.add_argument('--' + name, type=number)
    args = parser.parse_args()
    prices = (args.monthly_tasks, args.cloud_fixed, args.local_fixed, args.hourly)
    try:
        if args.example:
            if any(x is not None for x in prices):
                parser.error('Use --example by itself.')
            print('Illustrative data only. No model or service was called.')
            with Path(__file__).with_name('costs.example.csv').open(encoding='utf8', newline='') as f:
                runs = paired(f)
            report(runs, 100, (Decimal(20), Decimal(20)), Decimal(24))
        else:
            if None in prices:
                parser.error('Supply all four settings and pipe a CSV to standard input.')
            report(paired(sys.stdin), args.monthly_tasks, prices[1:3], args.hourly)
    except (ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
