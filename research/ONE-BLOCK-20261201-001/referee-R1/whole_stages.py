"""Compare the complete patterns carrying the registered-rule sign up to renaming."""
from collections import Counter, defaultdict
import argparse
import gzip
import json
from pathlib import Path
from time import perf_counter

import networkx as nx

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'


def incidence(stage):
    g = nx.Graph()
    for i, law in enumerate(stage):
        law_name = ('law',i)
        g.add_node(law_name, role='law')
        for x in law:
            g.add_node(x,role='distinction')
            g.add_edge(x,law_name)
    return g


def classify(stages):
    # Necessary invariant first, then exact comparison within each matching bucket.
    classes = defaultdict(list)
    attempts = 0
    for i, stage in stages:
        g = incidence(stage)
        histogram = tuple(sorted(Counter((g.nodes[n]['role'], g.degree[n]) for n in g).items()))
        choices = classes[histogram]
        for previous, members in choices:
            attempts += 1
            if nx.is_isomorphic(g,previous,node_match=lambda a,b:a['role']==b['role']):
                members.append(i)
                break
        else:
            choices.append((g,[i]))
    return dict(unlabelled_classes=[ids for value in classes.values() for _,ids in value],
                equal_degree_histogram_comparisons=attempts)


def run(pilot,full):
    begin = perf_counter()
    sign = defaultdict(set)
    if full:
        with gzip.open(HERE/'recount_triples.jsonl.gz','rt') as stream:
            for line in stream:
                d=json.loads(line)
                if d['form']=='MN' and d['sign_pairs']>0:
                    sign[d['round']].add(d['start'])
    else:
        for d in json.loads((OUT/'screen_seeded.json').read_text()):
            form, i, r = d['key']
            if form=='MN':
                sign[r].add(i)
    stages=defaultdict(list)
    with gzip.open(OUT/'later_stages.jsonl.gz','rt') as stream:
        for line in stream:
            d=json.loads(line)
            if d['form']=='MN' and d['start'] in sign[d['round']]:
                stages[d['round']].append((d['start'],d['stage']))
    result={}
    for r, rows in sorted(stages.items()):
        if pilot and r!=8:
            continue
        result[r]=classify(rows)
    return dict(from_full_inventory=full, round_classes=result, seconds=round(perf_counter()-begin,3))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--full-inventory',action='store_true')
    args=p.parse_args()
    ans=run(args.pilot,args.full_inventory)
    name='whole_stages'+('_pilot' if args.pilot else '')+'.json'
    (HERE/name).write_text(json.dumps(ans,indent=2)+'\n')
    print([(r,len(v['unlabelled_classes'])) for r,v in ans['round_classes'].items()],ans['seconds'])
