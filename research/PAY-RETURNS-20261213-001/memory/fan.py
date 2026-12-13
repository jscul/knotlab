"""Replay the named fan from the eight-name seed and check every joint flip."""

import argparse
import importlib.util
from itertools import product
from pathlib import Path


SPENDING = Path(__file__).resolve().parents[2] / "WHICH-CHOICE-20261212-001/spending/check.py"
SPEC = importlib.util.spec_from_file_location("fan_word_witness", SPENDING)
WITNESS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WITNESS)
R = WITNESS.R


def schedule(width, third_single=False):
    rows = []
    watches = {}

    def pay(role, inputs, watch=None):
        birth = R.step(role, inputs, 9 + 6 * len(rows))
        rows.append(birth)
        if watch is not None:
            watches[role] = watch
        return birth.output

    for number, pair in enumerate(((1, 2), (3, 9), (4, 10), (5, 11), (6, 7)), 1):
        seed_six = pay(f"opening {number}", pair)
    private = pay("high B", seed_six[:2])
    q = pay("high D", seed_six[2:4])
    sister = pay("high C", seed_six[4:])
    i = pay("high I", private[:2])
    s = pay("high S", private[2:4])
    t = pay("high T", i[:2])
    w = pay("high W", (private[4], i[2]))
    pay("high J", (t[0], w[0]))
    h = pay("h", (s[0], i[3]), (sister[0], q[0]))

    a = pay("A", q[:2])
    b = pay("B", q[2:4])
    d = pay("G", (a[0], b[0]), (q[4], b[2]))
    pay("expire h", h[:2])
    v = a[1:]
    x = pay("X", (v[0], b[1]))
    tip = pay("U0", v[1:3])
    fours = []
    for number in range(1, 2 * width + 1):
        fours.append(tip[2:])
        tip = pay(f"U{number}", tip[:2])
    blocks = []
    for j in range(width):
        start = 2 * j
        odd, even = fours[start : start + 2]
        z = pay(f"Z{j + 1}", (odd[0], even[0]))
        blocks.append((even, z))
    spare = pay("f", (tip[0], x[0]), (v[3], b[2]))
    pay("expire G", d[:2])

    if third_single:
        assert width == 2
        even, later_z = blocks[1]
        earlier_z = blocks[0][1]
        pay("e", (even[1], earlier_z[0]), (even[2], b[2]))
        spare = pay("expire f", (spare[0], later_z[0]))
        spare = pay("first single", (earlier_z[1], spare[0]))
        spare = pay("second single", (earlier_z[2], spare[0]))
        pay("third single", (earlier_z[3], spare[0]), (earlier_z[4], spare[1]))
        return rows, watches

    for j, (even, z) in enumerate(blocks, 1):
        pay(f"e{j}", (even[1], z[0]), (even[2], z[-1]))
    for j, (_, z) in enumerate(blocks, 1):
        first = pay(f"first single {j}", (z[1], spare[0]))
        spare = pay(f"second single {j}", (z[2], first[0]))
        child = pay(f"Q{j}", z[3:5])
        a = pay(f"child A{j}", child[:2])
        b = pay(f"child B{j}", child[2:4])
        pay(f"l{j}", (a[0], b[0]), (child[4], a[1]))
    return rows, watches


def offered(state, pairs):
    assert all(set(pair) <= state.live for pair in pairs)
    diagram, missing = R.missing_diagram(state)
    return R.POLICY.joint(diagram, missing, pairs)


def check_joint_words(state, pairs):
    """Pick one common word, then evaluate each choice against the full missing table."""
    assert offered(state, pairs)
    diagram, missing = R.missing_diagram(state)
    common = missing
    for pair in pairs:
        common = diagram.both(common, R.POLICY.flip(diagram, common, pair))
    base = WITNESS.one_word(diagram, common, state.live)
    watched_names = [name for pair in pairs for name in pair]
    assert len(set(watched_names)) == 2 * len(pairs)
    settings = set()
    for switches in product((0, 1), repeat=len(pairs)):
        word = base.copy()
        for (a, b), switch in zip(pairs, switches):
            word[a] ^= switch
            word[b] ^= switch
        assert diagram.evaluate(missing, word), switches
        settings.add(tuple(word[name] for name in watched_names))
    assert len(settings) == 2 ** len(pairs)
    return len(settings)


def replay(width, third_single=False):
    rows, watches = schedule(width, third_single)
    index = {row.role: number for number, row in enumerate(rows)}
    assert len(index) == len(rows)
    child_losses = [f"e{j}" for j in range(1, width + 1)]
    returns = [f"l{j}" for j in range(1, width + 1)]
    sixes = {f"Q{j}" for j in range(1, width + 1)}
    before = {}
    state = R.POLICY.seed()
    for row in rows:
        if row.role in watches:
            before[row.role] = state
            assert offered(state, [watches[row.role]]), (row.role, "actual before")
        state = R.write(state, row)[0]
        if row.role in watches:
            assert not offered(state, [watches[row.role]]), (row.role, "actual after")
        if row.role in sixes:
            assert set(R.modes(state, [row.output])) == {"0"}, row.role
        if row.role == child_losses[-1]:
            assert all(not offered(state, [watches[role]]) for role in child_losses)
    assert len(state.live) == 8 + 4 * len(rows)

    def omit(source, targets, expiry=None, odd_six=None):
        omitted = before[source]
        start = index[source] + 1
        stop = index[targets[-1]] + 1
        for row in rows[start:stop]:
            if row.role in targets:
                assert offered(omitted, [watches[row.role]]), (source, row.role, "before")
            omitted = R.write(omitted, row)[0]
            if row.role in targets:
                assert offered(omitted, [watches[row.role]]), (source, row.role, "after")
            if row.role == odd_six:
                assert set(R.modes(omitted, [row.output])) == {"0", "1"}, (source, odd_six)
        if expiry is not None:
            assert index[expiry] == index[targets[-1]] + 1
            attempt = rows[index[expiry]]
            missing_inputs = set(attempt.pair) - omitted.live
            assert missing_inputs and missing_inputs <= set(rows[index[source]].output)
            lost, receipt = omitted.attempt(attempt)
            assert lost is None and set(receipt["unavailable_names"]) == missing_inputs
        return omitted

    omit("h", ["G"], expiry="expire h")
    omit("G", ["f"], expiry="expire G")
    if third_single:
        omit("f", ["e"], expiry="expire f")
        omit("e", ["third single"])
        print(f"Width 2 third-single control passed at row {index['third single'] + 1}")
        return

    omitted = omit("f", child_losses, expiry="first single 1")
    probes = [watches[role] for role in child_losses]
    joint_count = check_joint_words(omitted, probes)
    for j, (child, target) in enumerate(zip(child_losses, returns), 1):
        omit(child, [target], odd_six=f"Q{j}")
    print(f"Width {width} gave {joint_count} joint words for {probes} at one exterior. "
          f"Child omissions passed through row {len(rows)} with {len(state.live)} names.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, choices=(1, 2, 3), help="default is all three")
    requested = parser.parse_args().width
    widths = (1, 2, 3) if requested is None else (requested,)
    for width in widths:
        replay(width)
        if width == 2:
            replay(width, third_single=True)
