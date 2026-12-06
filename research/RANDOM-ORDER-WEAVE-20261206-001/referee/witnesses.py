"""Check one independently constructed minimum matching and the whole final law from each late start."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json

from cover import initial_boards
from physical_menu import HERE, Physical, RESEARCH, Table


def runs(board):
    edges=[p for p in board.singles if all(board.counts[v]==3 for v in p)]
    graph=defaultdict(set)
    for a,b in edges:
        graph[a].add(b);graph[b].add(a)
    unused=set(graph);paths=[]
    while unused:
        beginning=max(v for v in unused if len(graph[v])==1)
        seq=[beginning]; last=None;current=beginning
        while True:
            unused.remove(current)
            nxt=graph[current]-{last}
            if not nxt:break
            current,last=next(iter(nxt)),current
            seq.append(current)
        paths.append(seq)
    return sorted(paths,key=lambda s:(-len(s),-s[0]))


def candidate(path):
    # Number path edges from one. Pick the middle of each next block of three,
    # shortening the last block if needed.
    k=len(path)-1;i=1
    chosen=[]
    while i<=k:
        picked=min(i+1,k)
        chosen.append(tuple(sorted((path[picked-1],path[picked]))))
        i=picked+2
    return chosen


def check_late(board,table):
    components=runs(board);chosen=[e for run in components for e in candidate(run)]
    assert sum((len(r)+1)//3 for r in components)==len(chosen)
    assert len(set(v for edge in chosen for v in edge))==2*len(chosen)
    payments=[]; mass=Fraction(1);word=Fraction(1)
    for pair in chosen:
        menu,_=board.offers(table)
        hit,=[row for q,z,row in menu if q==pair and z==-1]
        count=len(menu); written=len({t for _,_,t in menu});paying=sum(t==hit for _,_,t in menu)
        mass*=Fraction(1,count);word*=Fraction(1,written)
        payments.append({'actual_payer':pair,'new_row':hit,'all_paid':menu,'draws':count,'distinct_writes':written,
                         'payments_for_this_row':paying})
        board=Physical((*board.rows,hit))
    tail,scans=board.offers(table,True)
    return {'original_run_vertex_orders':components,'original_run_edge_lengths':[len(t)-1 for t in components],
            'minimum_cover_lower_bound':len(chosen),'actual_matching':chosen, 'all_steps':payments,
            'path_mass_paid':str(mass),'path_mass_uniform_rows':str(word),'final_rows':board.rows,
            'final_scans':scans,'final_actions':tail,'dead':not tail,'all_ternary_words_certified':board.faithful()}


def signed_literal(rows):
    names=sorted({v for t in rows for v in t});index={v:i for i,v in enumerate(names)}
    formula=[sum(1<<index[v] for v in t) for t in rows]
    solutions=[state for state in range(1<<len(names)) if all(state&clause not in (0,clause) for clause in formula)]
    source=set(map(tuple,rows));joint=Counter()
    for t in combinations(names,3):
        word={tuple((state>>index[v])&1 for v in t) for state in solutions}
        assert len(word)==(6 if t in source else 8)
        joint[len(word)]+=1
    return {'whole_binary_states':len(solutions),'ternary_projections_by_size':dict(joint)}


def hole(table):
    n=4; rows=[]
    def v(x,y): return x+(n+1)*y
    for x in range(n):
        for y in range(n):
            if (x,y)==(1,1):continue
            a,b,c,d=(v(x,y),v(x+1,y),v(x+1,y+1),v(x,y+1))
            rows.extend(((a,b,c),(a,c,d)))
    board=Physical(rows); row_opts,_=board.offers(table)
    euler=len(board.counts)-len(board.held)+len(board.rows)
    assert euler==0 and board.faithful() and all(board.link(v) for v in board.counts)
    assert any(p==(1,2) and z==-1 for p,z,_ in row_opts)
    return {'non_growth_control':True,'names':len(board.counts),'knots':len(board.rows),'Euler_number':euler,
            'all_ternary_words_certified':True,'lawful_sample_payer':[1,2],
            'sample_count':[board.counts[v] for v in (1,2)]}


if __name__=='__main__':
    table=Table()
    seed=json.loads((HERE/'seed_exact.json').read_bytes())['first_dead_classes'][0]
    defect=json.loads((RESEARCH/'WEAVE-MEMORY-20261206-001/referee/global_and_seed.json').read_bytes())['global_chain']
    old=Physical(defect['rows'])
    assert old.faithful() and all(old.link(v) for v in old.counts)
    print(json.dumps({'seed_literal':signed_literal(seed['rows']), 'circular_hole_control':hole(table),
                      'older_development_alias_control':{'physical_names':len(old.counts),'actual_signed_gate':True,
                                  'published_coincidences':defect['prefixes'][-1]['aliases']},
                      'late_rosters':[{'initial_knots':len(b.rows),'initial_fork_payer':p,**check_late(b,table)}
                                      for p,b in initial_boards()]},indent=2))
