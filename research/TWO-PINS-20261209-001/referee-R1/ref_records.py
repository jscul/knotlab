"""Referee R1, coordinator's question 3: are the three six-name sets already in the record implied knots of the
three-condition form, and are any of them (or the native finds) two five-name kinds in a row through middle names?

Stages are rebuilt from the stored tapes and histories (read as data). For each set: its words and parts (Glucose4), the
affine conditions its missed words satisfy, and a search for two five-name kinds K1, K2 (any of the three signed classes,
any pin pair, either orientation) with K1 | K2 = S | M for M a set of one or two names outside S, M inside K1 & K2,
candidates for M drawn from the names sharing a knot with S. A kind is read exactly: 24 words equal to a class's words.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/TWO-PINS-20261209-001/referee-R1/ref_records.py OUT.json
"""
from itertools import combinations, product
from pathlib import Path
import gzip
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ref_lib as R      # noqa: E402

ROOT = HERE.parents[2]
MISS = {
    'eq_same': lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) != w[0],
    'eq_opp': lambda w: w[0] == w[1] and (w[2] ^ w[3] ^ w[4]) == w[0],
    'neq': lambda w: w[0] != w[1] and (w[2] ^ w[3] ^ w[4]) != w[0],
}
CW = {c: {''.join(map(str, w)) for w in product((0, 1), repeat=5) if not f(w)} for c, f in MISS.items()}


def tape(name, births=300):
    t = json.loads((ROOT / f'research/MISSING-CELLS-20261208-001/tapes/{name}.json').read_text())
    base = [tuple(sorted(k)) for k in t['base']]
    return base + [tuple(sorted(k)) for k, _ in t['accepted'][:births]]


def hist(path, read):
    h = json.loads(gzip.decompress((ROOT / path).read_bytes()))
    kn = [tuple(sorted(k)) for k in h['start']] + [tuple(sorted(k)) for k in h['accepted']]
    return kn[:next(i for i, k in enumerate(kn) if max(k) >= read)]


def conditions(S, words):
    miss = R.full_words(S) - set(words)
    out = []
    for r in range(1, len(S) + 1):
        for T in combinations(range(len(S)), r):
            vals = {sum(int(w[i]) for i in T) & 1 for w in miss}
            if len(vals) == 1:
                out.append(([S[i] for i in T], vals.pop()))
    return out


def kind_of(rd, K):
    """(class, a, b) if the five names K read exactly a signed class with (a, b) as the pinned pair, else None."""
    K = list(K)
    w = rd.words(K)
    if len(w) != 24:
        return None
    for a, b in combinations(K, 2):
        for x, y in ((a, b), (b, a)):
            order = [x, y] + [v for v in K if v not in (x, y)]
            pos = [K.index(v) for v in order]
            wo = {''.join(s[i] for i in pos) for s in w}
            for c, cw in CW.items():
                if wo == cw:
                    return (c, x, y)
    return None


class Fast:
    """words of five names with early exit (a kind has exactly 24)."""
    def __init__(self, rd):
        self.rd = rd
        self.memo = {}

    def is_kind(self, K):
        K = tuple(sorted(K))
        if K in self.memo:
            return self.memo[K]
        allowed = 0; missed = 0
        for w in product((0, 1), repeat=5):
            if self.rd.s.solve(assumptions=[R.lit(v, b) for v, b in zip(K, w)]):
                allowed += 1
            else:
                missed += 1
            if missed > 8 or allowed > 24:
                self.memo[K] = None
                return None
        self.memo[K] = kind_of(self.rd, K) if allowed == 24 else None
        return self.memo[K]


