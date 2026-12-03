"""check_h3.py: the census's two rules tested one height up, where an exhaustive census is too large.
TOWER-AMONG-20261203-001.

Chords of P6^3 (81 distinctions), in the referee's form NAE(A[p], B[p], C[q]), q in N(p):
  break   the 216 chords (A[p] or B[p], C[q], C[q']) with q, q' opposite in N(p) (Proposition 1: kept beside P6^3, the
          grown stage P6^4 + chord refused);
  swap    the 108 chords (A[p], B[p], C[r]), r outside N(p) with r's last digit p's + 2 and its other digits in
          {p_j, p_j + 1} (Proposition 2: two laws spare at height 3, a strict core with the chord through the gate);
  other   300 further chords drawn uniformly (seed 20261203) from the rest: Propositions 1 and 2 say nothing about them;
          the census found none of them breaking or swapping at heights 1 and 2.
For each: the gate beside P6^3; for 'break' and 'other' the gate on P6^4 + chord (exact reader, 243+ distinctions); for
'swap' and 'other' the laws needed at the top of P6^3 + chord and the thinned core.
Usage: check_h3.py KIND OUT [START STOP]"""
import sys, json, itertools, random, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am
import run_a

H = 3


def word(x, side):
    g, i = divmod(x, side)
    return g, tuple((i // 3 ** (H - 1 - j)) % 3 for j in range(H))


def idx(g, w, side):
    i = 0
    for d in w:
        i = 3 * i + d
    return g * side + i


def N(p):
    return list(itertools.product(*[(d, (d + 1) % 3) for d in p]))


def predicted():
    side = 3 ** H
    brk, swp = set(), set()
    for p in itertools.product(range(3), repeat=H):
        Np = N(p)
        for q, q2 in itertools.combinations(Np, 2):
            if all(a != b for a, b in zip(q, q2)):
                for g in (0, 1):
                    brk.add(tuple(sorted((idx(g, p, side), idx(2, q, side), idx(2, q2, side)))))
        for pre in itertools.product(*[(d, (d + 1) % 3) for d in p[:-1]]):
            r = pre + ((p[-1] + 2) % 3,)
            swp.add(tuple(sorted((idx(0, p, side), idx(1, p, side), idx(2, r, side)))))
    return sorted(brk), sorted(swp)


def main(kind, outname, a=0, b=None):
    laws, n = am.stage(H)
    laws_up, n_up, cps = am.copies(H)
    emb = am.embed(H)
    brk, swp = predicted()
    if kind == 'break':
        chords = brk
    elif kind == 'swap':
        chords = swp
    else:
        L = set(laws) | set(brk) | set(swp)
        rest = [t for t in itertools.combinations(range(n), 3) if t not in L]
        chords = random.Random(20261203).sample(rest, 300)
    chords = chords[a:b]
    ref = run_a.reference(H) if kind != 'break' else None
    with open(HERE / outname, 'a') as f:
        for t in chords:
            t0 = time.time()
            d = {'kind': kind, 'chord': t, 'words': [word(x, 3 ** H) for x in t]}
            d['kept beside P6^3'] = am.faithful(laws + [t])
            if d['kept beside P6^3']:
                if kind in ('break', 'other'):
                    S = list(laws_up) + [tuple(sorted(emb[x] for x in t))]
                    d['P6^4 + chord faithful'] = am.faithful(S)
                    if not d['P6^4 + chord faithful']:
                        d['refused because'] = am.why_refused(S)
                if kind in ('swap', 'other'):
                    R = am.Readings(n, laws + [t]); allidx = list(range(len(laws) + 1))
                    need = R.needed(allidx, list(range(len(laws))))
                    d['tower laws needed at the top'] = len(need)
                    if len(need) < len(laws):
                        core = run_a.thin(R, allidx, list(range(len(laws))))
                        d['core'] = {'knots': len(core), 'with the chord': len(laws) in core,
                                     'every knot needed': len(R.needed(core, core)) == len(core),
                                     'crossings bound': R.crossings(core, H),
                                     'through the gate': am.faithful([(laws + [t])[i] for i in core])}
            d['seconds'] = round(time.time() - t0, 2)
            f.write(json.dumps(d) + '\n'); f.flush()


if __name__ == '__main__':
    kind, out = sys.argv[1], sys.argv[2]
    a = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    b = int(sys.argv[4]) if len(sys.argv) > 4 else None
    main(kind, out, a, b)
