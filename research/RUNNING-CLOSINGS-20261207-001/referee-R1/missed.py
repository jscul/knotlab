"""Referee search for credited readings the frozen reader missed (own code; imports nothing of the author's).

Bounded search within the instrument's derivation kinds and size caps, written independently:
  * originals from other originals through lower knots, at most 4 measured originals (closure);
  * an upper-born name through its birth knot;
  * the free name of a credited closing (the census's own list) through that closing.
Departures from the frozen reader, all in the direction of finding more:
  * up to K distinct support sets S per literal (default 48; the reader keeps 12), each with up to three
    lower-knot variants (the reader keeps one per S); for upper-born names the bucket keeps the deepest
    first and then the smallest S (--policy deep, the reader's order) or the smallest S first (--policy
    small); originals keep up to 64 sets each, smallest first;
  * a support gained by a name later is pushed forward to every name derived from it (the reader derives
    a fresh name's supports once, at its birth).
Each target old write is then tested with the instrument's credited-closing tests on the referee's own
SAT stage (stage.py): two supports agreeing on one bit, disjoint upper and lower knots, neither S inside
the other, |S| <= 13, free upper-born; word allowed before and lost after, every proper projection kept,
exact table (full before, only the word and its complement lost after), and at least one lower knot per
side whose omission alone returns the word, two in all (depth one).
Targets: on three tapes drawn with seed 20261210, eight uncredited old writes on three upper-born names
at more than 300 names each (four in 300-600, four in 600-1,200 where available), plus up to four credited
late writes per tape as positive controls. Run from the repository root:
  prlimit --as=8589934592 -- .venv/bin/python -B research/RUNNING-CLOSINGS-20261207-001/referee-R1/missed.py [--K 48]
"""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stage import Stage, load_base47, load_tape, L, STUDY  # noqa: E402

V = 47
KMAX = 13
VAR = 3          # lower-knot variants kept per support set S
POLICY = 'deep'  # bucket order for upper-born names; set by --policy


