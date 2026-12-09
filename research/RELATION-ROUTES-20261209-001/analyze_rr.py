"""Tally the relation study into analysis.json. Run from the repository root:
  .venv/bin/python -B research/RELATION-ROUTES-20261209-001/analyze_rr.py [OUTDIR]
"""
from collections import Counter
from pathlib import Path
import json
import sys

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'out'
HORIZONS = (130, 100)


def windows(rows, horizon):
    """Relations by the first change of their first-made members, made within `horizon` births of it, per window:
    W1 = (b100, b150], W2 = (b150, 650 - horizon]; against the fresh births and old writes in each window."""
    res = {}
    for name in ('W1', 'W2'):
        nb = old = fresh = olds = 0
        mk = Counter()
        for r in rows:
            lo, hi = (r['b100'], r['b150']) if name == 'W1' else (r['b150'], 650 - horizon)
            fr = {i for i in r['fresh_indices'] if lo < i <= hi}
            fresh += len(fr); olds += (hi - lo) - len(fr)
            rels = r['relations_150'] + [x for x in r['relations_end'] if not x['old'] and 'made_at' in x]
            for x in rels:
                if lo < x['first_change'] <= hi and x['made_at'] - x['first_change'] <= horizon:
                    nb += x['begun_at_a_newborn']; old += not x['begun_at_a_newborn']
                    mk[x['made_by']] += 1
        res[name] = {'fresh_births': fresh, 'old_writes': olds, 'relations_begun_at_a_newborn': nb,
                     'relations_begun_by_an_old_write': old, 'made_by': dict(mk),
                     'per_fresh_birth': round(nb / fresh, 5) if fresh else None,
                     'per_old_write': round(old / olds, 5) if olds else None,
                     'newborn_share': round(nb / (nb + old), 4) if nb + old else None}
    return res


