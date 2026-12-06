"""A small allowed-state check for the four-site historical-label obstruction."""
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check():
    # Archive order: A=(0,0), B=(1,0), C=(1,1), D=(0,1).
    square_pairs = {frozenset(p) for p in ((0,1),(1,2),(2,3),(3,0))}
    triangles = {frozenset(t) for t in ((0,1,2),(0,2,3))}
    perm = (0,3,2,1)
    def renamed(group):
        return frozenset(perm[i] for i in group)
    assert {renamed(row) for row in square_pairs} == square_pairs
    assert {renamed(row) for row in triangles} == triangles
    accepted = {word for word in product((0,1),repeat=4)
                if all(len({word[i] for i in row})==2 for row in triangles)}
    assert {tuple(word[i] for i in perm) for word in accepted}==accepted
    earlier = [sum(frozenset((u,v)) in square_pairs for u in range(v)) for v in range(4)]
    assert earlier==[0,1,1,2] and perm[0]==0 and earlier[perm[1]]!=earlier[1]
    return {'board_arrival_order':['A','B','C','D'],'earlier_board_neighbors_at_arrival':earlier,
            'diagonal_for_the_literal_triangles':['A','C'],'physical_knots':[['A','B','C'],['A','C','D']],
            'allowed_words':[''.join(map(str,row)) for row in sorted(accepted)],
            'permutation_of_ABCD':['A','D','C','B'],'original_board_seed_fixed':True,
            'physical_allowed_states_preserved':True,'different_tags_on_exchanged_names':[earlier[1],earlier[3]],
            'scope':'The square-board one/two count is historical. Identifying the first physical triple by a separate predicate changes the comparison.'}


if __name__=='__main__':
    print(json.dumps(check(),indent=1))