class Book:
    def __init__(self, base, K, K0=64):
        self.base, self.K = base, K
        self.sup = defaultdict(dict)       # (name, bit) -> {(S, low): (up, depth)}
        self.deps = defaultdict(list)      # name -> [(out, other, kid, bonus)]
        self._originals(K0)

    @staticmethod
    def merge(S1, S2, cap):
        S = S1 | S2
        if len(S) > cap:
            return None
        seen = {}
        for o, b in S:
            if seen.setdefault(o, b) != b:
                return None
        return S

    def _originals(self, K0, rounds=30):
        """Closure of original supports (at most 4 originals). Per literal at most K0 distinct S, smallest
        first (evicting the largest), and at most VAR lower-knot variants of each S."""
        for o in range(V):
            for b in (0, 1):
                self.sup[(o, b)][(frozenset({(o, b)}), frozenset())] = (frozenset(), 0)
        for r in range(rounds):
            changed = False
            for i, k in enumerate(self.base):
                for t in range(3):
                    x = k[t]
                    y, z = [k[j] for j in range(3) if j != t]
                    for s in (0, 1):
                        for (Sy, ly) in list(self.sup[(y, s)]):
                            for (Sz, lz) in list(self.sup[(z, s)]):
                                S = self.merge(Sy, Sz, 4)
                                if S is None or (x, 0) in S or (x, 1) in S:
                                    continue
                                if self._insert((x, 1 - s), (S, ly | lz | {i}), (frozenset(), 0), K0):
                                    changed = True
            if not changed:
                break
        self.original_rounds = r + 1

    def _insert(self, lit, key, val, cap=None):
        """Keep at most cap distinct S per literal (smallest S first) and VAR lower-knot variants per S."""
        cap = cap or self.K
        bucket = self.sup[lit]
        if key in bucket:
            return False
        S = key[0]
        same = [k for k in bucket if k[0] == S]
        if same:
            if len(same) >= VAR:
                return False
            bucket[key] = val
            return True
        if POLICY == 'deep' and cap == self.K:   # the reader's order: least depth, then largest S, most upper knots
            prio = lambda k_, v_: (v_[1], -len(k_[0]), -len(v_[0]), -len(k_[1]))
        else:                                      # smallest S first, then fewest upper and lower knots
            prio = lambda k_, v_: (-len(k_[0]), -len(v_[0]), -len(k_[1]))
        distinct = {}
        for k, v in bucket.items():
            distinct[k[0]] = max(distinct.get(k[0], prio(k, v)), prio(k, v))
        if len(distinct) >= cap:
            worst = min(distinct, key=distinct.get)
            if prio(key, val) <= distinct[worst]:
                return False
            for k in [k for k in bucket if k[0] == worst]:
                del bucket[k]
        bucket[key] = val
        return True

    def add_derivation(self, x, p, q, kid, bonus=0):
        """x = bit from p = 1-bit and q = 1-bit through knot kid; propagate forward."""
        self.deps[p].append((x, q, kid, bonus))
        self.deps[q].append((x, p, kid, bonus))
        work = []
        for bit in (0, 1):
            for (Sp, lp), (up_p, dp) in list(self.sup[(p, 1 - bit)].items()):
                for (Sq, lq), (up_q, dq) in list(self.sup[(q, 1 - bit)].items()):
                    S = self.merge(Sp, Sq, KMAX)
                    if S is None:
                        continue
                    key, val = (S, lp | lq), (up_p | up_q | {kid}, max(dp, dq, bonus))
                    if self._insert((x, bit), key, val):
                        work.append(((x, bit), key, val))
        self._propagate(work)

    def _propagate(self, work):
        steps = 0
        while work:
            (y, b), (Sy, ly), (up_y, dy) = work.pop()
            steps += 1
            for x, z, kid, bonus in self.deps[y]:
                # x = 1-b from y = b and z = b
                for (Sz, lz), (up_z, dz) in list(self.sup[(z, b)].items()):
                    S = self.merge(Sy, Sz, KMAX)
                    if S is None:
                        continue
                    key, val = (S, ly | lz), (up_y | up_z | {kid}, max(dy, dz, bonus))
                    if self._insert((x, 1 - b), key, val):
                        work.append(((x, 1 - b), key, val))
        return steps


def search(book, base, acc, i, knot):
    st = Stage(base, acc, i)
    found = []
    cands = 0
    panels = defaultdict(list)
    for fi in range(3):
        f = knot[fi]
        p, q = [knot[j] for j in range(3) if j != fi]
        if f < V:
            continue
        for s in (0, 1):
            for (Sp, lp), (up_p, _) in book.sup[(p, s)].items():
                for (Sq, lq), (up_q, _) in book.sup[(q, s)].items():
                    if up_p & up_q or lp & lq or Sp <= Sq or Sq <= Sp:
                        continue
                    S = Book.merge(Sp, Sq, KMAX)
                    if S is None:
                        continue
                    cands += 1
                    panels[(f, s, S)].append((lp, lq))
    fails = defaultdict(int)
    for (f, s, S), pairs in panels.items():
        Sl = sorted(S)
        axes = [o for o, _ in Sl] + [f]
        word = ''.join(str(b) for _, b in Sl) + str(s)
        lits = [L(v, int(b)) for v, b in zip(axes, word)]
        if not st.sat(lits, after=False) or st.sat(lits, after=True):
            fails['not_lost'] += 1
            continue
        if not all(st.sat(lits[:j] + lits[j + 1:], after=True) for j in range(len(lits))):
            fails['not_prime'] += 1
            continue
        full, lost = st.table(axes, word)
        comp = ''.join('1' if c == '0' else '0' for c in word)
        if not (full and sorted(lost) == sorted([word, comp])):
            fails['table'] += 1
            continue
        ret = {}
        ok = False
        for lp, lq in pairs:
            for k in lp | lq:
                if k not in ret:
                    ret[k] = bool(st.sat(lits, after=True, drop=k))
            cp = {k for k in lp if ret[k]}
            cq = {k for k in lq if ret[k]}
            if cp and cq and len(cp | cq) >= 2:
                found.append({'free': f, 'axes': axes, 'word': word, 'causes': sorted(cp | cq)})
                ok = True
                break
        if not ok:
            fails['causes'] += 1
    st.close()
    return found, cands, len(panels), dict(fails)


