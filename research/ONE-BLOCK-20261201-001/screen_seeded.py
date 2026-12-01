"""screen_seeded.py: an exhaustive two-layer screen for the stages where the plain screen ran out of nodes.
Every set of crossing triples that binds the top contains two triples sharing exactly one block with the other four
apart (out/sign_needed.json of OUTSIDE-TAKE).  So seed the search with each such pair, place its five blocks in the
two possible ways, and extend only by bound triples whose blocks are placed or disjoint from every placed block,
cutting a branch once a not-all-equal top word is lost.  Reports covering (all nine readings held, five or more
triples) and Pasch (four triples on six readings) candidates, and any binding set at all (other classes).  Run on
every later-round stage with the sign.  ONE-BLOCK-20261201-001."""
import sys, gzip, json, glob, itertools, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'research/OUTSIDE-TAKE-20261201-001'))
sys.argv = sys.argv[:1]
import outside_take as OT
NAE6, FULL, LAWMASK, TOPMASK = OT.NAE6, OT.FULL, OT.LAWMASK, OT.TOPMASK


def words(laws):
    m = FULL
    for law in laws: m &= LAWMASK[law]
    return {w for w, tm in TOPMASK.items() if m & tm}


def seeded(T, budget=2_000_000):
    T = [tuple(t) for t in T]
    pairs = []
    for a, b in itertools.combinations(range(len(T)), 2):
        common = set(T[a]) & set(T[b])
        if len(common) == 1:
            rest = [x for x in T[a] + T[b] if x not in common]
            if not any(p & q for p, q in itertools.combinations(rest, 2)):
                pairs.append((a, b))
    nodes = [0]; most = [0]; found = {'covering': set(), 'Pasch': set(), 'any binding set': set()}

    def law_of(t, placed):
        law = [None] * 3
        for b in t: law[placed[b][0]] = placed[b][1]
        return tuple(law)

    def grow(placed, laws, U, cands):
        nodes[0] += 1
        if nodes[0] > budget: return
        most[0] = max(most[0], len(U))
        w = words(laws)
        if not NAE6 <= w: return
        if w == NAE6:
            found['any binding set'].add(frozenset(U))
            if len(placed) == 9 and len(U) >= 5: found['covering'].add(frozenset(U))
            if len(placed) == 6 and len(U) == 4: found['Pasch'].add(frozenset(U))
        for n, t in enumerate(cands):
            if t in U: continue
            new = [b for b in t if b not in placed]
            old = [placed[b][0] for b in t if b in placed]
            if len(set(old)) < len(old): continue
            used = frozenset().union(*placed)
            if any(b & used for b in new) or any(p & q for p, q in itertools.combinations(new, 2)): continue
            free = [c for c in range(3) if c not in old]
            for perm in itertools.permutations(free):
                P = dict(placed); ok = True
                for b, c in zip(new, perm):
                    k = sum(1 for v in P.values() if v[0] == c)
                    if k >= 3: ok = False; break
                    P[b] = (c, k)
                if ok: grow(P, laws + [law_of(t, P)], U | {t}, cands[n + 1:])

    for a, b in pairs:
        t1, t2 = T[a], T[b]
        X = next(iter(set(t1) & set(t2)))
        y, z = [q for q in t1 if q != X]; y2, z2 = [q for q in t2 if q != X]
        for yy, zz in ((y2, z2), (z2, y2)):
            placed = {X: (0, 0), y: (1, 0), z: (2, 0), yy: (1, 1), zz: (2, 1)}
            used = frozenset().union(*placed)
            cands = [t for t in T if t not in (t1, t2) and all((q in placed) or not (q & used) for q in t)]
            grow(placed, [law_of(t1, placed), law_of(t2, placed)], {t1, t2}, cands)
    return {'sign pairs': len(pairs), 'nodes': nodes[0], 'finished': nodes[0] <= budget,
            'covering': len(found['covering']), 'Pasch': len(found['Pasch']),
            'any binding set': len(found['any binding set']), 'most compatible triples': most[0]}


if __name__ == '__main__':
    todo = {tuple(r['key']) for r in json.load(open(Path(__file__).parent / 'out/screen_later.json'))}
    rows = []
    for fn in sorted(glob.glob(str(Path(__file__).parent / 'out/later/read_*.jsonl.gz'))):
        with gzip.open(fn, 'rt') as f:
            for l in f:
                d = json.loads(l)
                if (d['form'], d['start'], d['round']) not in todo: continue
                T = list(dict.fromkeys(tuple(sorted((frozenset(b) for b in h['blocks']), key=sorted)) for h in d['hits']))
                t0 = time.time(); r = seeded(T); r['key'] = [d['form'], d['start'], d['round']]
                r['seconds'] = round(time.time() - t0, 1); rows.append(r); print(r, flush=True)
    (Path(__file__).parent / 'out/screen_seeded.json').write_text(json.dumps(rows, indent=1))
