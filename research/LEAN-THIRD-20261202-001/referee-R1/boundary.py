"""Alternative middle triples, simultaneous deletion and earlier prefix readings.

Run from the repository root with .venv/bin/python -B path/to/boundary.py
MODE [--pilot]. Output is written beside this file. No study code is imported.
"""
import argparse
import itertools
import json
import time
from collections import Counter
from pathlib import Path

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
DIGITS = [(0, 0, 0), (0, 0, 2), (0, 1, 2), (1, 1, 1),
          (2, 1, 1), (2, 1, 2), (2, 2, 2)]


def places(word):
    width = 3 ** len(word)
    return tuple(group * width + sum(DIGITS[letter][group] * 3 ** i
                                      for i, letter in enumerate(reversed(word)))
                 for group in range(3))


def template(depth):
    return [places(word) for word in itertools.product(range(7), repeat=depth)]


RAW = template(3)
LAYERS = [list(range(1, 82)), list(range(82, 109)),
          list(range(109, 118)), list(range(118, 121))]
TARGETS = [[tuple(layer[i] for i in trip) for trip in template(depth)]
           for depth, layer in zip([2, 1, 0], LAYERS[1:])]
TOP = TARGETS[-1][0]
HEAD = 'min_lean_layered_40_3_keep_0.json'


def read(path):
    return json.loads(path.read_text())


class Queries:
    def __init__(self):
        self.solver = Minisat22()
        for i, triple in enumerate(RAW):
            row = [x + 1 for x in triple]
            self.solver.add_clause([-self.switch(i)] + row)
            self.solver.add_clause([-self.switch(i)] + [-x for x in row])
        for children, parents in zip(LAYERS, LAYERS[1:]):
            for i, parent in enumerate(parents):
                for a, b in itertools.combinations(children[3*i:3*i+3], 2):
                    self.solver.add_clause([-a, -b, parent])
                    self.solver.add_clause([a, b, -parent])

    @staticmethod
    def switch(i):
        return 121 + i

    def active(self, kept):
        return [self.switch(i) for i in kept]

    def equal_allowed(self, switches, target):
        # Global complement exchanges 000 and 111 for both raw laws and majority.
        return self.solver.solve(assumptions=switches + list(target))

    def bound(self, switches, targets):
        return [t for t in targets if not self.equal_allowed(switches, t)]


def components(kept):
    support = {i: set(RAW[i]) for i in kept}
    remaining = set(kept)
    sizes = []
    while remaining:
        todo = [remaining.pop()]
        size = 0
        while todo:
            law = todo.pop()
            size += 1
            neighbours = {i for i in remaining if len(support[i] & support[law]) == 2}
            todo.extend(neighbours)
            remaining.difference_update(neighbours)
        sizes.append(size)
    return sorted(sizes)


def groups(q, pilot):
    result = {}
    for line in (OUT / 'why_keep.jsonl').read_text().splitlines():
        record = json.loads(line)
        filename = Path(record['file']).name
        kept = set(read(OUT / filename)['kept'])
        # These candidates are independently reidentified by the single-deletion
        # tests in readings.py. Here every subset of these candidates is tested.
        idle = [49*a + 7*b + c for a, b, c in record['their words']]
        wanted = q.bound(q.active(kept), TARGETS[0] + TARGETS[1] + [TOP])
        cases = []
        for size in range(1, len(idle)+1):
            for removed in itertools.combinations(idle, size):
                rest = kept.difference(removed)
                switches = q.active(rest)
                forced = [i for i in removed if not q.equal_allowed(switches,
                          [x+1 for x in RAW[i]])]
                held_count = len({x for i in rest for x in RAW[i]})
                # Old absent laws remain unforced under deletion. The only new
                # gate failures can come from the group just deleted.
                lost = [t for t in wanted if q.equal_allowed(switches, t)]
                parts = components(rest)
                cases.append(dict(removed=removed, forced=forced, held=held_count,
                                  component_sizes=parts, lost_bindings=lost,
                                  passes=not forced and not lost and held_count == 81 and len(parts)==1))
        result[filename] = {'ids': idle, 'cases': cases}
        if pilot:
            break
    return result


