"""Controls for the private holding and for the scope of the own-group claim."""

import argparse
import json
from pathlib import Path
from time import perf_counter

from tower import Readings, groups, parts

HERE = Path(__file__).resolve().parent


def own_group_stage():
    base, _, outputs, private = parts()
    changed = []
    for triple in private[0]:
        # Every certificate that formerly used input 0 uses 1 and 2 instead.
        # Its other member in 0,1,2 determines which one of 1,2 is missing.
        if 0 in triple:
            others = [x for x in triple if x]
            replacement = next(i for i in (1, 2) if (i, *others) not in private[0])
            triple = (replacement, *others)
        changed.append(triple)
    return base, changed, outputs[0]


def controls(pilot):
    begin = perf_counter()
    base, outside, outs, private = parts()
    full = set(range(len(base) + len(outside)))
    join = len(base) + outside.index(outs)
    anchors = {p: len(base) + outside.index((p, 27 + p, outs[2]))
               for p in (*range(9), *range(18, 27))}
    affected = [i for i, (p, _, q) in enumerate(base) if p in anchors and q in range(54, 63)]
    if pilot:
        affected = affected[:1]
    with Readings(base + outside, groups(3)) as r:
        top = r.layers[0][-1]
        interventions = {
            'law deleted': lambda p: set(),
            'law and its anchor deleted': lambda p: {anchors[p]},
            'law and output knot deleted': lambda p: {join},
            'law, its anchor and output knot deleted': lambda p: {join, anchors[p]},
            'law and another anchor of same leading letter and output knot deleted':
                lambda p: {join, anchors[p - p % 9 + (p + 1) % 9]},
        }
        by_test = {name: [i for i in affected
                          if not r.bound(full - {i} - dropped(base[i][0]), top)]
                   for name, dropped in interventions.items()}
        collective = full - set(affected)
        all_affected_deleted = r.words(collective, top)
        # No tower laws, no output knot. The only remaining constraints linking
        # the three private parts are the original-pair anchors on the C output.
        private_only = full - set(range(len(base))) - {join} - set(anchors.values())
        literal_outputs = [x + 1 for x in outs]
        no_anchors = r.words(private_only, literal_outputs)
        with_anchors = r.words(private_only | set(anchors.values()), literal_outputs)
    return {'laws examined': len(affected), 'equal top possible after each intervention': by_test,
            'top with all examined laws deleted together': all_affected_deleted,
            'output words with only three private parts': no_anchors,
            'output words with three private parts and old pair anchors': with_anchors,
            'seconds': round(perf_counter() - begin, 4)}


def own_group(pilot):
    from gate import check_gate, prefix_gates

    begin = perf_counter()
    base, outside, output = own_group_stage()
    # Introduce each private pair with a tower input.
    # Within those remaining, place pair-to-output knots before the two lists.
    pairs = {t[1:] for t in outside if min(t) < 27}
    order = [t for t in outside if min(t) < 27] + [
        t for t in outside if min(t) >= 27 and tuple(t[1:]) in pairs] + [
        t for t in outside if min(t) >= 27 and tuple(t[1:]) not in pairs]
    assert len(set(order)) == len(outside) == len(order)
    if pilot:
        order = order[:1]
    knots = base + order
    result = check_gate(knots)
    with Readings(knots, groups(3)) as r:
        ids = set(range(len(knots)))
        levels = r.layers[0]
        # The output is absent from the pilot stage.
        held = None if pilot else r.equivalent(ids, 1 + output, levels[2][0])
        choices = [0] if pilot else list(range(len(base)))
        needed = set(r.needed(ids, choices, levels[-1]))
    known = set().union(*base)
    for t in order:
        assert known.intersection(t)
        known.update(t)
    passes = []
    if result.passed:
        passes = [step.passed for step in prefix_gates(base, order)]
    return {'outside knots': len(order), 'gate': result.passed, 'reason': result.reason,
            'missing': list(result.missing), 'mixed bonds': list(result.bonds),
            'all prefixes tested': len(passes), 'first refused': next((i for i,b in enumerate(passes,1) if not b), None),
            'output holds A reading': held, 'top laws needed': len(needed),
            'spare laws by raw triple': [base[i] for i in choices if i not in needed],
            'seconds': round(perf_counter() - begin, 4)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('ablate', 'own-group'))
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    answer = (controls if args.mode == 'ablate' else own_group)(args.pilot)
    print(json.dumps(answer, indent=2))
