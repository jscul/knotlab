"""Registered chronological search on the three actual append-only parents."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import gzip
import json
from time import perf_counter

from payments import next_payers, run_payments
from semantics import WordFloor, equal_groups, flip, literal, pins, signed_classes, uniform_knots, words
from sources import ARTIFACTS, FAMILY, Offer, load_parents, menu_bound, old_support, require, sealed


DESIGN = '9c8750b2abd699c20e3e359d45b23eb792605d87'
INSTRUMENT = 'research/DEEPER-GROWN-JOINS-20261206-001/instrument.md'
REGISTRATION = 'research/DEEPER-GROWN-JOINS-20261206-001A/preregistration.md'


def verify_design():
    sources = []
    for location in (INSTRUMENT, REGISTRATION):
        raw = (FAMILY.parents[2] / location).read_bytes()
        digest = sha256(raw).hexdigest()
        sealed(DESIGN, location, digest)
        sources.append({'commit': DESIGN, 'path': location, 'sha256': digest})
    return sources


def portable(parent, extension, outcome, physical, sponsors):
    room = tuple(zip(outcome['axes'][:-1], map(int, outcome['word'][:-1]), strict=True))
    events = parent.events + physical['actual_suffix_events']
    return {'original_lower': parent.base, 'parent': parent.label, 'older_reading': parent.axes,
            'previous_lost_words': parent.lost, 'chronological_offers': events,
            'suffix_length': len(extension), 'output': outcome['axes'][-1], 'axes': outcome['axes'],
            'context': room, 'lost_output': int(outcome['word'][-1]), 'lost_word': outcome['word'],
            'held_output': 1-int(outcome['word'][-1]), 'signed_original_inputs': outcome['intact_same_original_states'],
            'separate_original_causes': [(c.lower, c.knot) for c in parent.cuts if c.lower is not None],
            'source_and_enclosing_closings': [(c.name, c.birth, c.knot) for c in parent.cuts if c.birth is not None],
            'source_readouts': parent.source_axes,
            'original_footprint': tuple(sorted({v for e in events for v in e['knot'] if v < 27} |
                                                {v for c in parent.cuts for v in c.knot if v < 27} | set(outcome['axes'][:-1]))),
            'next_same_sign_payers': sponsors}


def grade(parent, extension, axes, word):
    setup = tuple(o.knot for o in extension[:-1])
    result = literal(parent, setup, extension[-1].knot, axes, word)
    if result['status'] != 'all_literal_returns':
        return result
    paid = run_payments(parent, extension, axes)
    if paid['status'] != 'all_paid':
        return {'status': paid['status'], 'semantics': result, 'payments': paid}
    sponsors = next_payers(parent, extension, axes, word)
    return {'status': 'qualified', 'semantics': result, 'payments': paid, 'portable': portable(parent, extension, result, paid, sponsors)}


def test(parent, extension, axes, word, counts):
    counts['graded_spelling_and_word'] += 1
    trial = grade(parent, extension, axes, word)
    counts[trial['status']] += 1
    return trial


def one_write(parent):
    supported = old_support(parent.names, parent.written, parent.common_payers)
    counts = Counter()
    seen = set()
    with WordFloor(parent) as floor:
        for axes in parent.panels():
            for w in words(len(axes), canonical=True):
                counts['word_checks'] += 1
                status, first = floor.potential(axes, w)
                counts[status] += 1
                if first is None:
                    continue
                groups = signed_classes(floor.reader, pins(axes, w), first)
                laws = sorted(t for t in uniform_knots(equal_groups(groups, first)) if t in supported)
                if not laws:
                    counts['no_held_monochromatic_closer'] += 1
                for law in laws:
                    seen.add(law)
                    for offer in supported[law]:
                        result = test(parent, (offer,), axes, w, counts)
                        if result['status'] == 'qualified':
                            return {'parent': parent.label, 'counts': dict(counts), 'supported_closing_knots_reached': len(seen),
                                    'stop': 'winner', 'winner': result}
    return {'parent': parent.label, 'counts': dict(counts), 'supported_closing_knots_reached': len(seen),
            'stop': 'complete_old_name_one_write_menu', 'winner': None}


def copied_word(parent, retiring, context):
    old = dict(zip(parent.axes, parent.lost[0], strict=True))
    word = ''.join(old[v] for v in context) + old[retiring]
    return word if word[0] == '0' else flip(word)


def copies(parent, reference_only=False):
    """Try the prespecified lift g=v, keeping all previous real writes."""
    counts = Counter()
    trials = []
    grown = len(parent.names)
    payer_set = set(parent.common_payers)
    replaceable = (8,) if reference_only else tuple(sorted(parent.axes))
    for v in replaceable:
        reading = tuple(n for n in parent.axes if n != v)
        axes = reading + (grown,)
        target = copied_word(parent, v, reading)
        copies_of = tuple(sorted(tuple(n for n in row if n != v) for row in parent.written if v in row))
        for p, q in sorted(product(copies_of, repeat=2)):
            if p == q or not {p, q} <= payer_set:
                continue
            if reference_only and q != (18, 31):
                continue
            offered = (Offer(p, grown, True), Offer(q, grown))
            row = test(parent, offered, axes, target, counts)
            trials.append({'removed_from_reading': v, 'prep_payer': p, 'last_payer': q, 'status': row['status']})
            if row['status'] == 'qualified':
                return {'parent': parent.label, 'counts': dict(counts), 'earlier_attempts': trials,
                        'removed_from_reading': v, 'stop': 'winner', 'winner': row}
    return {'parent': parent.label, 'counts': dict(counts), 'earlier_attempts': trials,
            'stop': 'prespecified_copy_menu_exhausted', 'winner': None}


def fresh_unmeasured(parent, counts):
    """When h is hidden, the two constraints exclude exactly p=q!=r=s."""
    grown = len(parent.names)
    supported = parent.common_payers
    with WordFloor(parent) as floor:
        for axes in parent.panels():
            for w in words(len(axes), canonical=True):
                status, first = floor.potential(axes, w)
                counts['hidden_fresh_'+status] += 1
                if first is None:
                    continue
                for group in signed_classes(floor.reader, pins(axes, w), first):
                    by_bit = tuple(set(v for v in group if ((first >> v) & 1) == bit) for bit in (0, 1))
                    buy = tuple(tuple(p for p in supported if set(p) <= member) for member in by_bit)
                    for p, q in (*product(buy[0], buy[1]), *product(buy[1], buy[0])):
                        yield (Offer(p, grown, True), Offer(q, grown)), axes, w


def fresh_measured(parent, counts):
    grown = len(parent.names)
    common = set(parent.common_payers)
    setup = tuple(Offer(p, grown, True) for p in parent.common_payers)
    for prepare in setup:
        prefix = parent.written + (prepare.knot,)
        donors = tuple(sorted(common | set(combinations(prepare.knot, 2))))
        supported = old_support((*parent.names, grown), prefix, donors)
        with WordFloor(parent, (prepare.knot,)) as floor:
            for context in parent.panel_contexts():
                axes = context + (grown,)
                for w in words(len(axes), canonical=True):
                    status, first = floor.potential(axes, w)
                    counts['measured_fresh_'+status] += 1
                    if first is None:
                        continue
                    group = signed_classes(floor.reader, pins(axes, w), first)
                    for law in sorted(uniform_knots(equal_groups(group, first))):
                        if grown not in law and prepare.payer[-1] < 27:
                            continue
                        for close in supported.get(law, ()):
                            yield (prepare, close), axes, w


def fresh_two(parent):
    counts = Counter()
    for candidates in (fresh_measured, fresh_unmeasured):
        for offered, axes, word in candidates(parent, counts):
            row = test(parent, offered, axes, word, counts)
            if row['status'] == 'qualified':
                return {'parent': parent.label, 'counts': dict(counts), 'stop': 'winner', 'winner': row}
    return {'parent': parent.label, 'counts': dict(counts), 'stop': 'fresh_then_old_complete', 'winner': None}


def write_result(path, result, elapsed):
    packet = {'evidence': result, 'elapsed_seconds': elapsed}
    serialized = json.dumps(packet, separators=(',', ':'), allow_nan=False).encode()+b'\n'
    compressed = gzip.compress(serialized, mtime=0)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(json.loads(gzip.decompress(path.read_bytes()))['evidence'] == json.loads(serialized)['evidence'], 'Previously issued evidence differs')
    else:
        temp = path.with_suffix('.tmp')
        temp.write_bytes(compressed)
        temp.replace(path)
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=('one', 'copy-reference', 'copies', 'fresh'))
    options = parser.parse_args()
    start = perf_counter()
    design = verify_design()
    parents = load_parents()
    sequence = {'one': one_write, 'copy-reference': lambda p: copies(p, reference_only=True), 'copies': copies, 'fresh': fresh_two}
    rows = []
    for parent in parents:
        if options.step == 'copy-reference' and parent.label != 'seven_at_nine':
            continue
        row = sequence[options.step](parent)
        rows.append(row)
        if row['winner'] is not None:
            break
    evidence = {'design': design, 'tranche': options.step, 'menu_counts': [menu_bound(p) for p in parents], 'rows': rows,
                'actual_lower_and_prior_top_retained': True, 'new_raw_draws': 0}
    path = ARTIFACTS / (options.step+'.json.gz')
    elapsed = perf_counter()-start
    digest = write_result(path, evidence, elapsed)
    summary = []
    for row in rows:
        report = {key: row[key] for key in ('parent', 'counts', 'stop')}
        if row['winner'] is not None:
            report['winner'] = row['winner']['portable']
        summary.append(report)
    print(json.dumps({'path': str(path), 'sha256': digest, 'elapsed_seconds': elapsed, 'rows': summary}, separators=(',', ':')))


if __name__ == '__main__':
    main()
