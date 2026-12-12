"""Compare two inspections on anonymous holdings with exact physical symmetry classes."""
from collections import defaultdict, Counter
from itertools import combinations_with_replacement
from pathlib import Path
import argparse
import json
import random

from read import selected

BASE = Path(__file__).resolve().parents[1]


def holdings(knots):
    owner = defaultdict(list)
    adj = {i: Counter() for i in range(len(knots))}
    free = {i: set() for i in adj}
    for i, row in enumerate(knots):
        assert len(set(row)) == len(row) == 8
        for n in row:
            owner[n].append(i)
    for n, hosts in owner.items():
        if len(hosts) == 1:
            free[hosts[0]].add(n)
        else:
            a, b = hosts
            adj[a][b] += 1
            adj[b][a] += 1
    shared = {v: sum(e.values()) for v, e in adj.items()}
    assert all(len(free[v]) + shared[v] == 8 for v in adj)
    return adj, shared, free


def view(adj, shared, x, y, radius):
    sites = {x, y}
    for _ in range(radius):
        sites |= {v for u in sites for v in adj[u]}
    return ({u: {v: w for v, w in adj[u].items() if v in sites} for u in sites},
            {u: shared[u] for u in sites})


def offers(knots):
    adj, d, free = holdings(knots)
    result = set()
    for x, y in combinations_with_replacement([k for k in adj if free[k]], 2):
        local = view(adj, d, x, y, 2)
        take = selected(x, y, *local)
        assert take == selected(y, x, *local) == selected(x, y, adj, d)
        if take:
            result.update(tuple(sorted((a, b))) for a in free[x] for b in free[y] if a != b)
    return result


def on_file(pilot):
    data = json.loads((BASE / "replay/results.json").read_text())["reference_histories"]
    reports = {}
    for side, record in data.items():
        roster = record["final_roster"]
        out = []
        for i, item in enumerate(record["snapshots"][:2 if pilot else None]):
            rows = roster[:item["physical_knots"]]
            wanted = {tuple(p) for p in item["complete_target_orbit"]}
            # Only the unordered rows reach the reader. No role labels are passed.
            rng = random.Random(4100 + i)
            labels = sorted(set().union(*map(set, rows)))
            permute = dict(zip(labels, rng.sample(labels, len(labels))))
            scrambled = [tuple(permute[x] for x in row[::-1]) for row in rows]
            rng.shuffle(scrambled)
            got = offers(scrambled)
            assert got == {tuple(sorted(map(permute.get, p))) for p in wanted}
            out.append(len(got))
        reports[side] = out
    # The G pair is unchanged both times and admissible by the E6 factor.
    no = data["NO"]
    g1, g2 = no["snapshots"][1]["target_pair"]
    sight = []
    for n in (7, 8):
        a, d, free = holdings(no["final_roster"][:n])
        host, = [k for k in free if {g1, g2} <= free[k]]
        sight.append(view(a, d, host, host, 1))
    assert sight[0] == sight[1]
    assert (g1, g2) not in set(map(tuple, no["snapshots"][0]["complete_target_orbit"]))
    return reports


def patterns(across, rounds, pad):
    """Build the reference unordered incidence from the formula, only for comparison."""
    rows = [Counter()]

    def add(x, y):
        i = len(rows)
        rows.append(Counter((x, y)))
        for k, w in rows[i].items():
            rows[k][i] = w
        return i

    add(0, 0)
    add(0, 1)
    add(0, int(not across))
    add(int(across), 1)
    f, g = add(0, 2), add(0, 0)
    for block in range(rounds):
        fs = [f] if block == 0 else [f - 1, f]
        gs = [3, g] if across and block == 0 else [g]
        yield rows, ([(x, y) for x in fs for y in gs] if across else [(x, x) for x in fs])
        u = add(f, g if across else f)
        yield rows, [(f, g) if across else (g, g)]
        v = add(f if across else g, g)
        if block == 0 and pad:
            assert not across
            spare = v
            for _ in range(pad):
                spare = add(spare, spare)
        yield rows, [(f, u), (f, v)] if across else [(f, u)]
        add(f, u)
        yield rows, [(f, u)]
        w = add(f, u)
        yield rows, [(f, f)]
        f, g = w, add(f, f)
        across = not across


def formula(rounds, pads):
    cases = 0
    for initial, padding in [(True, 0), *((False, n) for n in pads)]:
        for adj, reference in patterns(initial, rounds, padding):
            d = [sum(e.values()) for e in adj]
            assert all(k in range(2, 9) for k in d)
            found = {(x, y) for x, y in combinations_with_replacement(range(len(d)), 2)
                     if selected(x, y, adj, d)}
            assert found == {tuple(sorted(p)) for p in reference}
            cases += 1
    return cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    small = parser.parse_args().pilot
    actual = on_file(small)
    rounds = 1 if small else 10
    pads = [0, 1] if small else [0, 1, 2, 3, 4, 5]
    total = formula(rounds, pads)
    print(json.dumps(dict(exact_physical=actual, same_first_inspection=True, rounds=rounds,
                          initial_no_padding=pads, formula_checks=total), indent=2))
