"""A literal finite check of the parity restriction and resolution simulation."""

from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from itertools import product

from pysat.solvers import Solver

from menus import E8, SEED, WEIGHTS, fresh, occurrences
from diagram import physical_read


def build():
    roster = [SEED]
    for _ in range(4):
        roster.append(fresh(roster, roster[-1][-2:]))
    marks = (0, 2, 4)
    for a, ap, b, bp in ((0, 2, 4, 2), (0, 3, 2, 2), (2, 3, 4, 3)):
        roster.append(fresh(roster, (roster[a][ap], roster[b][bp])))
    roster.append(fresh(roster, roster[5][-2:]))
    roster.append(fresh(roster, roster[-1][-2:]))
    return tuple(roster), marks


def lawful_prefixes(roster):
    owners = Counter()
    dd = E8()
    allowed = dd.physical_knot(SEED)
    for i, k in enumerate(roster):
        if i:
            assert sum(owners[n] == 1 for n in k) == 2 and all(owners[n] <= 1 for n in k)
            a, b = k[:2]
            allowed = dd.hide(dd.hide(dd.both(allowed, dd.physical_knot(k)), a), b)
        owners.update(k)
        shown = tuple(sorted(n for n, t in owners.items() if t == 1))
        assert allowed not in (0, 1) and all(dd.hide(allowed, n) == 1 for n in shown)
        assert allowed == physical_read(dd, roster[:i + 1], shown)
    return len(roster)


def local_axioms(names, pinned, permitted):
    old = tuple(n for n in names if n not in pinned)
    fixed_weight = sum(pinned[n] for n in names if n in pinned)
    return {frozenset(-n if b else n for n, b in zip(old, bits))
            for bits in product((0, 1), repeat=len(old)) if fixed_weight + sum(bits) not in permitted}


def pick_missing(roster, homogeneous):
    counts = occurrences(roster)
    private = [tuple(n for n in k if counts[n] == 1) for k in roster]
    assert all(len(r) >= 2 for r in private)
    pinned = {n: int(i == 0 and not (homogeneous and v == 5))
              for v, row in enumerate(private) for i, n in enumerate(row)}
    pinned[private[1][1]] = 1
    if homogeneous:
        assert len(roster) > 8
        pinned[private[-1][1]] = 1
    if sum(pinned.values()) % 2 == len(roster) % 2:
        pinned[private[0][2]] ^= 1
    assert sum(pinned.values()) % 2 != len(roster) % 2
    return pinned


def retained_reduction(roster, pinned):
    hosted = defaultdict(list)
    for v, row in enumerate(roster):
        for n in row:
            if n not in pinned:
                hosted[n].append(v)
    assert all(len(t) == 2 for t in hosted.values())
    links = {tuple(v): [] for v in hosted.values()}
    for n, hosted_pair in hosted.items():
        links[tuple(hosted_pair)].append(n)
    walks = [((0, 1, 2), (min(links[0, 1]), min(links[1, 2]))),
             ((2, 3, 4), (min(links[2, 3]), min(links[3, 4])))]
    walks.extend((tuple(hosted[n]), (n,)) for k in roster[5:8] for n in k[:2])
    fixed, transfer, h_edges = {}, {}, {}
    retain = {n for _, chain in walks for n in chain}
    keep = set(range(8))
    assert not any(a == b for a, b in hosted.values())
    demands = {v: (1 + sum(pinned.get(n, 0) for n in row)) % 2 for v, row in enumerate(roster)}

    for n, (a, b) in hosted.items():
        if n not in retain and {a, b} <= keep:
            fixed[n] = False
    outside = set(range(len(roster))) - keep
    attachments = []
    while outside:
        root = next(v for v in sorted(outside) if any(v in p and set(p) & keep for p in hosted.values()))
        root_link = min(n for n, p in hosted.items() if root in p and set(p) & keep)
        tree = {root: root_link}
        order = [root]
        for v in order:
            for n, pair in hosted.items():
                if v not in pair:
                    continue
                other, = set(pair) - {v}
                if other in outside and other not in tree:
                    tree[other] = n
                    order.append(other)
        unfilled = set(tree.values())
        for n, this in hosted.items():
            if set(this) & tree.keys() and n not in unfilled:
                assert n not in retain
                fixed.setdefault(n, False)
        for v in reversed(order):
            n = tree[v]
            others = [i for i, ends in hosted.items() if v in ends and i != n]
            fixed[n] = bool((demands[v] + sum(fixed[i] for i in others)) % 2)
        outside.difference_update(tree)
        attachments.append((root, root_link, fixed[root_link]))
    assert set(hosted) == set(fixed) | retain and not (fixed.keys() & retain)
    residual = {v: (q + sum(bit for n, bit in fixed.items() if v in hosted[n])) % 2
                for v, q in demands.items()}
    assert all(residual[v] == 0 for v in range(8, len(roster))) and sum(residual.values()) % 2 == 1
    h_vertices = sorted({v for path, _ in walks for v in (path[0], path[-1])})
    edge_log = []
    for dest, (path, chain) in enumerate(walks, 1):
        assert len(path) == len(chain) + 1
        sign = 1
        for k, n in enumerate(chain):
            assert set(path[k:k + 2]) == set(hosted[n]) and n not in transfer
            if k:
                sign *= -1 if residual[path[k]] else 1
            transfer[n] = dest * sign
        h_edges[dest] = path[0], path[-1]
        edge_log.append((dest, path, chain, sign))
    assert any(sign < 0 for _, _, _, sign in edge_log)
    h_axioms = {}
    h_demands = {}
    for v in h_vertices:
        incident = [n for n, pair in h_edges.items() if v in pair]
        charge = (residual[v] + sum(dest < 0 for n, dest in transfer.items() if v in hosted[n])) % 2
        h_demands[v] = charge
        h_axioms[v] = {frozenset(-n if x else n for n, x in zip(incident, bits))
                       for bits in product((0, 1), repeat=len(incident)) if sum(bits) % 2 != charge}
    assert sum(h_demands.values()) % 2 == 1
    return {**fixed, **transfer}, h_axioms, h_edges, edge_log, attachments, h_demands


