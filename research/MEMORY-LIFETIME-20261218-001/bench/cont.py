"""MEMORY-LIFETIME-20261218-001: one free continuation of a branch under the frozen weighting.

    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
        research/MEMORY-LIFETIME-20261218-001/bench/cont.py --branch 1 --seed 1 --horizon H --every K
Writes bench/out/cont_b<branch>_s<seed>.json.

Start: the branch state (S, then (490, 514) for branch 1 or (490, 538) for branch 2).  Each draw:
a uniformly drawn eligible first name among ALL living names (the exterior included), then a
uniformly drawn legal partner (random.Random(seed)); the pair is paid with the law, in the factor
(part) that holds it.  Recorded at every draw: the pair, whether it lies among the descendants,
and, when a descendant part changed, whether every descendant part is now PURE (every natural
group of two or more names mixed, single names free, total parity fixed; checked by projections
and an exact count).  At every checkpoint (every K draws, and at the first settled draw):
  * the paid reading: for each output of the transfer (U's, P's, Q's, R's six) still intact,
    whether it admits an odd word (the four-payment reader's verdict on an intact six, refereed);
    at every 2K-th checkpoint the reader itself is run on a fresh copy, with its named price;
  * the lineage lists (totals over each lineage's names; a new six counted with its second payer,
    and, as a scaffold check, with its first payer) and their shape up to renaming of lineages and
    translation;
  * the co-presence relation: for each descendant part, the set of the four issues its names
    descend from (a new six descends from both payers);
  * the descendant parts' sizes and, when settled, each part's class sizes and total parity.
"""
from fractions import Fraction as F
from itertools import permutations
from math import comb
from pathlib import Path
import argparse
import json
import random
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as C  # noqa: E402

law = C.law
S = C.S
T0 = time.time()
ISS = C.ISS


def shape(lists):
    """Canonical form of a set of 4-bit lists up to translation and permutation of the lineages."""
    vs = [tuple(int(c) for c in l) for l in lists]
    if not vs:
        return 'empty'
    best = None
    for base in vs:
        tr = [tuple(a ^ b for a, b in zip(v, base)) for v in vs]
        for p in permutations(range(4)):
            t = tuple(sorted(''.join(str(v[i]) for i in p) for v in tr))
            if best is None or t < best:
                best = t
    return ','.join(best)


def pure_over(f, groups):
    """Constant c when factor f is pure over `groups` (lists of its names), else None."""
    names = [x for g in groups for x in g]
    pv = S.parity_projection(f, [names])
    if len(pv) != 1:
        return None
    c = next(iter(pv))[0]
    for g in groups:
        if len(g) < 2:
            continue
        T = C.type_set_block(f, g)
        if not T <= {2, 3}:
            return None
    ev, od = 1, 0
    for g in groups:
        n = len(g)
        if n == 1:
            e1, o1 = 1, 1
        else:
            e1 = sum(comb(n, w) for w in range(2, n, 2))
            o1 = sum(comb(n, w) for w in range(1, n, 2))
        ev, od = ev * e1 + od * o1, ev * o1 + od * e1
    want = ev if c == 0 else od
    return c if C.count(f) == want else None


STARTS = {'UP': (490, 514), 'UQ': (490, 538), 'UP2': (501, 525), 'UQ2': (501, 549)}


