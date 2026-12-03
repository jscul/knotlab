"""census2.py: every two neighbours together beside P6, and the next layer.  TOWER-AMONG-20261203-001.

The single-neighbour census leaves combinations open: the sampled runs show strict cores using two chords neither of
which swaps alone, and breaks with no breaking chord.  At h = 1, exhaustively:
  chords  every unordered pair of distinct chords of P6 (knots on three of its nine distinctions, not laws);
  chain   every unordered pair of pair neighbours (x, y, o), (z, w, o) sharing their one outside distinction o;
  mixed   every chord with every pair neighbour (x, y, o).
For each: the gate on P6 + both (the pair is possible beside the tower only if it passes); then the gate on P6^2 + both
(the next layer, every order and cadence); the tower laws needed and a strict core using either neighbour, at both heights.
Each is classed by what the two do alone (from the single censuses): a pair that breaks or binds while neither neighbour
does alone is a joint effect.
Usage: census2.py KIND OUT"""
import sys, json, itertools, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am
import run_a


def single(t, laws, laws_up, emb):
    """alone: refused beside P6, kept and breaking the next layer, kept and swapping (a tower law spare at the next
    layer), or kept with neither"""
    if not am.faithful(laws + [t]):
        return 'refused'
    S = list(laws_up) + [tuple(sorted(emb.get(x, x) for x in t))]
    if not am.faithful(S):
        return 'breaks'
    R = am.Readings(len(set(x for l in laws_up for x in l)), S)
    idx = list(range(len(S)))
    if len(R.needed(idx, list(range(len(laws_up))))) < len(laws_up):
        return 'swaps'
    return 'kept'


def main(kind, outname):
    h = 1
    laws, n = am.stage(h)
    laws_up, n_up, cps = am.copies(h)
    emb = am.embed(h)
    ref = run_a.reference(h)
    L = set(laws)
    chords = [t for t in itertools.combinations(range(n), 3) if t not in L]
    o = n_up
    pairs = [(x, y, o) for x, y in itertools.combinations(range(n), 2)]
    if kind == 'chords':
        combos = list(itertools.combinations(chords, 2))
    elif kind == 'chain':
        combos = list(itertools.combinations(pairs, 2))
    else:
        combos = [(c, (x, y, o)) for c in chords for (x, y, _) in pairs]
    alone = {t: single(t, laws, laws_up, emb) for t in set(chords) | set(pairs)}
    t0 = time.time()
    with open(HERE / outname, 'w') as f:
        for a, b in combos:
            d = {'kind': kind, 'pair': [a, b], 'alone': [alone[a], alone[b]]}
            S0 = laws + [a, b]
            d['kept beside P6'] = am.faithful(S0)
            if d['kept beside P6'] and 'refused' not in d['alone']:
                st = run_a.read_stage(h, n, S0, list(range(len(laws))), [len(laws), len(laws) + 1], ref[h])
                d['start: tower laws needed'] = st['tower laws needed at the top']
                c = st.get('thinned, tower laws dropped first')
                d['start: strict core with neighbours'] = bool(c) and c['neighbours'] > 0 and c['every knot needed'] and c['through the gate']
                S = list(laws_up) + [tuple(sorted(emb.get(x, x) for x in t)) for t in (a, b)]
                d['next layer faithful'] = am.faithful(S)
                if d['next layer faithful']:
                    e = run_a.read_stage(h + 1, n_up, S, list(range(len(laws_up))), [len(laws_up), len(laws_up) + 1], ref[h + 1])
                    d['end: tower laws needed'] = e['tower laws needed at the top']
                    c = e.get('thinned, tower laws dropped first')
                    d['end: strict core with neighbours'] = bool(c) and c['neighbours'] > 0 and c['every knot needed'] and c['through the gate']
                    d['end: restricts readings'] = e['neighbours restrict the readings below the top']
            f.write(json.dumps(d) + '\n')
    print(json.dumps({'kind': kind, 'combos': len(combos), 'seconds': round(time.time() - t0, 1)}))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
