"""Literal missing-word replay for the frozen matched-birth comparison."""

import argparse
import hashlib
import importlib.util
import json
import resource
import sys
import time
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb, log2, prod
from pathlib import Path


WORDS_PATH = (
    Path(__file__).resolve().parents[3]
    / "research/DRAWN-CHOICE-20261218-001/bench/words.py"
)
WORDS_SHA256 = "d17e58059390ef66e84b663b400acfd5b34fe0e214272b6002be046229993bde"
assert hashlib.sha256(WORDS_PATH.read_bytes()).hexdigest() == WORDS_SHA256
spec = importlib.util.spec_from_file_location("missing_words", WORDS_PATH)
words = importlib.util.module_from_spec(spec)
spec.loader.exec_module(words)


@cache
def count(root):
    if root < 2:
        return root
    _, zero, one = words.nodes[root]
    return count(zero) + count(one)


@cache
def table_hash(root):
    if root < 2:
        return str(root)
    name, zero, one = words.nodes[root]
    message = f"{name} {table_hash(zero)} {table_hash(one)}"
    return hashlib.sha256(message.encode()).hexdigest()


@cache
def parity_counts(root):
    if root < 2:
        return root, 0
    _, zero, one = words.nodes[root]
    even_zero, odd_zero = parity_counts(zero)
    even_one, odd_one = parity_counts(one)
    return even_zero + odd_one, odd_zero + even_one


def measure(root, mixed_sixes=False):
    labels = words.labels(root)
    live = len(labels)
    missing = count(root)
    output = {
        "live": live,
        "missing": missing,
        "missing_fraction_all_words": str(Fraction(missing, 2**live)),
        "allowed_deficit_bits": live - log2(2**live - missing),
        "table_sha256": table_hash(root),
    }
    if mixed_sixes:
        quotient, remainder = divmod(live, 6)
        assert not remainder
        for offset in range(0, live, 6):
            block = labels[offset:offset+6]
            assert block == list(range(block[0], block[0] - 6, -1))
            for value in (0, 1):
                assert not words.fixes(root, tuple((name, value) for name in block))
        baseline = 62**quotient
        # Mixed sixes contribute 30 even and 32 odd words each.
        even = (baseline + (-2)**quotient) // 2
        odd = baseline - even
        totals = parity_counts(root)
        output["missing_total_parity_counts_even_odd"] = totals
        output["missing_fraction_all_mixed_sixes"] = str(Fraction(missing, baseline))
        output["missing_fraction_by_total_parity_mixed_sixes"] = [
            str(Fraction(amount, reference)) for amount, reference in zip(totals, (even, odd))
        ]
    return output


def trim_caches():
    # Keep canonical nodes and all finished states. Transient recursion caches
    # hold references into those nodes and can be discarded without a replay.
    for fn in (words.differs_once, words.common, words.fixes, words.intersect):
        if fn.cache_info().currsize > 120_000:
            fn.cache_clear()


def live_menu(root):
    adjacency, _, eligible, pairs = words.menu(root)
    remaining = set(adjacency)
    parts = []
    cliques = True
    while remaining:
        first = min(remaining)
        visited = {first}
        pending = [first]
        for name in pending:
            unseen = set(words.positions(adjacency[name])) - visited
            pending.extend(unseen)
            visited.update(unseen)
        cliques &= all(adjacency[name].bit_count() == len(visited) - 1 for name in visited)
        parts.append(visited)
        remaining.difference_update(visited)
    encoded = json.dumps(sorted(adjacency.items())).encode()
    return {
        "eligible": eligible,
        "pairs": pairs,
        "part_sizes": sorted(map(len, parts), reverse=True),
        "parts_complete": cliques,
        "menu_sha256": hashlib.sha256(encoded).hexdigest(),
    }


