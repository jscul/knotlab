"""Enumerate every paid order of the frozen marked rows, with designated core births."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
import json

from inherited import Language, Patch, opposite, reading, side, tri


ABC = 'ABC'
CORE = frozenset((ABC,'ACD','BCE'))
NINE = frozenset('ABC ACD ADG BCE CDF DFH DGI DHI HIJ'.split())
SUFFIX = ('BEK','CEL','CFL')
MIRROR = str.maketrans('ABDE','BAED')


def rev(value):
    return ''.join(sorted(value.translate(MIRROR)))


def make_points(rows):
    points = {'A':(0,0),'B':(1,0),'C':(1,1)}
    known = {ABC}
    while known != set(rows):
        ready = [(a,b) for a in sorted(known) for b in sorted(set(rows)-known)
                 if len(set(a)&set(b))==2]
        assert ready
        a,b = ready[0]
        pair = set(a)&set(b)
        earlier, = set(a)-pair
        target, = set(b)-pair
        pos = opposite(*(points[v] for v in pair), points[earlier])
        assert points.setdefault(target,pos)==pos
        known.add(b)
    assert len(set(points.values()))==len(points)
    return points


class FixedTarget:
    def __init__(self, final, language):
        self.final = tuple(sorted(final))
        self.language = language
        self.points = make_points(final)
        self.names = {p:n for n,p in self.points.items()}

    @cache
    def menu(self, rows):
        present = set(''.join(rows))
        stage = Patch([tri(self.points[v] for v in row) for row in rows],
                      {self.points[v]: v for v in present})
        reading(stage)
        out = []
        for pair in sorted(stage.boundary):
            offer = stage.offer(pair,self.language)
            if not offer:
                continue
            assert not offer['collision']
            pay = ''.join(sorted(self.names[v] for v in pair))
            observed = '+' if offer['kind']=='fresh' else self.names[offer['third_position']]
            physical_name = self.names.get(offer['third_position'],'?')
            new_row = ''.join(sorted(pay+physical_name))
            out.append((pay,observed,new_row))
        return tuple(sorted(out))

    def all_orders(self):
        start = frozenset([ABC])
        counts = {start:Counter({None:1})}
        examples = {(start,None):[]}
        for size in range(1,len(self.final)):
            for old in [rows for rows in counts if len(rows)==size]:
                present = set(''.join(old))
                for pay,third,new_row in self.menu(old):
                    if new_row not in self.final or new_row in old:
                        continue
                    new_name, = set(new_row)-set(pay)
                    assert (third=='+')==(new_name not in present)
                    if (new_name=='D' and third=='+' and new_row!='ACD' or
                        new_name=='E' and third=='+' and new_row!='BCE'):
                        continue
                    if new_row in ('ACD','BCE') and (third!='+' or
                        pay != {'ACD':'AC','BCE':'BC'}[new_row]):
                        continue
                    new = old|{new_row}
                    new_counts = counts.setdefault(new,Counter())
                    for origin,ways in counts[old].items():
                        target_origin = origin
                        if origin is None and new_row in ('ACD','BCE'):
                            target_origin = new_row
                        new_counts[target_origin] += ways
                        examples.setdefault((new,target_origin),examples[old,origin]+[f'{pay}>{new_row}'])
        return counts,examples


def words(rows):
    names = sorted(set(''.join(rows)))
    core = 'ABCDE'
    result = set()
    total = 0
    for state in range(1<<len(names)):
        bit = {v:(state>>i)&1 for i,v in enumerate(names)}
        if all(len({bit[v] for v in row})>1 for row in rows):
            total += 1
            result.add(''.join(str(bit[v]) for v in core))
    return total, sorted(result)


def audit(nine, suffix, language):
    full = nine|set(suffix)
    target = FixedTarget(full,language)
    counts, examples = target.all_orders()
    rows = nine
    core_words = words(CORE)[1]
    result = []
    for i in range(4):
        menu = target.menu(rows)
        w, sub = words(rows)
        assert sub==core_words
        initial = next(iter(counts[nine]))
        assert set(counts[rows]) == ({initial} if i<3 else {'ACD','BCE'})
        if i<3:
            assert len(menu)==1 and menu[0][-1]==suffix[i]
        result.append({'roster':sorted(rows), 'all_actual_offers':menu,
                       'paid_histories_by_first_core':counts[rows],
                       'actual_paid_examples':{key:examples[rows,key] for key in counts[rows]},
                       'binary_states':w,'projected_ABCDE':sub})
        if i<3:
            rows = rows|{suffix[i]}
    controls = []
    unmarked = FixedTarget(CORE|set(suffix[:2]),language)
    available = CORE
    for i in range(3):
        menu = unmarked.menu(available)
        controls.append({'roster':sorted(available),'unmarked_actual_offers':menu})
        if i<2:
            assert any(row==suffix[i] and third=='+' for p,third,row in menu)
            available = available|{suffix[i]}
    removed = {old:sorted(counts.get(nine-{old},{})) for old in sorted(nine-CORE)}
    assert all(not value for value in removed.values())
    return {'stages':result,'single_old_mark_removals_possible_histories':removed,
            'entire_mark_removed_then_same_paid_suffix':controls}


def main():
    language = Language(full=True)
    f = audit(NINE,SUFFIX,language)
    r = audit(frozenset(map(rev,NINE)),tuple(map(rev,SUFFIX)),language)
    for forward,reverse in zip(f['stages'],r['stages']):
        assert list(sorted(map(rev,forward['roster']))) == reverse['roster']
        for holder,comparison,receiver in ((forward,reverse,[]),(reverse,forward,[])):
            side_rows = holder['roster']
            old = comparison['roster']
            for p,t,row in holder['all_actual_offers']:
                receiver.append({'payer':p, 'actual_holder_count':sum(set(p)<=set(k) for k in side_rows),
                                  'opposite_holder_count':sum(set(p)<=set(k) for k in old),
                                  'same_paid_action_available':any(q==p and z==t for q,z,_ in comparison['all_actual_offers'])})
            holder['matched_receiver_controls'] = receiver
    print(json.dumps({'complete_donors':len(language.keys),'forward':f,'reverse':r},indent=2))


if __name__ == '__main__':
    main()
