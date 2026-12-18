"""Second pass, P5, P6, P7 (ticket F, entry B543): every complement-closed
even seed on six names with least weight two, one per class under
permutations of the names, independent code.

Such a seed is a graph on the six names: its weight-two words and their
complements are missing. Every legal record is walked to the stated length
(literal twins refined by birth group; identical tables with identical
pieces). At every state, with the opening at the seed (h = 2):
  * excess = least weight - 2 - r; checked >= 0 and never falling;
  * every name that had no partner at the parent still has none;
  * d = pieces with both private signs; checked d >= 2 + excess;
  * once every seed name is paid: the multiset of piece sizes, and for
    2+2+2 with d = 3 whether two viable tuples differ on exactly two pieces
    or one tuple is viable;
  * at d = 2: exactly one viable tuple, the actual table is the product of
    the private tables at it, and every one of the 32767 labelled seeds of
    this kind has no other viable tuple there (agreement of rivals);
  * whether some unpaid seed name is left without a partner.
Usage: foundation_seeds6.py <out.json> <q>:<depth> [...]
"""
import sys, json, hashlib, time, itertools
from multiprocessing import Pool
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from foundation_law import *
from foundation_count import private_tables, assemble

PAIRS6 = [(i, j) for i in range(6) for j in range(i + 1, 6)]
ALL6 = 63


def seed_words(gmask):
    H = set()
    for k, (i, j) in enumerate(PAIRS6):
        if (gmask >> k) & 1:
            w = (1 << i) | (1 << j)
            H.add(w)
            H.add(ALL6 ^ w)
    return H


def graph_classes():
    n = 1 << 15
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for t in range(5):
        perm = list(range(6))
        perm[t], perm[t + 1] = perm[t + 1], perm[t]
        pidx = {}
        for k, (i, j) in enumerate(PAIRS6):
            a, b = sorted((perm[i], perm[j]))
            pidx[k] = PAIRS6.index((a, b))
        for g in range(n):
            h = 0
            for k in range(15):
                if (g >> k) & 1:
                    h |= 1 << pidx[k]
            a, b = find(g), find(h)
            if a != b:
                parent[b] = a
    cls = {}
    for g in range(1, n):
        cls.setdefault(find(g), []).append(g)
    return [min(v) for v in cls.values()], {min(v): len(v) for v in cls.values()}


ALL_SEED_MASKS = None


def all_seed_masks():
    global ALL_SEED_MASKS
    if ALL_SEED_MASKS is None:
        arr = []
        for g in range(1, 1 << 15):
            m = 0
            for w in seed_words(g):
                m |= 1 << w
            arr.append(m)
        ALL_SEED_MASKS = arr
    return ALL_SEED_MASKS


def viable_tuples(H, pieces, avail):
    out = []
    for combo in itertools.product(*avail):
        ok = True
        for x in range(64):
            if all(sum((x >> (i - 1)) & 1 for i in p['inputs']) % 2 == t for p, t in zip(pieces, combo)):
                if x not in H:
                    ok = False
                    break
        if ok:
            out.append(combo)
    return out


def run_job(args):
    g, q, depth = args
    H = seed_words(g)
    st0 = seed_state(6, lambda x: x in H)
    seen = set()
    S = dict(states=0, excess_negative=0, excess_fell=0, regained=0, d_lt=0, d2_states=0,
             d2_fail=0, rival_fail=0, all_paid=0, shapes={}, ddd3_pair=0, ddd3_single=0,
             partnerless_unpaid=0, max_excess=0)
    t0 = time.time()
    masks = all_seed_masks() if depth else None

    def visit(st, r, parent_excess, parent_lonely):
        key = hashlib.sha1(st.T.tobytes()).hexdigest() + str(sorted(map(tuple, (sorted(p) for p, _ in st.history))))
        if key in seen:
            return
        seen.add(key)
        S['states'] += 1
        w = min_weight(st)
        ex = w - 2 - r
        S['max_excess'] = max(S['max_excess'], ex)
        S['excess_negative'] += ex < 0
        S['excess_fell'] += ex < parent_excess
        lp = legal_pairs(st)
        partners = set()
        for i, j in lp:
            partners.add(st.names[i])
            partners.add(st.names[j])
        lonely = {n for n in st.names if n not in partners}
        S['regained'] += len(parent_lonely & partners)
        pieces = private_tables(6, st.history, st.names)
        avail = [[t for t in (0, 1) if p['G'][t].any()] for p in pieces]
        d = sum(1 for a in avail if len(a) == 2)
        S['d_lt'] += d < 2 + ex
        unpaid = [n for n in st.names if n <= 6]
        if any(n in lonely for n in unpaid):
            S['partnerless_unpaid'] += 1
        if not unpaid:
            S['all_paid'] += 1
            shape = '+'.join(str(s) for s in sorted((len(p['inputs']) for p in pieces), reverse=True))
            S['shapes'][shape] = S['shapes'].get(shape, 0) + 1
            if shape == '2+2+2' and d == 3:
                vt = viable_tuples(H, pieces, avail)
                pair = any(sum(a != b for a, b in zip(u, v)) == 2 for u in vt for v in vt)
                if pair:
                    S['ddd3_pair'] += 1
                elif len(vt) == 1:
                    S['ddd3_single'] += 1
        if d == 2:
            S['d2_states'] += 1
            vt = viable_tuples(H, pieces, avail)
            target = tuple(1 if len(a) == 2 else 0 for a in avail)
            ok = vt == [target] and np.array_equal(assemble(pieces, st.names, target), st.T)
            S['d2_fail'] += not ok
            # rivals: every labelled seed of this kind, candidate tuples over available signs
            for combo in itertools.product(*avail):
                if combo == target:
                    continue
                P = 0
                for x in range(64):
                    if all(sum((x >> (i - 1)) & 1 for i in p['inputs']) % 2 == t for p, t in zip(pieces, combo)):
                        P |= 1 << x
                if any((P & ~m) == 0 for m in masks):
                    S['rival_fail'] += 1
        if r == depth or not lp:
            return
        tw = twin_classes(st)
        birth = {n: t + 1 for t, (_, issue) in enumerate(st.history) for n in issue}
        reps = {}
        for i, j in lp:
            ci = (tw[i], birth.get(st.names[i], 0))
            cj = (tw[j], birth.get(st.names[j], 0))
            reps.setdefault((min(ci, cj), max(ci, cj), ci == cj), (i, j))
        for i, j in reps.values():
            visit(pay(st, st.names[i], st.names[j], q), r + 1, ex, lonely - {st.names[i], st.names[j]})

    visit(st0, 0, 0, set())
    allowed_even = 32 - len(H)
    return dict(graph=g, edges=bin(g).count('1'), q=q, depth=depth, seed_missing=len(H),
                allowed_even=allowed_even, seed_offers=len(legal_pairs(st0)),
                stats=S, seconds=round(time.time() - t0, 1))


if __name__ == '__main__':
    reps, sizes = graph_classes()
    jobs = []
    for spec in sys.argv[2:]:
        q, d = map(int, spec.split(':'))
        jobs += [(g, q, d) for g in reps]
    with Pool(4) as pool:
        res = pool.map(run_job, jobs, chunksize=4)
    for r in res:
        r['class_size'] = sizes[r['graph']]
    json.dump(res, open(sys.argv[1], 'w'), indent=1)
    print(len(reps), 'classes', sum(sizes.values()), 'labelled seeds')
    tot = {}
    for r in res:
        for k, v in r['stats'].items():
            if isinstance(v, int):
                tot[(r['q'], k)] = tot.get((r['q'], k), 0) + v
    print(tot)
