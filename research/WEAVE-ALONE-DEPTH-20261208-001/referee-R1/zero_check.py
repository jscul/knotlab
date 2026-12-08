"""Referee R1, claim 3: the zero. At every checkpoint of every reading (the brief asks for two of W = 200; all forty are
cheap), list A454's current closes with the referee's own replay (a454.py), find every close naming two outputs of live
credited closings (parts read from parts/*.json.gz: output = free name, reading = the lost word's letters but the last,
forcing the output to the opposite of the last letter), record the name checks, and then run the later readiness steps
on every such pair with the name checks lifted:
  J   orient both readings to force their outputs to s = 0 and merge (clash fails); J must have a state on the stage;
      the panel of J must be full before (as READY-DEPTH-TWO's step 2);
  3   (J, g = s) allowed before the write; lost after;
  4   prime: J with g is itself the prime lost word (every one-letter removal allowed after);
  5   the panel J + g full before and losing exactly the word and its complement after;
  6   separately necessary lower knots: of each part's own causes, those whose omission alone returns the word after
      the write and, with it omitted, let its own output take the other value while the other output holds; 2^(d-1)
      on each side and 2^d in all, d = 1 + the smaller part depth (two and four for depth-one parts, as A471).
Also the actual closes in each stretch: how many names of each are live outputs at that time.
Independent solver (Minisat22 via pysat); imports nothing of the author's.
"""
from pathlib import Path
from collections import Counter
from itertools import combinations
import gzip
import json
import sys
from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from a454 import Stage, srt  # noqa: E402
from census_check import load_sample, frozen, lit, CASES  # noqa: E402

SELL, SELW = 100_000, 200_000


class Oracle:
    def __init__(self, lower):
        self.s = Minisat22()
        self.nlow = len(lower)
        for i, (a, b, c) in enumerate(lower):
            g = SELL + i
            self.s.add_clause([a + 1, b + 1, c + 1, -g])
            self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
        self.w = 0

    def add(self, k):
        a, b, c = k
        self.s.add_clause([a + 1, b + 1, c + 1])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1)])

    def write(self, k):
        self.w += 1
        g = SELW + self.w
        a, b, c = k
        self.s.add_clause([a + 1, b + 1, c + 1, -g])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
        return g

    def sat(self, lits, w=None, after=False, drop=None):
        assume = [-(SELL + i) if i == drop else SELL + i for i in range(self.nlow)]
        if w is not None:
            assume.append(w if after else -w)
        return self.s.solve(assumptions=assume + list(lits))


def part(e):
    S = tuple((o, int(b)) for o, b in zip(e['axes'][:-1], e['word'][:-1]))
    return {'out': e['free'], 'S': S, 'bit': 1 - int(e['word'][-1]), 'causes': frozenset(e['causes']),
            'depth': e['depth'], 'birth': e['after_prefix'], 'operands': tuple(e['operands'])}


def oriented(P, s):
    return P['S'] if P['bit'] == s else tuple((o, 1 - b) for o, b in P['S'])


def name_checks(P, Q, parents):
    why = []
    if P['out'] == Q['out'] or P['causes'] & Q['causes']:
        why.append('same_output_or_shared_cause')
    if P['out'] in Q['operands'] or Q['out'] in P['operands']:
        why.append('output_is_operand_of_other_closing')
    if P['out'] in parents.get(Q['out'], ()) or Q['out'] in parents.get(P['out'], ()):
        why.append('output_born_on_other_output')
    return why


