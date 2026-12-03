"""run_a.py: half (a), the built strict tower among sampled neighbours.  TOWER-AMONG-20261203-001.

One sample: the tower P6^h (built, a sample under A347; it has a legal growth from one knot, ONE-HELD Theorem 1) sits
as the copy under (0, 3, 6) of P6^(h+1).  k neighbour knots are sampled around it under a named weighting (`among`:
W_one(b) or W_pair(b)), each kept only through the gate.  Then the next layer grows: the other five copies' laws are
born by one-distinction births (each sharing a distinction with the stage), under one of three cadences of the gate:
  each   the registered cadence: the gate read after every birth; a refused birth is not made and the next candidate in
         breadth-first order is tried (a refused law can be tried again later);
  copy   the gate read once per copy (six^h births at a time), copies taken in breadth-first order;
  layer  the gate read once, on the whole grown stage.
Neighbours come either all before the growth ('before') or at k random points of the growth ('during'; the gate read
after every birth of either kind).

Read at the start (height h) and at the end (height h+1): the tower's laws needed at its top (strict needs all), the
top's words, the crossing triples bound, the words of the readings one layer below the top with and without the
neighbours, whether the neighbours restrict the tower's states (`among.restricts`, exact), and whether the tower
restricts the neighbours'.  If some tower law stops being needed, the stage is thinned (knots not needed at the top
dropped one at a time, neighbours first or tower laws first) to see whether a strict core uses neighbours.
Usage: run_a.py H K WEIGHTING B SEED [WHEN] [CADENCES]  (prints one JSON line)"""
import sys, json, random, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import among as am

CACHE = {}


def reference(h, T=am.P6):
    """the tower alone, at heights h and h+1: needed laws, top words, readings one layer below the top"""
    key = (h, tuple(T))
    if key in CACHE:
        return CACHE[key]
    out = {}
    for hh in (h, h + 1):
        laws, n = am.stage(hh, T)
        R = am.Readings(n, laws); idx = list(range(len(laws)))
        below = R.layers[-2]
        out[hh] = {'laws': len(laws), 'needed': len(R.needed(idx, idx)), 'top words': len(R.words(idx, R.top)),
                   'words below the top': len(R.words(idx, below)), 'crossings': R.crossings(idx, hh, T)}
    CACHE[key] = out
    return out


def bfs_rank(S, placed, cand):
    """breadth-first order over `cand` by shared distinctions from the placed knots"""
    order = []; seen = set(placed); frontier = list(placed); held = {x for i in placed for x in S[i]}
    rest = set(cand)
    while rest:
        layer = sorted(j for j in rest if held & set(S[j]))
        if not layer:
            break
        for j in layer:
            order.append(j); rest.discard(j); held |= set(S[j])
    return order + sorted(rest)


def thin(R, idx, first):
    """drop knots not needed at the top, one at a time, those in `first` before the rest; returns the core"""
    cur = list(idx)
    for group in (first, [i for i in idx if i not in set(first)]):
        changed = True
        while changed:
            changed = False
            for i in [j for j in cur if j in set(group)]:
                rest = [j for j in cur if j != i]
                if R.bound(rest, R.top):
                    cur = rest; changed = True; break
    return cur


def read_stage(h, n, S, tower_idx, nb_idx, ref, T=am.P6):
    """the readings of a stage (tower laws + neighbours) in the tower's numbering"""
    R = am.Readings(n, S)
    allidx = tower_idx + nb_idx
    out = {'top bound': R.bound(allidx, R.top), 'top words': len(R.words(allidx, R.top))}
    need_t = R.needed(allidx, tower_idx)
    out['tower laws needed at the top'] = len(need_t)
    out['neighbours needed at the top'] = len(R.needed(allidx, nb_idx))
    out['crossings bound'] = R.crossings(allidx, h, T)
    below = R.layers[-2]
    out['words below the top'] = len(R.words(allidx, below))
    out['words below the top, tower alone'] = ref['words below the top']
    out['neighbours restrict the readings below the top'] = out['words below the top'] < ref['words below the top']
    tower = [S[i] for i in tower_idx]; nbs = [S[i] for i in nb_idx]
    r1 = am.restricts(tower, nbs); r2 = am.restricts(nbs, tower)
    out['neighbours restrict the tower'] = r1[0]
    out['tower restricts the neighbours'] = r2[0]
    if len(need_t) < len(tower_idx):
        unneeded = [i for i in tower_idx if i not in set(need_t)]
        out['tower laws not needed'] = [S[i] for i in unneeded]
        for name, first in (('neighbours dropped first', nb_idx), ('tower laws dropped first', tower_idx)):
            core = thin(R, allidx, first)
            core_n = [i for i in core if i in set(nb_idx)]
            need = R.needed(core, core)
            out['thinned, ' + name] = {'tower laws': len(core) - len(core_n), 'neighbours': len(core_n),
                                       'every knot needed': len(need) == len(core),
                                       'crossings bound': R.crossings(core, h, T),
                                       'through the gate': am.faithful([S[i] for i in core]),
                                       'neighbours kept': [S[i] for i in core_n]}
    return out