@dataclass
class State:
    root: int
    fresh: int
    price_draws: bool = True

    def copy(self):
        return State(self.root, self.fresh, self.price_draws)

    def birth(self, pair, steps, stage):
        assert len(pair) == 2 and pair[0] != pair[1]
        live = set(words.labels(self.root))
        assert live.issuperset(pair)
        result = words.pay(self.root, *pair, self.fresh)
        issued = tuple(range(self.fresh, self.fresh + 6)) if result else ()
        row = {"stage": stage, "pair": pair, "issued": issued}
        if self.price_draws:
            first, second = pair
            adj, deg, eligible, all_pairs = words.menu(self.root)
            assert bool(result) == bool(adj[first] & (1 << second))
            price = (
                (Fraction(1, deg[first]) + Fraction(1, deg[second])) / eligible
                if result else Fraction(0)
            )
            row.update(eligible=eligible, pairs=all_pairs, degrees=[deg[first], deg[second]], price=str(price))
        steps.append(row)
        if result:
            assert set(words.labels(result)) == live.difference(pair).union(issued)
            self.root = result
            self.fresh += 6
        trim_caches()
        return issued


def demand(state, pair, steps, stage):
    issued = state.birth(pair, steps, stage)
    if not issued:
        raise RuntimeError(f"Required payment refused: {steps[-1]}")
    return issued


def named_price(steps):
    if steps and "price" not in steps[0]:
        return None
    return str(prod(Fraction(row["price"]) for row in steps))


def opens(word):
    return sum(word) % 2 or len(set(word)) == 1


def check_twelve(root):
    """Independently enumerate the 4,096 words after the first birth."""
    literal = set()
    for left in product(range(2), repeat=6):
        for right in product(range(2), repeat=6):
            if not any(opens(left + paid) and opens(paid + right)
                       for paid in product(range(2), repeat=2)):
                literal.add(sum(bit << name for name, bit in enumerate(left + right, 3)))

    def unfold(node, prefix):
        if node == 1:
            yield prefix
        if node > 1:
            name, zero, one = words.nodes[node]
            yield from unfold(zero, prefix)
            yield from unfold(one, prefix | (1 << name))

    assert literal == set(unfold(root, 0)) and len(literal) == 1920
    adj = words.menu(root)[0]
    for first, second in combinations(range(3, 15), 2):
        flip = (1 << first) | (1 << second)
        assert bool(adj[first] & (1 << second)) == any(w ^ flip in literal for w in literal)
    return {"missing_words": len(literal), "checked_pairs": 66}


def opening(k):
    state = State(words.seed(), 9)
    steps = []
    first = demand(state, (1, 2), steps, "seed")
    check = check_twelve(state.root)
    units = [tuple(range(3, 9)), first]
    separate = []
    for _ in range(0, k - 2, 2):
        p, q = units[:2]
        units = units[2:]
        for a, b in zip(p[:4], q[:4]):
            units.append(demand(state, (a, b), steps, "make_sixes"))
        separate.extend((p[4:], q[4:]))
    records = []
    for orig in units:
        a = demand(state, orig[:2], steps, "A")
        b = demand(state, orig[2:4], steps, "B")
        records.append((orig, a, b))
    return state, records, separate, {"check": check, "steps": steps, "price": named_price(steps)}


def matching(a, b, kind):
    if kind == "within":
        return [(a[0], a[1]), (b[0], b[1])]
    if kind == "across":
        return [(a[0], b[0]), (a[1], b[1])]
    assert kind == "crossed"
    return [(a[0], b[1]), (a[1], b[0])]


def doubles(state, names, steps, stage):
    assert len(names) % 2 == 0
    return [
        demand(state, names[i:i + 2], steps, stage)
        for i in range(0, len(names), 2)
    ]


