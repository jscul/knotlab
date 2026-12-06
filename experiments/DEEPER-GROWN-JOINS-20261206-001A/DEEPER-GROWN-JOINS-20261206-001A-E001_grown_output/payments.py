"""Check the actual spelling on all literal and matched paid histories."""

from itertools import combinations
import sys

from semantics import SharedOriginal, pins, symmetric_pair
from sources import ORIGINALS, ROOT, held, require


PREVIOUS = ROOT / 'experiments/COMPOSE-GROWN-JOINS-20261206-001B/COMPOSE-GROWN-JOINS-20261206-001B-E001_composed_join'
module_paths = sys.path[:]
try:
    sys.path.insert(0, str(PREVIOUS))
    import top_physical as native
finally:
    sys.path[:] = module_paths


def map_names(names, pivot):
    return tuple(v if v < pivot else v+2 for v in names)


def comparison(prefix, chosen, tail, excluded, expected):
    """Try each allowable anchor; an early paid preparation can later fail."""
    anchors = tuple(sorted(pair for pair in held(prefix) if set(pair) <= ORIGINALS and set(pair).isdisjoint(excluded)))
    refusals = []
    for anchor in anchors:
        fork = native.local_match(prefix, chosen, ORIGINALS-set(anchor))
        if not fork['passes']:
            refusals.append({'anchor': anchor, 'reason': 'local_true_or_neutral_first_refusal', 'first_trials': fork['trials']})
            continue
        private = fork['private']
        arms = {side: native.run(fork[f'{side}_stage'], tail, private=private, mapped=(private[0], 2))
                for side in ('true', 'neutral')}
        if not all(state['passes'] for state in arms.values()):
            refusals.append({'anchor': anchor, 'reason': 'later_actual_offer_refusal',
                             'first_failures': {side: state['first_failure'] for side, state in arms.items()}})
            continue
        # The two added preparation knots and the neutral comparison are
        # exactly the private rows, and p=1-a, q=1-third lifts any real state.
        for side, state in arms.items():
            real_rows = tuple(law for law in state['stage'] if all(v not in private for v in law))
            require(tuple(sorted(real_rows)) == tuple(sorted(map_names(law, private[0]) for law in expected[side])),
                    'A matched arm has a different set of real retained rows')
        return {'passes': True, 'anchor': anchor, 'preparation': fork, 'arms': arms, 'preceding_failed_anchors': refusals}
    return {'passes': False, 'tried_anchors': refusals, 'eligible_anchors': len(anchors)}


def lower_comparison(parent, events, cut, excluded, expected):
    i = cut.lower
    prefix = parent.base[:i] + parent.base[i+1:]
    candidates = tuple(pair for pair in combinations(cut.knot, 2) if pair in held(prefix))
    rejected = []
    for pair in candidates:
        third, = set(cut.knot)-set(pair)
        reinstate = {'birth': 0, 'knot': cut.knot, 'held_pair': pair, 'third': third, 'fresh': False}
        run = comparison(prefix, reinstate, events, excluded, expected)
        if run['passes']:
            return run | {'reinsertion_payer': pair, 'actual_reinsertion_third': third, 'earlier_payers': rejected}
        rejected.append({'reinsertion_payer': pair, 'first_refusals': run})
    return {'passes': False, 'choices': rejected}


def omitted_roster(parent, cut):
    if cut is None or cut.lower is None:
        return parent.base
    return parent.base[:cut.lower] + parent.base[cut.lower+1:]


def run_payments(parent, offers, axes):
    events = parent.events + tuple(offer.event(len(parent.events)+i) for i, offer in enumerate(offers, 1))
    final = events[-1]
    arms = {}
    controls = [('intact', None)] + [(c.name, c) for c in parent.cuts]
    for label, cut in controls:
        run = native.run(omitted_roster(parent, cut), events, omit=None if cut is None else cut.birth)
        arms[label] = run
        if not run['passes']:
            return {'status': f'physical_refusal_{label}', 'literal_replays': arms}
    excluded = set(axes) | set(final['knot']) | {v for a in parent.source_axes for v in a} | {v for c in parent.cuts for v in c.knot}
    matched_final = {}
    for label, _ in controls:
        written = arms[label]['stage']
        expected = {'true': written, 'neutral': written[:-1]}
        match = comparison(written[:-1], final, (), excluded, expected)
        matched_final[label] = match
        if not match['passes']:
            return {'status': f'current_matched_refusal_{label}', 'literal_replays': arms, 'current_matched': matched_final}
    matched_earlier = {}
    for cut in parent.cuts:
        expected = {'true': arms['intact']['stage'], 'neutral': arms[cut.name]['stage']}
        forbidden = excluded | set(cut.knot)
        if cut.lower is not None:
            match = lower_comparison(parent, events, cut, forbidden, expected)
        else:
            prefix = parent.base + tuple(e['knot'] for e in events[:cut.birth-1])
            event = events[cut.birth-1]
            match = comparison(prefix, event, events[cut.birth:], forbidden, expected)
        matched_earlier[cut.name] = match
        if not match['passes']:
            return {'status': f'historical_matched_refusal_{cut.name}', 'literal_replays': arms,
                    'current_matched': matched_final, 'historical_matched': matched_earlier}

    nested = {}
    for label, match in matched_earlier.items():
        pivot = match['preparation']['private'][0]
        mapped_final = final | {'knot': map_names(final['knot'], pivot), 'held_pair': map_names(final['held_pair'], pivot),
                                'third': map_names((final['third'],), pivot)[0]}
        for side, branch in match['arms'].items():
            tip = branch['stage']
            result = comparison(tip[:-1], mapped_final, (), excluded, {'true': tip, 'neutral': tip[:-1]})
            nested[f'{label}_{side}'] = result
    return {'status': 'all_paid', 'literal_replays': arms, 'current_matched': matched_final, 'historical_matched': matched_earlier,
            'nested_separate_sensitivity': {'all_pass': all(r['passes'] for r in nested.values()), 'rows': nested},
            'actual_suffix_events': events[len(parent.events):]}


def next_payers(parent, offers, axes, word):
    old = parent.written + tuple(o.knot for o in offers[:-1])
    real = old + (offers[-1].knot,)
    width = max(v for law in real for v in law)+1
    out = axes[-1]
    surviving = '0' if word[-1] == '1' else '1'
    known_before = pins(axes, word)
    known_after = pins(axes, word[:-1]+surviving)
    reports = []
    with SharedOriginal((old, real), width) as both:
        for pair in sorted(p for p in held(real) if out in p):
            other, = set(pair)-{out}
            aligned = both.models((known_before, known_after+pins((other,), surviving)))
            if aligned is not None:
                reports.append({'payer': pair, 'other_grown': other >= 27, 'surviving_sign': surviving,
                                'intact_signed_states': symmetric_pair(aligned, width),
                                'donor_indices': tuple(j for j, law in enumerate(real) if set(pair) <= set(law))})
    return reports