def image(clause, substitution):
    seen = set()
    for literal in clause:
        item = substitution[abs(literal)]
        if isinstance(item, bool):
            if item == (literal > 0):
                return None
            continue
        value = item if literal > 0 else -item
        if -value in seen:
            return None
        seen.add(value)
    return frozenset(seen)


def resolve(left, right, literal):
    assert literal in left and -literal in right
    c = (left - {literal}) | (right - {-literal})
    return None if any(-l in c for l in c) else c


def bounded(axioms, width):
    pending = deque(c for c in sorted(axioms, key=sorted) if len(c) <= width)
    known = set()
    by_lit = defaultdict(set)
    # Width-bounded resolution without weakening suffices as a refutation test:
    # replacing any weakened premise by its subclause preserves a subclause of each later result.
    while pending:
        c = pending.popleft()
        if c in known:
            continue
        if not c:
            return True, len(known) + 1
        known.add(c)
        for literal in c:
            for peer in by_lit[-literal]:
                result = resolve(c, peer, literal)
                if result is not None and len(result) <= width and result not in known:
                    pending.append(result)
            by_lit[literal].add(c)
    return False, len(known)


@dataclass(frozen=True)
class Step:
    clause: frozenset
    parents: tuple = ()
    pivot: int = 0


def refutation(axioms):
    steps = [Step(c) for c in sorted(axioms, key=sorted)]
    ids = {s.clause: i for i, s in enumerate(steps)}
    active = set(axioms)
    while frozenset() not in active:
        variables = sorted({abs(l) for c in active for l in c})
        incidence = {v: (sorted((c for c in active if v in c), key=sorted),
                         sorted((c for c in active if -v in c), key=sorted)) for v in variables}
        pivot = min(variables, key=lambda v: len(incidence[v][0]) * len(incidence[v][1]))
        left, right = incidence[pivot]
        active.difference_update(left + right)
        for a, b in product(left, right):
            c = resolve(a, b, pivot)
            if c is None:
                continue
            if c not in ids:
                ids[c] = len(steps)
                steps.append(Step(c, (ids[a], ids[b]), pivot))
            active.add(c)
    active_ids = {ids[frozenset()]}
    for i in reversed(range(len(steps))):
        if i in active_ids:
            active_ids.update(steps[i].parents)
    kept = tuple(sorted(active_ids))
    compact = {i: rank for rank, i in enumerate(kept)}
    return tuple(Step(steps[i].clause, tuple(compact[j] for j in steps[i].parents), steps[i].pivot) for i in kept)


def sim_rule(a, b, c, pivot, substitution):
    left, right, result = (image(x, substitution) for x in (a, b, c))
    if result is None:
        return "true_image", None, ()
    value = substitution[pivot]
    if isinstance(value, bool):
        action, start, parents = "constant_pivot", right if value else left, (1,) if value else (0,)
    elif left is None or right is None:
        action, start, parents = "true_premise", right if left is None else left, (1,) if left is None else (0,)
    else:
        action, start, parents = "resolve_images", resolve(left, right, value), (0, 1)
    assert start is not None and start <= result
    return action, start, parents


