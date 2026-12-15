"""Read the attainable parities of a named closure in complete missing words.

With a proposed flip, require the same exterior word, except for those flips,
to be missing as well. Each incidence table has a fixed total parity. Thus the
change on its link to its parent equals the parity of all exterior flips below
that link. This determines all link changes without guessing. Each subsequent
message records the parent bit and the parity of the marked exterior letters.
"""
from itertools import product
import json
import sys
from controls import HERE, SEED, pay, read_menus, legal
from sample_engine import make_incidence, holder_words, missing_count, traversal


def supports(incidence, marked, flip):
    order, parents = traversal(incidence)
    holders = len(incidence.exterior)
    message = {}
    change = {}
    for table in reversed(order):
        up = parents[table]
        if table < holders:
            names, links = incidence.exterior[table], incidence.links[table]
            outside_mask = sum(1 << i for i, n in enumerate(names) if n in flip)
            marked_mask = sum(1 << i for i, n in enumerate(names) if n in marked)
            change[up] = (outside_mask.bit_count() + sum(change[u] for u in links if u != up)) % 2
            delta = outside_mask | sum(change[u] << i for i, u in enumerate(links, len(names)))
            rows = set(holder_words(len(names)+len(links), incidence.constant_rows[table]))
            feasible = set()
            for word in rows:
                if word ^ delta not in rows:
                    continue
                parities = {(word & marked_mask).bit_count() % 2}
                outgoing = 0
                for slot, u in enumerate(links, len(names)):
                    bit = (word >> slot) & 1
                    if u == up:
                        outgoing = bit
                    else:
                        parities = {p ^ q for p in parities for b, q in message[u] if b == bit}
                feasible.update((outgoing, p) for p in parities)
        else:
            links = incidence.block_holders[table - holders]
            change[up] = sum(change[u] for u in links if u != up) % 2
            feasible = {((len(links)-1) % 2, 0)}
            for u in links:
                if u != up:
                    feasible = {(a ^ b, p ^ q) for a, p in feasible for b, q in message[u]}
        message[up] = feasible
    assert change[None] == 0
    return sorted(p for b, p in message[None] if b == 0)


def physical_closure(tape, six, unpaid):
    names = set(six)
    for x, y, *fresh in tape[1:]:
        if x in names and y in names:
            names.update(fresh)
    return names & unpaid


def check(row, ways, alternative, read_retained=False):
    tape = [SEED]
    for pair in row["prelude"]:
        pay(tape, *pair)
    receipts = [step[2:] for step in tape[1:]]
    retained = [(7, 8)] + [six[4:6] for six in receipts if six[0] not in row["contrib_sixes"]]
    for way, u in zip(ways, row["contrib_sixes"]):
        v = pay(tape, u, u+1)[0]
        pair = (u+2, u+3) if way == "A" else ((u+2, v) if alternative == "B" else (v, v+1))
        pay(tape, *pair)
    joins = [pay(tape, *pair) for pair in row["tape"][:row["k"]]]
    for pair in row["tape"][row["k"]:]:
        pay(tape, *pair)
    menu = read_menus(tape)
    unpaid = set(menu)
    target = physical_closure(tape, joins[0], unpaid)
    probe = set(row["probe"])
    assert probe <= target
    incidence = make_incidence(tape)
    support = supports(incidence, target, set())
    with_flip = supports(incidence, target, probe)
    assert bool(with_flip) == legal(menu, *row["probe"])
    result = {"target_missing_word_parities": support, "target_two_flip_parities": with_flip,
              "outside_missing_word_parities": supports(incidence, unpaid-target, set()),
              "target_unpaid": len(target)}
    if alternative == "B":
        k = row["k"]
        factors = ([(0, 2)] * (k-2) + [(900, 1920) if way == "A" else (0, 1860) for way in ways]
                   + [(0, 1729800)] * (k-1) + [(115320, 55800)])
        even, odd = 1, 0
        for local_even, local_odd in factors:
            even, odd = even*local_even + odd*local_odd, even*local_odd + odd*local_even
        predicted = (even, odd)[k % 2]
        actual = missing_count(incidence)
        assert actual == predicted
        result["missing_words"] = actual
    if read_retained:
        result["retained_pair_parities"] = {str(tuple(pair)): supports(incidence, set(pair), set())
                                            for pair in retained}
    return result


if __name__ == "__main__":
    data = {}
    if sys.argv[1:] == ["--one-larger"]:
        from literal_three import tree_tape
        k = 13
        tape = tree_tape(k)
        row = {"k": k, "prelude": [b.pair for b in tape.prelude], "contrib_sixes": [s[0] for s in tape.contributions],
               "tape": [b.pair for b in tape.common], "probe": tape.probe}
        labels = ["A"*k, "B"*k, "C"*k] + ["B"*i + "A" + "B"*(k-i-1) for i in range(k)]
        for label in labels:
            data[label] = check(row, label, "C" if "C" in label else "B", read_retained=True)
    else:
        for variant in ("B", "C"):
            file = sorted((HERE.parent/"results").glob(f"tree_ref_{variant}_3_*.json"))[0]
            for row in json.loads(file.read_text())[:2]:
                k = row["k"]
                data[f"{k}_{variant}"] = {"".join(ways): check(row, ways, variant)
                                          for ways in product(("A", variant), repeat=k)}
    print(json.dumps(data, indent=2))
