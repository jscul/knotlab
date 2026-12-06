"""Rebuild each real link and ternary table, and develop the actual rows across their held pairs."""

from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def structure(rows):
    links = defaultdict(lambda: defaultdict(set))
    owners = defaultdict(list)
    for t in rows:
        for p in combinations(t, 2):
            owners[p].append(t)
        for v in t:
            a, b = (u for u in t if u != v)
            links[v][a].add(b)
            links[v][b].add(a)
    cycles, ends, count = set(), {}, {}
    for v, link in links.items():
        visited, stack = set(), [next(iter(link))]
        while stack:
            w = stack.pop()
            if w not in visited:
                visited.add(w)
                stack.extend(link[w] - visited)
        if len(visited) != len(link) or max(map(len, link.values())) > 2:
            return None
        deg1 = tuple(w for w in link if len(link[w]) == 1)
        if not deg1:
            cycles.add(v)
        else:
            assert len(deg1) == 2
            ends[v] = deg1
        count[v] = sum(map(len, link.values())) // 2
    if any(len(keepers) > 2 for keepers in owners.values()):
        return None
    return owners, cycles, ends, count


def menu(rows, strict, priority, guard, *, adjacency='boundary', readiness='guarded'):
    owners, previous_cycles, _, counts = structure(rows)
    border = [p for p, ts in owners.items() if len(ts) == 1]
    fresh_name = max(counts) + 1
    offers = {tuple(sorted((*p, z))) for p in border for z in (*counts, fresh_name) if z not in p}
    active, primitive = {}, set()
    for t in offers.difference(rows):
        new = structure((*rows, t))
        if new is None:
            continue
        ps, cycles, ends, count = new
        closes = cycles - previous_cycles
        if (any(count[v] > 6 for v in t) or any(count[v] != 6 for v in closes)
                or (strict and any(count[v] >= 6 and v in ends for v in t))):
            continue
        primitive.update(closes)
        if guard and any((adjacency == 'co_knotted' or len(old) == 1)
                         and a in ends and b in ends and min(count[a], count[b]) >= 5 for (a, b), old in ps.items()):
            continue
        active[t] = closes
    origins = primitive if readiness == 'primitive' else set().union(*active.values())
    return sorted(t for t, cs in active.items() if cs or priority == 'none'
                  or not (origins if priority == 'global' else origins.intersection(t)))


def develop(rows):
    owners, *_ = structure(rows)
    seed = rows[0]
    pos = dict(zip(seed, ((0, 0), (1, 0), (0, 1))))
    queue, seen = deque([seed]), {seed}
    while queue:
        t = queue.popleft()
        for a, b in combinations(t, 2):
            c, = set(t) - {a, b}
            for nxt in owners[a, b]:
                if nxt == t:
                    continue
                d, = set(nxt) - {a, b}
                wanted = tuple(l + r - o for l, r, o in zip(pos[a], pos[b], pos[c]))
                if d in pos:
                    assert pos[d] == wanted
                pos[d] = wanted
                if nxt not in seen:
                    queue.append(nxt)
                    seen.add(nxt)
    assert len(seen) == len(rows)
    return [[u, v, pos[u]] for u, v in combinations(sorted(pos), 2) if pos[u] == pos[v]]


@lru_cache(maxsize=None)
def truth_columns(n):
    size = 1 << n
    universe = (1 << size) - 1
    cols = []
    for i in range(n):
        block = (1 << (1 << i)) - 1
        ones = universe // (block + 2) * (block + 1)
        cols.append((universe ^ ones, ones))
    return universe, cols


def gate(rows):
    n = len({i for t in rows for i in t})
    universe, cols = truth_columns(n)
    allowed = universe
    for a, b, c in rows:
        allowed &= ~(cols[a][0] & cols[b][0] & cols[c][0] | cols[a][1] & cols[b][1] & cols[c][1])
    roster = set(rows)
    for a, b, c in combinations(range(n), 3):
        for i, j, k in product((0, 1), repeat=3):
            overlap = allowed & cols[a][i] & cols[b][j] & cols[c][k]
            assert bool(overlap) == ((a, b, c) not in roster or i != j or j != k)
    return allowed.bit_count()


def replay(record, strict, priority, guard):
    rows = [tuple(t) for t in record['rows']]
    prefix = [rows[0]]
    assert prefix == [(0, 1, 2)]
    states, menu_counts = [gate(prefix)], []
    for t in rows[1:]:
        legal = menu(prefix, strict, priority, guard)
        assert t in legal, (t, prefix)
        menu_counts.append(len(legal))
        prefix.append(t)
        states.append(gate(prefix))
    legal = menu(prefix, strict, priority, guard)
    assert len(legal) == record['menu']
    aliases = develop(prefix)
    assert set(tuple(sorted((u, v))) for u, v, _ in aliases) == {tuple(sorted(p)) for p in record['boundary_aliases']}
    return {'allowed_state_counts': states, 'prefix_menu_counts': menu_counts,
            'final_legal_rows': legal, 'all_name_aliases': aliases, 'final_rows': rows}


def main():
    records = json.loads((HERE / 'boundary_12.json').read_text())
    checked = []
    for rec in records:
        outcomes = {flag: replay(data, rec['strict'], rec['priority'], rec['no_adjacent_fifths'])
                    for flag, data in rec['first'].items()}
        checked.append({k: rec[k] for k in ('strict', 'priority', 'no_adjacent_fifths')} | {'by_certificate': outcomes})
    print(json.dumps(checked, indent=2))


if __name__ == '__main__':
    main()
