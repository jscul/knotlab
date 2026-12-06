"""Replay signed holder availability on the eight sealed actual tapes."""

import argparse
import gzip
import hashlib
import json
import subprocess
from collections import Counter
from contextlib import ExitStack
from pathlib import Path

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
SEAL = "87dabfb2345147d5e59880035831f36cfa614038"
FORK = f"research/{SCOPE}/reader/fork.json"
STREAMS = f"artifacts/{SCOPE}/{SCOPE}-E001_free/streams"
MARK, END = 65, 112
S, R, Q = (46, 4, 44, 25), (3, 4, 44, 25), (3, 4, 18, 25)
SIGNS = ("1110", "0001")
ALIGNED = dict(zip(SIGNS, ("0110", "1001")))
ROLES = {"omit_65": "omit_65", "omit_58": "bare_K", "omit_D": "omit_D", "omit_J": "omit_J"}
CUTS = ((3, 44, 46), (6, 15, 44), (4, 13, 21), (14, 23, 28))
SLOTS = (1, 3)
REVERSE = {"omit_65": 46, "omit_58": 44}


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def stage_digest(stage):
    return sha(json.dumps(stage, separators=(",", ":")).encode("ascii"))


def read_sealed(path, hashes):
    raw = subprocess.check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    hashes[path] = sha(raw)
    return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)


def literal(name, bit, shift=0):
    variable = name + 1 + (shift if name >= 27 else 0)
    return variable if int(bit) else -variable


def pins(names, word, shift=0):
    return [literal(name, bit, shift) for name, bit in zip(names, word, strict=True)]


def cnf(stage, shift=0):
    return [pins(knot, word, shift) for knot in stage for word in ("111", "000")]


def source_check(raw):
    """Pin the retained names and rule out either direction of a source-word mismatch."""
    checked = {}
    with ExitStack() as stack:
        for role, axes in (("omit_58", R), ("omit_D", Q), ("omit_J", Q)):
            solver = stack.enter_context(Minisat22(bootstrap_with=cnf(raw[role])))
            for slot in SLOTS:
                for sign in SIGNS:
                    old = pins(axes, ALIGNED[sign])
                    current = pins(S, sign)
                    retained = [pin for i, pin in enumerate(current) if i != slot]
                    assert solver.solve(assumptions=current + old)
                    assert all(not solver.solve(assumptions=current + [-pin]) for pin in old)
                    assert not solver.solve(assumptions=retained + old + [-current[slot]])
            checked[role] = len(SLOTS) * len(SIGNS)
    return checked


def source_words(solvers):
    result = {role: [sign for sign in SIGNS if solver.solve(assumptions=pins(S, sign))]
              for role, solver in solvers.items()}
    assert all(len(words) in (0, 2) for words in result.values())
    return result


def masks(solvers, holder, shift=0):
    result = []
    for role, solver in solvers.items():
        signed = []
        for sign in SIGNS:
            units = pins(S, sign)
            if shift:
                units += [literal(name, int(sign[S.index(name)]) ^ (name == REVERSE[role]), shift)
                          for name in (46, 44)]
            value_mask = 0
            for bit in (0, 1):
                test = units + [literal(holder, bit)]
                if shift:
                    test.append(literal(holder, bit, shift))
                if solver.solve(assumptions=test):
                    value_mask |= 1 << bit
            signed.append(value_mask)
        complement = ((signed[0] & 1) << 1) | ((signed[0] & 2) >> 1)
        assert signed[1] == complement
        result.append(signed[0])
    return result


def intersects(arms):
    common = 3
    for arm_mask in arms:
        common &= arm_mask
    return common


def payment(reading, step, receipt):
    passed = {role: arm["passes"] for role, arm in step["arms"].items()}
    assert all(not value or step["arms"][role]["drawn_used"] for role, value in passed.items())
    status = [reading["all_fourteen_paid"], reading["governing_ten_paid"],
              [passed[native] for native in ROLES.values()]]
    assert status[0] == all(passed[role] for role in receipt["primary_paid_roles"])
    assert status[1] == all(passed[role] for role in receipt["governing_ten_roles"])
    return status