def count_first_image(indices, pilot):
    # For each pair of nine-bit assignments, the laws on the third group
    # prescribe individual bits. All other bits can be chosen independently.
    laws = [(a, b-9, c-18) for a, b, c in (template(2)[i] for i in sorted(indices))]
    count = 0
    first_count = 8 if pilot else 512
    for a_bits in range(first_count):
        for b_bits in range(512):
            ones = zeros = 0
            for a, b, c in laws:
                x = (a_bits >> a) & 1
                y = (b_bits >> b) & 1
                if x == y:
                    if x:
                        zeros |= 1 << c
                    else:
                        ones |= 1 << c
            if not ones & zeros:
                count += 2 ** (9 - (ones | zeros).bit_count())
    return {'first_group_words_examined': first_count, 'second_group_words_examined': 512,
            'satisfying_words': count}


def clipped_orders(q, pilot):
    order = read(OUT / HEAD)['order']
    witnessed = {}
    for law in order[:12] if pilot else order:
        kept = [i for i in order if i != law]
        pairs = set(itertools.combinations(RAW[kept[0]], 2))
        for i in kept[1:]:
            new_pairs = set(itertools.combinations(RAW[i], 2))
            if pairs.isdisjoint(new_pairs):
                break
            pairs.update(new_pairs)
        else:
            if len({x for i in kept for x in RAW[i]}) != 81:
                continue
            active = q.active(kept)
            # All previously absent laws have witnesses inherited from the old
            # prefix. A violating endpoint witness for the sole newly absent
            # law is a witness at every earlier prefix that holds its places.
            if q.equal_allowed(active, [x+1 for x in RAW[law]]):
                witnessed[law] = not q.equal_allowed(active, TOP)
    return {'all_81_held_and_clipped_order_legal_and_faithful': sorted(witnessed),
            'among_these_top_preserved': sorted(i for i, kept in witnessed.items() if kept)}