def deep(O, P, Q, g, s=0):
    """Readiness steps after the name checks, with the name checks lifted. Returns (first failing step or READY, info)."""
    RP, RQ = dict(oriented(P, s)), dict(oriented(Q, s))
    if any(RQ.get(o, b) != b for o, b in RP.items()):
        return 'name_clash', {}
    if set(RP.items()) <= set(RQ.items()) or set(RQ.items()) <= set(RP.items()):
        return 'nested_readings', {}
    if P['out'] in RQ or Q['out'] in RP:
        return 'output_measured_by_other', {}
    J = sorted({**RP, **RQ}.items())
    L = [lit(o, b) for o, b in J]
    info = {'J': J}
    if not O.sat(L):
        return 'joined_impossible', info
    axes = [o for o, _ in J]
    if not all(O.sat([lit(v, (m >> i) & 1) for i, v in enumerate(axes)]) for m in range(1 << len(axes))):
        return 'joined_panel_not_full_before', info
    word = L + [lit(g, s)]
    if not O.sat(word):
        return 'output_already_held', info
    t = srt((P['out'], Q['out'], g))
    w = O.write(t)
    if O.sat(word, w, True):
        return 'not_lost_after', info
    if not all(O.sat(word[:i] + word[i + 1:], w, True) for i in range(len(word))):
        T = list(word)
        for x in list(T[:-1]):
            trial = [y for y in T if y != x]
            if not O.sat(trial, w, True):
                T = trial
        info['shrunk'] = T
        return 'joined_word_not_prime', info
    ax = [abs(x) - 1 for x in word]
    tgt = tuple(x > 0 for x in word)
    comp = tuple(not x for x in tgt)
    for m in range(1 << len(ax)):
        bits = tuple(bool((m >> i) & 1) for i in range(len(ax)))
        ls = [lit(v, b) for v, b in zip(ax, bits)]
        if not O.sat(ls):
            return 'panel_not_full_before', info
        if O.sat(ls, w, True) == (bits in (tgt, comp)):
            return 'panel_loses_more_than_the_pair', info
    own = {}
    for side, (A, B) in (('P', (P, Q)), ('Q', (Q, P))):
        ok = set()
        for k in A['causes']:
            if O.sat(word, w, True, drop=k) and O.sat(word + [lit(A['out'], 1 - s), lit(B['out'], s)], w, True, drop=k):
                ok.add(k)
        own[side] = sorted(ok)
    info.update(cp=own['P'], cq=own['Q'])
    need = 2 ** min(P['depth'], Q['depth'])   # A471: 2^(d-1) on each side, 2^d in all, d = 1 + the smaller part depth
    if not (len(own['P']) >= need and len(own['Q']) >= need and len(set(own['P']) | set(own['Q'])) >= 2 * need):
        return 'too_few_separately_necessary_causes', info
    return 'READY', info


def run_case(seed, W, count=10):
    c = json.loads(gzip.decompress((HERE.parent / 'parts' / f'R_s{seed}_W{W}.json.gz').read_bytes()))
    knots = load_sample(seed)
    first, lower, upper = frozen(knots, W, c['ratio_stop'])
    assert len(upper) == c['births_read']
    parts_all = sorted((part(e) for e in c['closings']), key=lambda p: p['birth'])
    marks = [round(len(upper) * (i + 1) / count) for i in range(count)]
    O = Oracle(lower)
    st = Stage(lower)
    parents, n = {}, W
    rows, actual_rows = [], []
    j = 0
    for ci, hi in enumerate(marks):
        while j < hi:
            k = upper[j]
            if k[2] < st.names:   # an actual close: count live outputs among its names, with parts credited before it
                live_outs = {P['out'] for P in parts_all if P['birth'] <= j and P['out'] in k
                             and O.sat([lit(o, b) for o, b in P['S']])}
                if len(live_outs) >= 2:
                    actual_rows.append({'birth': j + 1, 'knot': k, 'live_outputs': sorted(live_outs)})
            else:
                parents[k[2]] = (k[0], k[1])
            O.add(k)
            st.add(k)
            j += 1
        parts = [P for P in parts_all if P['birth'] <= hi]
        live = [P for P in parts if O.sat([lit(o, b) for o, b in P['S']])]
        by_out = {}
        for P in live:
            by_out.setdefault(P['out'], []).append(P)
        closes = sorted(st.closes())
        two = [t for t in closes if sum(x in by_out for x in t) >= 2]
        tested = []
        for t in two:
            for g in t:
                a, b = [x for x in t if x != g]
                if a not in by_out or b not in by_out:
                    continue
                for P in by_out[a]:
                    for Q in by_out[b]:
                        refusal = name_checks(P, Q, parents)
                        status, info = (deep(O, P, Q, g) if g >= W else ('free_name_is_original', {}))
                        tested.append({'close': t, 'g': g, 'parts': (P['birth'], Q['birth']), 'outputs': (a, b),
                                       'name_refusals': refusal, 'parents_of_outputs': (parents.get(a), parents.get(b)),
                                       'deep_status': status, 'info': {k: v for k, v in info.items()}})
        rows.append({'checkpoint': ci + 1, 'births': hi, 'names': st.names, 'fresh_offers': len(st.fresh_pairs()),
                     'closes': len(closes), 'parts': len(parts), 'live_parts': len(live),
                     'closes_with_two_live_outputs': len(two), 'pairs': tested})
    return {'seed': seed, 'W': W, 'checkpoints': rows, 'actual_closes_with_two_live_outputs': actual_rows}


def main():
    out = []
    for seed, W in CASES:
        r = run_case(seed, W)
        out.append(r)
        for row in r['checkpoints']:
            print(seed, W, row['checkpoint'], row['births'], row['names'], 'offers', row['fresh_offers'] + row['closes'],
                  'closes', row['closes'], 'parts', row['parts'], 'live', row['live_parts'],
                  'two-live', row['closes_with_two_live_outputs'],
                  [(p['close'], p['g'], p['parts'], p['name_refusals'], p['deep_status']) for p in row['pairs']], flush=True)
        print(seed, W, 'actual closes with >= 2 live outputs:', r['actual_closes_with_two_live_outputs'], flush=True)
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results/zero_check.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
