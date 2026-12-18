"""Referee R1: summarise joint_<prep>.json.gz and compare it with the study's bench/out/search_<prep>.json.

    analyse.py <prep>   -> ../out/analysis_<prep>.json
"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
STUDY = HERE.parents[1] / 'bench' / 'out'


def key(r):
    return (tuple(r['Ga']), tuple(r['Gb']))


def lineage_exchanges():
    out = []
    for up in (0, 1):
        for qr in (0, 1):
            perm = [1, 0, 2, 3] if up else [0, 1, 2, 3]
            if qr:
                perm[2], perm[3] = 3, 2
            out.append(tuple(4 * perm[g // 4] + g % 4 for g in range(16)))
    return out


def orbits(autos):
    seen, orbs = {}, []
    for i, A in enumerate(core.GP):
        for B in core.GP[i:]:
            if (A, B) in seen:
                continue
            o = sorted({tuple(sorted((core.gimg(p, A), core.gimg(p, B)))) for p in autos})
            for m in o:
                seen[m] = len(orbs)
            orbs.append(o)
    return orbs, seen


def kinds(r):
    return Counter(j[0] for j in r['joint'])


def inv(r):
    """An orbit invariant of a row's verdicts."""
    k = kinds(r)
    return (r['legal_ab'], k.get('one', 0), k.get('tog', 0), k.get('legal', 0), r.get('group_joint_removal'),
            r.get('lineage_joint_removal'), tuple(sorted((r.get('kept') or [0, 0, 0])[:2])) + tuple((r.get('kept') or [0, 0, 0])[2:]))


