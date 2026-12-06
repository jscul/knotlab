"""Read actual ternary incidences. Report each paying pair and its written knot."""

from collections import Counter, defaultdict, deque
from gzip import open as gzopen
from itertools import combinations
from pathlib import Path
from struct import iter_unpack
import json


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
DICTIONARY = RESEARCH/'GROWN-ORDER-20261206-001/language/active_language.json.gz'


def side(a,b):
    return (a,b) if a<b else (b,a)


def order_faces(rows, first, a, b, holders):
    """Number real names by crossing shared pairs in increasing already assigned labels."""
    third, = set(first)-{a,b}
    labels = {a:0,b:1,third:2}
    seen={first}; todo=deque([first])
    while todo:
        current=todo.popleft()
        edges=sorted(combinations(current,2),key=lambda p:side(*(labels[v] for v in p)))
        for edge in edges:
            for other in holders[side(*edge)]:
                if other in seen: continue
                far,=set(other)-set(edge)
                if far not in labels: labels[far]=len(labels)
                seen.add(other);todo.append(other)
    if len(seen)!=len(rows): return None
    code=tuple(sorted(tuple(sorted(labels[v] for v in r)) for r in rows))
    return code,labels


def owners(rows):
    result=defaultdict(list)
    for r in rows:
        for p in combinations(r,2):
            result[p].append(r)
    return result


def rooted(rows,payer):
    held=owners(rows)
    containing,=held[payer]
    found=[order_faces(rows,containing,a,b,held) for a,b in (payer,payer[::-1])]
    if found[0] is None:
        assert found[1] is None
        return None,[]
    best=min(x[0] for x in found)
    return best,[labels for value,labels in found if value==best]


def canonical(rows):
    held=owners(rows); choices=[]
    for r in rows:
        for p in combinations(r,2):
            if len(held[p])!=1: continue
            for a,b in (p,p[::-1]):
                cost=order_faces(rows,r,a,b,held)
                assert cost, 'The whole grown roster must be connected across paid pairs.'
                choices.append(cost[0])
    if not choices: # A fully closed finite roster still has a canonical flag.
        for r in rows:
            for a in r:
                for b in r:
                    if a!=b: choices.append(order_faces(rows,r,a,b,held)[0])
    return min(choices)


class Table:
    def __init__(self):
        with gzopen(DICTIONARY,'rt') as file:
            donor=json.load(file)['allowed_third_images']
        self.rules={}; self.shapes=set()
        for encoded,reference in donor.items():
            ns=tuple(i for i, in iter_unpack('>H',bytes.fromhex(encoded)))
            rows=tuple(tuple(ns[i:i+3]) for i in range(1,len(ns),3))
            key, maps=rooted(rows,(0,1))
            assert key is not None # any disconnected induced candidate cannot match any of the 461.
            v,=reference
            image,=set(-1 if v==-1 else m[v] for m in maps)
            self.rules[key]=image
            self.shapes.add((ns[0],len(rows),tuple(sorted(sum(k in r for r in rows) for k in [0,1]))))
        assert len(self.rules)==len(donor)==461


class Physical:
    def __init__(self,rows):
        self.rows=tuple(sorted(tuple(sorted(r)) for r in rows))
        self.held=owners(self.rows)
        self.counts=Counter(v for r in self.rows for v in r)
        self.next=max(self.counts)+1
        self.neighbors=defaultdict(set)
        for a,b in self.held:
            self.neighbors[a].add(b);self.neighbors[b].add(a)
        self.singles=tuple(sorted(p for p,holders in self.held.items() if len(holders)==1))

    def view(self,payer):
        known=set(payer); frontier=set(payer)
        for depth in range(10):
            nexts=set().union(*(self.neighbors[v] for v in frontier))-known
            if not nexts: break
            known.update(nexts);frontier=nexts
        return known,tuple(r for r in self.rows if all(v in known for v in r))

    def link(self,v,extra=None):
        links=defaultdict(set)
        for r in (*self.rows, *((extra,) if extra else ())):
            if v not in r: continue
            a,b=(u for u in r if u!=v)
            if b in links[a]: return False
            links[a].add(b);links[b].add(a)
        if not links or max(map(len,links.values()))>2: return False
        seen=set(); pending=[next(iter(links))]
        while pending:
            u=pending.pop()
            if u in seen: continue
            seen.add(u);pending.extend(links[u]-seen)
        if len(seen)!=len(links): return False
        ends=sum(len(s)==1 for s in links.values())
        k=sum(map(len,links.values()))//2
        return (ends==2 and k<6) or (ends==0 and k==6)

    def local_ok(self,pr,p):
        if pr in self.rows or len(set(pr))!=3 or not set(p)<=set(pr): return False
        if any(len(self.held.get(k,()))>=2 for k in combinations(pr,2)): return False
        return all(self.link(v,pr) for v in pr)

    def colour_certificate(self):
        first=self.rows[0]
        cols=dict(zip(first,range(3)));seen={first};todo=[first]
        while todo:
            r=todo.pop()
            for a,b in combinations(r,2):
                for other in self.held[a,b]:
                    if other in seen: continue
                    z,=set(other)-{a,b}
                    if cols.setdefault(z,3-cols[a]-cols[b])!=3-cols[a]-cols[b]: return None
                    seen.add(other);todo.append(other)
        if len(seen)!=len(self.rows) or any(len({cols[v] for v in r})!=3 for r in self.rows):
            return None
        return cols

    def faithful(self):
        cols=self.colour_certificate()
        existing=set(self.rows)
        if cols is not None:
            unproved={(a,b,c) for a,b in self.held for c in self.neighbors[a]&self.neighbors[b]
                      if c>b and (a,b,c) not in existing}
            if not unproved: return True
        else:
            unproved=set(combinations(sorted(self.counts),3))
        # Colour/flag is sufficient. A missing certificate triggers direct signed checks.
        from pysat.solvers import Solver
        clauses=[]
        for a,b,c in self.rows:
            clauses.extend(([a+1,b+1,c+1],[-a-1,-b-1,-c-1]))
        with Solver(name='g4',bootstrap_with=clauses) as solver:
            for row in unproved:
                for mask in ((0,) if cols is not None else range(4)):
                    if mask==0 and row in existing: continue
                    pins=[v+1 if mask>>i&1 else -v-1 for i,v in enumerate(row)]
                    if not solver.solve(assumptions=pins): return False
        return True

    def offers(self,table, audit=False):
        offers=[]; scans=[]
        for p in self.singles:
            counts=tuple(sorted(self.counts[v] for v in p))
            active=None; why='no old donor'
            if counts==(3,3):
                active=-1;why='new fresh'
            else:
                names,rs=self.view(p)
                if (len(names),len(rs),counts) in table.shapes:
                    root, maps=rooted(rs,p)
                    if root in table.rules:
                        source=table.rules[root]
                        active,=set(-1 if source==-1 else next(v for v,i in m.items() if i==source) for m in maps)
                        why='old donor'
            if active is not None:
                t=tuple(sorted((*p,self.next if active==-1 else active)))
                if not self.local_ok(t,p): why='physical links reject'
                elif not Physical((*self.rows,t)).faithful(): why='signed words reject'
                else: offers.append((p,active,t))
            if audit: scans.append((p,counts,why))
        return offers,scans
