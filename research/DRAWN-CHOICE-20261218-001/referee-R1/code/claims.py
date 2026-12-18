"""Referee R1: the state at the choice S, claim 3's counts and chance, and the renamings of S.

S is rebuilt from the records: collect.json's 80 payments of history 1 (each named price checked
against collect.json), then the frozen transfer of FOUR-RECEIVERS turnover.md (each named price
checked against its table).  Then, by the referee's own traversals:
  * living names, eligible names, parts, the part of 88, its degrees and every pair's price;
  * the table on the 88 is every mixed word of its parity vectors over the 16 groups (exact count);
  * the lists Sigma over the four issues' descendants;
  * every one of the 3,828 pairs paid: the lists it keeps, pulled back from every missing word after
    it (a missing word after pulls back to two missing words before, at the two fillings);
  * the chance that the first free draw changes the lists, under the frozen weighting;
  * transpositions of two descendants that carry the table onto itself (equal cofactors);
  * every size-keeping permutation of the 16 groups that keeps the parity vectors, its action on
    the four outputs and on the four issues, the classes (orbits) of group pairs, the class sizes
    of the two branch pairs.
Writes referee-R1/out/claims.json.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb, prod
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out' / 'claims.json'
T0 = time.time()
TRANSFER_PRICES = ['1/3772', '1/4482', '1/5208', '1/5950', '1/6708', '1/7482', '1/8272', '1/9078', '1/9900',
                   '1/10738', '1/11592', '1/12462', '1/13348', '1/14250', '1/15168', '1/16102']


def tick(m):
    print('%7.1f s %s' % (time.time() - T0, m), flush=True)


def main():
    out = {}
    S = core.build_S()
    h, nxt, groups = S['h'], S['nxt'], S['groups']
    out['transfer prices equal turnover.md'] = [r['named'] for r in S['transfer_rows']] == TRANSFER_PRICES
    out['transfer pairs'] = [r['pair'] for r in S['transfer_rows']]
    tick('S built')
    core.check_levels(h)
    keys = core.gkeys()
    G = [groups[k] for k in keys]
    desc = sorted(x for g in G for x in g)
    adj, deg, e, total = law.menu(h)
    names = core.living(h)
    ps = core.parts(h)
    p88 = [p for p in ps if desc[0] in p][0]
    out['S'] = dict(living=len(names), eligible=e, legal_pairs=total, next_fresh=nxt,
                    parts=sorted(len(p) for p in ps), part_of_descendants=len(p88),
                    part_is_the_88=set(p88) == set(desc),
                    degrees_in_part=sorted({deg[x] for x in desc}),
                    exterior=len(names) - len(desc),
                    every_part_complete=all(deg[x] == len(p) - 1 for p in ps for x in p),
                    group_sizes={'%s.%s' % k: len(groups[k]) for k in keys})
    pair_price = (F(1, 87) + F(1, 87)) / e
    out['S']['price of a pair in the part'] = str(pair_price)
    out['S']['uniform over legal pairs'] = str(F(1, total))
    fr = core.frontier(h, min(desc))
    out['S']['descendants a separate factor (one frontier node)'] = len(fr) == 1
    pv = core.parity_vectors(h, G)
    f0 = next(iter(fr))
    cnt = core.count_to(h, f0)
    expected = sum(prod(core.mixed(len(g), b) for g, b in zip(G, v)) for v in pv)
    out['S']['parity vectors over the 16 groups'] = len(pv)
    out['S']['missing words on the 88 at one exterior'] = cnt
    out['S']['table is every mixed word of the parity vectors'] = cnt == expected
    lin = [[x for kk in ('A5', 'B5', 'C', 'D') for x in groups[(X, kk)]] for X in core.ISS]
    Sigma = sorted(core.parity_vectors(h, lin))
    SigSet = set(Sigma)
    out['S']['lists (totals over each issue descendants)'] = [core.s(v) for v in Sigma]
    outs = [groups[(X, 'D')] for X in core.ISS]
    out['S']['output lists'] = [core.s(v) for v in sorted(core.parity_vectors(h, outs))]
    tick('S read')

    # ---------------------------------------------------------------- every pair of the part
    gof = {x: k for k in keys for x in groups[k]}
    Z = list(range(nxt, nxt + 6))
    rows = []
    for x, y in combinations(desc, 2):
        assert adj[x] >> y & 1
        h2 = law.pay(h, x, y, nxt)
        assert h2
        i, j = core.ISS.index(gof[x][0]), core.ISS.index(gof[y][0])
        bl = [[z for z in L if z not in (x, y)] for L in lin] + [Z]
        after = core.parity_vectors(h2, bl)
        kept = set()
        for v in after:
            t, zeta = list(v[:4]), v[4]
            # pre-words: fillings (px, py) with px + py = 1 + zeta; the pre total of an issue adds its payer's letter
            for px in (0, 1):
                py = (1 + zeta + px) % 2
                sig = t[:]
                sig[i] ^= px
                sig[j] ^= py
                # Z is outside the four lineage blocks here, so no Z bookkeeping enters
                kept.add(tuple(sig))
        assert kept <= SigSet, 'a pull-back leaves the lists'
        rows.append(dict(pair=[x, y], groups=['%s.%s' % gof[x], '%s.%s' % gof[y]], kept=sorted(core.s(v) for v in kept)))
        if len(rows) % 500 == 0:
            tick('%d pairs' % len(rows))
    six = [core.s(v) for v in Sigma]
    inside = [r for r in rows if r['groups'][0][0] == r['groups'][1][0]]
    across = [r for r in rows if r['groups'][0][0] != r['groups'][1][0]]
    inside_keep = [r for r in inside if r['kept'] == six]
    inside_change = [r for r in inside if r['kept'] != six]
    kinds = {}
    for r in inside_change:
        kk = tuple(sorted(g.split('.')[1] for g in r['groups']))
        kinds[kk] = kinds.get(kk, 0) + 1
    by_issue = {}
    for r in inside_change:
        by_issue.setdefault(r['groups'][0][0], set()).add(tuple(r['kept']))
    rule_ok = True
    for r in across:
        i, j = core.ISS.index(r['groups'][0][0]), core.ISS.index(r['groups'][1][0])
        rule = sorted(core.s(v) for v in Sigma if tuple(b ^ (k in (i, j)) for k, b in enumerate(v)) in SigSet)
        rule_ok &= rule == r['kept']
    cls = {}
    for r in across:
        key = ''.join(sorted((r['groups'][0][0], r['groups'][1][0]), key=core.ISS.index)) + ':' + ','.join(r['kept'])
        cls[key] = cls.get(key, 0) + 1
    changed = [r for r in rows if r['kept'] != six]
    out['claim 3'] = dict(pairs=len(rows), inside_one_issue=len(inside), inside_keep_six=len(inside_keep),
                          inside_change=len(inside_change), inside_change_by_group_kinds={'-'.join(k): v for k, v in kinds.items()},
                          inside_change_lists_by_issue={k: [list(x) for x in v] for k, v in by_issue.items()},
                          across=len(across), across_rule_holds_for_all=rule_ok, across_classes=cls,
                          pairs_changing_lists=len(changed),
                          chance_first_draw_changes_lists=str(len(changed) * pair_price),
                          equals_2804_over_17052=len(changed) * pair_price == F(2804, 17052),
                          the_advisor_2420_over_17052=len(changed) * pair_price == F(2420, 17052))
    tick('claim 3')

    # ---------------------------------------------------------------- renamings
    gi = {x: n for n, k in enumerate(keys) for x in groups[k]}
    sw_in = sw_out = 0
    ok_in, any_out = True, False
    for x, y in combinations(desc, 2):
        c = core.law.cofactors(h, x, y)
        sym = c[0, 1] == c[1, 0]
        if gi[x] == gi[y]:
            sw_in += 1
            ok_in &= sym
        else:
            sw_out += 1
            any_out |= sym
    sizes = [len(g) for g in G]
    autos = core.group_autos(pv, sizes)
    outs_idx = [keys.index((X, 'D')) for X in core.ISS]
    act_out = sorted({''.join(core.ISS[outs_idx.index(phi[g])] for g in outs_idx) for phi in autos})
    # action on issues (a renaming may split an issue: report the image of each issue's companions)
    comp_img = sorted({''.join(keys[phi[keys.index((X, 'A5'))]][0] for X in core.ISS) for phi in autos})
    # generators check
    def perm_of(swaps):
        p = list(range(16))
        for a, b in swaps:
            ia, ib = keys.index(a), keys.index(b)
            p[ia], p[ib] = p[ib], p[ia]
        return tuple(p)
    gens = [perm_of([((X, 'A5'), (X, 'B5'))]) for X in core.ISS]
    gens.append(perm_of([((('U', kk)), ('P', kk)) for kk in ('A5', 'B5', 'C', 'D')]))
    gens.append(perm_of([((('Q', kk)), ('R', kk)) for kk in ('A5', 'B5', 'C', 'D')]))
    gens.append(perm_of([(('U', 'D'), ('P', 'D'))]))
    A = set(autos)
    closure = {tuple(range(16))}
    frontier_ = list(closure)
    while frontier_:
        nf = []
        for p in frontier_:
            for g in gens:
                q = tuple(g[p[k]] for k in range(16))
                if q not in closure:
                    closure.add(q)
                    nf.append(q)
        frontier_ = nf
    # orbits of unordered pairs of groups (with repetition)
    pairs_g = [(a, b) for a in range(16) for b in range(a, 16)]
    seen, orbits = set(), []
    for pg in pairs_g:
        if pg in seen:
            continue
        orb = {tuple(sorted((phi[pg[0]], phi[pg[1]]))) for phi in autos}
        seen |= orb
        orbits.append(orb)

    def pair_count(orb):
        return sum(comb(sizes[a], 2) if a == b else sizes[a] * sizes[b] for a, b in orb)

    def orbit_of(x, y):
        pg = tuple(sorted((gi[x], gi[y])))
        o = next(o for o in orbits if pg in o)
        return dict(group_pairs=sorted('%s.%s~%s.%s' % (keys[a] + keys[b]) for a, b in o), pairs=pair_count(o))
    out['renamings'] = dict(transpositions_inside_groups=sw_in, all_inside_preserve=ok_in,
                            transpositions_across_groups=sw_out, any_across_preserves=any_out,
                            group_level_renamings=len(autos), generated_by_the_three_kinds=closure == A,
                            each_generator_is_a_renaming=all(g in A for g in gens),
                            action_on_outputs=act_out, action_on_companions_issue=comp_img,
                            classes_of_group_pairs=len(orbits),
                            class_total_pairs=sum(pair_count(o) for o in orbits),
                            branch1_490_514=orbit_of(490, 514), branch2_490_538=orbit_of(490, 538),
                            UR_490_562=orbit_of(490, 562), UPimage_496_514=orbit_of(496, 514),
                            UP2_501_525=orbit_of(501, 525), UQ2_501_549=orbit_of(501, 549),
                            UU_490_501=orbit_of(490, 501), QQ_538_549=orbit_of(538, 549))
    out['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          diagram_nodes=len(law.nodes))
    OUT.write_text(json.dumps(out, indent=1, default=list))
    print(json.dumps(out, indent=1, default=list)[:8000])


if __name__ == '__main__':
    main()
