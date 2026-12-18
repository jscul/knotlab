"""Census: every legal history through D payments (one representative per sequence of issuing knots), every candidate pair
at every state.  Usage: census.py D [shard nshards].  Shard 0 also does the states before depth 3; the subtrees under the
depth-3 states are dealt round robin, and the law's tables are reset between subtrees (memory)."""
import sys, time, json
sys.path.insert(0, '.')
sys.path.insert(0, '../../bench')
import reflib
from reflib import *
from menu_tree import propagation_rule, local_nonempty   # the study's code, compared, not relied on

D = int(sys.argv[1]); shard = int(sys.argv[2]) if len(sys.argv) > 2 else 0; nsh = int(sys.argv[3]) if len(sys.argv) > 3 else 1
CUT = 4 if D >= 6 else 3
tally = dict(states=0, pairs=0, legal=0, count_eq=0, gac_eq=0, built_ok=0, study_prop_eq=0, study_local_eq=0,
             adv3_eq=0, adv4_eq=0, empty_table=0, illegal_by_propagation=0, knot_relays_pairs=0, levels_checked=0,
             legal_with_forced=0)
rounds_hist = {}
mism = []
t0 = time.time()


def reset_law():
    law.nodes[:] = [(0, 0, 0), (0, 1, 1)]
    for f in (law.node, law.intersect, law.fixes, law.pay, law.common, law.differs_once, law.menu):
        f.cache_clear()
    reflib._cnt.clear(); reflib._cnt.update({0: 0, 1: 1})


def visit(pairs, h, prefixes):
    depth = len(pairs)
    if depth == CUT and prefixes is not None:
        prefixes.append(list(pairs))
        return
    tally['states'] += 1
    if tally['levels_checked'] < 300:
        check_levels(h); tally['levels_checked'] += 1
    for (x, y) in candidates(h):
        nxt = law.pay(h, x, y, first(depth + 1))
        legal = bool(nxt)
        lc = law_count(nxt) if legal else 0
        newp = pairs + [(x, y)]
        living, links = net(newp)
        T = Tree(living, links)
        ec = exact_count(T)
        cons, dom, info = gac(T)
        bl = (build_solution(T, dom) is not None) if cons else False
        r3, r4 = advisor_rules(T)
        lk = [(a, b, None) for a, b in links]
        sp = propagation_rule(living, lk); sl = local_nonempty(living, lk)
        tally['pairs'] += 1; tally['legal'] += legal
        tally['count_eq'] += (lc == ec); tally['gac_eq'] += (cons == legal); tally['built_ok'] += (bl == legal)
        tally['study_prop_eq'] += (sp == legal); tally['study_local_eq'] += (sl == legal)
        tally['adv3_eq'] += (r3 == legal); tally['adv4_eq'] += (r4 == legal)
        if not legal:
            tally['empty_table'] += info['empty_table']
            if not info['empty_table']:
                tally['illegal_by_propagation'] += 1
                ok, rnd = rounds_to_decide(T)
                rounds_hist[rnd] = rounds_hist.get(rnd, 0) + 1
                tally['knot_relays_pairs'] += (info['knot_relays'] > 0)
        else:
            tally['legal_with_forced'] += any(len(d) == 1 for d in dom)
        if (lc != ec or cons != legal or bl != legal or sp != legal or sl != legal or r3 != legal) and len(mism) < 10:
            mism.append(dict(pairs=newp, legal=legal, lc=str(lc)[:30], ec=str(ec)[:30], gac=cons, built=bl, sp=sp, sl=sl, r3=r3))
        if legal and depth + 1 <= D:
            visit(newp, nxt, prefixes)


prefixes = []
if shard == 0:
    visit([], law.seed(), prefixes)
else:
    saved = dict(tally); visit([], law.seed(), prefixes); tally.update(saved); rounds_hist.clear(); mism.clear()
for idx, pre in enumerate(prefixes):
    if idx % nsh != shard:
        continue
    reset_law()
    h = replay(pre)
    assert h
    visit(pre, h, None)
tally['seconds'] = round(time.time() - t0, 1)
tally['prefixes'] = len(prefixes)
print(json.dumps(dict(D=D, shard=shard, nsh=nsh, tally=tally, rounds_to_contradiction=rounds_hist, mismatches=mism)))
