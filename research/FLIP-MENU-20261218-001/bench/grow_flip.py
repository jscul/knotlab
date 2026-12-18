"""(G), (G4): growth under the flip menu and the named draw, one tape, from the seed (or from a supplied start).
Run with KNOT_W=1,3,5,7.  The menu is the syndrome rule S; while births <= EXACT_MAX the exact diagram is grown alongside
and its flip menu F must equal S name for name (asserted).
usage: KNOT_W=1,3,5,7 python -B grow_flip.py BIRTHS SEED CAP EXACT_MAX [--timing]
Draw (as THIRD-KNOT's grow2.py): rng = random.Random(SEED); x = rng.choice(names with a partner, ascending);
y = rng.choice(x's partners, ascending).  One JSON line per birth and a summary line.
"""
import sys, os, json, time, random
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flip as F
vt = F.vt
assert sorted(vt.W) == [1, 3, 5, 7], 'run with KNOT_W=1,3,5,7'
from grow import hank_shares          # THIRD-KNOT's measure (largest block of knots and spent names)


class Shape:
    def __init__(self, cap):
        self.cap = cap; self.live = set(range(1, 9)); self.holders = {v: [0] for v in range(1, 9)}; self.births = 0

    def birth(self, x, y):
        k = self.births + 1
        first = 9 + 6 * (k - 1)
        spends = 0
        for v in (x, y):
            self.holders[v].append(k)
            if len(self.holders[v]) >= self.cap:
                self.live.discard(v); spends += 1
        for f in range(first, first + 6):
            self.live.add(f); self.holders[f] = [k]
        self.births = k
        return spends


