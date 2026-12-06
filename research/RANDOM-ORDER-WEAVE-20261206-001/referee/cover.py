"""A lower bound on any physical suffix that clears every initially enabled (3,3) payer."""

from collections import defaultdict
from functools import cache
from gzip import open as gzopen
import json

from physical_menu import Physical, RESEARCH


def initial_boards():
    source=RESEARCH/'GROWN-ORDER-20261206-001A/full_search.json.gz'
    with gzopen(source,'rt') as src:
        raw=json.load(src)
    examples=[]
    for group in raw['four_children']:
        for run in group['oldest_schedules']:
            rows=[*group['common_rows'],*(t['written_knot'] for t in run['history'])]
            examples.append((run['history'][0]['payer'],Physical(rows)))
    return examples


def cover(board):
    primary=[p for p in board.singles if all(board.counts[v]==3 for v in p)]
    initial={v for p in primary for v in p}
    boundary=defaultdict(set)
    for a,b in board.singles:
        boundary[a].add(b);boundary[b].add(a)
    assert all(len(xs)==2 for xs in boundary.values())
    old_closes=[]
    for v,neighbours in boundary.items():
        if board.counts[v]==5 and neighbours<=initial:
            old_closes.append([v,sorted(neighbours)])
    choices=[(v,) for v in initial]+primary+[tuple(pair) for v,pair in old_closes]
    kills={pair:sum(1<<i for i,e in enumerate(primary) if set(pair)&set(e)) for pair in choices}
    # All cost one. Cover inclusion allows exact removal of a weaker choice for this relaxation.
    allowed=sorted({mask for mask in kills.values() if not any(mask!=s and mask&s==mask for s in kills.values())})
    by_item=[[mask for mask in allowed if mask>>i&1] for i in range(len(primary))]
    @cache
    def solve(todo):
        if not todo: return ()
        i=min((i for i in range(len(primary)) if todo>>i&1),key=lambda i:len(by_item[i]))
        return min(((mask,)+solve(todo&~mask) for mask in by_item[i]),key=len)
    solution=solve((1<<len(primary))-1)
    return {'original_exception_edges':primary,'original_five_with_two_participating_original_neighbours':old_closes,
            'first_touch_options':[[p,[i for i in range(len(primary)) if mask>>i&1]] for p,mask in sorted(kills.items())],
            'minimum_relaxed_writes':len(solution),'solver_states':solve.cache_info().currsize,
            'one_minimum_relaxed_cover':[next(p for p,mask in kills.items() if mask==best) for best in solution]}


if __name__=='__main__':
    print(json.dumps([{'released_after':len(b.rows),'fork_payer':p,**cover(b)} for p,b in initial_boards()],indent=2))