class Run:
    def __init__(self, branch, seed, start=None, weighting='frozen'):
        w0, s = C.world_S()
        pair = STARTS[start] if start else ((490, 514) if branch == 1 else (490, 538))
        self.weighting = weighting
        self.proj_cache = {}
        self.outputs = s['outputs']
        self.w = w0.pay(*pair)
        z0 = C.first_name(w0.k)
        # natural groups of the descendants
        self.group = {}
        gid = 0
        for key, g in s['groups'].items():
            for x in g:
                self.group[x] = gid
            gid += 1
        for z in range(z0, z0 + 6):
            self.group[z] = gid
        self.gid = gid + 1
        for x in pair:
            self.group.pop(x, None)
        # lineage, first-payer lineage, descent sets
        self.first_lin = dict(self.w.lineage)
        for z in range(z0, z0 + 6):
            self.first_lin[z] = s['lineage'][pair[0]]
        self.desc = {x: frozenset([X]) for x, X in s['lineage'].items()}
        for x in pair:
            self.desc.pop(x, None)
        for z in range(z0, z0 + 6):
            self.desc[z] = frozenset([s['lineage'][pair[0]], s['lineage'][pair[1]]])
        # starting parts: the descendant parts just after the choice; a new six belongs to its payers' one
        self.start_part = {}
        for i, f in enumerate(self.w.factors):
            names = list(self.w.menus()[i][0])
            if names[0] in self.desc:
                for x in names:
                    self.start_part[x] = len(self.start_sizes) if hasattr(self, 'start_sizes') else 0
                self.start_sizes = getattr(self, 'start_sizes', []) + [len(names)]
        self.alive_at_choice = set(self.desc)
        self.refused_outputs = set()
        self.rng = random.Random(seed)
        self.t = 0
        self.nD = 0
        self.pure_cache = {}
        self.log = []
        self.checks = []
        self.first_settled = None
        self.paid_zero = None
        self.paying_now = None

    def descendant_factors(self):
        out = []
        for i, f in enumerate(self.w.factors):
            adj = self.w.menus()[i][0]
            x = next(iter(adj))
            if x in self.desc:
                out.append(i)
        return out

    def pure_state(self):
        parts = []
        for i in self.descendant_factors():
            f = self.w.factors[i]
            if f not in self.pure_cache:
                names = list(self.w.menus()[i][0])
                gs = {}
                for x in names:
                    gs.setdefault(self.group[x], []).append(x)
                groups = sorted(gs.values(), key=min)
                c = pure_over(f, groups)
                self.pure_cache[f] = None if c is None else (tuple(sorted(len(g) for g in groups)), c)
            p = self.pure_cache[f]
            if p is None:
                return None
            parts.append(p)
        return tuple(sorted(parts))

    def draw(self):
        w = self.w
        if self.weighting == 'frozen':
            cand = []
            for i, m in enumerate(w.menus()):
                adj, deg = m[0], m[1]
                for x in adj:
                    if deg[x]:
                        cand.append((i, x))
            i, x = cand[self.rng.randrange(len(cand))]
            adj = w.menus()[i][0]
            partners = list(law.positions(adj[x]))
            y = partners[self.rng.randrange(len(partners))]
            ch = w.chance(x, y)
        else:   # uniform over legal pairs (scaffold variation)
            tot = sum(m[3] for m in w.menus())
            r = self.rng.randrange(tot)
            for i, m in enumerate(w.menus()):
                if r < m[3]:
                    break
                r -= m[3]
            adj = m[0]
            pairs = sorted((u, v) for u in adj for v in law.positions(adj[u]) if u < v)
            assert len(pairs) == m[3]
            x, y = pairs[r]
            if self.rng.randrange(2):
                x, y = y, x
            ch = F(1, tot)
        z0 = C.first_name(w.k)
        nw = w.pay(x, y)
        assert nw is not None
        isd = x in self.desc
        if isd:
            self.nD += 1
            g = self.gid
            self.gid += 1
            assert self.start_part[x] == self.start_part[y]
            for z in range(z0, z0 + 6):
                self.group[z] = g
                self.first_lin[z] = self.first_lin[x]
                self.desc[z] = self.desc[x] | self.desc[y]
                self.start_part[z] = self.start_part[x]
            for v in (x, y):
                self.group.pop(v, None)
                self.first_lin.pop(v, None)
                self.desc.pop(v, None)
                self.start_part.pop(v, None)
        self.w = nw
        self.t += 1
        row = dict(t=self.t, pair=[x, y], descendants=isd, chance=str(ch), eligible=w.eligible(),
                   living=w.living())
        if isd:
            if self.paying_now:
                rd = self.outputs_read(False)
                self.paying_now = sum(1 for v in rd.values() if v['verdict'] == 'pays')
                row['paying'] = self.paying_now
                if self.paying_now == 0 and self.paid_zero is None:
                    self.paid_zero = dict(t=self.t, nD=self.nD)
            row['lists_shape'] = shape(self.lists(self.w.lineage))
            ps = self.pure_state()
            row['settled'] = ps is not None
            if ps is not None and self.first_settled is None:
                self.first_settled = dict(t=self.t, nD=self.nD, parts=[[list(p[0]), p[1]] for p in ps])
                row['first settled'] = True
        self.log.append(row)
        return row

    def lists(self, lin):
        sets = []
        for i in self.descendant_factors():
            f = self.w.factors[i]
            names = set(self.w.menus()[i][0])
            blocks = [[x for x in names if lin.get(x) == X] for X in ISS]
            key = (f, tuple(tuple(sorted(b)) for b in blocks))
            if key not in self.proj_cache:
                self.proj_cache[key] = S.parity_projection(f, blocks)
            sets.append(self.proj_cache[key])
        out = {(0, 0, 0, 0)}
        for pv in sets:
            out = {tuple(a ^ b for a, b in zip(u, v)) for u in out for v in pv}
        return sorted(''.join(map(str, v)) for v in out)

    def outputs_read(self, run_reader=False):
        res = {}
        for X, six in self.outputs.items():
            try:
                i = self.w.factor_of(six[0])
            except KeyError:
                res[X] = dict(verdict='spent')
                continue
            names = set(self.w.menus()[i][0])
            if not set(six) <= names:
                res[X] = dict(verdict='spent')
                continue
            pv = S.parity_projection(self.w.factors[i], [six])
            r = dict(verdict='pays' if (1,) in pv else 'refused')
            # theorem: the words on unpaid names only shrink, so a refused intact output never pays again
            assert not (X in self.refused_outputs and r['verdict'] == 'pays'), ('a refused output pays again', X)
            if r['verdict'] == 'refused':
                self.refused_outputs.add(X)
            if run_reader:
                r.update(self.reader(sorted(six)))
                assert (r['reader'] == 'pays') == (r['verdict'] == 'pays'), ('reader disagrees', X, r)
            res[X] = r
        return res

    def reader(self, X):
        w = self.w
        price = F(1)
        k0 = w.k
        a0, b0 = C.first_name(k0), C.first_name(k0 + 1)
        steps = [(X[0], X[1]), (X[2], X[3]), (X[4], a0), (X[5], b0)]
        for n, (x, y) in enumerate(steps):
            ch = w.chance(x, y)
            if ch == 0:
                return dict(reader='refused', refused_at=n + 1)
            price *= ch
            w = w.pay(x, y)
        return dict(reader='pays', named_price=str(price))

    def checkpoint(self, run_reader=False, why='every'):
        parts = []
        for i in self.descendant_factors():
            names = self.w.menus()[i][0]
            parts.append(dict(n=len(names), issues=''.join(sorted(set().union(*(self.desc[x] for x in names))))))
        cop = sorted(p['issues'] for p in parts)
        best = None
        for p in permutations('UPQR'):
            m = dict(zip('UPQR', p))
            t = tuple(sorted(''.join(sorted(m[c] for c in s)) for s in cop))
            if best is None or t < best:
                best = t
        sp = [0] * len(self.start_sizes)
        nopartner = 0
        for i in self.descendant_factors():
            adj, deg = self.w.menus()[i][0], self.w.menus()[i][1]
            for x in adj:
                sp[self.start_part[x]] += 1
                nopartner += (deg[x] == 0)
        living = set().union(*(set(self.w.menus()[i][0]) for i in self.descendant_factors()))
        ls = self.lists(self.w.lineage)
        lf = self.lists(self.first_lin)
        ps = self.pure_state()
        rd = self.outputs_read(run_reader)
        c = dict(t=self.t, nD=self.nD, why=why, living=self.w.living(), eligible=self.w.eligible(),
                 descendant_parts=sorted((p['n'] for p in parts), reverse=True),
                 starting_parts=sp, starting_parts_at_choice=self.start_sizes,
                 descendant_names_without_partner=nopartner,
                 names_alive_at_choice_still_living=len(self.alive_at_choice & living),
                 copresence=cop, copresence_shape=list(best),
                 lists=ls, lists_shape=shape(ls), lists_first_payer=lf, lists_first_payer_shape=shape(lf),
                 outputs=rd, paying=sum(1 for v in rd.values() if v['verdict'] == 'pays'),
                 settled=ps is not None, pure_parts=[[list(p[0]), p[1]] for p in ps] if ps else None,
                 seconds=round(time.time() - T0, 1),
                 peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 diagram_nodes=len(law.nodes))
        self.checks.append(c)
        return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--branch', type=int, required=True)
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--horizon', type=int, required=True)
    ap.add_argument('--every', type=int, default=10)
    ap.add_argument('--out', default=None)
    ap.add_argument('--start', default=None, choices=sorted(STARTS))
    ap.add_argument('--weighting', default='frozen', choices=['frozen', 'uniform-pairs'])
    a = ap.parse_args()
    r = Run(a.branch, a.seed, a.start, a.weighting)
    r.checkpoint(run_reader=True, why='start')
    r.paying_now = r.checks[-1]['paying']
    k = 0
    while r.t < a.horizon:
        row = r.draw()
        if row.get('first settled'):
            r.checkpoint(run_reader=True, why='first settled')
        if r.t % a.every == 0:
            k += 1
            r.checkpoint(run_reader=(k % 2 == 0), why='every')
            print('%7.1f s t=%d nD=%d parts=%s paying=%d lists=%s settled=%s nodes=%d' % (
                time.time() - T0, r.t, r.nD, r.checks[-1]['descendant_parts'][:6], r.checks[-1]['paying'],
                r.checks[-1]['lists_shape'], r.checks[-1]['settled'], len(law.nodes)), flush=True)
    out = Path(a.out) if a.out else HERE / 'out' / ('cont_b%d_s%d.json' % (a.branch, a.seed))
    out.write_text(json.dumps(dict(branch=a.branch, seed=a.seed, horizon=a.horizon, every=a.every,
                                   start=a.start or ('UP' if a.branch == 1 else 'UQ'), weighting=a.weighting,
                                   first_settled=r.first_settled, paid_zero=r.paid_zero, checkpoints=r.checks, draws=r.log,
                                   compute=dict(seconds=round(time.time() - T0, 1),
                                                peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                                                diagram_nodes=len(law.nodes))), indent=1))


if __name__ == '__main__':
    main()