def images(q, pilot):
    stage = read(OUT / HEAD)['kept']
    switches = q.active(stage)
    result = []
    for index, (layer, wanted) in enumerate(zip(LAYERS[1:3], TARGETS[:2])):
        width = len(layer) // 3
        split = [layer[i:i+width] for i in range(0, len(layer), width)]
        bounds = []
        words = Counter()
        for i, target in enumerate(itertools.product(*split)):
            if pilot and i >= 70:
                break
            allowed = []
            for bits in itertools.product((0, 1), repeat=3):
                probe = [v if bit else -v for v, bit in zip(target, bits)]
                if q.solver.solve(assumptions=switches + probe):
                    allowed.append(''.join(map(str, bits)))
            words[','.join(allowed)] += 1
            if len(allowed) < 8:
                bounds.append(target)
        lifted_support = ({i//7 for i in stage} if index==0 else {i//49 for i in stage})
        bound_ids = {wanted.index(t) for t in bounds if t in wanted}
        result.append(dict(arity=len(layer), word_sets=words, outside_template=[t for t in bounds if t not in wanted],
                           bound_law_indices=sorted(bound_ids), projected_raw_support=sorted(lifted_support),
                           every_bound_triple_in_template=set(bounds)<=set(wanted),
                           support_equals_bound=(bound_ids==lifted_support) if not pilot else None))
    return {"projections": result, "first_image_count_by_constant_block_lift":
            count_first_image({i//7 for i in stage}, pilot),
            "single_law_clipped_order_check": clipped_orders(q, pilot)}


def orders():
    found = {}
    for mask in ['min_*.json', 'lean_*.json', 'third3_joint_*.json', 'forward_*.json']:
        for path in sorted(OUT.glob(mask)):
            def visit(item, context):
                if isinstance(item, list):
                    for index, row in enumerate(item):
                        visit(row, context+'/'+str(index))
                elif isinstance(item, dict):
                    if item.get('order'):
                        order = tuple(item['order'])
                        found.setdefault(order, []).append(context)
                    for key in ('runs', 'removal runs'):
                        if key in item:
                            visit(item[key], context+'/'+key)
            visit(read(path), path.name)
    return sorted(found.items(), key=lambda row: (HEAD not in row[1], row[1]))


def first_time(order, test):
    if not test(len(order)):
        return None
    low, high = 0, len(order)
    while high-low > 1:
        middle = (low+high)//2
        if test(middle):
            high = middle
        else:
            low = middle
    return high


def scan(q, order):
    switches = q.active(order)
    first = lambda t: first_time(order, lambda k: not q.equal_allowed(switches[:k], t))
    bound_top = first(TOP)
    out = {'first_top': bound_top}
    if bound_top is None:
        return out
    def spare(k, targets):
        # A single witness rules out the every-law condition.
        for j, i in enumerate(order[:k]):
            rest = switches[:j] + switches[j+1:k]
            if not any(q.equal_allowed(rest, target) for target in targets):
                return i
        return None
    out['top_spare_at_first_bound'] = spare(bound_top, [TOP])
    # One and the same law refutes the fourth reading throughout the interval:
    # it is already top-spare when the top first binds and even the final
    # endpoint without it does not force it.
    certificate = None
    for j, law in enumerate(order[:bound_top]):
        initial_rest = switches[:j] + switches[j+1:bound_top]
        final_rest = switches[:j] + switches[j+1:]
        if (not q.equal_allowed(initial_rest, TOP)
                and q.equal_allowed(final_rest, [x+1 for x in RAW[law]])):
            certificate = law
            break
    out['persistently_top_spare_and_unforced'] = certificate
    # The seven upper crossings are the only available ones on these blocks.
    # Dropping even one allows an equal top word on free readings (separate
    # brute-force nine-bit certificate). Hence all seven are required for mediation.
    upper_times = [first(t) for t in TARGETS[1]]
    out['upper_firsts'] = upper_times
    if None in upper_times:
        return out
    thresholds = [first(t) for t in TARGETS[0]]
    # Only additions binding a new crossing could make every law crossing-essential.
    candidate_sizes = {k for k in thresholds+upper_times if k and k >= max(upper_times)}
    events = []
    for k in sorted(candidate_sizes):
        present = [t for t, threshold in zip(TARGETS[0], thresholds) if threshold and threshold <= k]
        events.append({'prefix': k, 'bound_first': len(present), 'crossing_spare': spare(k, present+TARGETS[1])})
    out['possible_layered_events'] = events
    return out


def upper_control():
    def unequal(triple):
        return len(set(triple)) > 1
    cube = list(itertools.product((0, 1), repeat=9))
    def top_equal(bits):
        return len({sum(bits[i:i+3]) >= 2 for i in (0, 3, 6)}) == 1
    trips = template(1)
    return [sum(top_equal(bits) and all(unequal([bits[i] for i in t]) for t in trips if t != skip)
                for bits in cube) for skip in trips]


def main():
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['groups', 'images', 'prefixes'])
    p.add_argument('--pilot', action='store_true')
    args = p.parse_args()
    start = time.monotonic()
    q = Queries()
    if args.mode == 'groups':
        data = groups(q, args.pilot)
    elif args.mode == 'images':
        data = images(q, args.pilot)
    else:
        data = {'nine_bit_equal_top_after_deleting_each_upper_law': upper_control(), 'orders': []}
        for order, names in orders():
            data['orders'].append({'sources': names, 'length': len(order), **scan(q, order)})
            if args.pilot:
                break
    q.solver.delete()
    elapsed = round(time.monotonic()-start, 3)
    name = 'boundary_' + args.mode + ('_pilot' if args.pilot else '') + '.json'
    (HERE/name).write_text(json.dumps({'seconds': elapsed, 'data': data}, indent=1)+'\n')
    print(name, elapsed, flush=True)


if __name__ == '__main__':
    main()