def in_a_row(knots, rd, S, max_m=2, cap=None):
    """Two five-name kinds K1, K2 covering S | M with M inside K1 & K2 (M outside S, |M| <= max_m), M from S's knot
    neighbours (for |M| = 2, the second name also from the first's neighbours)."""
    S = list(S)
    nb = {}
    for k in knots:
        for v in k:
            nb.setdefault(v, set()).update(k)
    N1 = sorted(set().union(*(nb.get(v, set()) for v in S)) - set(S))
    F = Fast(rd)
    found = []
    t0 = time.time()
    Ms = [(m,) for m in N1]
    if max_m >= 2:
        two = set()
        for m1 in N1:
            for m2 in (set(N1) | nb.get(m1, set())) - set(S) - {m1}:
                two.add(tuple(sorted((m1, m2))))
        Ms += sorted(two)
    for M in Ms:
        if cap and time.time() - t0 > cap:
            return found, 'cut', len(Ms)
        U = S + list(M)
        # K1 holds M and |U| - 5 + |M| ... enumerate K1 over 5-subsets of U holding M; K2 must hold M and U - K1
        for K1 in combinations(U, 5):
            if not set(M) <= set(K1):
                continue
            rest = set(U) - set(K1)
            if len(rest) + len(M) > 5:
                continue
            k1 = F.is_kind(K1)
            if not k1:
                continue
            need = rest | set(M)
            others = [v for v in K1 if v not in need]
            for extra in combinations(others, 5 - len(need)):
                K2 = tuple(sorted(need | set(extra)))
                if K2 == tuple(sorted(K1)):
                    continue
                k2 = F.is_kind(K2)
                if k2:
                    found.append({'M': list(M), 'K1': sorted(K1), 'K1_kind': list(k1), 'K2': list(K2), 'K2_kind': list(k2)})
    return found, 'complete', len(Ms)


def native_cover(kinds, S):
    """Pairs of listed native kinds whose union holds S, with the names outside S."""
    out = []
    for K1, K2 in combinations(kinds, 2):
        U = set(K1['set']) | set(K2['set'])
        if set(S) <= U:
            out.append({'K1': K1['set'], 'K2': K2['set'], 'outside': sorted(U - set(S)), 'shared': sorted(set(K1['set']) & set(K2['set']))})
    return out


def main():
    t0 = time.time()
    cases = [
        ('KINDS-UP l94_closed_s15 at birth 300', tape('l94_closed_s15'), [5, 9, 64, 91, 126, 164]),
        ('KINDS-UP l94_open_s10 at birth 300', tape('l94_open_s10'), [4, 9, 15, 56, 78, 83]),
        ('KINDS-UP A_s9 at read 300', hist('research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s9_b3000.json.gz', 300), [21, 23, 44, 51, 64, 76]),
        ('TWO-PINS 2b A_s0 read 200 (2,59)=,(2,9)!=', hist('research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz', 200), [2, 5, 9, 29, 38, 59]),
        ('TWO-PINS 2b A_s0 read 200 (6,22)!=,(22,29)=', hist('research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s0_b3000.json.gz', 200), [6, 22, 29, 39, 44, 53]),
    ]
    fl = json.loads((ROOT / 'research/FIVE-LEAST-20261209-001/out/native.json').read_text())
    out = []
    for name, kn, S in cases:
        rd = R.Reader(kn)
        n, free, parts = rd.implied(S)
        cond = conditions(S, rd.words(S))
        rec = {'case': name, 'set': S, 'knots': len(kn), 'allowed': n, 'parts_free': free, 'parts': parts,
               'conditions': cond}
        # independent dimension of the conditions (the missed set is affine of dimension len(S) - 3 when 3 conditions)
        rec['missed'] = 2 ** len(S) - n
        found, status, nM = in_a_row(kn, rd, S, max_m=2, cap=400)
        rec['two_kinds_in_a_row'] = found[:20]; rec['two_kinds_found'] = len(found); rec['search'] = status; rec['M_tried'] = nM
        if 'A_s0' in name:
            kinds = [r for r in fl if r['history'] == 'A_s0']
            rec['native_kind_cover'] = native_cover(kinds, S)
        rd.close()
        out.append(rec)
        print(json.dumps({k: rec[k] for k in ('case', 'set', 'allowed', 'parts_free', 'conditions', 'two_kinds_found', 'search', 'M_tried')}),
              found[:3], round(time.time() - t0, 1), flush=True)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + '\n')


if __name__ == '__main__':
    main()