def replay_stream(index, fork, raw, hashes):
    folder = f"{STREAMS}/stream-{index}"
    tape = read_sealed(f"{folder}/physical.json", hashes)
    receipt = read_sealed(f"{folder}/readings.json.gz", hashes)
    stage = list(fork["stage"])
    start_hash = stage_digest(stage)
    assert tape["group"] == index and tape["birth_offset"] == receipt["start"] == MARK
    assert tape["whole_source_stage"] == receipt["fork_stage_sha256"] == start_hash
    assert tape["terminal_absolute_birth"] == receipt["end"] == END
    assert len(tape["births"]) == END - MARK
    seen = {name for knot in stage for name in knot}
    assert seen == set(range(48))
    shift = 1 + max(name for knot in stage + tape["births"] for name in knot)
    born = {}
    uses, closures = [], []
    prior_payment = [True, True, [True] * len(ROLES)]
    with ExitStack() as stack:
        solvers = {role: stack.enter_context(Minisat22(bootstrap_with=cnf(laws)))
                   for role, laws in raw.items()}
        twin_solvers = {role: stack.enter_context(Minisat22(bootstrap_with=cnf(raw[role]) + cnf(stage, shift)))
                        for role in REVERSE}
        prior_words = source_words(solvers)
        assert all(words == list(SIGNS) for words in prior_words.values())

        steps = zip(tape["births"], tape["new_accepted_events"], receipt["prefixes"],
                    receipt["retained_steps"], strict=True)
        for birth, (knot, event, reading, step) in enumerate(steps, MARK + 1):
            assert birth == event["absolute_birth"] == reading["birth"] == step["birth"]
            assert knot == event["knot"] == reading["knot"] == step["knot"]
            payer = event["held_pair"]
            assert payer == reading["payer"] == step["payer"]
            assert set(payer) < set(knot) and any(set(payer) < set(law) for law in stage)
            assert event["verdict"] == "accepted"

            holders = sorted(set(knot) & born.keys())
            assert holders == reading["eligible_holders"]
            before = {h: masks(solvers, h) for h in holders}
            paired_before = {h: masks(twin_solvers, h, shift) for h in holders}
            stage.append(knot)
            assert stage_digest(stage) == event["stage_sha256"]
            for solver in solvers.values():
                solver.append_formula(cnf([knot]))
            for solver in twin_solvers.values():
                solver.append_formula(cnf([knot]) + cnf([knot], shift))

            paid = payment(reading, step, receipt)
            after_words = source_words(solvers)
            for j, (role, native) in enumerate(ROLES.items()):
                old_word = {sign: sign for sign in SIGNS} if role == "omit_65" else ALIGNED
                assert {old_word[sign] for sign in prior_words[role]} == set(reading["source_signs_open_before"][native])
                assert {old_word[sign] for sign in after_words[role]} == set(reading["source_signs_open"][native])
                assert set(after_words[role]) <= set(prior_words[role])
                if prior_words[role] and not after_words[role]:
                    closures.append({"birth": birth, "role": role, "knot": knot, "payer": payer,
                                     "arm_paid_before": prior_payment[2][j], "arm_paid_after": paid[2][j],
                                     "fourteen_paid": paid[0], "ten_paid": paid[1]})

            for h in holders:
                after = masks(solvers, h)
                paired_after = masks(twin_solvers, h, shift)
                assert all((new & ~old) == 0 for old, new in zip(before[h] + paired_before[h], after + paired_after))
                for position in (0, 1):
                    assert (paired_before[h][position] & ~before[h][position]) == 0
                    assert (paired_after[position] & ~after[position]) == 0
                uses.append({"birth": birth, "holder": h, "introduced": born[h], "knot": knot, "payer": payer,
                             "before": before[h], "after": after, "common": [intersects(before[h]), intersects(after)],
                             "mates_before": paired_before[h], "mates_after": paired_after,
                             "paid_before": prior_payment, "paid_after": paid})

            born.update({name: birth for name in set(knot) - seen})
            seen.update(knot)
            prior_words, prior_payment = after_words, paid

    assert stage_digest(stage) == tape["stage_sha256"]
    archived_closures = receipt["source_word_first_closed"]
    assert {ROLES[row["role"]]: row["birth"] for row in closures} == {
        role: birth for role, birth in archived_closures.items() if role in ROLES.values()
    }
    return {"stream": index, "physical_births": END - MARK, "source_word_closures": closures, "uses": uses}


def distribution(pairs):
    counts = Counter(tuple(pair) for pair in pairs)
    return {
        "before_0_1_2_bits": [sum(count for (a, _), count in counts.items() if a == n) for n in range(3)],
        "after_0_1_2_bits": [sum(count for (_, b), count in counts.items() if b == n) for n in range(3)],
        "transitions": {f"{a}->{b}": count for (a, b), count in sorted(counts.items())},
    }


