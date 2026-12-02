"""async_cover.py: the self-cover law without rounds.  SELF-COVER-20261202-001.

Each knot carries a depth (the founder 0).  One step: a knot K of depth d < D, chosen by a seeded random draw among
those, lays R's cover at depth d + 1 on its distinctions' depth-(d+1) successors (x's successors keyed by x, slot and
depth, so every knot holding x uses the same ones), and K's depth becomes d + 1 (K is its own slot-0 law one level
down); its new laws are born at depth d + 1.  A law whose birth meets no held distinction waits.  Repeated until every
knot has depth D.  So rounds are replaced by a depth stamp on each knot and each successor.  The registered gate is read
on every CHECK-th prefix and the last; the final stage is compared with R^D under the record's naming.
Usage: async_cover.py D SEED CHECK [RECIPE] [VARIANT]   (VARIANT: removals for the knot's places, such as shared)"""
import sys, json, random, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
_argv = sys.argv[:]
import selfcover as SC
import takeup as tk
import controls
sys.argv = _argv


def run(D, seed, check, recipe='P6', variant='base'):
    t0 = time.time()
    W = SC.World(SC.RECIPES[recipe], variant, seed)
    rng = random.Random(seed)
    depth = {(0, 1, 2): 0}
    held = {0, 1, 2}; stage = [(0, 1, 2)]; kset = {(0, 1, 2)}
    names = {0: 0, 1: 1, 2: 2}; nxt = 3
    read = ok = 0; first_bad = None; waited = 0; births = 0
    pending = []
    def gate():
        T = [tuple(sorted(names[x] for x in k)) for k in stage]
        V = max(max(k) for k in T) + 1
        return tk.registered(V, T) if V <= 100 else bool(tk.Reader(V, T).read()['faithful'])
    while True:
        cands = [k for k in stage if depth[k] < D]
        if not cands and not pending:
            break
        if cands:
            K = rng.choice(sorted(cands))
            d = depth[K]
            W.round = d + 1                      # successors keyed by depth
            W.knots = stage                      # the stage as it stands, for rules that read it (shared)
            a, b, c = W.places(K)
            for (sa, sb, sc) in W.R:
                t = tuple(sorted(W.successor(x, s) for x, s in zip((a, b, c), (sa, sb - 3, sc - 6))))
                pending.append((t, d + 1))
            depth[K] = d + 1
        progress = True
        while progress:
            progress = False; later = []
            for t, dt in pending:
                if t in kset:
                    continue
                if set(t) & held:
                    for x in sorted(x for x in t if x not in held):
                        names[x] = nxt; nxt += 1
                    stage.append(t); kset.add(t); held |= set(t); depth[t] = dt; births += 1; progress = True
                    if births % check == 0:
                        read += 1; g = gate(); ok += g
                        if not g and first_bad is None:
                            first_bad = births
                else:
                    later.append((t, dt)); waited += 1
            pending = later
        if not cands and pending:
            break
    read += 1; final = gate(); ok += final
    # compare with R^D under the record (digits keyed by depth)
    laws, n = controls.stage(SC.RECIPES[recipe], D)
    W.knots = stage
    same = {tuple(sorted(SC.label(W, x, D) for x in k)) for k in stage} == {tuple(sorted(l)) for l in laws}
    return {'depth': D, 'seed': seed, 'recipe': recipe, 'births': births, 'knots': len(stage), 'births that waited': waited,
            'never legal': len(pending), 'prefixes read': read, 'faithful': ok, 'first refusal': first_bad,
            'final faithful': final, 'equals R^D under the record': same, 'seconds': round(time.time() - t0, 1)}


if __name__ == '__main__':
    D, seed, check = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    recipe = sys.argv[4] if len(sys.argv) > 4 else 'P6'
    variant = sys.argv[5] if len(sys.argv) > 5 else 'base'
    out = [run(D, s, check, recipe, variant) for s in range(seed, seed + 5)]
    for o in out:
        print(json.dumps(o), flush=True)
    json.dump(out, open(HERE / (f'out/async_{recipe}_D{D}_{seed}.json' if variant == 'base' else f'out/async_{recipe}_{variant.replace("/", "+")}_D{D}_{seed}.json'), 'w'), indent=1)