def choose_and_replace(open_state, records, separate, switches, keep=False, reverse=False):
    state = open_state.copy()
    steps = []
    k = len(records)
    order = range(k - 1, -1, -1) if reverse else range(k)
    matches = [None] * k
    for i in order:
        _, a, b = records[i]
        kind = switches[i]
        if kind == "omit":
            state.fresh += 12
            continue
        x, y = [demand(state, pair, steps, "choice") for pair in matching(a, b, kind)]
        matches[i] = (x, y)
    original_live = set(words.labels(state.root))
    choices = steps.copy()
    steps.clear()

    d_units = [None] * k
    matching_children = [None] * k
    for i in order:
        orig, a, b = records[i]
        d_units[i] = demand(state, orig[4:], steps, "D")
        x_y = matches[i]
        offset = 2 if x_y else 0
        doubles(state, a[offset:], steps, "A remainder")
        doubles(state, b[offset:], steps, "B remainder")
        if x_y and not keep:
            x, y = x_y
            x_children = doubles(state, x, steps, "X replacement")
            y_children = doubles(state, y, steps, "Y replacement")
            matching_children[i] = (x_children[0], y_children[0])
        if x_y and keep:
            matching_children[i] = x_y
    for pair in (reversed(separate) if reverse else separate):
        demand(state, pair, steps, "separate pair")

    surviving = sorted(original_live.intersection(words.labels(state.root)))
    return state, d_units, matching_children, {
        "choices": choices,
        "choice_price": named_price(choices),
        "replacement": steps,
        "replacement_price": named_price(steps),
        "live_at_choices": len(original_live),
        "survivors": surviving,
    }


def read_prefix(state, issue, steps):
    a = demand(state, issue[:2], steps, "read double")
    b = demand(state, issue[2:4], steps, "read double")
    demand(state, (issue[4], a[0]), steps, "read third")
    return issue[5], b[0]


def read(state, issue, steps):
    return bool(state.birth(read_prefix(state, issue, steps), steps, "read trial"))


def read_all(start, d_units, order=None):
    state = start.copy()
    output = []
    if order is None:
        order = range(len(d_units))
    for i in order:
        steps = []
        pays = read(state, d_units[i], steps)
        output.append({"D": i, "pays": pays, "steps": steps, "price": named_price(steps)})
        if not pays:
            break
    return state, output