def grow(S, start, rest_tower, copy_of, cadence, S_ok):
    """grow the remaining tower laws onto the placed start (indices) under a cadence; returns (placed, info)"""
    gate_fast = am.FastGate(S) if S_ok else None
    def ok(P):
        return gate_fast.ok(P) if S_ok else am.faithful([S[i] for i in P])
    placed = list(start); left = list(rest_tower); refusals = 0; reasons = {}
    if cadence == 'layer':
        good = S_ok
        return (placed + left if good else placed), {'complete': good, 'gate readings': 1, 'refused readings': int(not good)}
    readings = 0
    if cadence == 'copy':
        groups = {}
        for j in left:
            groups.setdefault(copy_of[j], []).append(j)
        pending = sorted(groups)
        while pending:
            held = {x for i in placed for x in S[i]}
            moved = False
            for c in pending:
                if not any(held & set(S[j]) for j in groups[c]):
                    continue
                readings += 1
                if ok(placed + groups[c]):
                    placed += groups[c]; pending.remove(c); moved = True; break
                refusals += 1
            if not moved:
                break
        return placed, {'complete': not pending, 'gate readings': readings, 'refused readings': refusals}
    while left:
        held = {x for i in placed for x in S[i]}
        order = bfs_rank(S, placed, left)
        moved = False
        for j in order:
            if not held & set(S[j]):
                continue
            readings += 1
            if ok(placed + [j]):
                placed.append(j); left.remove(j); moved = True; break
            refusals += 1
            if not S_ok:
                w = am.why_refused([S[i] for i in placed + [j]]); reasons[w] = reasons.get(w, 0) + 1
        if not moved:
            break
    return placed, {'complete': not left, 'gate readings': readings, 'refused readings': refusals,
                    'refusal reasons': reasons, 'laws left unborn': len(left)}


