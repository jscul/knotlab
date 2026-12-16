"""Independent referee: the same closure as search.py, started from every part
type of the rebuilt 70-payment preparation (at chosen ranks), so that parts
made only after long work, such as the six singletons of O, are followed.

Usage: python -B search2.py CAP RANKS [--maxtypes M] [--budget SECONDS] [--partial FILE]
   RANKS is a comma list of ranks of the preparation (e.g. 40,50,60,70).
Censored: parts above CAP names are classified but not followed; the run
stops after M types.
"""
import sys, json, time
from collections import Counter, defaultdict
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import wlaw
import search

ROOT = __file__.rsplit('/research/', 1)[0]
REC = ROOT + '/research/KEEP-THE-BLOCK-20261215-001/paired/physical.json'


def tag_of(state, b, size):
    if b == 0:
        return 'S'
    if size == 6:
        o = state.births[b]['origins']
        return 'D' if o[0] == o[1] else 'X'
    return '-'


def start_types(ranks):
    rec = json.load(open(REC))
    s = wlaw.State.seed()
    out = []
    for r in rec['all_prices']:
        i, j = r['paid']
        s = s.pay(i, j)
        if r['rank'] in ranks:
            for F in s.factors:
                cells = [(len(n), tag_of(s, b, len(n))) for b, n in F.cells]
                out.append((r['rank'], cells, set(F.T)))
    return out


def main(cap, ranks, maxtypes):
    t0 = time.time()
    seen = {}
    frontier = []
    for rank, cells, T in start_types(ranks):
        k, _ = search.canon(cells, T)
        if k not in seen:
            seen[k] = 0
            if sum(s for s, _ in cells) <= cap:
                frontier.append(k)
    nstart = len(seen)
    receivers = defaultdict(Counter)
    first = {}
    stats = Counter()
    depth = 0
    odd = 0
    const = 0
    incomplete = 0
    # classify the starts too
    for k in list(seen):
        tags = [t for _, t in k[0]]
        if all(t in 'DX' for t in tags) and all(s == 6 for s, _ in k[0]) and len(tags) <= 3:
            sg = search.classify(k[0], k[1])
            receivers[(len(tags), ''.join(sorted(tags)))][sg] += 1
            first.setdefault((len(tags), ''.join(sorted(tags)), sg), 0)
    budget = float(BUDGET[0]) if BUDGET else 1e18
    while frontier and len(seen) < maxtypes and time.time() - t0 < budget:
        depth += 1
        nxt = []
        for key in frontier:
            cells, TT = key
            succ, lp, tp = search.successors(list(cells), set(TT))
            stats['types_expanded'] += 1
            if lp != tp:
                incomplete += 1
            for ab, res in succ:
                stats['payments'] += 1
                for cl, G in res:
                    size = sum(s for s, _ in cl)
                    odd += size % 2
                    k2, exact = search.canon(cl, G)
                    if k2 in seen:
                        continue
                    seen[k2] = depth
                    tags = [t for _, t in k2[0]]
                    if all(t in 'DX' for t in tags) and all(s == 6 for s, _ in k2[0]) and len(tags) <= 3:
                        sg = search.classify(k2[0], k2[1])
                        tk = ''.join(sorted(tags))
                        receivers[(len(tags), tk)][sg] += 1
                        first.setdefault((len(tags), tk, sg), depth)
                    if size <= cap:
                        nxt.append(k2)
                    else:
                        stats['over_cap'] += 1
                    if len(seen) >= maxtypes:
                        break
        frontier = nxt
        print(json.dumps(dict(depth=depth, types=len(seen), frontier=len(frontier),
                              seconds=round(time.time() - t0, 1))), file=sys.stderr, flush=True)
        if PARTIAL:
            with open(PARTIAL[0], 'w') as fh:
                json.dump(dict(depth=depth, types=len(seen), frontier=len(frontier),
                               receivers=[dict(k=a, tags=b, signs=sg, types=c)
                                          for (a, b), cnt in sorted(receivers.items())
                                          for sg, c in cnt.items()]), fh, default=list)
    rec = []
    bad = []
    for (kk, tk), cnt in sorted(receivers.items()):
        for sg, c in cnt.items():
            ok = sg in search.EXPECT[kk]
            if kk == 3:
                ok = ok and ((sg == ('001', '010', '100')) == ('D' in tk))
            rec.append(dict(k=kk, tags=tk, signs=sg, types=c, matches_claim=ok,
                            first_depth=first[(kk, tk, sg)]))
            if not ok:
                bad.append(rec[-1])
    return dict(cap=cap, ranks=sorted(ranks), maxtypes=maxtypes, start_types=nstart,
                finished=not frontier, depth=depth, types=len(seen), stats=dict(stats),
                receivers=rec, counterexamples=bad, odd_parts=odd,
                incomplete_menus=incomplete, seconds=round(time.time() - t0, 1))


BUDGET = []
PARTIAL = []

if __name__ == '__main__':
    if '--budget' in sys.argv:
        BUDGET.append(sys.argv[sys.argv.index('--budget') + 1])
    if '--partial' in sys.argv:
        PARTIAL.append(sys.argv[sys.argv.index('--partial') + 1])
    cap = int(sys.argv[1])
    ranks = {int(x) for x in sys.argv[2].split(',')}
    mt = int(sys.argv[sys.argv.index('--maxtypes') + 1]) if '--maxtypes' in sys.argv else 10 ** 6
    print(json.dumps(main(cap, ranks, mt), indent=1, default=list))
