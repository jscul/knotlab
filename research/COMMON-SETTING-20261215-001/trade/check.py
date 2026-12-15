"""Test two disjoint exchanges on the projected missing function of each physical tape."""
import argparse
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter

PREVIOUS = Path(__file__).resolve().parents[2] / "ORDER-EXCHANGE-20261215-001" / "audit"
sys.path.insert(0, str(PREVIOUS))
from trade_words import inputs, negate, replay, restrict, variables


def toggle(word, places):
    return tuple(bit ^ (i in places) for i, bit in enumerate(word))


def query(d, h, labels, exchanges):
    rows = {bits: restrict(d, h, dict(zip(labels, bits, strict=True)))
            for bits in product((0, 1), repeat=4)}
    exists = dict(p_works=False, p_loses=False, q_works=False, q_loses=False,
                  common_separate=False, common_joint=False, interference=False)
    for bits, row in rows.items():
        unequal_p, unequal_q = bits[0] != bits[2], bits[1] != bits[3]
        p = rows[toggle(bits, (0, 2))]
        q = rows[toggle(bits, (1, 3))]
        if not exchanges or unequal_p:
            exists['p_works'] |= bool(d.op(row, p))
            exists['p_loses'] |= bool(d.op(row, negate(d, p)))
        if not exchanges or unequal_q:
            exists['q_works'] |= bool(d.op(row, q))
            exists['q_loses'] |= bool(d.op(row, negate(d, q)))
        if exchanges and not (unequal_p and unequal_q):
            continue
        common = d.op(d.op(row, p), q)
        both = rows[toggle(bits, (0, 1, 2, 3))]
        exists['common_separate'] |= bool(common)
        exists['common_joint'] |= bool(d.op(common, both))
        exists['interference'] |= bool(d.op(common, negate(d, both)))
    return exists


def explicit_word(tape):
    word = {}
    def put(names, bits):
        assert len(bits) == len(names) and not any(n in word for n in names)
        word.update(zip(names, bits))
    groups = tape['groups']
    for pair in groups['high']:
        put(pair['free'], (0,1))
    put(groups['left']['terminal']['names'], (1,0))
    for side in ('left','right'):
        for i,g in enumerate(groups[side]['balanced']['mixed']):
            if len(g) == 3:
                put(g, (0,0,1) if i == 0 else (0,1,1))
            else:
                put(g, (1,0,0,0,0) if i == 0 else (1,1,0,0,0))
    for row, child in enumerate(groups['right']['terminal']['children']):
        for col, six in enumerate(child['children']):
            odd = row > 0 and col == 0
            put(six['names'], (1,0,0,0,0,0) if odd else (1,1,0,0,0,0))
    return word


def check(high):
    data = inputs(high)
    a = data['A']['groups']
    original = [a['left']['terminal']['names'][0], a['left']['balanced']['mixed'][0][0],
                *a['high'][0]['free']]
    mapping = {int(k):v for k,v in data['correspondence'].items()}
    r = Fraction(128761, 79440)
    denominator = 3 + 2*r + high*(3+r)
    output = {}
    for side in ('A','B'):
        labels = original if side == 'A' else [mapping[n] for n in original]
        d, h, info = replay(data[side])
        result = {}
        for kind in ('unequal_exchanges','double_flips'):
            flags = query(d,h,labels,kind == 'unequal_exchanges')
            assert all(flags[k] for k in ('p_works','p_loses','q_works','q_loses','common_separate'))
            assert (flags['common_joint'], flags['interference']) == (side == 'B',side == 'A')
            result[kind] = flags
        base = explicit_word(data[side])
        assert set(base) == set(variables(d,h))
        a0,x0,u,v = labels
        assert base[a0]!=base[u] and base[x0]!=base[v]
        pattern = []
        for changes in ([],[a0,u],[x0,v],[a0,u,x0,v]):
            settings = {n:bit ^ (n in changes) for n,bit in base.items()}
            pattern.append(restrict(d,h,settings))
        assert pattern == [1,1,1,int(side == 'B')]
        n = len(base)
        mass = int(d.size(h) * (1<<n))
        loss = Fraction(d.exchange(h,a0,x0,n),mass)
        success = Fraction(2,3)*2*(1+high+(r if side=='A' else 0))/denominator
        assert loss == (1-success)/2
        result.update(labels=labels, common_word_four_rows=pattern,
                      loss_on_a_x=str(loss), physical_joins=info['direct_joins_and_projections_checked'])
        output[side] = result
        d.clear()
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('high', type=int, nargs='?', choices=(20,21), default=20)
    args = parser.parse_args()
    if args.pilot:
        start = perf_counter()
        tape = inputs(20)['A']
        d,h,info = replay(tape,prefix=40)
        labels = variables(d,h)[:4]
        query(d,h,labels,True)
        query(d,h,labels,False)
        print('40 physical joins, two four-place queries, seconds', round(perf_counter()-start,4))
    else:
        print(json.dumps(check(args.high),indent=2))