def main():
    ap = ArgumentParser()
    ap.add_argument('--K', type=int, default=48)
    ap.add_argument('--seed', type=int, default=20261210)
    ap.add_argument('--tapes', nargs='*')
    ap.add_argument('--policy', choices=('deep', 'small'), default='deep')
    a = ap.parse_args()
    global POLICY
    POLICY = a.policy
    base = load_base47()
    stems = sorted(p.stem for p in (STUDY / 'census').glob('*.json') if p.name != 'summary.json')
    rng = random.Random(a.seed)
    chosen = a.tapes or sorted(rng.sample(stems, 3))
    out = {'K': a.K, 'policy': a.policy, 'seed': a.seed, 'tapes': chosen, 'targets': []}
    for stem in chosen:
        cen = json.loads((STUDY / f'census/{stem}.json').read_text())
        acc = load_tape(stem)
        credited = {r['birth']: r for r in cen['closings']}
        names_at = {}
        n = V
        for j, (k, fr) in enumerate(acc, 1):
            n += fr
            names_at[j] = n
        un = [w for w in cen['old_writes'] if w[2] == 0 and w[3] == 0 and names_at[w[0]] > 300]
        mid = [w for w in un if names_at[w[0]] <= 600]
        late = [w for w in un if names_at[w[0]] > 600]
        pick = rng.sample(mid, min(4, len(mid))) + rng.sample(late, min(4, len(late)))
        pos = [w for w in cen['old_writes'] if w[3] == 1 and names_at[w[0]] > 300]
        pos = rng.sample(pos, min(4, len(pos)))
        targets = sorted([(w[0], 'uncredited') for w in pick] + [(w[0], 'credited') for w in pos])
        book = Book(base, a.K)
        t0 = time.time()
        ti = 0
        for j, (knot, fresh) in enumerate(acc, 1):
            while ti < len(targets) and targets[ti][0] == j:
                b, kind = targets[ti]
                found, cands, panels, fails = search(book, base, acc, j, knot)
                row = {'tape': stem, 'birth': j, 'names': names_at[j], 'knot': list(knot), 'reader': kind,
                       'reader_candidates': next(w[6] for w in cen['old_writes'] if w[0] == j),
                       'referee_candidates': cands, 'referee_panels': panels, 'fails': fails,
                       'referee_found': found[:3], 'referee_credits': len(found)}
                if kind == 'credited':
                    r = credited[j]
                    row['reader_axes'] = r['axes']
                    row['reader_word'] = r['word']
                out['targets'].append(row)
                print(json.dumps({k: row[k] for k in ('tape', 'birth', 'names', 'reader', 'reader_candidates',
                                                      'referee_candidates', 'referee_credits', 'fails')}),
                      round(time.time() - t0, 1), flush=True)
                ti += 1
            if ti >= len(targets):
                break
            if fresh:
                z = max(knot)
                p, q = [v for v in knot if v != z]
                book.add_derivation(z, p, q, ('b', j))
            elif j in credited:
                r = credited[j]
                p, q = r['operands']
                book.add_derivation(r['free'], p, q, ('c', j), bonus=r['depth'])
    un = [t for t in out['targets'] if t['reader'] == 'uncredited']
    pos = [t for t in out['targets'] if t['reader'] == 'credited']
    out['summary'] = {'uncredited_searched': len(un), 'uncredited_with_referee_credit': sum(1 for t in un if t['referee_credits']),
                      'positive_controls': len(pos), 'positive_controls_found': sum(1 for t in pos if t['referee_credits'])}
    (HERE / (f'missed_K{a.K}_{a.policy}' + ('_' + '_'.join(a.tapes) if a.tapes else '') + '.json')).write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(json.dumps(out['summary']))


if __name__ == '__main__':
    main()