def d_projection(root, blocks):
    """Reachable literal weights, then exact word sums using block symmetry."""
    moves = {name: 7**i for i, block in enumerate(blocks) for name in block}
    for block in blocks:
        assert all(words.swap(root, block[0], name) for name in block[1:])

    @cache
    def possibilities(node):
        if node < 2:
            return node
        index, zero, one = words.nodes[node]
        return possibilities(zero) | (possibilities(one) << moves.get(index, 0))

    joint_words = 0
    joint_signs = set()
    individual = [set() for _ in blocks]
    for encoded in words.positions(possibilities(root)):
        weights = [(encoded // 7**i) % 7 for i in range(len(blocks))]
        joint_words += prod(comb(6, weight) for weight in weights)
        joint_signs.add("".join(str(weight % 2) for weight in weights))
        for seen, weight in zip(individual, weights):
            seen.add(weight)
    independent_word_count = prod(sum(comb(6, w) for w in support) for support in individual)
    independent_sign_count = prod(len({w % 2 for w in support}) for support in individual)
    return {
        "joint_words": joint_words,
        "separate_words_product": independent_word_count,
        "joint_signs": sorted(joint_signs),
        "separate_signs_product": independent_sign_count,
    }


def snapshot(state, blocks):
    result = measure(state.root, mixed_sixes=True)
    result.update(live_menu(state.root))
    result["D"] = [list(block) for block in blocks]
    result["projection"] = d_projection(state.root, blocks)
    return result


def compare(left, right):
    same_names = words.labels(left.root) == words.labels(right.root)
    result = {"same_names": same_names, "same_missing_table": left.root == right.root}
    if same_names:
        intersection = count(words.intersect(left.root, right.root))
        result["missing_only_left"] = count(left.root) - intersection
        result["missing_only_right"] = count(right.root) - intersection
        result["same_named_menu"] = words.menu(left.root)[0] == words.menu(right.root)[0]
    return result


def second_choices(start, descendants, modes):
    state = start.copy()
    steps = []
    for i, mode in enumerate(modes):
        x, y = descendants[i]
        for pair in matching(x, y, mode):
            demand(state, pair, steps, "second choice")
    return state, {"steps": steps, "price": named_price(steps)}


def fork_d(start, issue, mode):
    state = start.copy()
    steps = []
    a = demand(state, issue[:2], steps, "fork A")
    b = demand(state, issue[2:4], steps, "fork B")
    for pair in matching(a, b, mode):
        demand(state, pair, steps, "fork choice")
    downstream = demand(state, issue[4:], steps, "fork D")
    before_read = state.copy()
    readings = read_all(state, [downstream])[1]
    return before_read, {
        "steps": steps, "price": named_price(steps), "readings": readings,
        "new_D": d_projection(before_read.root, [downstream]),
    }


def product_controls(left, right, left_issue, right_issue):
    left, right = left.copy(), right.copy()
    left_prefix, right_prefix = [], []
    target = read_prefix(left, left_issue, left_prefix)
    assert target == read_prefix(right, right_issue, right_prefix)
    assert words.labels(left.root) == words.labels(right.root)
    left_adj = words.menu(left.root)[0]
    right_adj = words.menu(right.root)[0]
    assert not (left_adj[target[0]] & (1 << target[1]))
    assert right_adj[target[0]] & (1 << target[1])
    alternatives = {
        endpoint: {
            "common": list(words.positions(left_adj[endpoint] & right_adj[endpoint])),
            "left_only": list(words.positions(left_adj[endpoint] & ~right_adj[endpoint])),
            "right_only": list(words.positions(right_adj[endpoint] & ~left_adj[endpoint])),
        }
        for endpoint in target
    }
    actual_trace = []
    actual_paid = right.copy()
    actual = demand(actual_paid, target, actual_trace, "actual distinguishing payment")
    bypass_pair = (target[0], alternatives[target[0]]["common"][0])
    bypass = []
    for state in (left.copy(), right.copy()):
        steps = []
        product_issue = demand(state, bypass_pair, steps, "matched other payment")
        bypass.append({"steps": steps, "readings": read_all(state, [product_issue])[1]})
    return {
        "target": target, "left_prefix": left_prefix, "right_prefix": right_prefix,
        "partners_for_either_target_name": alternatives,
        "actual": {"steps": actual_trace, "readings": read_all(actual_paid, [actual])[1]},
        "bypass": bypass,
    }


def run(k, mode, selected=None, queries=None):
    open_state, records, separate, preparation = opening(k)
    origin = words.labels(open_state.root)
    assert all(name in origin for _, a, b in records for name in a[:2] + b[:2])
    assert len({name for _, a, b in records for name in a[:2] + b[:2]}) == 4 * k
    comparisons = []
    output = {"k": k, "mode": mode, "preparation": preparation, "rows": []}

    for switches in product(("across", "within"), repeat=k - 1):
        branch = "".join("1" if v == "within" else "0" for v in switches)
        if selected is not None and branch != selected:
            continue
        print(f"k={k} choices={branch} nodes={len(words.nodes)}", file=sys.stderr, flush=True)
        start, d_units, descendants, history = choose_and_replace(
            open_state, records, separate, (*switches, "across")
        )
        assert not history["survivors"]
        assert len(words.labels(start.root)) == 6 * (11*k + len(separate))
        cut = snapshot(start, d_units)
        row = {"choices": branch, "cut": cut, "history": history}
        if queries is None:
            row["readings"] = read_all(start, d_units)[1]
        else:
            state, trace = second_choices(start, descendants, queries)
            query_cut = {**measure(state.root), **live_menu(state.root)}
            trim_caches()
            state.price_draws = False
            row["queries"] = {
                "trace": trace, "cut": query_cut,
                "readings": read_all(state, d_units)[1],
            }
        output["rows"].append(row)
        comparisons.append((start, d_units, descendants))
        if mode == "pilot":
            break

    if mode == "controls":
        extras(open_state, records, separate, output)
    output["comparisons"] = [
        {"left": i, "right": j, **compare(comparisons[i][0], comparisons[j][0])}
        for i, j in combinations(range(len(comparisons)), 2)
    ]
    return output


def extras(open_state, records, separate, output):
    k = len(records)
    variants = [
        ("crossed", (*(("across",) * (k - 2)), "crossed", "across"), False, False),
        ("omitted", (*(("across",) * (k - 2)), "omit", "across"), False, False),
        ("reverse", ("across",) * k, False, True),
        ("intact", ("across",) * k, True, False),
    ]
    output["variants"] = {}
    base, all_d, all_xy, _ = choose_and_replace(open_state, records, separate, ("across",) * k)
    for key, switches, keep, reverse in variants:
        cut, d_units, _, history = choose_and_replace(open_state, records, separate, switches, keep, reverse)
        order = reversed(range(k)) if reverse else None
        output["variants"][key] = {
            "cut": snapshot(cut, d_units), "history": history,
            "readings": read_all(cut, d_units, order)[1],
            "compared_to_across": compare(base, cut),
        }
    switched = ("within",) + ("across",) * (k - 1)
    one_start, one_d, one_xy, _ = choose_and_replace(open_state, records, separate, switched)
    assert all_d == one_d and all_xy == one_xy
    assert k == 2, "The secondary switch and fork are tested at k=2."
    output["second_choices"] = {}
    for mode in ("across", "within", "crossed"):
        left, left_trace = second_choices(base, all_xy, (mode,))
        right, right_trace = second_choices(one_start, one_xy, (mode,))
        output["second_choices"][mode] = {
            **compare(left, right),
            "left": left_trace, "right": right_trace,
            "left_readings": read_all(left, all_d)[1],
            "right_readings": read_all(right, one_d)[1],
        }
    output["fork_D"] = {}
    left_prefix, first_left = read_all(base, all_d, range(k - 1))
    right_prefix, first_right = read_all(one_start, one_d, range(k - 1))
    assert all(row["pays"] for row in first_left + first_right)
    for mode in ("across", "within"):
        left, left_trace = fork_d(left_prefix, all_d[-1], mode)
        right, right_trace = fork_d(right_prefix, one_d[-1], mode)
        output["fork_D"][mode] = {**compare(left, right), "left": left_trace, "right": right_trace}
    output["distinguishing_product"] = product_controls(
        left_prefix, right_prefix, all_d[-1], one_d[-1]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("k", type=int, choices=(2, 4))
    parser.add_argument("mode", choices=("pilot", "core", "controls"))
    parser.add_argument("--choices", help="Run one indexed matching string, with within=1.")
    parser.add_argument("--keep", help="After replacement, keep the variable choices at 1 and erase those at 0.")
    args = parser.parse_args()
    if args.choices is not None and (len(args.choices) != args.k - 1 or set(args.choices) - {"0", "1"}):
        parser.error("--choices must give one bit per variable unit")
    if args.mode == "controls" and (args.k != 2 or args.choices is not None):
        parser.error("controls covers both branches at k=2")
    if args.keep is not None and (len(args.keep) != args.k - 1 or set(args.keep) - {"0", "1"}):
        parser.error("--keep must give one bit per variable unit")
    if args.keep is not None and args.mode == "controls":
        parser.error("controls has its own matched keep and erase payments")
    started = time.monotonic()
    queries = tuple("within" if bit == "1" else "across" for bit in args.keep) if args.keep else None
    output = run(args.k, args.mode, args.choices, queries)
    if args.keep:
        output["keep"] = args.keep
    output["resources"] = {
        "wall_seconds": round(time.monotonic() - started, 3),
        "max_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "word_nodes": len(words.nodes),
        "words_sha256": WORDS_SHA256,
    }
    print(json.dumps(output, separators=(",", ":")))


if __name__ == "__main__":
    main()