def first_by_arm(rows):
    result = {}
    for role in ROLES:
        matching = [row for row in rows if row["role"] == role]
        first = min((row["birth"] for row in matching), default=None)
        result[role] = [row for row in matching if row["birth"] == first]
    return result


def summarize(streams):
    rows = [{"stream": stream["stream"], **row} for stream in streams for row in stream["uses"]]
    pairs = [[mask.bit_count() for mask in row["common"]] for row in rows]
    births = {}
    common_drops, arm_drops = [], []
    for row, pair in zip(rows, pairs, strict=True):
        key = row["stream"], row["birth"]
        prior = births.get(key, (0, 0))
        births[key] = [max(old, new) for old, new in zip(prior, pair, strict=True)]
        context = {key: row[key] for key in ("stream", "birth", "holder", "knot", "payer", "paid_after")}
        losses = {role: old & ~new for role, old, new in zip(ROLES, row["before"], row["after"])}
        arm_drops.extend({**context, "role": role, "lost_bit_mask": lost} for role, lost in losses.items() if lost)
        if pair[0] != pair[1]:
            lost_common = row["common"][0] & ~row["common"][1]
            common_drops.append({**context, "common": row["common"],
                                 "responsible_arms": [role for role, lost in losses.items() if lost_common & lost]})

    closures = [{"stream": stream["stream"], **row}
                for stream in streams for row in stream["source_word_closures"]]

    def paired_counts(n):
        return distribution([(row["common"][0] & intersects(row["mates_before"][:n])).bit_count(),
                             (row["common"][1] & intersects(row["mates_after"][:n])).bit_count()] for row in rows)

    return {
        "holder_uses": len(rows),
        "distinct_physical_births_with_use": len(births),
        "intersection_on_holder_uses": distribution(pairs),
        "intersection_on_best_holder_at_each_birth": distribution(births.values()),
        "intersection_on_fourteen_paid_uses": distribution(pair for row, pair in zip(rows, pairs) if row["paid_after"][0]),
        "intersection_with_required_same_original_65_mate": paired_counts(1),
        "intersection_with_both_same_original_mates": paired_counts(2),
        "common_bit_drops": common_drops,
        "earliest_holder_bit_drops_by_arm": first_by_arm(arm_drops),
        "earliest_entire_word_closures_by_arm": first_by_arm(closures),
    }


def run():
    hashes = {}
    fork = read_sealed(FORK, hashes)
    assert fork["birth"] == MARK and fork["new_draws"] == 0
    assert len(fork["stage"]) == 99 and stage_digest(fork["stage"]) == fork["fork_stage_sha256"]
    assert [list(axes) for axes in (S, R, Q)] == [fork["configuration"][label] for label in ("S", "R", "Q")]
    assert list(SLOTS) == fork["configuration"]["slots"]
    raw = {}
    for (role, native), knot in zip(ROLES.items(), CUTS, strict=True):
        cuts = fork["cuts"][native]
        assert len(cuts) == 1 and fork["stage"][cuts[0]] == list(knot)
        raw[role] = [law for i, law in enumerate(fork["stage"]) if i not in cuts]

    alignment = source_check(raw)
    with Minisat22(bootstrap_with=cnf(fork["stage"])) as intact:
        assert all(not intact.solve(assumptions=pins(S, sign)) for sign in SIGNS)
    streams = [replay_stream(index, fork, raw, hashes) for index in range(8)]
    return {
        "archive_seal": SEAL,
        "sealed_inputs_sha256": hashes,
        "source_axes": S,
        "checked_signs": SIGNS,
        "role_order": list(ROLES),
        "alignment_checks_at_fork": alignment,
        "slot_order": SLOTS,
        "paired_order": list(REVERSE),
        "holder_mask_bits": {"1": "holder=0", "2": "holder=1"},
        "payment_columns": ["all_fourteen", "governing_ten", "actual_payer_passes_in_role_order"],
        "summary": summarize(streams),
        "streams": streams,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write availability.json")
    args = parser.parse_args()
    result = run()
    encoded = (json.dumps(result, separators=(",", ":")) + "\n").encode("ascii")
    receipt = Path(__file__).with_suffix(".json")
    if args.write:
        receipt.write_bytes(encoded)
    else:
        assert receipt.read_bytes() == encoded, "availability receipt does not replay"
    print(json.dumps({key: value for key, value in result["summary"].items() if key.startswith("intersection_")
                      or key in ("holder_uses", "distinct_physical_births_with_use")}, indent=2))
    print(sha(encoded))


if __name__ == "__main__":
    main()
