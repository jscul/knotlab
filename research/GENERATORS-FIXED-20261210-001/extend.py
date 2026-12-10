"""Does every assignment of one block extend to the next block and to the previous one under the template's knots?
(If both, every state of a finite chain extends to the two-way endless chain.)"""
import json, sys
from itertools import product
tm = json.loads(sys.argv[1]); b = tm['b']
inner = [tuple(x) for x in tm['in']]; cross = [tuple(x) for x in tm['x']]
def ok(assign, knots):
    return all(not (assign[x] == assign[y] == assign[z]) for x, y, z in knots)
blocks = [a for a in product((0, 1), repeat=b) if ok(dict(enumerate(a)), inner)]
fwd = all(any(ok(dict(enumerate(a + c)), cross) for c in blocks) for a in blocks)
bwd = all(any(ok(dict(enumerate(a + c)), cross) for a in blocks) for c in blocks)
print('block states', len(blocks), 'every block extends forward', fwd, 'backward', bwd)
