"""Prove an order-independent obstruction by considering the two possible omissions."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import gzip
import json
import time

from check import HERE, ROOT, SCOPE, Oracle, prior_frame, input_upper, written_inside

REF = ROOT/'research'/(SCOPE+'P')/'referee'/'systems.json.gz'


def load(path):
    with gzip.open(path,'rt') as f:
        return json.load(f)


def conflicts(raw, axes):
    together = defaultdict(list)
    for j,row in enumerate(raw,1):
        outside = set(row)-axes
        if len(outside)==1:
            h,=outside
            together[h].append((j, set(row)&axes))
    return [(i,j,h) for h,pairs in together.items()
            for (i,first),(j,second) in combinations(pairs,2)
            if first.isdisjoint(second)]


def fixed_sources(case,raw):
    feeds=sorted({(tuple((*leaf.signed_public,(feed.measured,1),(feed.hidden,0))),feed.payer)
                  for role in (case.left,case.right) for parent in role.past_parents
                  for leaf in parent.leaves for feed in leaf.feeds})
    return [(wrong,pair,[i for i,row in enumerate(raw,1) if set(pair)<=set(row)])
            for wrong,pair in feeds]


def prove(case, board, upper, mode, max_nodes):
    axes=set(case.physical_axes)
    needed=set(case.required_raw_positions)
    arcs=conflicts(board.raw,axes)
    sources=fixed_sources(case,board.raw) if mode=='paid' else []
    used=0
    def visit(omit):
        nonlocal used
        if used>=max_nodes:
            return False,{'stop':'node_budget'}
        used+=1
        coarse=board.first_released(omit,upper)
        if coarse:
            return True,{'coarse':coarse}
        for wrong,pair,donors in sources:
            kept=[i for i in donors if i not in omit]
            if not kept or (len(kept)==1 and kept[0] in needed):
                return True,{'unpayable_pair':pair,'absolute':not kept,'after_cut':kept[0] if kept else None}
            sat=board.model(omit,pins=wrong)
            if sat is not None:
                return True,{'wrong_source':wrong,'state':sat}
        remaining=[(i,j,h) for i,j,h in arcs if i not in omit and j not in omit]
        if not remaining:
            return False,{'stop':'no_remaining_two_knot_certificate'}
        degree=Counter(n for i,j,h in remaining for n in (i,j))
        i,j,h=min(remaining,key=lambda a:(-sum(n in needed for n in a[:2]),-sum(degree[n] for n in a[:2]),a))
        parts=[]
        for remove in (i,j):
            if remove in needed:
                done,sub=True,{'required':remove}
            else:
                done,sub=visit(omit | {remove})
            parts.append(sub)
            if not done:
                return False,{'conflict':[i,j,h],'branches':parts}
        return True,{'conflict':[i,j,h],'branches':parts}
    roots=written_inside(board.raw,axes)
    done,tree=visit(roots)
    return dict(proved=done,visited=used,tree=tree)


def run(count,budget):
    frame=prior_frame()
    board=Oracle(frame.raw)
    upper=input_upper(frame)
    coarse=load(HERE/'all.json.gz')['rows']
    earlier=load(REF)
    todo=[]
    for case,a,b in zip(frame.residual,coarse,earlier,strict=True):
        assert case.structural_rank==a['eligible_rank']==b['eligible_rank1']
        already_pure=(bool(a['coarse']) or b['coarse_missing_word'] is not None or not b['coarse_and_sixteen_allow_earlier_full'])
        already_role=already_pure or bool(a['source_force'] or a['donor'] or b['actual_sources_with_all_antecedents_and_h_visible'])
        if not already_pure:
            todo.append((case,already_role))
    assert len(todo)==321 and sum(not r for c,r in todo)==184
    report=[];counts=Counter()
    start=time.monotonic()
    for c,already_role in todo[:count]:
        pure=prove(c,board,upper,'original',budget)
        paid=None
        if not already_role and not pure['proved']:
            paid=prove(c,board,upper,'paid',budget)
        counts['examined']+=1
        counts['new_original_exclusions']+=pure['proved']
        counts['new_fixed_source_exclusions_including_originals']+=not already_role and (pure['proved'] or paid['proved'])
        report.append(dict(eligible_rank=c.structural_rank,already_excluded_with_its_sources=already_role,
                           original=pure,same_sources=paid))
    duration=time.monotonic()-start
    board.board.delete()
    return dict(node_limit_per_mode_per_pair=budget,eligible_count=len(todo),elapsed_seconds=duration,
                originally_excluded=1093,already_excluded_with_same_sources=1230,counts=counts,rows=report)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--count',type=int,required=True)
    p.add_argument('--nodes',type=int,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    r=run(args.count,args.nodes)
    args.output.write_bytes(gzip.compress(json.dumps(r,separators=(',',':')).encode()+b'\n',mtime=0))
    print(dict(r['counts']),round(r['elapsed_seconds'],4))
