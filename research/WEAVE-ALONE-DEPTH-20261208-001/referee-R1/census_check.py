"""Referee R1, claim 2: recount the parts census and check it against the stored samples with the referee's own code.

For each case (seed, W): replay the stored sample under the referee's A454 (a454.py) through the read window; build the
frozen reading (lower = knots before the first knot naming W or more); stop where the census says it stops (before the
fresh birth that would take the names past ratio_stop * W); list every old write with its count of base names; compare
with the census rows; recount credited rows by class; and check every credited closing's word with an independent
solver (Minisat22 via pysat): allowed before and lost after the write, prime after, panel exact, each listed cause's
omission alone returns the word, at least two causes. Reads parts/*.json.gz as data; imports nothing of the author's.
"""
from pathlib import Path
from collections import Counter
import gzip
import json
import sys
from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from a454 import Stage, is_offer, srt  # noqa: E402

ROOT = HERE.parents[2]
SAMPLES = ROOT / 'research/ROUGH-WEAVE-20261206-001A/samples'
CASES = ((0, 100), (1, 100), (2, 100), (0, 200))
SELL, SELW = 100_000, 200_000


def load_sample(seed):
    d = json.loads(gzip.decompress((SAMPLES / f'seed_{seed:02d}.json.gz').read_bytes()))
    return [tuple(k) for k in d['knots']]


def frozen(knots, W, ratio_stop):
    first = next(i for i, k in enumerate(knots) if max(k) >= W)
    lower = [srt(k) for k in knots[:first]]
    n = W
    upper = []
    for k in knots[first:]:
        k = srt(k)
        if k[2] >= n and n + 1 > ratio_stop * W:
            break
        upper.append(k)
        if k[2] >= n:
            assert k[2] == n
            n += 1
    return first, lower, upper


def lit(v, b):
    return v + 1 if b else -(v + 1)


class Oracle:
    def __init__(self, lower, upper, write):
        self.s = Minisat22()
        for i, (a, b, c) in enumerate(lower):
            g = SELL + i
            self.s.add_clause([a + 1, b + 1, c + 1, -g])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
        self.nlow = len(lower)
        for a, b, c in upper:
            self.s.add_clause([a + 1, b + 1, c + 1])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
        a, b, c = write
        self.s.add_clause([a + 1, b + 1, c + 1, -SELW])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -SELW])

    def sat(self, lits, after, drop=None):
        assume = [-(SELL + i) if i == drop else SELL + i for i in range(self.nlow)]
        assume.append(SELW if after else -SELW)
        return self.s.solve(assumptions=assume + list(lits))


def check_credit(lower, upper, e):
    i = e['after_prefix'] - 1
    write = upper[i]
    assert write == srt((e['free'], *e['operands'])), (write, e)
    O = Oracle(lower, upper[:i], write)
    word = [lit(o, int(b)) for o, b in zip(e['axes'], e['word'])]
    res = {'allowed_before': O.sat(word, False), 'lost_after': not O.sat(word, True)}
    res['prime'] = all(O.sat(word[:j] + word[j + 1:], True) for j in range(len(word)))
    axes = e['axes']
    tgt = tuple(int(b) for b in e['word'])
    comp = tuple(1 - b for b in tgt)
    exact = True
    for m in range(1 << len(axes)):
        bits = tuple((m >> j) & 1 for j in range(len(axes)))
        w = [lit(v, b) for v, b in zip(axes, bits)]
        if not O.sat(w, False) or O.sat(w, True) == (bits in (tgt, comp)):
            exact = False
            break
    res['panel_exact'] = exact
    res['causes_return_word'] = all(O.sat(word, True, drop=k) for k in e['causes'])
    res['two_causes'] = len(e['causes']) >= 2
    res['free_upper_born'] = e['free'] >= len({v for k in lower for v in k})
    return res


def main():
    out = {}
    for seed, W in CASES:
        c = json.loads(gzip.decompress((HERE.parent / 'parts' / f'R_s{seed}_W{W}.json.gz').read_bytes()))
        knots = load_sample(seed)
        first, lower, upper = frozen(knots, W, c['ratio_stop'])
        assert len(lower) == c['lower_knots'], (len(lower), c['lower_knots'])
        bad = None
        st = Stage([knots[0]])
        for j in range(1, first + len(upper) + 1):   # one birth past the window too
            if not is_offer(st, knots[j]):
                bad = j
                break
            st.add(knots[j])
        n = W
        mine = []
        for j, k in enumerate(upper, 1):
            if k[2] < n:
                mine.append((j, n, sum(v < W for v in k)))
            else:
                n += 1
        rows = c['old_writes']
        theirs = [(r[0], r[1], r[2]) for r in rows]
        credited = [r for r in rows if r[5]]
        by_class = Counter(r[2] for r in rows)
        cred_class = Counter(r[2] for r in credited)
        depths = Counter(e['depth'] for e in c['closings'])
        checks = [check_credit(lower, upper, e) for e in c['closings']]
        all_pass = [all(x.values()) for x in checks]
        same_birth = [r[0] for r in credited] == [e['after_prefix'] for e in c['closings']]
        out[f's{seed}_W{W}'] = {
            'sample_replays_under_referee_A454_through_window': bad is None, 'first_bad': bad,
            'lower_knots': len(lower), 'births_read': len(upper), 'census_births_read': c['births_read'],
            'final_names': n, 'old_writes_mine': len(mine), 'old_writes_census': len(rows),
            'old_write_rows_identical': mine == theirs, 'late_writes': by_class.get(3, 0),
            'closes_by_base_names': dict(sorted(by_class.items())), 'credited': len(credited),
            'closings_listed': len(c['closings']), 'credited_by_base_names': dict(sorted(cred_class.items())),
            'credited_rows_match_closings': same_birth, 'depths': dict(depths),
            'held_before': Counter(e['held_before'] for e in c['closings']),
            'credits_passing_referee_sat': sum(all_pass), 'credit_checks': checks}
        o = out[f's{seed}_W{W}']
        print(seed, W, {k: v for k, v in o.items() if k != 'credit_checks'}, flush=True)
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results/census_check.json').write_text(json.dumps(out, indent=1, default=str) + '\n')


if __name__ == '__main__':
    main()
