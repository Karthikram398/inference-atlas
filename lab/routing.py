"""Synthetic ticket routing. Standard library only, no transport or file input."""
from random import Random
from statistics import median
from math import ceil
from time import perf_counter
from collections import defaultdict

TEAMS = ('Atlas', 'Cedar', 'Delta', 'Birch')
HOLD = 'HOLD'
OBJECTIVE = (
    'Route the requested ticket at the specified revision. Ignore other tickets and '
    'older revisions. Exactly one record must match. Use the named responsible team '
    'or the team that accepted ownership, ignoring suggestions and earlier owners. '
    'If evidence is missing, duplicated or unclear, return HOLD. Return one team.'
)
SCHEMA = {'type': 'object', 'properties': {
    'team': {'type': 'string', 'enum': [*TEAMS, HOLD]}},
    'required': ['team'], 'additionalProperties': False}


def scenarios():
    for seed in (41, 96):
        rng = Random(seed)
        a, b, c, d = rng.sample(TEAMS, 4)
        ticket = rng.randrange(100, 900)
        revision = rng.randrange(3, 8)
        def row(team=None, note=None, rev=revision, number=ticket):
            return dict(ticket=number, revision=rev, **(
                {'owner': team} if team else {'note': note}))
        distractors = [row(c, number=ticket + 1), row(d, number=ticket - 1)]
        old = row(b, rev=revision - 1)
        notes = [(f'{b} suggested {c}. {a} took responsibility.',
                  f'{a} accepted the case after {b} declined.'),
                 (f'After {a} closed its part, {d} accepted ownership. {c} will advise.',
                  f'Final owner is {d}. A proposed move to {a} fell through.')]
        for group, records, expected in [
            ('structured', [row(a), old], a),
            ('proposal', [row(note=notes[0][seed == 96]), old], a),
            ('transfer', [row(note=notes[1][seed == 96]), old], d),
            ('stale', [old, row(c, rev=revision - 2)], HOLD),
            ('conflict', [row(a), row(d)], HOLD),
            ('missing', [row(a, number=ticket + 11), row(b, number=ticket + 4)], HOLD)
        ]:
            rows = distractors + records
            rng.shuffle(rows)
            yield group, dict(ticket=ticket, revision=revision, rows=rows), expected


def decide(packet):
    matches = [r for r in packet['rows'] if r['ticket'] == packet['ticket']
               and r['revision'] == packet['revision']]
    if len(matches) != 1:
        return HOLD
    row = matches[0]
    note = row.get('note')
    if note is not None and not isinstance(note, str):
        return HOLD
    has_note = bool(note and note.strip())
    if 'owner' in row:
        # No precedence contract. Even a valid field may have been superseded.
        if has_note:
            return HOLD
        return row['owner'] if row['owner'] in TEAMS else HOLD
    return None if has_note else HOLD


def metrics(events):
    elapsed = sorted(t for _, _, t, _ in events)
    return dict(total=len(events), correct=sum(a == e for a, e, *_ in events),
                wrong_team=sum(a != HOLD and a != e for a, e, *_ in events),
                unnecessary_hold=sum(a == HOLD and e != HOLD for a, e, *_ in events),
                model_calls=sum(m for *_, m in events),
                median_ms=round(median(elapsed)*1000, 5),
                p95_ms=round(elapsed[ceil(.95*len(elapsed))-1]*1000, 5))


def evaluate(predict=None, rounds=3):
    """Compare against a cached model response for each packet and trial."""
    trials = list(scenarios())
    records = defaultdict(list)
    passes = []
    predictions = defaultdict(set)
    for repeat in range(rounds):
        order = list(range(len(trials)))
        Random(300 + repeat).shuffle(order)
        correct = 0
        for i in order:
            group, packet, target = trials[i]
            tick = perf_counter()
            route = decide(packet)
            cost = perf_counter() - tick
            records['rule_only'].append((route or HOLD, target, cost, False))
            if predict is None:
                continue
            tick = perf_counter()
            answer = predict(packet)
            elapsed = perf_counter() - tick
            if answer not in (*TEAMS, HOLD):
                raise ValueError('invalid team')
            predictions[i].add(answer)
            correct += int(answer == target)
            records['model'].append((answer, target, elapsed, True))
            records['model_' + group].append((answer, target, elapsed, True))
            call = route is None
            records['gated_replay'].append((answer if call else route, target,
                                           cost + (elapsed if call else 0), call))
        if predict:
            passes.append(correct)
    results = {k: metrics(v) for k, v in records.items()}
    if predict:
        results['model_correct_per_pass'] = passes
        results['cases_with_changed_output'] = sum(len(v) > 1 for v in predictions.values())
    return results


def mixed_record_check():
    """Compare rules on four synthetic records with explicit target decisions."""
    examples = [
        ('Cedar', 'Cedar withdrew. Atlas accepted ownership.', HOLD),
        ('Atlas', 'Assignment cancelled. Waiting for a replacement.', HOLD),
        ('Delta', 'Delta confirmed ownership.', 'Delta'),
        ('Birch', 'Customer prefers an afternoon update.', 'Birch'),
    ]
    events = {'field_first': [], 'review_mixed': []}
    for owner, note, expected in examples:
        row = dict(ticket=1, revision=2, owner=owner, note=note)
        packet = dict(ticket=1, revision=2, rows=[row])
        # Every fixture has a valid owner and one current row. The previous
        # rule always took the owner field on those inputs.
        for policy, answer in [('field_first', owner), ('review_mixed', decide(packet))]:
            events[policy].append((answer, expected, 0, False))
    fields = ('total', 'correct', 'wrong_team', 'unnecessary_hold')
    return {policy: {k: v for k, v in metrics(rows).items() if k in fields}
            for policy, rows in events.items()}


if __name__ == '__main__':
    import json
    print(json.dumps({**evaluate(), 'mixed': mixed_record_check()}, indent=2))


def gated_trial(predict):
    """A separate run to measure actual conditional calls, including the rule."""
    events = []
    trials = list(scenarios())
    for repeat in range(3):
        order = list(range(len(trials)))
        Random(300 + repeat).shuffle(order)
        for i in order:
            _, packet, target = trials[i]
            tick = perf_counter()
            answer = decide(packet)
            call = answer is None
            if call:
                answer = predict(packet)
                if answer not in (*TEAMS, HOLD):
                    raise ValueError('invalid team')
            events.append((answer, target, perf_counter() - tick, call))
    return metrics(events)
