"""DRAWN-CHOICE-20261218-001, step 1: check the advisor's hand claims on the exact state
just after the transfer, before any evidence run.

Run from the repository root:
    systemd-run --user --scope -q -p MemoryMax=8G .venv/bin/python -B \
        research/DRAWN-CHOICE-20261218-001/bench/check_claims.py
Writes bench/out/claims.json.

Checked:
 (a) the 88 descendants are one complete part of a 392-name state, every name eligible, and
     every pair inside costs 1/17052 under the frozen weighting;
 (b) every one of the 3,828 pairs of the part, paid once: legal, its price, the set of lists
     (sigma_U, sigma_P, sigma_Q, sigma_R) it keeps on the totals (by pulling every missing word
     after the payment back to the two words it came from), the output lists right after,
     and the descendant parts;
 (c) the cross-lineage rule, for every kind of payer (untouched five of A, of B, C, output):
     a pair across lineages i, j keeps exactly the lists s with s and s + e_i + e_j both lists;
 (d) the renamings the state allows: transpositions of two descendants that preserve the table
     (law.swap) are exactly those inside one of the sixteen groups; then every permutation of
     the sixteen groups preserving sizes and the 5,376 parity vectors, and its action on U, P,
     Q, R;
 (e) the chance that the first free draw changes the lists.
"""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import json
import resource
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import state as S  # noqa: E402

law = S.law
OUT = HERE / 'out' / 'claims.json'
T0 = time.time()
KINDS = ('A5', 'B5', 'C', 'D')   # untouched five of A, untouched five of B, third issue, output


def s(v):
    return ''.join(map(str, v))


