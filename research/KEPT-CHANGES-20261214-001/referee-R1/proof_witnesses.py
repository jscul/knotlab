"""Prepare three named seed histories and check the decisive cuts."""
from itertools import combinations
from pathlib import Path
import json
from law import State

HERE = Path(__file__).resolve().parent


class History:
    def __init__(self):
        self.rows = []
        self.stock = [tuple(range(3,9)), self.pay(1,2)]

    def pay(self, x, y):
        first = 9 + 6*len(self.rows)
        fresh = tuple(range(first,first+6))
        self.rows.append((x,y,*fresh))
        return fresh

    def shorten(self, a, b, times):
        return [self.pay(x,y) for x,y in zip(a[:times],b[:times])]

    def four_stock(self):
        a,b = self.stock
        extra = self.shorten(a,b,3)
        self.pay(a[3],a[4])
        self.pay(b[3],b[4])
        self.stock = extra + [self.pay(a[-1],b[-1])]

    def filter(self, group):
        i = self.pay(group[0],group[1])
        j = self.pay(group[2],group[3])
        self.pay(i[0],j[0])
        if len(group)==6:
            self.pay(group[4],i[1])


def prepare(kind):
    h = History()
    if kind != "two_triples":
        h.four_stock()
    a,b = h.stock[:2]
    extras = h.shorten(a,b,3)
    t,side = a[3:],b[3:]
    if kind == "use_up":
        c,d = h.stock[2:]
        extras.extend(h.shorten(c,d,3))
        for v in (side,c[3:],d[3:]):
            h.pay(*v[:2])
        single = [side[-1],c[-1],d[-1]]
        groups = [t]
    elif kind == "extra_division":
        c,d = h.stock[2:]
        extras.extend(h.shorten(c,d,2))
        extras.append(d[2:])
        h.pay(*side[:2])
        single = [side[-1]]
        groups = [t,c[2:]]
    else:
        single = []
        groups = [t,side]
    for e in extras:
        h.filter(e)
    pre = sorted([x for g in groups for x in g]+single)
    prepared = len(h.rows)
    if kind == "use_up":
        f = h.pay(t[0],single[0])
        k = len(h.rows)
        h.pay(single[1],f[0])
        h.pay(single[2],f[1])
    elif kind == "two_triples":
        h.pay(t[0],side[0])
        k = len(h.rows)
        h.pay(*t[1:])
    else:
        d,e,r,s = groups[1]
        h.pay(d,e)
        h.pay(t[0],r)
        k = len(h.rows)
        h.pay(*t[1:])
    return h,prepared,k,pre,groups


class Words:
    """Small literal missing sets, with named exterior letters."""
    def __init__(self,names,rows):
        self.names=list(names)
        self.rows=set(rows)

    @classmethod
    def prepared(cls,names,groups):
        masks=[sum(1<<names.index(x) for x in g) for g in groups]
        return cls(names,(a for a in range(1<<len(names))
                   if a.bit_count()%2==(1+len(groups))%2
                   and all(a&m not in (0,m) for m in masks)))

    def pay(self,x,y,fresh):
        pos=[i for i,n in enumerate(self.names) if n not in (x,y)]
        ix,iy=self.names.index(x),self.names.index(y)
        rows=set()
        for a in self.rows:
            if not a>>ix&1 and (a^(1<<ix)^(1<<iy)) in self.rows:
                small=sum(((a>>old)&1)<<i for i,old in enumerate(pos))
                want=1^((a>>iy)&1)
                rows.update(small+(u<<len(pos)) for u in range(1,63) if u.bit_count()%2==want)
        return Words([self.names[i] for i in pos]+list(fresh),rows)

    def meets(self,x,y):
        mask=(1<<self.names.index(x))|(1<<self.names.index(y))
        return any((a^mask) in self.rows for a in self.rows)


def check(kind):
    h,prepared,k,pre,groups=prepare(kind)
    state=State.seed()
    cuts=[]
    for i,row in enumerate(h.rows,1):
        x,y,*fresh=row
        if i==prepared+1:
            assert state.part_of(pre[0]).names==set(pre)
            literal=Words.prepared(pre,groups)
        if i==k:
            replay=state.copy()
            alt=literal
        move=state.step(x,y,fresh)
        if i<=prepared:
            continue
        literal=literal.pay(x,y,fresh)
        if i<k:
            continue
        if i==k:
            labels={n:j for j,p in enumerate(move.parts) for n in p.names}
        else:
            assert labels[x]==labels[y]
            labels.update(dict.fromkeys(fresh,labels[x]))
            if x in alt.names and y in alt.names:
                replay.step(x,y,fresh)
                alt=alt.pay(x,y,fresh)
        common=set(literal.names)&set(alt.names)
        pairs=list(combinations(sorted(common),2))
        for a,b in pairs:
            assert state.can_meet(a,b)==literal.meets(a,b)
            assert replay.can_meet(a,b)==alt.meets(a,b)
        direct=sum(labels[a]!=labels[b] and alt.meets(a,b) for a,b in pairs)
        cuts.append(dict(birth=i,direct=direct,actual_words=len(literal.rows),replay_words=len(alt.rows)))
    want={"use_up":[4,2,0],"two_triples":[4,0],"extra_division":[28,12]}
    assert [r["direct"] for r in cuts]==want[kind]
    return dict(prepared_at=prepared,prepared_names=pre,mixed_lists=groups,loss_at=k,cuts=cuts,rows=h.rows)


if __name__=="__main__":
    out={kind:check(kind) for kind in ["use_up","two_triples","extra_division"]}
    (HERE/"proof_witnesses.json").write_text(json.dumps(out,indent=2)+"\n")