def main(prep):
    d = json.load(gzip.open(OUT / ('joint_%s.json.gz' % prep), 'rt'))
    rows = {key(r): r for r in d['rows']}
    info = d['info']
    assert len(rows) == 9316
    autos = d['autos'] if d['autos'] else lineage_exchanges()
    orbs, where = orbits([tuple(a) for a in autos])
    res = dict(prep=prep, info=info, configurations=len(rows), renamings=len(autos), classes=len(orbs))
    # orbit invariance
    bad = [o[0] for o in orbs if len({inv(rows[m]) for m in o}) > 1]
    res['orbits_with_differing_verdicts'] = len(bad)
    res['orbits_with_differing_verdicts_examples'] = bad[:5]
    J = [k for k, r in rows.items() if r['joint']]
    Jc = sorted({where[k] for k in J})
    res['joint_configurations'] = len(J)
    res['joint_classes'] = len(Jc)
    res['b_illegal_configurations'] = sum(not r['legal_ab'] for r in rows.values())
    res['b_illegal_classes'] = sum(not rows[o[0]]['legal_ab'] for o in orbs)
    res['first_payment_illegal_configurations'] = sum(not (r['legal_a'] and r['legal_b']) for r in rows.values())
    for fam in ('one', 'tog', 'legal'):
        res['joint_classes_on_' + fam] = sum(any(j[0] == fam for j in rows[orbs[c][0]]['joint']) for c in Jc)
        res['joint_configurations_on_' + fam] = sum(any(j[0] == fam for j in rows[k]['joint']) for k in J)
    res['joint_polarities'] = sorted({j[2] for k in J for j in rows[k]['joint']})
    res['monotone_violations'] = sum(bool(r['mono']) for r in rows.values())
    res['commutes_everywhere'] = all(r['commutes'] for r in rows.values())
    res['second_rep_checked'] = sum('second_rep_same' in r for r in rows.values())
    res['second_rep_agree'] = all(r.get('second_rep_same', True) for r in rows.values())
    res['projection_crosschecks'] = [sum('projection_crosscheck' in r for r in rows.values()),
                                     all(r.get('projection_crosscheck', True) for r in rows.values())]
    r0 = next(iter(rows.values()))
    res['S_every_reader_pays'] = all(r['S_all_one'] for r in rows.values() if 'S_all_one' in r)
    res['S_every_single_payment_legal'] = all(r['S_all_legal'] for r in rows.values() if 'S_all_legal' in r)
    res['S_readers_in_turn_refused_example_count'] = len(r0.get('S_tog_refused', []))
    res['S_readers_in_turn_refused_first'] = r0.get('S_tog_refused', [])[:6]
    full = 'composition' in r0
    two = [k for k, r in rows.items() if r['two_crossings']]
    two_c = sorted({where[k] for k in two})
    res['two_crossing_configurations'] = len(two)
    res['classes_with_two_crossing_member'] = len(two_c)
    res['two_crossing_joint_configurations'] = sum(bool(rows[k]['joint']) for k in two)
    res['classes_with_two_crossing_member_and_joint'] = sum(bool(rows[orbs[c][0]]['joint']) for c in two_c)
    res['legal_two_crossing_classes'] = sum(rows[orbs[c][0]]['legal_ab'] for c in two_c)
    if full:
        res['composition_everywhere'] = all(all(r['composition'].values()) for r in rows.values() if 'composition' in r)
        res['group_joint_removal_configurations'] = sum(bool(r.get('group_joint_removal')) for r in rows.values())
        res['lineage_joint_removal_configurations'] = sum(bool(r.get('lineage_joint_removal')) for r in rows.values())
        gj = sorted({where[k] for k, r in rows.items() if r.get('group_joint_removal')})
        res['group_joint_removal_classes'] = len(gj)
        res['group_joint_removal_without_joint_effect'] = sum(bool(r.get('group_joint_removal')) and not r['joint']
                                                             for r in rows.values())
        res['strong_classes'] = sum(bool(rows[orbs[c][0]]['joint']) for c in gj)
        res['strong_configurations'] = sum(len(orbs[c]) for c in gj if rows[orbs[c][0]]['joint'])
        res['strong_all_two_crossings'] = all(rows[k]['two_crossings'] for c in gj for k in orbs[c])
        res['strong_classes_with_joint_reader'] = sum(any(j[0] == 'one' for j in rows[orbs[c][0]]['joint']) for c in gj)
        res['weak_classes'] = len(Jc) - res['strong_classes']
        res['weak_configurations'] = len(J) - res['strong_configurations']
        # the advisor's lineage claim on two-crossing configurations
        ok = True
        for k in two:
            r = rows[k]
            if not r['legal_ab']:
                continue
            L = r['lists']
            ok &= set(L['ab']) == set(L['a']) & set(L['b']) and r['nested']
        res['two_crossing_lists_after_both_intersection_and_nested_or_illegal'] = bool(ok)
        res['joint_Kab_left_by_one_payment'] = sum(bool(rows[k].get('Kab_left_by_one_payment')) for k in J)
        res['joint_Lab_left_by_one_payment'] = sum(bool(rows[k].get('Lab_left_by_one_payment')) for k in J)
    # own-output payments: a companion of X paid with a name of X's output
    own = lambda G: G[0] // 4 == G[1] // 4 and G[0] != G[1] and 3 in (G[0] % 4, G[1] % 4)   # noqa: E731
    own_QR = lambda G: own(G) and G[0] // 4 in (2, 3)   # noqa: E731
    res['joint_configs_with_QR_companion_own_output'] = sum(own_QR(k[0]) or own_QR(k[1]) for k in J)
    # families, at the class level, with list tables
    fams = []
    for c in Jc:
        rep = orbs[c][0]
        r = rows[rep]
        k = kinds(r)
        refused_one = sorted(j[1] for j in r['joint'] if j[0] == 'one')
        fams.append(dict(rep=[list(rep[0]), list(rep[1])], size=len(orbs[c]), a=r['a'], b=r['b'],
                         lists=r.get('lists'), one=refused_one, tog=k.get('tog', 0), legal=k.get('legal', 0),
                         strong=r.get('group_joint_removal')))
    res['joint_class_table'] = fams
    # comparison with the study's merged search
    p = STUDY / ('search_%s.json' % prep)
    if not p.exists() and (STUDY / ('search_%s.json.gz' % prep)).exists():
        theirs = json.load(gzip.open(STUDY / ('search_%s.json.gz' % prep), 'rt'))
    else:
        theirs = json.loads(p.read_text())
    cmp = dict(their_summary=theirs['summary'], rows=len(theirs['rows']), mismatches=[])
    for t in theirs['rows']:
        k = (tuple(t['Ga']), tuple(t['Gb']))
        k = tuple(sorted(k))
        r = rows[k]
        o = orbs[where[k]]
        tk = Counter(j[0] for j in t['joint'])
        mine = dict(legal_ab=r['legal_ab'], joint=bool(r['joint']), size=len(o),
                    one=kinds(r).get('one', 0), tog=kinds(r).get('tog', 0), pay=kinds(r).get('legal', 0))
        their = dict(legal_ab=t['legal_ab'], joint=bool(t['joint']), size=t['class_size'],
                     one=tk.get('six', 0), tog=tk.get('together', 0), pay=tk.get('pay', 0))
        if full and 'lists' in t:
            mine['lists'] = r['lists']
            their['lists'] = {kk: sorted(vv) for kk, vv in t['lists'].items()}
            mine['gjr'] = bool(r['group_joint_removal'])
            their['gjr'] = bool(t['group_joint_removal'])
        if mine != their:
            cmp['mismatches'].append(dict(Ga=t['Ga'], Gb=t['Gb'], mine=mine, theirs=their))
    cmp['n_mismatches'] = len(cmp['mismatches'])
    cmp['mismatches'] = cmp['mismatches'][:10]
    res['comparison_with_study'] = cmp
    (OUT / ('analysis_%s.json' % prep)).write_text(json.dumps(res, indent=1))
    short = {k: v for k, v in res.items() if k not in ('joint_class_table', 'comparison_with_study', 'info')}
    short['n_mismatches'] = cmp['n_mismatches']
    print(json.dumps(short, indent=1))


if __name__ == '__main__':
    main(sys.argv[1])
