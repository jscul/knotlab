"""Test both laws on the named marks; enumerate complete target-row chronologies from ABC."""

from collections import Counter
from fractions import Fraction
from functools import cache
import json

from physical_menu import Physical, Table


NINE=frozenset('ABC ACD ADG BCE CDF DFH DGI DHI HIJ'.split())
MIRROR=str.maketrans('ABDE','BAED')
def mirror(row):return ''.join(sorted(row.translate(MIRROR)))
def encode(row):return tuple(sorted(ord(v)-65 for v in row))
def decode(ids):return ''.join(chr(i+65) for i in sorted(ids))


class Reader:
    def __init__(self,table,augmented):
        self.table=table;self.augmented=augmented

    @cache
    def options(self,rows):
        board=Physical(tuple(map(encode,rows)));paid,_=board.offers(self.table)
        return [(decode(p),'+' if z==-1 else chr(z+65)) for p,z,t in paid
                if self.augmented or any(board.counts[v]!=3 for v in p)]

    def all_reaching(self,target):
        def entries(s):
            names=set(''.join(s))
            for p,z in self.options(s):
                for dst in target-s:
                    if set(p)<=set(dst):
                        t,=set(dst)-set(p)
                        if (z=='+' and t not in names) or z==t:
                            yield p,z,t,dst

        states={frozenset(['ABC']):Counter({(None,True):1})}
        example={}
        start=next(iter(states));example[start,None,True]=[]
        for size in range(1,len(target)):
            ready=[s for s in states if len(s)==size]
            for s in ready:
                for p,z,new,dst in entries(s):
                    nexts=s|{dst}
                    valid=True
                    if dst in ('ACD','BCE'):
                        valid=z=='+' and p=={'ACD':'AC','BCE':'BC'}[dst]
                    elif z=='+' and new in 'DE':
                        valid=False
                    for (origin,strict),n in states[s].items():
                        label=(origin or (dst if dst in ('ACD','BCE') else None))
                        key=label,strict and valid
                        states.setdefault(nexts,Counter())[key]+=n
                        example.setdefault((nexts,*key),[*example[s,origin,strict],f'{p}>{dst}'])
        found=states.get(target,{})
        return ({k[0]:v for k,v in found.items() if k[1]},
                {name:sum(v for (k,strict),v in found.items() if k==name) for name,strict in found},
                {k[0]:example[target,*k] for k in found if k[1]})


def projection(rows):
    names=sorted(set(''.join(rows)));offset={v:i for i,v in enumerate(names)};scale=range(1<<len(names))
    mask=[sum(1<<offset[v] for v in row) for row in rows]
    kept=[v for v in names if v>'E']; words=set()
    for s in scale:
        if all(s&m not in (0,m) for m in mask): words.add(tuple((s>>offset[v])&1 for v in kept))
    return words


def test(table,augmented):
    tool=Reader(table,augmented)
    pending=[(NINE,[])];result=[]
    while pending:
        curr,path=pending.pop(0);opp=frozenset(map(mirror,curr))
        orders,written,examples=tool.all_reaching(curr)
        rev_orders,rev_written,rev_examples=tool.all_reaching(opp)
        assert {mirror(n):v for n,v in orders.items()}==rev_orders
        assert {mirror(n):v for n,v in written.items()}==rev_written
        menu=tool.options(curr);other=tool.options(opp)
        assert {(mirror(p),'+' if z=='+' else mirror(z)) for p,z in menu}==set(other)
        assert projection(curr)==projection(opp)
        rows=tuple(sorted(curr));spread={p:sum(set(p)<=set(row) for row in rows) for p in ('AC','BC','AD','BE')}
        controls=[];fresh=chr(ord(max(''.join(curr)))+1)
        for p,z in menu:
            new=''.join(sorted(p+(fresh if z=='+' else z)))
            rep={'payer':p,'third':z,'incidence_in_other':sum(set(p)<=set(k) for k in opp),
                 'same_paid_action_in_other':(p,z) in other,'payer_or_old_third_outside_ABCDE':
                     any(v>'E' for v in p) or (z!='+' and z>'E'),
                 'born':new}
            controls.append(rep)
            if len(orders)==1: pending.append((curr|{new},[*path,f'{p}>{new}']))
        if len(orders)>1:grade='opposite actual past exists; all futures couple'
        elif not menu:grade='still protected, empty complete menu'
        else:grade='protected, has recorded paid choices'
        result.append({'knots':len(curr),'from_nine':path,'roster':rows,'strict_source_order':orders,
                       'written_order_only':written,'strict_witnesses':examples,'old_pair_counts':spread,
                       'literal_menu_and_aligned_receivers':controls,
                       'outside_five_projected_words':len(projection(curr)),
                       'same_complete_outside_five_projection_on_mirror':True,'grade':grade})
    return result


if __name__=='__main__':
    table=Table()
    print(json.dumps({'original':test(table,False),'augmented':test(table,True)},indent=2))
