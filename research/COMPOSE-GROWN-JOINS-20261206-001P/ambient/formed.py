"""Check whether an eight-name prime word was lost at a birth in the unthinned construction."""
import json
from math import comb
from time import monotonic

from pysat.solvers import Cadical195

from check import EXPECTED, FILE, HERE, WIDTH, format_words, read, subset_at
from trace import changes, clauses
from hashlib import sha256


def main():
    raw = FILE.read_bytes()
    assert sha256(raw).hexdigest() == EXPECTED
    rows = json.loads(raw)['attempts'][0]['record']['knots list']
    assert len(rows) == 59
    visited = 0
    start = monotonic()
    for end in (59, 53, 47, 41, 35, 29, 23, 17):
        stage = rows[:end]
        present = set().union(*map(set,stage))
        with Cadical195(bootstrap_with=[c for r in stage for c in clauses(r)]) as solver:
            for i in range(20000):
                visited += 1
                names = subset_at(i * 66791 % comb(27,8))
                if not set(names) <= present or any(set(r) <= set(names) for r in stage):
                    continue
                words = read(solver,names)
                holes = set(range(256)) - words
                if not holes or not all(all((w ^ (1<<b)) in words for b in range(8)) for w in holes):
                    continue
                first = changes(stage,names,min(holes))
                # Require every measured distinction to have actually appeared before the marking birth.
                if not set(names) <= set().union(*map(set,rows[:first['prefix']-1])):
                    continue
                assert first['flipped_words_survive'] and first['proper_projection_sizes']==[128]*8
                return dict(checkpoints=[59,53,47,41,35,29,23,17],per_checkpoint=20000,visited=visited,
                            source_sha256=EXPECTED,names=names,checkpoint=end,order_index=i+1,
                            missing_then=format_words(holes),actual_first_loss=first,seconds=monotonic()-start)
    return dict(checked=visited,found=False,seconds=monotonic()-start)


if __name__ == '__main__':
    value=main()
    (HERE/'formed.json').write_text(json.dumps(value,indent=2)+'\n')