def main():
    res = {}
    for law in ('A', 'walk'):
        rows = [r for f in sorted(D.glob(f'rr_{law}_*.json')) for r in json.loads(f.read_text())]
        if not rows:
            continue
        r150 = [x for r in rows for x in r['relations_150']]
        rE = [x for r in rows for x in r['relations_end']]
        newR = [x for x in rE if not x['old']]
        nk = [e for r in rows for e in r['new_kinds']]
        k150 = sum(r['kinds_150'] for r in rows); kE = sum(r['kinds_end'] for r in rows)
        defects = Counter()
        for r in rows:
            defects.update(r['defects'])
        res[law] = {
            'histories': len(rows),
            'kinds_150': k150, 'relations_150': len(r150), 'kinds_per_relation_150': round(k150 / len(r150), 2) if r150 else None,
            'kinds_end': kE, 'relations_end': len(rE), 'kinds_per_relation_end': round(kE / len(rE), 2) if rE else None,
            'growth_kinds': round(kE / k150, 2), 'growth_relations': round(len(rE) / len(r150), 2) if r150 else None,
            'relations_end_old': len(rE) - len(newR), 'relations_end_new': len(newR),
            'largest_relation_end': max(x['kinds'] for x in rE),
            'relations_end_by_kinds': dict(sorted(Counter(min(x['kinds'], 10) for x in rE).items())),
            'class_size_largest_end': dict(sorted(Counter(min(max(x['class_sizes']), 10) for x in rE).items())),
            'new_relations_made_by': dict(Counter(x.get('made_by', 'no new member') for x in newR)),
            'new_relations_begun_at_a_newborn': sum(x.get('begun_at_a_newborn', False) for x in newR),
            'new_relations_newborn_in_pin_at_making': sum(x.get('newborn_in_pin', False) for x in newR),
            'relations_150_made_by': dict(Counter(x['made_by'] for x in r150)),
            'relations_150_begun_at_a_newborn': sum(x['begun_at_a_newborn'] for x in r150),
            'new_kinds': len(nk),
            'new_kinds_by_role_and_write': {f'{a} | {b}': c for (a, b), c in sorted(Counter((e['role'], e['made_by']) for e in nk).items())},
            'new_kinds_made_at_a_newborn_by_place': dict(Counter(e['newborn_place'] for e in nk if e['made_by'] == 'newborn')),
            'new_kinds_begun_at_a_newborn_by_role': dict(Counter(e['role'] for e in nk if e['first_is_newborn'])),
            'windows': {f'horizon {h}': windows(rows, h) for h in HORIZONS},
            'defects': dict(defects),
        }
        # pin families: relations sharing one pin name, the relation and their classes' least names (a newborn in a pin copies
        # a relation onto a new pin); and the newborn lemma's check: a relation made at a newborn's birth has it in the pin
        fam_end = fam_new = 0
        fam_norel = 0
        for r in rows:
            rels0 = [tuple(x['relation']) for x in r['relations_end']]
            par0 = {k: k for k in rels0}

            def find0(k):
                while par0[k] != k:
                    par0[k] = par0[par0[k]]; k = par0[k]
                return k
            by0 = {}
            for k in rels0:
                for i in (0, 1):
                    by0.setdefault((k[i],) + k[3:], []).append(k)
            for ks in by0.values():
                for k in ks[1:]:
                    par0[find0(k)] = find0(ks[0])
            fam_norel += len({find0(k) for k in rels0})
        for r in rows:
            rels = [tuple(x['relation']) for x in r['relations_end']]
            parent = {k: k for k in rels}

            def find(k):
                while parent[k] != k:
                    parent[k] = parent[parent[k]]; k = parent[k]
                return k
            by = {}
            for k in rels:
                for i in (0, 1):
                    by.setdefault((k[i], k[2]) + k[3:], []).append(k)
            for ks in by.values():
                for k in ks[1:]:
                    parent[find(k)] = find(ks[0])
            old_of = {tuple(x['relation']): x['old'] for x in r['relations_end']}
            roots = {}
            for k in rels:
                roots.setdefault(find(k), []).append(old_of[k])
            fam_end += len(roots); fam_new += sum(1 for v in roots.values() if not any(v))
        res[law]['pin_families_end'] = fam_end
        res[law]['pin_families_end_new'] = fam_new
        res[law]['pin_families_end_ignoring_the_relation'] = fam_norel
        defects['relation made at a newborn birth without the newborn in its pin'] += sum(
            1 for x in r150 + newR if x.get('made_by') == 'newborn' and not x.get('newborn_in_pin'))
        res[law]['defects'] = dict(defects)
        # the 150 relations' fates, ranks, the first forced birth of the new relations' parities, copies
        res[law]['relations_150_fates'] = dict(Counter(x['fate'] for x in r150))
        rk = [r['ranks_end'] for r in rows]
        res[law]['rank_end'] = {'relations': sum(x['relations'] for x in rk), 'rank': sum(x['rank'] for x in rk),
                                'rank_old': sum(x['rank_old'] for x in rk),
                                'new_independent': sum(x['rank'] - x['rank_old'] for x in rk)}
        res[law]['new_relations_parity_forced_by_150'] = sum(x.get('parity_at_150', False) for x in newR)
        res[law]['new_relations_parity_forced_before_its_first_kind'] = sum(
            x['first_forced'] < x['made_at'] for x in newR if 'first_forced' in x)
        res[law]['new_relations_parity_forced_by'] = dict(Counter(x.get('forced_by', 'none') for x in newR))
        res[law]['relations_150_parity_forced_by'] = dict(Counter(x['forced_by'] for x in r150))
        res[law]['relations_made_at_a_newborn'] = {
            'at 150: copies / first namings': f"{sum(1 for x in r150 if x['made_by'] == 'newborn' and x.get('copy'))} / "
                                              f"{sum(1 for x in r150 if x['made_by'] == 'newborn' and not x.get('copy'))}",
            'new: copies / first namings': f"{sum(1 for x in newR if x.get('made_by') == 'newborn' and x.get('copy'))} / "
                                           f"{sum(1 for x in newR if x.get('made_by') == 'newborn' and not x.get('copy'))}",
            'newborn in the pin': sum(1 for x in r150 + newR if x.get('made_by') == 'newborn' and x.get('newborn_in_pin'))}
        res[law]['new_kinds_made_at_a_newborn'] = dict(Counter(f"{e['newborn_place']}, {'copy' if e.get('copy') else 'first naming'}, {e['role']}"
                                                               for e in nk if e['made_by'] == 'newborn'))
        # growth of relations against kinds, with a bootstrap over histories and without the three largest
        import random as _r
        rng = _r.Random(20261209)
        g = [(r['kinds_150'], r['kinds_end'], len(r['relations_150']), len(r['relations_end'])) for r in rows]

        def ratio(sample):
            k1, k2, r1, r2 = (sum(x[i] for x in sample) for i in range(4))
            if not sample:
                return None
            return (r2 / r1) / (k2 / k1) if r1 and k1 else None
        boots = sorted(x for x in (ratio([g[rng.randrange(len(g))] for _ in g]) for _ in range(2000)) if x is not None)
        top = sorted(range(len(rows)), key=lambda i: -(rows[i]['kinds_end'] - rows[i]['kinds_150']))[:3]
        res[law]['growth_ratio_relations_over_kinds'] = {
            'all': round(ratio(g), 3), 'interval_95': [round(boots[int(0.025 * len(boots))], 3), round(boots[int(0.975 * len(boots))], 3)],
            'without_the_three_largest': (lambda v: round(v, 3) if v is not None else None)(ratio([x for i, x in enumerate(g) if i not in top]))}
        nbR = [x for x in newR if x.get('begun_at_a_newborn')]
        res[law]['newborn_begun_new_relations_with_one_kind'] = f"{sum(x['kinds'] == 1 for x in nbR)} of {len(nbR)}"
        # newborn-begun kinds that are the only kind of their relation (the stop rule's second half)
        alone = total = 0
        for r in rows:
            size = {tuple(x['relation']): x['kinds'] for x in r['relations_end']}
            for e in r['new_kinds']:
                if e['first_is_newborn'] and e['relation']:
                    total += 1; alone += size[tuple(e['relation'])] == 1
        res[law]['new_kinds_begun_at_a_newborn_alone_in_relation'] = f'{alone} of {total}'
    for name in ('0.8', '0.9', 'w0.9'):
        arm = [r for f in sorted(D.glob(f'arm_{name}_*.json')) for r in json.loads(f.read_text())]
        if not arm:
            continue
        rs = [x for r in arm for x in r.get('relations', [])]
        res[f'arm_{name}'] = {
            'histories': len(arm), 'stalled': sum(r['stalled_after_births'] is not None for r in arm),
            'kinds': sum(r.get('kinds', 0) for r in arm), 'relations': len(rs),
            'relations_made_by': dict(Counter(x['made_by'] for x in rs)),
            'relations_begun_at_a_newborn': sum(x['begun_at_a_newborn'] for x in rs),
            'defects': dict(sum((Counter(r.get('defects', {})) for r in arm), Counter())),
        }
    (D.parent / 'analysis.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
