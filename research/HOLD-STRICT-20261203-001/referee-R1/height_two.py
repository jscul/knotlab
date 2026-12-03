"""Recheck the earlier 175-birth whole top crossing used for comparison."""

import argparse
import json
from time import perf_counter

from gate import check_gate, prefix_gates
from tower import Readings, groups, parts


def recount(pilot):
    start = perf_counter()
    base, births, outputs, _ = parts(height=2)
    if pilot:
        births = births[:1]
    knots = base + births
    full = set(range(len(knots)))
    with Readings(knots, groups(2)) as r:
        top = r.layers[0][-1]
        needed = r.needed(full, range(len(base)), top)
        held = (None if pilot else [r.equivalent(full, v+1, y) for v,y in zip(outputs,top)])
        words = r.words(full,top)
        outside_words = r.words(full-set(range(len(base))),top)
    return {'tower laws': len(base), 'births':len(births), 'gate':check_gate(knots).passed,
            'prefixes admitted':sum(result.passed for result in prefix_gates(base,births)),
            'all outputs held':held,'original laws necessary':len(needed),
            'top words':words,'top words with all original laws removed':outside_words,
            'seconds':round(perf_counter()-start,3)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot', action='store_true')
    print(json.dumps(recount(p.parse_args().pilot),indent=1))