def main():
    st = S.state_at_the_choice(1)
    h, k = st['h'], st['k']
    cp = st['copies']
    groups16 = [g for X in S.ISSUES for g in cp[X]['groups']]
    lineage = {x: X for X in S.ISSUES for g in cp[X]['groups'] for x in g}
    kind = {x: KINDS[j] for X in S.ISSUES for j, g in enumerate(cp[X]['groups']) for x in g}
    names88 = sorted(lineage)
    out = {}

    # (a) the part
    adj, deg, e, offers = law.menu(h)
    ps = S.parts(h)
    part = S.part_of(ps, names88[0])
    out['a'] = dict(living=len(law.labels(h)), eligible=e, descendant_part=len(part),
                    part_is_the_88=set(part) == set(names88),
                    complete=all(deg[x] == 87 for x in names88),
                    separate_factor=len(S.frontier(h, set(names88))) == 1,
                    pairs=len(list(combinations(names88, 2))))

    # the lists before
    pv = S.parity_projection(h, groups16)
    lin_groups = [[x for g in cp[X]['groups'] for x in g] for X in S.ISSUES]
    Sigma = sorted(S.parity_projection(h, lin_groups))
    out['before'] = dict(parity_vectors=len(pv), lists=[s(v) for v in Sigma])
    SigmaSet = set(Sigma)
    outputs = [cp[X]['D'] for X in S.ISSUES]

    # (b) every pair
    first = S.first_name(k)
    Z = list(range(first, first + 6))
    rows = []
    for x, y in combinations(names88, 2):
        i, j = S.ISSUES.index(lineage[x]), S.ISSUES.index(lineage[y])
        nxt, row = law.step(h, (x, y), first)
        offered = bool(adj[x] >> y & 1)
        assert offered == bool(nxt) == (law.witness(h, x, y) is not None)
        r = dict(pair=[x, y], lineages=lineage[x] + lineage[y], kinds=kind[x] + '-' + kind[y],
                 legal=bool(nxt), named=row['named'])
        if nxt:
            # groups: each lineage's remaining descendants (payers removed), then Z alone
            g5 = [[z for z in lg if z not in (x, y)] for lg in lin_groups] + [Z]
            after = S.parity_projection(nxt, g5)
            kept = set()
            for v in after:
                t, zeta = list(v[:4]), v[4]
                if i == j:
                    sig = t[:]
                    sig[i] ^= 1 ^ zeta
                    pulls = [tuple(sig)]
                else:
                    a = t[:]
                    a[j] ^= 1 ^ zeta          # filling p_x = 0, p_y = 1 + zeta
                    b = t[:]
                    b[i] ^= 1
                    b[j] ^= zeta              # filling p_x = 1, p_y = zeta
                    pulls = [tuple(a), tuple(b)]
                assert all(p in SigmaSet for p in pulls), 'a pull-back leaves the lists'
                kept.update(pulls)
            r['kept'] = [s(v) for v in sorted(kept)]
            if i != j:
                eij = [0, 0, 0, 0]
                eij[i] ^= 1
                eij[j] ^= 1
                rule = sorted(v for v in Sigma if tuple(a ^ b for a, b in zip(v, eij)) in SigmaSet)
                r['cross_rule_holds'] = sorted(kept) == rule
            intact = [o for o in outputs if x not in o and y not in o]
            ol = S.parity_projection(nxt, intact)
            r['intact_outputs'] = [S.ISSUES[outputs.index(o)] for o in intact]
            r['output_lists'] = [s(v) for v in sorted(ol)]
            pa = S.parts(nxt)
            desc = set(names88) | set(Z)
            r['descendant_parts'] = sorted((len(p) for p in pa if p & desc), reverse=True)
        rows.append(r)
    out['tick_pairs_s'] = round(time.time() - T0, 1)

    # classes
    classes = {}
    for r in rows:
        key = (''.join(sorted(r['lineages'], key=S.ISSUES.index)), tuple(r['kept']))
        c = classes.setdefault(key, dict(pairs=0, chance=Q(0)))
        c['pairs'] += 1
        c['chance'] += Q(r['named'])
    out['b'] = dict(
        all_legal=all(r['legal'] for r in rows),
        all_prices_1_over_17052=all(r['named'] == '1/17052' for r in rows),
        classes=[dict(lineages=a, kept=list(b), pairs=c['pairs'], chance=str(c['chance']))
                 for (a, b), c in sorted(classes.items())])
    by_kept = {}
    for r in rows:
        by_kept.setdefault(tuple(r['kept']), []).append(r)
    out['b']['by_lists_kept'] = [dict(kept=list(kk), pairs=len(v),
                                      lineage_pairs=sorted({''.join(sorted(r['lineages'], key=S.ISSUES.index)) for r in v}))
                                 for kk, v in sorted(by_kept.items(), key=lambda z: -len(z[1]))]
    # (c) cross rule for every kind of payer
    kinds_seen = {}
    for r in rows:
        if 'cross_rule_holds' in r:
            kinds_seen.setdefault(r['kinds'], []).append(r['cross_rule_holds'])
    out['c'] = dict(cross_rule_holds_for_every_cross_pair=all(r.get('cross_rule_holds', True) for r in rows),
                    cross_pairs=sum('cross_rule_holds' in r for r in rows),
                    by_payer_kinds={kk: dict(pairs=len(v), holds=all(v)) for kk, v in sorted(kinds_seen.items())})
    # outputs and parts right after, per (lineage pair, payer kinds)
    shape = {}
    for r in rows:
        key = '%s %s' % (r['lineages'], r['kinds'])
        sh = (tuple(r['kept']), tuple(r['intact_outputs']), tuple(r['output_lists']), tuple(r['descendant_parts']))
        shape.setdefault(key, set()).add(sh)
    out['b']['one_shape_per_lineage_and_kind_pair'] = all(len(v) == 1 for v in shape.values())
    out['b']['shapes'] = {kk: dict(kept=list(v[0][0]), intact_outputs=list(v[0][1]), output_lists=list(v[0][2]),
                                   descendant_parts=list(v[0][3]))
                          for kk, vs in sorted(shape.items()) for v in [sorted(vs)]}

    # (d) renamings
    swaps = {}
    for x, y in combinations(names88, 2):
        same = any(x in g and y in g for g in groups16)
        swaps.setdefault(same, []).append(law.swap(h, x, y))
    out['d'] = dict(transpositions_inside_a_group_preserve_the_table=all(swaps[True]),
                    transpositions_across_groups_preserve_the_table=any(swaps[False]),
                    inside=len(swaps[True]), across=len(swaps[False]))
    autos = group_automorphisms(pv, [len(g) for g in groups16])
    acts = set()
    keeps_lineages = True
    for phi in autos:
        perm = []
        for li in range(4):
            imgs = {phi[4 * li + m] // 4 for m in range(4)}
            if len(imgs) != 1:
                keeps_lineages = False
            perm.append(S.ISSUES[min(imgs)])
        acts.add(''.join(perm))
    out['d'].update(group_automorphisms=len(autos), every_one_maps_lineages_to_lineages=keeps_lineages,
                    actions_on_UPQR=sorted(acts),
                    within_lineage_parts=sorted({tuple(phi[4 * li + m] % 4 for m in range(4))
                                                 for phi in autos for li in range(4)}))
    # (e)
    changed = sum((Q(r['named']) for r in rows if r['kept'] != out['before']['lists']), Q(0))
    out['e'] = dict(chance_lists_change=str(changed), equals_2420_over_17052=changed == Q(2420, 17052),
                    pairs_that_change=sum(r['kept'] != out['before']['lists'] for r in rows),
                    chance_inside_the_part=str(sum((Q(r['named']) for r in rows), Q(0))))
    out['compute'] = dict(seconds=round(time.time() - T0, 1),
                          peak_resident_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          diagram_nodes=len(law.nodes))
    out['rows'] = rows
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True))
    print(json.dumps({kk: v for kk, v in out.items() if kk != 'rows'}, indent=1, sort_keys=True)[:6000])


def group_automorphisms(pv, sizes):
    """Every permutation phi of the groups with equal sizes that maps the set of parity
    vectors onto itself (backtracking on projections)."""
    n = len(sizes)
    vecs = list(pv)
    autos = []

    def proj(gs):
        return {tuple(v[g] for g in gs) for v in vecs}

    def rec(phi):
        m = len(phi)
        if m == n:
            if {tuple(v[phi.index(t)] for t in range(n)) for v in vecs} == pv:
                autos.append(tuple(phi))
            return
        for t in range(n):
            if t in phi or sizes[t] != sizes[m]:
                continue
            cand = phi + [t]
            if proj(list(range(m + 1))) == proj(cand):
                rec(cand)
    rec([])
    # check: phi maps v to w with w[phi[g]] = v[g]
    for phi in autos:
        img = set()
        for v in vecs:
            w = [0] * n
            for g in range(n):
                w[phi[g]] = v[g]
            img.add(tuple(w))
        assert img == pv
    return autos


if __name__ == '__main__':
    main()
