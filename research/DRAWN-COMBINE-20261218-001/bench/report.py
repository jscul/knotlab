"""DRAWN-COMBINE-20261218-001: print the numbers the finding quotes, from the output files only."""
from pathlib import Path
import json

OUT = Path(__file__).resolve().parent / 'out'
ISS, KIN = 'UPQR', ('A5', 'B5', 'C', 'D')


def gname(g):
    return ISS[g // 4] + KIN[g % 4]


def pair(G):
    return gname(G[0]) + '-' + gname(G[1])


def main():
    s = json.loads((OUT / 'search.json').read_text())
    print(json.dumps(s['summary'], indent=1))
    for r in s['rows']:
        if not r['joint']:
            continue
        six = sorted({j[1] for j in r['joint'] if j[0] == 'six'})
        tog = [j[1] for j in r['joint'] if j[0] == 'together']
        pays = r['joint_pay_group_pairs']
        print('class %d (%d configurations): %s then %s; a=%s b=%s' % (r['class'], r['class_size'], pair(r['Ga']),
                                                                     pair(r['Gb']), r['a'], r['b']))
        print('   readers lost jointly:', [gname(int(x)) for x in six], '| sets in turn:', len(tog),
              '| single payments:', sum(j[0] == 'pay' for j in r['joint']), 'in group pairs',
              [pair(p) for p in pays])
        print('   lists a, b, ab:', r['lists'], '| parts a, b, ab:', r['parts'])
        print('   prices a, b, b after a, a after b:', r['price_a'], r['price_b'], r['price_b_after_a'],
              r['price_a_after_b'], '| model joint:', bool(r['model_joint']), '| members', r['members'],
              'two-crossing members', r['crossing_members'])
    for f in ('readers.json', 'chance.json', 'control.json', 'parts.json', 'within.json'):
        p = OUT / f
        if not p.exists():
            print(f, 'not present')
            continue
        d = json.loads(p.read_text())
        print(f, json.dumps({k: v for k, v in d.items() if k not in ('rows', 'every')}, indent=1)[:1500])


if __name__ == '__main__':
    main()