def sample(h, k, weighting, b, seed, when='before', cadences=('each', 'copy', 'layer'), nb_cadence='each'):
    t0 = time.time()
    rng = random.Random(seed)
    ref = reference(h)
    laws_up, n_up, cps = am.copies(h)
    copy_of = {i: c for c, ix in enumerate(cps) for i in ix}
    laws_h, n_h = am.stage(h)
    emb = am.embed(h); inv = {v: u for u, v in emb.items()}
    start = [tuple(emb[x] for x in l) for l in laws_h]
    assert sorted(start) == sorted(laws_up[i] for i in cps[0])
    out = {'h': h, 'k': k, 'weighting': weighting, 'b': b, 'seed': seed, 'when': when}
    if when == 'before':
        if nb_cadence == 'each':
            nbs, info = am.sample_neighbours(start, k, b, weighting, rng, nxt=n_up)
        else:
            nbs, info = am.sample_batch(start, k, b, weighting, rng, nxt=n_up)
        out['neighbour cadence'] = nb_cadence
        out['neighbours'] = nbs; out['sampling'] = info
        out['chords (all three distinctions in the tower)'] = sum(all(x < n_up for x in t) for t in nbs)
        # the start, in P6^h's own numbering (outside distinctions keep their names, all >= n_up > n_h)
        back = lambda t: tuple(sorted(inv.get(x, x) for x in t))
        S0 = laws_h + [back(t) for t in nbs]
        out['start'] = read_stage(h, n_h, S0, list(range(len(laws_h))), list(range(len(laws_h), len(S0))), ref[h])
        S = list(laws_up) + list(nbs)
        T_idx = list(range(len(laws_up))); N_idx = list(range(len(laws_up), len(S)))
        out['grown stage faithful'] = S_ok = am.faithful(S)
        if not S_ok:
            out['grown stage refused because'] = am.why_refused(S)
        if S_ok:
            fg = am.FastGate(S)
            forced = fg.forced_by_others([i for i in T_idx if copy_of[i] != 0])
            out['tower laws implied by the rest of the grown stage'] = len(forced)
        res = {}
        placed_each = None
        if S_ok and h >= 3 and out['tower laws implied by the rest of the grown stage'] == 0:
            # every order of the remaining births passes (Lemma 1 with the start fixed): not followed birth by birth
            cadences = ()
            res = {c: {'complete': True, 'by Lemma 1': True} for c in ('each', 'copy', 'layer')}
            placed_each = list(range(len(S)))
        if not S_ok and h >= 2:
            # the final stage fails the gate, so no cadence and no order completes the tower beside these neighbours;
            # the births' own refusals are not followed (an exact reading per birth, too slow above height 1)
            cadences = ()
            res = {c: {'complete': False, 'not followed': True} for c in ('each', 'copy', 'layer')}
        for cad in cadences:
            placed, info = grow(S, cps[0] + N_idx, [i for i in T_idx if copy_of[i] != 0], copy_of, cad, S_ok)
            res[cad] = info
            if cad == 'each':
                placed_each = placed
        out['growth'] = res
        if placed_each is not None and len(placed_each) == len(S):
            out['end'] = read_stage(h + 1, n_up, S, T_idx, N_idx, ref[h + 1])
    else:   # neighbours at k random points of the growth, the gate read after every birth of either kind
        order = bfs_rank(laws_up, cps[0], [i for i in range(len(laws_up)) if copy_of[i] != 0])
        points = sorted(rng.sample(range(len(order) + 1), k)) if k <= len(order) + 1 else sorted(rng.choices(range(len(order) + 1), k=k))
        knots = list(start); placed_t = list(cps[0]); left = list(order); nbs = []; nxt = n_up
        refusals = 0; nb_info = {'proposals refused by the gate': 0, 'repeats drawn again': 0}
        pi = 0; stuck = False
        for step in range(len(order) + 1):
            while pi < len(points) and points[pi] == step:
                # an outside proposal equal to a tower law not yet born is not an outside knot (the referee's fix 3;
                # the recorded during-arrival rows predate this line and are corrected in decision.md by recount)
                got, inf = am.sample_neighbours(knots, 1, b, weighting, rng, nxt=nxt,
                                                exclude={tuple(laws_up[j]) for j in left})
                nb_info['proposals refused by the gate'] += inf['proposals refused by the gate']
                nb_info['repeats drawn again'] += inf['repeats drawn again']
                if got:
                    knots.append(got[0]); nbs.append(got[0]); nxt = max(nxt, max(got[0]) + 1)
                pi += 1
            if step == len(order) or stuck:
                continue
            held = {x for t in knots for x in t}
            moved = False
            for j in bfs_rank(laws_up, placed_t, left):
                if not held & set(laws_up[j]):
                    continue
                if am.faithful(knots + [laws_up[j]]):
                    knots.append(laws_up[j]); placed_t.append(j); left.remove(j); moved = True; break
                refusals += 1
            if not moved:
                stuck = True
        # births refused earlier may pass later: retry the left laws until nothing moves
        while left:
            held = {x for t in knots for x in t}; moved = False
            for j in bfs_rank(laws_up, placed_t, left):
                if held & set(laws_up[j]) and am.faithful(knots + [laws_up[j]]):
                    knots.append(laws_up[j]); placed_t.append(j); left.remove(j); moved = True; break
                refusals += 1
            if not moved:
                break
        out['neighbours'] = nbs; out['sampling'] = nb_info
        out['chords (all three distinctions in the tower)'] = sum(all(x < n_up for x in t) for t in nbs)
        out['growth'] = {'each': {'complete': not left, 'refused readings': refusals, 'laws left unborn': len(left)}}
        S = list(laws_up) + nbs
        out['grown stage faithful'] = am.faithful(S)
        if not left:
            out['end'] = read_stage(h + 1, n_up, S, list(range(len(laws_up))), list(range(len(laws_up), len(S))), ref[h + 1])
    out['seconds'] = round(time.time() - t0, 2)
    return out


if __name__ == '__main__':
    h, k, w, b, seed = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
    when = sys.argv[6] if len(sys.argv) > 6 else 'before'
    nbc = sys.argv[7] if len(sys.argv) > 7 else 'each'
    print(json.dumps(sample(h, k, w, b, seed, when, nb_cadence=nbc)), flush=True)
