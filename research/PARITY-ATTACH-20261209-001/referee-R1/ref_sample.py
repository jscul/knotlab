"""Referee R1: Part 3 of PARITY-ATTACH, re-read.

1. Exact stall chances from the single knot under both laws (my own enumeration of the first writes, gate by full
   enumeration of states on at most five names).
2. My own re-implementation of the two laws' draws (written from the A477 / law-A definitions and the archived draw's
   order of random calls), on growth.Held (its pair list and bad_fan) and growth.ModelBank (the exact word scan);
   checked against stored histories, then used to regrow sample seeds, with the forced exclusive-ors of each final stage
   read by my own SAT affine hull.
Usage: .venv/bin/python -B ref_sample.py stall
       .venv/bin/python -B ref_sample.py replaycheck
       .venv/bin/python -B ref_sample.py regrow LAW SEEDSPEC BIRTHS OUT     (SEEDSPEC: a-b or r:COUNT:SEED for random seeds < 400000)
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import glob
import gzip
import json
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births'))
import growth   # noqa: E402  (Held, ModelBank only)
from ref_core import Small, Big, walk_end   # noqa: E402

START = [(0, 1, 2)]


# ------------------------------------------------------------------ 1. exact stall chances

def stall_chance(law, b, s):
    sm = Small(5)

    def gate(knots):
        return sm.faithful(knots)

    def raw(knots, n):
        """raw chance of each distinct offer (sorted knot) at the stage; offers refused for repeats/in-pair dropped."""
        held = sorted({p for k in knots for p in combinations(k, 2)})
        P = len(held)
        nb = {}
        for k in knots:
            for v in k:
                nb.setdefault(v, set()).update(set(k) - {v})
        out = Counter()
        for p in held:
            out[tuple(sorted((*p, n)))] += (1 - b) / P
            if law == 'A':
                for x in range(n):
                    out[tuple(sorted((*p, x)))] += b / n / P
            else:
                for v in p:
                    for x, q in walk_end(nb, v, s).items():
                        out[tuple(sorted((*p, x)))] += b * 0.5 * q / P
        return {t: q for t, q in out.items() if len(set(t)) == 3 and t not in knots}

    memo = {}

    def p_stall(knots):
        key = frozenset(knots)
        if key in memo:
            return memo[key]
        n = len({v for k in knots for v in k})
        offers = {t: q for t, q in raw(knots, n).items() if gate(list(knots) + [t])}
        if not offers:
            memo[key] = (1.0, True)
            return memo[key]
        Z = sum(offers.values())
        tot = 0.0
        for t, q in offers.items():
            if max(t) >= 4:   # the fifth name is born: E
                continue
            tot += q / Z * p_stall(tuple(sorted(set(knots) | {t})))[0]
        memo[key] = (tot, False)
        return memo[key]

    pr = p_stall(tuple(START))[0]
    dead = [sorted(k) for k, v in memo.items() if v[1]]
    return pr, dead


# ------------------------------------------------------------------ 2. the laws, re-implemented

class Stage:
    def __init__(self):
        self.H = growth.Held(START)
        self.nb = {}
        for t in START:
            self._nb_add(t)

    def _nb_add(self, t):
        for a in t:
            c = self.nb.setdefault(a, Counter())
            for x in t:
                if x != a:
                    c[x] += 1

    def _nb_del(self, t):
        for a in t:
            c = self.nb[a]
            for x in t:
                if x != a:
                    c[x] -= 1
                    if not c[x]:
                        del c[x]

    def draw(self, law, b, stop, rng):
        H = self.H
        members = list(rng.choice(H.pairs))
        if law == 'walk':
            if rng.random() < b:
                v = rng.choice(members)
                while True:
                    v = rng.choice(sorted(self.nb[v]))
                    if rng.random() < stop:
                        break
                members.append(v)
            else:
                members.append(H.n)
        else:
            nxt = H.n
            while len(members) < 3:
                if rng.random() < b:
                    members.append(rng.randrange(H.n))
                else:
                    members.append(nxt); nxt += 1
        t = tuple(sorted(members))
        return None if len(set(t)) < 3 or t in H.have else t

    def offer(self, t, bank):
        H = self.H
        old_n = H.n
        H.add(t); self._nb_add(t)
        if H.bad_fan([t]):
            ok = False
        elif t[-1] >= old_n:
            ok = True
        else:
            ok = bank.check(H.knots, H.n, Counter())[0]
        if not ok:
            self._nb_del(t); H.undo(old_n)
        return ok


def all_refused(knots):
    H = growth.Held(knots)
    n = H.n
    bank = growth.ModelBank(11)
    for p in list(H.pairs):
        for z in [*range(n), n]:
            t = tuple(sorted((*p, z)))
            if len(set(t)) < 3 or t in H.have:
                continue
            H.add(t)
            try:
                if H.bad_fan([t]):
                    continue
                if t[-1] >= n or bank.check(H.knots, H.n, Counter())[0]:
                    return False
            finally:
                H.undo(n)
    return True


def regrow(law, seed, births, b=0.9, stop=0.5):
    rng = random.Random(seed)
    st = Stage()
    bank = growth.ModelBank(8431)
    acc = []
    streak = 0
    while len(acc) < births:
        t = st.draw(law, b, stop, rng)
        if t is None:
            continue
        if st.offer(t, bank):
            acc.append(t); streak = 0
        else:
            streak += 1
            if streak >= 2000:
                streak = 0
                if all_refused(START + acc):
                    return acc, True
    return acc, False


def replaycheck():
    res = {}
    for law, pat in (('walk', 'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s*_b1600.json.gz'),
                     ('A', 'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s*_b3000.json.gz')):
        same = tot = 0
        for f in sorted(glob.glob(str(ROOT / pat)))[:12]:
            h = json.loads(gzip.decompress(Path(f).read_bytes()))
            if law == 'walk' and h.get('chance') != 0.9:
                continue
            want = [tuple(k) for k in h['accepted'][:150]]
            got, stalled = regrow(law, h['seed'], 150)
            tot += 1
            ok = got[:len(want)] == want and (stalled == (h['stalled_after_births'] is not None and h['stalled_after_births'] <= 150))
            same += ok
            print(law, 'seed', h['seed'], 'stalled' if stalled else 'grown', len(got), 'matches stored' if ok else 'DIFFERS', flush=True)
        res[law] = (same, tot)
    print(res)
    return res


def regrow_cmd(law, spec, births, out):
    if spec.startswith('r:'):
        _, cnt, sd = spec.split(':')
        seeds = sorted(random.Random(int(sd)).sample(range(400000), int(cnt)))
    else:
        a, b_ = map(int, spec.split('-'))
        seeds = list(range(a, b_))
    # the study's stalled seeds, for the split check
    theirs = set()
    for f in glob.glob(str(HERE.parent / f'out/sample/{law}_*.json')):
        d = json.loads(Path(f).read_text())
        theirs |= {h_['seed'] for h_ in d['hits']}
    t0 = time.time()
    rows = []
    for s in seeds:
        acc, stalled = regrow(law, s, births)
        knots = START + acc
        bg = Big(knots, seed=s)
        forced = bg.forced_xors()
        bg.close()
        names = len({v for k in knots for v in k})
        rows.append({'seed': s, 'stalled': stalled, 'births': len(acc), 'names': names, 'forced': [list(f) for f in forced],
                     'study_has_a_fixed_parity': s in theirs})
    S = Counter()
    for r in rows:
        S['histories'] += 1
        S['stalled'] += r['stalled']
        S['growing'] += not r['stalled']
        S['growing with a forced xor'] += (not r['stalled']) and bool(r['forced'])
        S['stalled with exactly 0123'] += r['stalled'] and r['forced'] == [[0, 1, 2, 3]]
        S['agrees with the study (forced xor iff listed)'] += bool(r['forced']) == r['study_has_a_fixed_parity']
        S['growing names'] += 0 if r['stalled'] else r['names']
        S['growing births ok'] += (not r['stalled']) and r['births'] == births
    res = {'law': law, 'spec': spec, 'births': births, 'summary': dict(S), 'seconds': round(time.time() - t0, 1),
           'growing_hits': [r for r in rows if r['forced'] and not r['stalled']], 'rows': rows}
    Path(out).write_text(json.dumps(res) + '\n')
    print(law, spec, dict(S), res['seconds'], 's', flush=True)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'stall':
        out = {}
        for law, b, s in (('walk', 0.9, 0.5), ('walk', 0.5, 0.5), ('A', 0.9, None)):
            pr, dead = stall_chance(law, b, s)
            out[f'{law} b={b} s={s}'] = {'stall': pr, 'dead_stages': dead}
            print(law, b, s, 'P(stall) =', pr, 'dead stages', dead, flush=True)
        print('486/1175 =', 486 / 1175, '2/69 =', 2 / 69, '81/182 =', 81 / 182)
        (HERE / 'stall_ref.json').write_text(json.dumps(out, indent=1) + '\n')
    elif cmd == 'replaycheck':
        r = replaycheck()
        (HERE / 'replaycheck_ref.json').write_text(json.dumps(r) + '\n')
    else:
        regrow_cmd(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])
