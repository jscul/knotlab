"""Second replacement controls on the independent six's actual descendants."""

from itertools import product
import json
from math import prod

from turnover import pairing
from compose import compact, issue_groups, literal_parts, opening, trace
from paired import conjunction, either, mixed, parity, pay, prepayment_price


def one_odd(d, groups):
    root = 0
    for j in range(len(groups)):
        clause = conjunction(d, (parity(d, group, int(i == j)) for i, group in enumerate(groups)))
        root = either(d, root, clause)
    return conjunction(d, [root, *(mixed(d, group) for group in groups)])


def take(d, state, pairs, fresh_start):
    ledger = []
    for i, pair in enumerate(pairs):
        before = state
        issue = tuple(range(fresh_start + 6 * i, fresh_start + 6 * (i + 1)))
        state, status = pay(d, state, pair, issue)
        if status != "paid":
            return None, ledger, {"step": i + 1, "pair": pair, "status": status}
        ledger.append({"pair": pair, "issue": issue, "price": prepayment_price(d, before, pair)})
    return state, ledger, None


def roles(groups, doubles):
    half = [6 - 2 * d for d in doubles]
    groups_paid = []
    tails = [list(g[2 * h:]) for g, h in zip(groups, doubles, strict=True)]
    pairs = []
    for i, (group, count) in enumerate(zip(groups, doubles, strict=True)):
        indices = []
        for j in range(count):
            indices.append(len(pairs))
            pairs.append((group[2 * j], group[2 * j + 1]))
            groups_paid.append((i, i))
        yield indices
    across = [(a, b, (half[a] + half[b] - half[3 - a - b]) // 2) for a, b in ((0, 1), (0, 2), (1, 2))]
    if any(cross < 0 for _, _, cross in across):
        yield None
        return
    for a, b, cross in across:
        for _ in range(cross):
            pairs.append((tails[a].pop(), tails[b].pop()))
            groups_paid.append((a, b))
    assert not any(tails) and len(pairs) == 9
    yield pairs, groups_paid


def viable(indices_by_group, types):
    flips = {0}
    for a, b in types:
        if a != b:
            edge = (1 << a) | (1 << b)
            flips |= {x ^ edge for x in flips}
    viable_vectors = []
    for r in product((0, 1), repeat=len(types)):
        if all(any(r[i] == 0 for i in indices) for indices in indices_by_group):
            base = 0
            for bit, (a, _) in zip(r, types, strict=True):
                if bit == 0:
                    base ^= 1 << a
            if all((base ^ x).bit_count() == 1 for x in flips):
                viable_vectors.append(r)
    return tuple(viable_vectors)


def parity_words(d, issues, vectors):
    if not vectors:
        return 0
    if not issues:
        return 1
    parts = []
    for bit in (0, 1):
        suffix = parity_words(d, issues[1:], [word[1:] for word in vectors if word[0] == bit])
        parts.append(d.and_(parity(d, issues[0], bit), suffix))
    return either(d, *parts)


def run():
    tape, even = opening()
    groups = tuple(tape.pay(f"three_old_doubles_{j // 2}", even[j], even[j + 1]) for j in (0, 2, 4))
    ranks = {9}
    d, states, prefix, failed = trace(tape.rows, ranks)
    assert failed is None
    opening_state = states[9]
    active = {n for g in groups for n in g}
    exterior = d.exists(d.negate(opening_state[0]), active)
    assert d.and_(exterior, one_odd(d, groups)) == d.negate(opening_state[0])
    considered = {}
    repeated = None
    for doubles in product(range(4), repeat=3):
        first, second, third, match = roles(groups, doubles)
        if match is None:
            continue
        pairs, types = match
        vectors = viable((first, second, third), types)
        worker, snap = compact(d, {"opening": opening_state})
        endpoint, ledger, obstruction = take(worker, snap["opening"], pairs, 63)
        assert bool(vectors) == (obstruction is None)
        key = ",".join(map(str, doubles))
        considered[key] = {"viable_parity_vectors": len(vectors), "named_rows": len(ledger), "failure": obstruction}
        if endpoint is None:
            continue
        issues = [row["issue"] for row in ledger]
        outside = worker.exists(worker.negate(snap["opening"][0]), active)
        target = conjunction(worker, [outside, parity_words(worker, issues, vectors),
                                      *(mixed(worker, group) for group in issues)])
        assert target == worker.negate(endpoint[0]), (doubles, vectors)
        considered[key]["parts"] = sorted(map(len, literal_parts(worker, endpoint)))
        if doubles == (1, 1, 3):
            _, _, _, _, _, *cross = issues
            assert len(cross) == 4
            pure_names = frozenset(n for issue in cross for n in issue)
            pure = conjunction(worker, [parity(worker, pure_names, 1), *(mixed(worker, g) for g in cross)])
            assert worker.and_(pure, worker.exists(worker.negate(endpoint[0]), pure_names)) == worker.negate(endpoint[0])
            q3_names = {n for k in third for n in issues[k]}
            recreated = one_odd(worker, [issues[k] for k in third])
            assert worker.and_(recreated, worker.exists(worker.negate(endpoint[0]), q3_names)) == worker.negate(endpoint[0])
            next_pairs, next_clauses = pairing(issue_groups(pure_names))
            next_state, next_ledger, failure = take(worker, endpoint, next_pairs, 117)
            assert failure is None
            fixed = {clause[0] for clause in next_clauses.values()}
            free = [record["issue"] for record in next_ledger if record["pair"] not in fixed]
            retained = frozenset(n for issue in free for n in issue)
            pure8 = conjunction(worker, [parity(worker, retained, 1), *(mixed(worker, g) for g in free)])
            assert len(free) == 8
            assert worker.and_(pure8, worker.exists(worker.negate(next_state[0]), retained)) == worker.negate(next_state[0])
            repeated = {"opening_ledger": prefix, "old_only_Q3": ledger, "pure4_then_pure8": next_ledger,
                        "price_for_both_after_opening": prod(row["price"] for row in (*ledger, *next_ledger)),
                        "pure4": sorted(pure_names), "pure8": sorted(retained)}
    assert repeated is not None
    return {"all_matchings_up_to_same_issue_slot_permutations": considered, "repeated": repeated}


if __name__ == "__main__":
    print(json.dumps(run(), default=str, separators=(",", ":")))