def transfer_proof(steps, substitution, axioms):
    outcomes = Counter()
    accepted = {}
    proof = []

    def put(clause, hint, indices=(), pivot=0):
        number = len(proof)
        proof.append((clause, hint, indices, pivot))
        return number

    for i, line in enumerate(steps):
        mapped = image(line.clause, substitution)
        if mapped is None:
            outcomes["true_image"] += 1
            continue
        assert len(mapped) <= len(line.clause)
        if not line.parents:
            assert mapped in axioms
            outcomes["axiom"] += 1
            accepted[i] = put(mapped, "axiom")
            continue
        a, b = line.parents
        assert line.clause == resolve(steps[a].clause, steps[b].clause, line.pivot)
        action, included, use = sim_rule(steps[a].clause, steps[b].clause, line.clause, line.pivot, substitution)
        outcomes[action] += 1
        source = tuple(accepted[line.parents[p]] for p in use)
        if len(source) == 2:
            lit = substitution[line.pivot]
            assert resolve(proof[source[0]][0], proof[source[1]][0], lit) == included
            source = (put(included, "resolution", source, lit),)
        if included != mapped:
            assert proof[source[0]][0] < mapped
            source = (put(mapped, "weakening", source),)
            outcomes["weakened"] += 1
        assert proof[source[0]][0] == mapped
        accepted[i] = source[0]
    assert proof[accepted[len(steps) - 1]][0] == frozenset()
    assert len(proof) <= 2 * len(steps)
    return proof, dict(outcomes)


def resolution_controls():
    checked = Counter()
    extras = [frozenset(j * s for j, s in zip((2, 3), bits) if s) for bits in product((-1, 0, 1), repeat=2)]
    for a, b in product(extras, repeat=2):
        c = resolve(a | {1}, b | {-1}, 1)
        if c is None:
            continue
        for transform in product((False, True, 1, -1, 2, -2), repeat=3):
            transform = dict(zip((1, 2, 3), transform))
            action, start, _ = sim_rule(a | {1}, b | {-1}, c, 1, transform)
            checked[action] += 1
            if start is not None and start < image(c, transform):
                checked["needed_weakening"] += 1
    assert all(checked[k] for k in ("true_image", "true_premise", "constant_pivot", "resolve_images"))
    assert checked["needed_weakening"]
    return dict(checked)


def case(roster, marks, homogeneous):
    pinned = pick_missing(roster, homogeneous)
    original = [local_axioms(row, pinned, WEIGHTS) for row in roster]
    strength = [local_axioms(row, pinned, (1, 3, 5, 7)) for row in roster]
    assert all(a <= b for a, b in zip(original, strength))
    if homogeneous:
        assert any(a < b for a, b in zip(original, strength))
    original_flat = set().union(*original)
    with Solver(name="cadical153", bootstrap_with=[list(c) for c in original_flat]) as oracle:
        assert not oracle.solve()
    subst, h_axioms, edges, edge_log, attachments, demands = retained_reduction(roster, pinned)
    for v, clauses in enumerate(strength):
        images = {image(c, subst) for c in clauses} - {None}
        assert images == h_axioms.get(v, set()), (v, images)
        assert {image(c, subst) for c in original[v]} - {None} <= images
        assert all(mapped is None or len(mapped) <= len(c) for c in clauses for mapped in [image(c, subst)])
    small_axioms = set().union(*h_axioms.values())
    h_min_cut = min(sum((a in marked) != (b in marked) for a, b in edges.values())
                    for values in product((0, 1), repeat=len(h_axioms))
                    for marked in [set(v for v, b in zip(h_axioms, values) if b)]
                    if 1 <= len(marked.intersection(marks)) <= 2)
    bound = max(map(len, small_axioms))
    status = []
    for w in range(bound - 1, len(edges) + 1):
        positive, count = bounded(small_axioms, w)
        status.append((w, positive, count))
        if positive:
            break
    assert status[-1][1] and h_min_cut <= status[-1][0]
    proof = refutation(original_flat)
    pushed, kinds = transfer_proof(proof, subst, small_axioms)
    width = max(len(s.clause) for s in proof)
    mapped_width = max(len(c) for c, *_ in pushed)
    assert status[-1][0] <= mapped_width <= width
    return {"knots": len(roster), "homogeneous_exterior_control": homogeneous, "visible_pins": pinned,
            "balanced_mark_cut": h_min_cut, "kept_marked_holders": marks, "compact_edges": edges,
            "compact_charges": demands, "path_transports": edge_log, "outside_attachment_choices": attachments,
            "signed_substitution_with_constants": subst,
            "original_axioms": sum(map(len, original)), "added_odd_axioms": sum(len(b - a) for a, b in zip(original, strength)),
            "width_checks": {"bounded_width_closure": status, "minimum_width_compact": status[-1][0]},
            "source_refutation": {"lines": len(proof), "width": width,
                                  "proof": [[sorted(s.clause), s.parents, s.pivot] for s in proof]},
            "transported_refutation": {"lines": len(pushed), "width": mapped_width, "line_kinds": kinds,
                                       "proof": [[sorted(c), op, j, p] for c, op, j, p in pushed]}}


def run_transfer(pilot):
    roster, marks = build()
    prefix = roster[:8] if pilot else roster
    cases = [(8, False)] if pilot else [(8, False), (9, True), (10, True)]
    return {"roster": prefix, "lawful_prefixes": lawful_prefixes(prefix),
            "literal_transfers": [case(prefix[:n], marks, homogeneous) for n, homogeneous in cases],
            "local_substitution_controls": resolution_controls()}