def main(P, seed, cap, exact_max, timing=False):
    rng = random.Random(seed)
    s = Shape(cap)
    ex = vt.State(cap=cap) if exact_max > 0 else None
    t0 = time.time()
    tally = Counter()
    dcount = Counter()
    chances = []
    stop = None
    max_far = 0
    for k in range(1, P + 1):
        R = s.births + 1
        live = sorted(s.live)
        L = len(live)
        code = F.Code(R, s.holders, s.live)
        adj = code.menu()
        rec = dict(birth=k, names=L, c=code.c, consistent=code.consistent)
        if ex is not None and s.births <= exact_max:
            te = time.time()
            exm, _ = F.exact_menu(ex.h, live)
            assert sorted(ex.live) == live
            agree = all(exm[v] == adj[v] for v in live)
            assert agree, ('F != S', seed, k)
            rec.update(exact_checked=True, exact_seconds=round(time.time() - te, 2), diagram_nodes=len(vt.nodes))
            tally['exact states'] += 1
        deg = {v: len(adj[v]) for v in live}
        elig = [v for v in live if deg[v]]
        if not elig:
            stop = 'menu empty'
            break
        n = len(elig)
        kadj = F.knot_adj(s.holders, R)
        # exact chances under the named draw on F and under the blind draw, by holder classes
        bfs = {}

        def dd(A, B):
            if A not in bfs:
                bfs[A] = F.dist_from(kadj, A)
            d = bfs[A]
            best = -1
            for v in B:
                if d[v] >= 0 and (best < 0 or d[v] < best):
                    best = d[v]
            return best
        hc = defaultdict(list)
        for v in live:
            hc[tuple(s.holders[v])].append(v)
        hcl = list(hc.items())
        m_short = m_link = b_short = b_link = 0.0
        far = 0
        legal = 0
        pt = L * (L - 1) / 2
        for i in range(len(hcl)):
            for j in range(i, len(hcl)):
                A, na = hcl[i]; B, nb = hcl[j]
                if i == j:
                    if len(na) < 2:
                        continue
                    cnt = len(na) * (len(na) - 1) / 2; u, w = na[0], na[1]
                else:
                    cnt = len(na) * len(nb); u, w = na[0], nb[0]
                d = dd(A, B)
                b_short += cnt * (d in (1, 2)); b_link += cnt * (d == 1)
                if w in adj[u]:
                    legal += cnt
                    p = (1 / deg[u] + 1 / deg[w]) / n * cnt
                    m_short += p * (d in (1, 2)); m_link += p * (d == 1)
                    far += cnt * (d >= 1)
        max_far = max(max_far, far)
        chances.append((m_short, m_link, b_short / pt, b_link / pt))
        x = rng.choice(elig)
        y = rng.choice(sorted(adj[x]))
        d = dd(tuple(s.holders[x]), tuple(s.holders[y]))
        i1, i2 = F.invariants(code, s.holders)
        # the advisor's corollary, recorded (not asserted): (i) F = the same-holder menu; (ii) c = K - S/2;
        # (iii) the largest hank (block of knots and spent names, THIRD-KNOT's measure) has at most CAP knots
        same = F.same_holder_menu(s.holders, s.live)
        cor1 = all(same[v] == adj[v] for v in live)
        nspent = sum(1 for v in s.holders if v not in s.live)
        cor2 = 2 * code.c == 2 * R - nspent
        hank_knots = round(hank_shares(s.holders, s.live, R) * R)
        cor3 = hank_knots <= cap
        tally['corollary i'] += cor1; tally['corollary ii'] += cor2; tally['corollary iii'] += cor3
        tally['max hank knots'] = max(tally['max hank knots'], hank_knots)
        rec.update(eligible=n, legal_pairs=int(legal), legal_pairs_d_ge1=int(far), classes=len({code.s[v] for v in elig}),
                   pair=[x, y], holders=[list(s.holders[x]), list(s.holders[y])], d=d,
                   chance_short=round(m_short, 6), chance_linked=round(m_link, 6),
                   blind_short=round(b_short / pt, 6), blind_linked=round(b_link / pt, 6), I1=i1, I2=i2,
                   same_holder_menu=cor1, c_formula=cor2, largest_hank_knots=hank_knots)
        tally['births'] += 1
        tally['short'] += d in (1, 2)
        tally['linked'] += d == 1
        tally['d0'] += d == 0
        tally['d_ge1'] += d >= 1
        tally['I1 and I2'] += i1 and i2
        tally['takes_two_holder'] += sum(len(s.holders[v]) >= 2 for v in (x, y))
        dcount[d] += 1
        sp = s.birth(x, y)
        tally['spent'] += sp
        if ex is not None:
            if s.births <= exact_max:
                ex.birth(x, y)
            else:
                ex = None
        rec.update(spends=sp, seconds=round(time.time() - t0, 2))
        if timing:
            print(json.dumps(dict(birth=k, names=L, c=code.c, seconds=rec['seconds'],
                                  exact_seconds=rec.get('exact_seconds'), nodes=rec.get('diagram_nodes'))), flush=True)
        else:
            print(json.dumps(rec), flush=True)
    R = s.births + 1
    code = F.Code(R, s.holders, s.live)
    nb = max(1, tally['births'])
    summ = dict(summary=True, rule=sorted(vt.W), cap=cap, seed=seed, births=tally['births'], stop=stop,
                short_share=tally['short'] / nb, linked_share=tally['linked'] / nb, d0_share=tally['d0'] / nb,
                births_d_ge1=tally['d_ge1'],
                short_share_d_ge1=(tally['short'] / tally['d_ge1']) if tally['d_ge1'] else None,
                linked_share_d_ge1=(tally['linked'] / tally['d_ge1']) if tally['d_ge1'] else None,
                d_distribution={str(a): b for a, b in sorted(dcount.items())}, spent_names=tally['spent'],
                takes_two_holder=tally['takes_two_holder'], exact_states=tally['exact states'],
                states_I1_I2=tally['I1 and I2'], max_legal_pairs_d_ge1=max_far,
                states_same_holder_menu=tally['corollary i'], states_c_formula=tally['corollary ii'],
                states_hank_at_most_cap=tally['corollary iii'], max_hank_knots=tally['max hank knots'],
                c_at_end=code.c, syndrome_classes_at_end=len({code.s[v] for v in code.live if code.s[v]}),
                consistent_at_end=code.consistent,
                largest_hank_share=round(hank_shares(s.holders, s.live, R), 4), live_names=len(s.live),
                seconds=round(time.time() - t0, 1))
    if chances:
        m = len(chances)
        summ.update(mean_chance_short=sum(c[0] for c in chances) / m, mean_chance_linked=sum(c[1] for c in chances) / m,
                    mean_blind_short=sum(c[2] for c in chances) / m, mean_blind_linked=sum(c[3] for c in chances) / m)
    if not timing:
        print(json.dumps(summ), flush=True)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    main(int(a[0]), int(a[1]), int(a[2]), int(a[3]), timing='--timing' in sys.argv)
