"""Whole named comparison, quotient only by zero classes. Test all matching maps."""
from collections import Counter, defaultdict
from itertools import combinations_with_replacement,combinations
from trees import measure,legal,HALF

def val(data,i,j):
    return data[i,j] if i<=j else data[j,i]


def compress(state,values,extended=False):
    sizes = state[0]
    groups = []
    for i,s in enumerate(sizes):
        if s==0:
            continue
        for group in groups:
            if val(values,i,group[0])[0][0]==0:
                group.append(i)
                break
        else:
            groups.append([i])
    count = tuple(sum(sizes[a] for a in g) for g in groups)
    labs = {}
    for i,j in combinations_with_replacement(range(len(groups)),2):
        if i==j and count[i]==1:
            labs[i,j]=()
            continue
        colors = {val(values,a,b)[:3 if extended else 2] for a in groups[i] for b in groups[j]
                  if a!=b or sizes[a]>1}
        assert len(colors)==1
        labs[i,j]=colors.pop()
    return groups,(count,labs)


def row_keys(table):
    count,labs = table
    n = len(count)
    bases = [(v,labs[i,i]) for i,v in enumerate(count)]
    return [(bases[i],tuple(sorted((bases[j],val(labs,i,j)) for j in range(n) if j!=i)))
            for i in range(n)]


def maps(s,t,fixed=()):
    # Exact maps of classes. Equal multiplicities, both internal and between-class counts.
    keys = row_keys(s)
    dest = row_keys(t)
    if sorted(keys)!=sorted(dest):
        return
    n = len(keys)
    options = [[j for j in range(n) if keys[i]==dest[j]] for i in range(n)]
    for i,j in fixed:
        if j not in options[i]:
            return
        options[i] = [j]
    order = sorted(range(n),key=lambda i:len(options[i]))
    done = {}
    seen = set()
    def visit(k):
        if k==n:
            yield tuple(done[i] for i in range(n))
            return
        i = order[k]
        for j in options[i]:
            if j in seen:
                continue
            if all(val(s[1],i,p)==val(t[1],j,q) for p,q in done.items()):
                done[i] = j
                seen.add(j)
                yield from visit(k+1)
                del done[i]
                seen.remove(j)
    yield from visit(0)


def actor(state,groups,pair):
    # Select representatives inside the two classes.
    a,b = pair
    i = groups[a][0]
    j = groups[b][1 if a==b and state[0][i]==1 else 0]
    return min(i,j),max(i,j)


def successor(state,groups,pair,child,values):
    # Ordered output classes use old indices and a last, protected index for fresh letters.
    # Old classes can shrink or vanish. Surviving letters within each remain interchangeable.
    sizes = child[0]
    parts = [[t for t in g if sizes[t]] for g in groups]+[[len(state[0])]]
    out = {}
    for i,j in combinations_with_replacement(range(len(parts)),2):
        g,f = parts[i],parts[j]
        if not g or not f or i==j and sum(sizes[x] for x in g)<2:
            continue
        choices = {val(values,x,y)[:2] for x in g for y in f if x!=y or sizes[x]>1}
        assert len(choices)==1
        out[i,j] = choices.pop()
    return out


def compare_updates(a,b,mapping):
    mapping = mapping+(len(mapping),)
    assert len(a)==len(b)
    for (i,j),label in a.items():
        other = val(b,mapping[i],mapping[j])
        if label!=other:
            return i,j,label,other
    return None
