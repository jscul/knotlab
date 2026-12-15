"""Exact independent census. One JSON object per law and successful rank."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb
import sys
from time import perf_counter

from readings import exact_reading, read_table, role_key, signatures, verify_map
from relation import canonical_relation, law_list, named_pairs, project, strides


@dataclass
class Node:
    history: tuple
    groups: tuple
    multiplicity: int


def level_record(width, forbidden, level, states):
    ties = defaultdict(list)
    examples = []
    for number, (code, node) in enumerate(sorted(states.items())):
        shape, truth = code
        answers = read_table(shape,truth)
        profile = signatures(shape,answers)
        ties[profile].append((number,node.groups,answers))
        examples.append({"id":number, "history":node.history, "named_histories":node.multiplicity,
                         "relation_digest":sha256(bytes(shape)+b'|'+truth).hexdigest(),
                         "indexed_profile":[(*p,n) for p,n in sorted(Counter(profile).items())]})
    matches = []
    total_readings = 0
    for bucket in ties.values():
        if len(bucket) == 1:
            total_readings += 1
            continue
        exact = defaultdict(list)
        for i,groups,answers in bucket:
            code, representative = exact_reading(groups,answers)
            for other,prior_groups,prior_answers,prior_rep in exact[code]:
                mapping = {a:b for left,right in zip(prior_rep,representative,strict=True)
                           for a,b in zip(left,right,strict=True)}
                verify_map(prior_groups,prior_answers,groups,answers,mapping)
                matches.append({"relations":[other,i], "bijection":sorted(mapping.items())})
            exact[code].append((i,groups,answers,representative))
        total_readings += len(exact)
    return {"width":width, "forbidden":forbidden, "rank":level, "relation_classes":len(states),
            "reading_classes":total_readings, "named_histories":sum(n.multiplicity for n in states.values()),
            "profile_tied_pairs":sum(comb(len(a),2) for a in ties.values()),
            "matches":matches, "representatives":examples}


def census(width, forbidden, stop):
    first,raw = project(width,forbidden,())
    seed,groups = canonical_relation(first,raw)
    states = {seed:Node((),groups,1)}
    for depth in range(stop+1):
        yield level_record(width,forbidden,depth,states)
        if depth == stop:
            break
        children = {}
        for node in states.values():
            for pair,ways in named_pairs(node.groups):
                history = (*node.history,pair)
                born,raw = project(width,forbidden,history)
                if not any(raw):
                    continue
                code,groups = canonical_relation(born,raw)
                if code not in children:
                    children[code] = Node(history,groups,0)
                children[code].multiplicity += ways * node.multiplicity
        states = children


def small_controls():
    # Direct assignment of EACH shared and exposed name, independent of the weight contraction.
    width, forbidden = 6,(0,2,4,6)
    history = ((1,2),(3,7))
    for f in (forbidden, (3,), (0,3,6), (2,4)):
        cohorts_here,raw = project(width,f,history)
        names = tuple(sorted(n for g in cohorts_here for n in g))
        rules = [tuple(range(1,width+1))]
        for j,pair in enumerate(history):
            start = width+1+j*(width-2)
            rules.append(pair+tuple(range(start,start+width-2)))
        all_names = max(max(t) for t in rules)
        allowed = set()
        full_masks = [sum(1 << (i-1) for i in rule) for rule in rules]
        for w in range(1<<all_names):
            if all((w & mask).bit_count() not in f for mask in full_masks):
                allowed.add(tuple(w>>(i-1)&1 for i in names))
        idx = {n:i for i,n in enumerate(names)}
        q = strides(tuple(map(len,cohorts_here)))
        for word in product((0,1),repeat=len(names)):
            source = sum(step*sum(word[idx[i]] for i in group) for step,group in zip(q,cohorts_here))
            assert bool(raw[source]) == (word not in allowed)

    # A literal common-word search on labelled coordinates tests all three kinds of reading.
    groups = ((1,2),(3,4,5),(6,))
    shape = tuple(map(len,groups))
    raw = bytes((a+b+c)%2 == 0 and 0<b<3 and (a or c)!=0
                for a,b,c in product(*(range(z+1) for z in shape)))
    steps = strides(shape)
    labels = [n for g in groups for n in g]
    cat = {n:j for j,g in enumerate(groups) for n in g}
    all_words = list(product((0,1),repeat=6))
    def allowed_value(bits):
        return raw[sum(steps[cat[n]]*v for n,v in zip(labels,bits))]
    literal = {sum(v<<i for i,v in enumerate(bits)) for bits in all_words if allowed_value(bits)}
    answers = read_table(shape,raw)
    singles = []
    for i,j in combinations(range(6),2):
        mask = 1<<i | 1<<j
        ids = (labels[i],labels[j])
        key = role_key(0,[cat[n] for n in ids])
        assert answers[key] == any(x^mask in literal for x in literal)
        singles.append((mask,ids))
    for (p,ab),(q,cd) in combinations(singles,2):
        common = set(ab).intersection(cd)
        if common:
            u, = common
            order = (u,*(set(ab+cd)-common))
            key = role_key(1,[cat[n] for n in order])
        else:
            key = role_key(2,[cat[n] for n in ab+cd])
        assert answers[key] == any(x^p in literal and x^q in literal and x^p^q not in literal for x in literal)
    # Separate and reverse the group labels before any matching. This erases the supplied grouping.
    reversed_names = list(reversed(labels))
    single_groups = tuple((n,) for n in reversed_names)
    single_raw = bytes(allowed_value(tuple(reversed(b))) for b in all_words)
    ca,_ = canonical_relation(groups,raw)
    cb,_ = canonical_relation(single_groups,single_raw)
    assert ca==cb
    x,xa = exact_reading(groups,answers)
    individual = read_table((1,)*6,single_raw)
    assert signatures(shape,answers) == signatures((1,)*6,individual)
    y,ya = exact_reading(single_groups,individual)
    assert x==y
    verify_map(groups,answers,single_groups,individual,
               {a:b for g,h in zip(xa,ya) for a,b in zip(g,h)})
    changed = bytearray(single_raw)
    changed[0] ^= 1
    assert canonical_relation(single_groups,bytes(changed))[0] != ca
    corrupted = dict(individual)
    corrupted[(0,0,1)] = not corrupted[(0,0,1)]
    assert exact_reading(single_groups,corrupted)[0] != x
    # Equal incidence profiles alone do not decide a match. Give the exact fallback a known tie.
    graphs = []
    for links in [[(i,(i+1)%6) for i in range(6)],
                  [*combinations(range(3),2),*combinations(range(3,6),2)]]:
        graph = dict.fromkeys(individual,False)
        for i,j in links:
            graph[role_key(0,(i,j))] = True
        graphs.append((signatures((1,)*6,graph),exact_reading(single_groups,graph)[0]))
    assert graphs[0][0] == graphs[1][0] and graphs[0][1] != graphs[1][1]

    # A real reading collision out of scope, and a marked fork from a unique anonymous opening.
    results = []
    for f in ((0,2,4),(1,3)):
        open_groups,raw_parity = project(4,f,())
        relation,_ = canonical_relation(open_groups,raw_parity)
        readings = read_table((4,),raw_parity)
        results.append((relation,exact_reading(open_groups,readings)[0]))
    assert results[0][0]!=results[1][0] and results[0][1]==results[1][1]
    path = ((1,2),)
    g,h = project(8,(0,2,6,8),path)
    qr = read_table(tuple(map(len,g)),h)
    assert exact_reading(g,qr)[0][0] == (12,)
    separate = []
    for pair in [(3,4),(3,9)]:
        g,h = project(8,(0,2,6,8),path+(pair,))
        assert any(h)
        separate.append(canonical_relation(g,h)[0])
    assert separate[0] != separate[1]
    print('Direct physical truth assignments, all 120 labelled pair and pair-pair entries,'
          ' restored and corrupted recodings, equal-profile rejection, parity aliases'
          ' and one marked fork passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--depth',type=int,choices=range(5),default=3)
    parser.add_argument('--width',type=int,choices=(4,6,8,10))
    parser.add_argument('--forbidden',help='one increasing comma-separated list')
    parser.add_argument('--controls',action='store_true')
    args = parser.parse_args()
    if args.controls:
        small_controls()
        sys.exit(0)
    laws = list(law_list())
    assert Counter(r for r,_ in laws) == {4:4,6:7,8:12,10:20}
    if args.width:
        laws = [(r,f) for r,f in laws if r==args.width]
    if args.forbidden:
        wanted = tuple(map(int,args.forbidden.split(',')))
        laws = [(r,f) for r,f in laws if f==wanted]
    assert laws
    for width, forbidden in laws:
        start = perf_counter()
        for record in census(width,forbidden,args.depth):
            print(json.dumps(record,separators=(',',':')),flush=True)
        print(width,forbidden,'seconds',round(perf_counter()-start,4),file=sys.stderr,flush=True)
