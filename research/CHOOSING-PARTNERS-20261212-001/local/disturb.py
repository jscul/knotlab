"""Two different orders with the same literal supports after an extra birth."""
import argparse
import json
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location

from check import offers, holdings

previous = Path(__file__).resolve().parents[2] / "MEETINGS-AND-RETURNS-20261212-001"
spec = spec_from_file_location("prior", previous / "replay/check.py")
physical = module_from_spec(spec)
spec.loader.exec_module(physical)


def lifted_rows(tape, rename):
    return frozenset(frozenset(rename.get(n, n) for n in row) for row in tape.roster)


def test(pilot):
    starts = physical.initial()
    F, G, _ = physical.first_round(starts)
    prefix = starts[1]
    two = [prefix.copy(), prefix.copy()]
    U, V = [tuple(range(prefix.last + i, prefix.last + i + 6)) for i in (1, 7)]
    swap = dict(zip(U + V, V + U))
    for index, (t, change) in enumerate(zip(two, ({}, swap))):
        assert t.add((F[index], G[index]), "first") == U
        assert t.add((F[1-index], G[1-index]), "second") == V
        t.add(tuple(change.get(v, v) for v in U[-2:]), "same extra double in both histories")
    assert lifted_rows(two[0], {}) == lifted_rows(two[1], swap)
    possible = []
    for index, t in enumerate(two):
        # First in each chronological tape. In common physical names this is U then V.
        remaining = U if index else U[:4]
        pairs = [(a, b) for a in F[2:] for b in remaining]
        if pilot:
            pairs = pairs[:1]
        for pair in pairs:
            branch = t.copy()
            branch.add(pair, "first-produced preference")
        possible.append(len(pairs))
    if pilot:
        return dict(first_choice_each_order=possible)
    assert possible == [16, 24]
    # The actual two-inspection rule sees the undisturbed output in both orders.
    target = {(x, y) for x in F[2:] for y in V}
    assert offers(two[0].roster) == target
    assert {tuple(sorted(swap.get(v, v) for v in pair))
            for pair in offers(two[1].roster)} == target
    t = two[0]
    t.add((F[2], V[0]), "use intact output")
    assert offers(t.roster) == {(x, y) for x in F[3:] for y in V[1:]}
    W = t.add((F[3], V[1]), "repeat")
    assert offers(t.roster) == {F[-2:]}
    Z = t.add(F[-2:], "use remaining pair")
    # Verify the NO answer, then test whether the prescribed next within-pair is selected.
    physical.compare((t,), W, Z, (False,))
    chose = offers(t.roster)
    assert chose == {tuple(sorted((x, y))) for x in Z for y in Z if x != y}
    adj, d, free = holdings(t.roster)
    w, = [k for k in free if W[0] in free[k]]
    z, = [k for k in free if Z[0] in free[k]]
    # W has two single connections, Z has one double. They are physically distinct.
    assert sorted(adj[w].values()) == [1, 1] and list(adj[z].values()) == [2]
    t.copy().add(W[:2], "prescribed reference continuation")
    t.copy().add(Z[:2], "actual local choice")
    return dict(same_unordered_holdings=True, knots_after_interruption=len(t.roster) - 3,
                legal_first_output_pairs=possible, available_counts=[[4, 4], [4, 6]],
                selector_first_takes=len(target), next_groups_can_meet=False,
                differing_next_choices=[W[:2], Z[:2]], both_legal=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    print(json.dumps(test(parser.parse_args().pilot), indent=2))
