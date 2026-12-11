"""Can the next old pair be recovered from the physical history?"""
from copy import deepcopy
from itertools import combinations
import json
from finite.replay import WrittenMedium, SEEDS, MEETINGS, advance, meeting

m = WrittenMedium()
offers = {advance(key) for key in SEEDS}
for _,i,j in SEEDS:
    for kinds in MEETINGS:
        rule = meeting(kinds,i,j)
        if set(rule.inputs) <= set(m.primary) and rule.output not in m.primary:
            offers.add(rule)
assert len(offers) == 5 and all(len(rule.inputs)==1 for rule in offers)
histories = set()
outcomes = []
for first in sorted(offers):
    stage = deepcopy(m)
    stage.claims[first.output] = first
    assert not stage.step(first)
    histories.add(tuple(stage.seeds+stage.writes))
    helper = stage.writes[-1][-1]
    assert stage.primary == m.primary
    possible = set()
    for second in offers:
        turn = deepcopy(stage)
        turn.claims[second.output] = second
        assert not turn.step(second)
        possible.add(tuple(sorted(turn.writes[-1][:-1])))
    involving = [pair for pair in possible if helper in pair]
    assert involving == [(stage.primary[first.inputs[0]],helper)]
    outcomes.append(dict(claimed_input=first.inputs[0],old_pairs=sorted(possible)))
assert len(histories)==1
assert all(x['old_pairs']!=y['old_pairs'] for x,y in combinations(outcomes,2))
print(json.dumps(dict(identical_history=histories.pop(),offers=outcomes),indent=1))
