"""DRAWN-COMBINE-20261218-001: the issue-level model's predictions for every class, written before
the freeze.  No payment of the law is made here; the classes and representatives come from
out/setup.json (computed from the table at S and its renamings).  Writes out/model_predictions.json.
"""
from itertools import combinations
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import model  # noqa: E402

OUT = HERE / 'out'


def choose(groups, G, used):
    g, h = G
    pool = lambda n: [x for x in groups[n] if x not in used]
    if g == h:
        return tuple(sorted(pool(g)[:2]))
    return tuple(sorted((pool(g)[0], pool(h)[0])))


def main(prep, lists):
    st = json.loads((OUT / ('setup_%s.json' % prep)).read_text())
    groups = st['groups']
    gi = {x: n for n, g in enumerate(groups) for x in g}
    rows = []
    for c, (cfg, size) in enumerate(st['class_list']):
        Ga, Gb = tuple(cfg[0]), tuple(cfg[1])
        a = choose(groups, Ga, set())
        b = choose(groups, Gb, set(a))
        paid = set(a) | set(b)
        sixes = [s for s in st['sixes'] if not (set(groups[s]) & paid)]
        names = [x for x in sorted(gi) if x not in paid]
        pg = sorted({tuple(sorted((gi[x], gi[y]))) for x, y in combinations(names, 2)})
        pred = model.predict(model.LISTS[lists], Ga, Gb, sixes, pg)
        j = model.joint(pred)
        kinds = lambda G: ''.join(model.ISSUES[g // 4] + model.KINDS[g % 4] for g in G)
        O = model.omega(model.LISTS[lists])
        Oa, Ob = model.pay(O, *Ga), model.pay(O, *Gb)
        Oab = model.pay(Oa, *Gb)
        rows.append(dict(cls=c, Ga=Ga, Gb=Gb, size=size, kinds=[kinds(Ga), kinds(Gb)], a=a, b=b,
                         legal_ab=pred['legal_ab'], joint=j, lists=pred['lists'],
                         joint_removal=bool(Oab) and Oab != (Oa & Ob)))
    autos = [tuple(p) for p in st['autos']]
    cross = lambda G: G[0] // 4 != G[1] // 4
    im = lambda p, G: tuple(sorted((p[G[0]], p[G[1]])))
    for r in rows:
        mem = {tuple(sorted((im(p, r['Ga']), im(p, r['Gb'])))) for p in autos}
        r['two_crossing_members'] = sum(cross(A) and cross(B) for A, B in mem)
    J = [r for r in rows if r['joint']]
    inside = lambda G: G[0] // 4 == G[1] // 4 and (G[0] % 4 == 3) != (G[1] % 4 == 3)   # companion with own output
    summ = dict(prep=prep, classes=len(rows), predicted_second_illegal=sum(not r['legal_ab'] for r in rows),
                predicted_classes_with_joint=len(J),
                predicted_configurations_with_joint=sum(r['size'] for r in J),
                predicted_reader_joint=sum(any(k.startswith('six') for k in r['joint']) for r in rows),
                predicted_together_joint=sum(any(k.startswith('together') for k in r['joint']) for r in rows),
                predicted_pay_joint=sum(any(k.startswith('pair') for k in r['joint']) for r in rows),
                classes_with_a_two_crossing_member=sum(bool(r['two_crossing_members']) for r in rows),
                predicted_joint_classes_with_a_two_crossing_member=sum(bool(r['two_crossing_members']) for r in J),
                predicted_every_joint_has_an_inside_pair=all(inside(r['Ga']) or inside(r['Gb']) for r in J),
                predicted_joint_removal_classes=sum(r['joint_removal'] for r in rows),
                predicted_joint_classes_with_joint_removal=sum(r['joint_removal'] for r in J))
    (OUT / ('model_predictions_%s.json' % prep)).write_text(json.dumps(dict(summary=summ, rows=rows), indent=1))
    print(json.dumps(summ, indent=1))
    for r in J[:12]:
        print(r['cls'], r['kinds'], r['joint'][:6])


if __name__ == '__main__':
    main(sys.argv[1], dict(S='six', seven='seven', odd='odd')[sys.argv[1]])
