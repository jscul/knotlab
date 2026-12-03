"""Read the stored first losses by enumerating the lifts of each upper word."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import random
import sys
from time import perf_counter


RESEARCH = Path(__file__).resolve().parents[2]
OUT = RESEARCH / 'CHECK-ABOVE-20261203-001' / 'out'
HELD = RESEARCH / 'HELD-TIE-20261203-001' / 'out'
CROSSINGS = tuple((i, 3 + i, 6 + (i + j) % 3) for i, j in product(range(3), range(2)))
POOL = tuple(product(range(9), range(9, 18), range(18, 27)))
PLAIN = tuple(tuple(3 * block + member % 3 for block, member in zip(upper, lower))
              for upper, lower in product(CROSSINGS, repeat=2))
FOUNDER = (0, 9, 18)
FOUR = ((0, 12, 18), (0, 13, 19), (1, 12, 19), (1, 13, 18))
WORDS = tuple(product(range(2), repeat=9))


def blocks(knot):
    return tuple(distinction // 3 for distinction in knot)


def kind(knot):
    a, b, _ = blocks(knot)
    if blocks(knot) in CROSSINGS:
        return 'on a crossing'
    return 'other off' if a + 3 == b else 'joining'


def pair_code(word, knot):
    a, b, c = blocks(knot)
    return 2 * (word[a] != word[b]) + (word[b] != word[c])


def bit_words(words):
    return sorted(''.join(map(str, word)) for word in words)


def read_json(path):
    return json.loads(path.read_text())


class Lifts:
    def __init__(self):
        self.upper = tuple(word for word in WORDS
                           if all(word[a] != word[b] or word[b] != word[c] for a, b, c in CROSSINGS))
        self.representatives = tuple(word for word in self.upper if word[0] == 0)
        self.domain = (1 << (4 ** 9)) - 1
        self.flips = self.flip_masks()
        self.patterns = {knot: self.knot_masks(knot) for knot in POOL}
        self.codes = {knot: tuple(pair_code(word, knot) for word in self.representatives) for knot in POOL}

    def flip_masks(self):
        # A mask bit is one lift. Its nine base-four digits select the minority member,
        # with digit 0 for a constant block. Each digit class repeats periodically.
        masks = []
        for block in range(9):
            width = 4 ** block
            repeats = self.domain // ((1 << (4 * width)) - 1)
            for member in range(1, 4):
                pattern = ((1 << width) - 1) << (member * width)
                masks.append(repeats * pattern)
        return tuple(masks)

    def knot_masks(self, knot):
        a, b, c = (self.flips[distinction] for distinction in knot)
        ab, bc = a ^ b, b ^ c
        different_ab, different_bc = self.domain ^ ab, self.domain ^ bc
        return (ab | bc, ab | different_bc, different_ab | bc, different_ab | different_bc)

    def restrict(self, survivors, knot):
        masks = self.patterns[knot]
        return tuple(live & masks[code] for live, code in zip(survivors, self.codes[knot]))

    def state_lifts(self, knots, word):
        survivors = self.domain
        for knot in knots:
            survivors &= self.patterns[knot][pair_code(word, knot)]
            if not survivors:
                break
        return survivors

    def missing(self, survivors):
        # All not-all-equal constraints survive a simultaneous flip of every value.
        lost = [word for word, live in zip(self.representatives, survivors) if not live]
        return bit_words(lost + [tuple(1 - bit for bit in word) for word in lost])

    def all_lifts(self):
        return (self.domain,) * len(self.representatives)

    def preceding_counts(self, preceding, survivors):
        lost = {}
        for word, before, after in zip(self.representatives, preceding, survivors):
            if not after:
                count = before.bit_count()
                for name in bit_words((word, tuple(1 - bit for bit in word))):
                    lost[name] = count
        return dict(sorted(lost.items()))


def verify_reader(lifts):
    # Compare the masks with direct majority and not-all-equal on a three-block case.
    knot = FOUR[0]
    upper_blocks = blocks(knot)
    local_words = list(product(range(2), repeat=3))
    for readings, choices in product(local_words, product(range(4), repeat=3)):
        word = [0] * 9
        for block, reading in zip(upper_blocks, readings):
            word[block] = reading
        lower = tuple(tuple(reading ^ (choice == slot + 1) for slot in range(3))
                      for reading, choice in zip(readings, choices))
        assert tuple(int(sum(row) >= 2) for row in lower) == readings
        values = tuple(row[member % 3] for row, member in zip(lower, knot))
        index = sum(choice * 4 ** block for block, choice in zip(upper_blocks, choices))
        mask = lifts.patterns[knot][pair_code(word, knot)]
        assert bool((mask >> index) & 1) == (len(set(values)) != 1)
    assert all(mask.bit_count() == 4 ** 8 for mask in lifts.flips)
    assert len(lifts.upper) == 126
    assert lifts.missing(lifts.all_lifts()) == []
    plain_survivors = tuple(lifts.state_lifts(PLAIN, word) for word in WORDS)
    assert tuple(word for word, live in zip(WORDS, plain_survivors) if live) == lifts.upper
    constant = [knot for knot in POOL if all(live & 1 for live in lifts.restrict(lifts.all_lifts(), knot))]
    assert set(constant) == {knot for knot in POOL if kind(knot) == 'on a crossing'}
    return {
        'upper words': len(lifts.upper),
        'members per block': 3,
        'lifts per upper word before reading any knots': 4 ** 9,
        'constant lift admitted knots': len(constant),
        'constant lift refused knots': len(POOL) - len(constant),
        'P6 squared knots': len(PLAIN),
        'P6 squared upper words realised': sum(bool(live) for live in plain_survivors),
        'direct mask checks': 8 * 4 ** 3,
    }


def read_histories(lifts, limit=None):
    rows = []
    by_file = {}
    for source in sorted(HELD.glob('grow_cover+join*.json')):
        data = read_json(source)
        _, pool, cadence, weighting, runs, seed, *stop_at = data['argv']
        cadence = int(cadence)
        assert pool == 'cover+join' and len(data['rows']) == int(runs)
        histories = data['rows'] if limit is None else data['rows'][:limit]
        by_file[source.name] = {'cadence': cadence, 'weighting argument': weighting,
                                'stop condition': stop_at[0] if stop_at else 'all crossings bound',
                                'seed': int(seed), 'histories': len(histories),
                                'sha256': sha256(source.read_bytes()).hexdigest()}
        for row_number, history in enumerate(histories, start=1):
            knots = [tuple(knot) for knot in history['knots list']]
            assert len(knots) == len(set(knots)) == history['births'] + 1
            assert knots[0] == FOUNDER
            assert all(kind(knot) != 'other off' for knot in knots)
            assert all(any(len(set(knot) & set(earlier)) >= 2 for earlier in knots[:i])
                       for i, knot in enumerate(knots[1:], start=1))
            # Each recorded two-knot batch is complete. The raw birth count excludes the founder.
            assert len(knots) % cadence == 1 % cadence
            survivors = lifts.all_lifts()
            for i, knot in enumerate(knots):
                preceding = survivors
                survivors = lifts.restrict(survivors, knot)
                if all(survivors):
                    continue
                before_counts = lifts.preceding_counts(preceding, survivors)
                batch_end = ((i + cadence - 1) // cadence) * cadence
                for later in knots[i + 1:batch_end + 1]:
                    survivors = lifts.restrict(survivors, later)
                batch = knots[batch_end - cadence + 1:batch_end + 1]
                assert any(kind(earlier) != 'on a crossing' for earlier in knots[:i + 1])
                rows.append({'file': source.name, 'row': row_number, 'cadence': cadence,
                             'length of first losing prefix including founder': i + 1,
                             'birth index excluding founder': i,
                             'knot': knot, 'kind': kind(knot), 'lost words': list(before_counts),
                             'preceding lifts for each lost word': before_counts,
                             'birth count at end of first losing batch': batch_end,
                             'first losing batch': batch,
                             'first losing batch entirely on crossings': all(kind(t) == 'on a crossing' for t in batch),
                             'lost words at end of first losing batch': lifts.missing(survivors)})
                break
    lengths = [row['length of first losing prefix including founder'] for row in rows]
    by_cadence = {}
    for cadence in (1, 2):
        same = [row for row in rows if row['cadence'] == cadence]
        by_cadence[cadence] = {
            'first loss by individual knot kind': dict(Counter(row['kind'] for row in same)),
            'first loss before its batch ends': sum(row['birth index excluding founder'] !=
                                                     row['birth count at end of first losing batch'] for row in same),
            'first losing batch entirely on crossings': sum(row['first losing batch entirely on crossings'] for row in same),
            'first losing batch includes a joining knot': sum(not row['first losing batch entirely on crossings'] for row in same),
        }
    return {
        'histories by input file': by_file,
        'histories read': sum(entry['histories'] for entry in by_file.values()),
        'histories with a loss': len(rows),
        'first loss by individual knot kind': dict(Counter(row['kind'] for row in rows)),
        'first losses with a lost word previously having more than one lift':
            sum(max(row['preceding lifts for each lost word'].values()) > 1 for row in rows),
        'range with founder counted': [min(lengths), max(lengths)] if lengths else None,
        'range with founder excluded': [min(lengths) - 1, max(lengths) - 1] if lengths else None,
        'by cadence': by_cadence,
        'rows': rows,
    }


def read_single(lifts, registered, limit=None):
    source = OUT / 'single.json'
    reported = read_json(source)
    saved = {tuple(row['knot']): row for row in reported['rows']}
    assert len(saved) == len(reported['rows']) == len(POOL) and set(saved) == set(POOL)
    plain = tuple(lifts.state_lifts(PLAIN, word) for word in lifts.representatives)
    # If adding t to P6 squared preserves all words, that union is a finished
    # extension of {t}. It also witnesses that the certificate cannot kill {t}.
    counts = Counter()
    discrepancies = []
    tested = POOL if limit is None else POOL[:limit]
    for knot in tested:
        alone = len(lifts.missing(lifts.restrict(lifts.all_lifts(), knot)))
        beside = len(lifts.missing(lifts.restrict(plain, knot)))
        stage = tuple(sorted(set(PLAIN) | {knot}))
        gate = registered(27, stage)
        category = kind(knot)
        counts[(category, alone, beside, gate)] += 1
        row = {'knot': list(knot), 'kind': category, 'alone: states lost': alone,
               'alone: dead by the certificate': False if beside == 0 else None,
               'beside P6^2: states lost': beside, 'beside P6^2: gate': gate}
        if row != saved[knot]:
            discrepancies.append({'source': saved[knot], 'recount': row})
    tally = {str((category, bool(alone), False, bool(beside))): count
             for (category, alone, beside, _), count in counts.items()}
    return {'knots read': len(tested), 'row discrepancies': discrepancies, 'matches saved tally': tally == reported['tally'],
            'source sha256': sha256(source.read_bytes()).hexdigest(),
            'counts': [{'kind': category, 'alone lost words': alone, 'beside lost words': beside,
                        'beside passes registered gate': gate, 'knots': count}
                       for (category, alone, beside, gate), count in sorted(counts.items())]}


def read_few(lifts, registered, limit=None):
    source = OUT / 'fewknots.json'
    saved = read_json(source)

    def missing(knots):
        survivors = lifts.all_lifts()
        for knot in knots:
            survivors = lifts.restrict(survivors, knot)
        return lifts.missing(survivors)

    lost = missing(FOUR)
    three = [missing(part) for part in combinations(FOUR, 3)]
    expected = bit_words(word for word in lifts.upper if word[0] == word[4] == word[6])
    eight = tuple(product((0, 1), (12, 13), (18, 19)))
    assert missing(eight) == lost
    lifted = {'four knots on blocks (0,4,6): states lost': len(lost),
              'equal to the states reading alike on (0,4,6)': lost == expected,
              'any three of them lose a state': any(three)}

    by_blocks = defaultdict(list)
    off = [knot for knot in POOL if kind(knot) != 'on a crossing']
    for knot in off:
        by_blocks[blocks(knot)].append(knot)
    assert len(by_blocks) == 21 and all(len(knots) == 27 for knots in by_blocks.values())
    rng = random.Random(7)
    total = 0
    same_losing = 0
    for _, knots in sorted(by_blocks.items()):
        for i in range(150):
            sample = rng.sample(knots, 3)
            if limit is None or i < limit:
                total += 1
                same_losing += bool(missing(sample))
    any_trials = 2000 if limit is None else limit
    any_losing = sum(bool(missing(rng.sample(off, 3))) for _ in range(any_trials))
    lifted.update({'same-block triples sampled': total, 'of them losing a state': same_losing,
                   'off-crossing triples sampled': any_trials, 'of them losing a state (any)': any_losing})
    return {'recount': lifted, 'matches saved tally': lifted == saved, 'source sha256': sha256(source.read_bytes()).hexdigest(),
            'sample seed': 7, 'lost words': lost, 'lost words by three-knot subset': three,
            'four-knot witness passes registered gate': registered(27, FOUR),
            'eight-knot extension passes registered gate': registered(27, eight),
            'eight-knot extension loses the same words': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', type=int, help='limit each replay file and each sample component')
    args = parser.parse_args()
    if args.pilot is not None and not 1 <= args.pilot <= 15:
        parser.error('--pilot must be between 1 and 15')
    sys.path.insert(0, str(RESEARCH / 'TAKE-UP-20261202-001'))
    from takeup import registered

    timings = {}
    start = perf_counter()
    lifts = Lifts()
    result = {'upper reading': verify_reader(lifts)}
    timings['lift masks and controls'] = round(perf_counter() - start, 3)
    for name, run in (
        ('first losses', lambda: read_histories(lifts, args.pilot)),
        ('single knots', lambda: read_single(lifts, registered, args.pilot)),
        ('few knots', lambda: read_few(lifts, registered, args.pilot)),
    ):
        start = perf_counter()
        result[name] = run()
        timings[name] = round(perf_counter() - start, 3)
    result['section elapsed seconds'] = timings
    if args.pilot is not None:
        del result['first losses']['rows']
        result['pilot units per input stratum'] = args.pilot
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
