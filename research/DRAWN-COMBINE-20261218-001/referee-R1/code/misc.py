"""Referee R1: two small controls.
(1) Exterior control at S: a payment in an exterior part (one pair in each exterior part size) leaves
    the descendant factor the same diagram node, alone and after the payment (538, 555) inside it.
(2) wT: whether its table on the 88 is every mixed word of its parity vectors (the finding: it is not).
    misc.py   -> ../out/misc.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402
import joint  # noqa: E402

law = core.law
OUT = Path(__file__).resolve().parent.parent / 'out'


def main():
    st = joint.setup('S')
    h, F, first, desc = st['h'], st['F'], st['first'], st['desc']
    fm = law.menu(F)
    adj = law.menu(h)[0]
    parts = {}
    for x in st['ext']:
        part = frozenset([x] + list(law.positions(adj[x])))
        parts.setdefault(len(part), part)
    res = dict(exterior_part_sizes=sorted(parts))
    rows = []
    groups = st['groups']
    Fa_in = law.pay(F, 538, 555, first)
    blocks_a = joint.blocks_after(groups, {538, 555}, [list(range(first, first + 6))])
    Pa = core.projection2(Fa_in, blocks_a)
    ma = law.menu(Fa_in)
    for size, part in sorted(parts.items()):
        x, y = sorted(part)[:2]
        he = law.pay(h, x, y, first)                       # exterior payment, issues first..first+5
        me = law.menu(he)
        Pe = core.projection2(he, groups)                  # other names summed over
        dmask = sum(1 << z for z in desc)
        same_menu = all((me[0][z] & dmask) == fm[0][z] for z in desc)
        hea = law.pay(he, 538, 555, first + 6)             # then the inside payment, issues first+6..
        blocks_e = joint.blocks_after(groups, {538, 555}, [list(range(first + 6, first + 12))])
        Pea = core.projection2(hea, blocks_e)
        mea = law.menu(hea)
        da = [z for z in desc if z not in (538, 555)]
        dmask2 = sum(1 << z for z in da)
        shift = {z: z for z in da}
        same_menu2 = all(bool(mea[0][u] >> v & 1) == bool(ma[0][u] >> v & 1) for u in da for v in da if u < v)
        rows.append(dict(part_size=size, pair=[x, y], projection_on_groups_unchanged=(Pe == st['V']),
                         menu_on_the_88_unchanged=same_menu,
                         after_inside_payment_same_projection=(Pea == Pa),
                         after_inside_payment_same_menu_on_common=same_menu2))
    res['exterior_control'] = rows
    w = joint.setup('wT')
    res['wT_every_mixed_word'] = core.every_mixed_word(w['F'], w['groups'], w['V'])
    res['wT_vectors'] = len(w['V'])
    (OUT / 'misc.json').write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
