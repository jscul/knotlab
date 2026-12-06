"""Replay an old forcing pair and a synthetic faithful shared-pair append.

For a roster A on old names and a holder h with sole prior knot (p,r,h),
pinning h=t leaves two completion cases after adding (p,x,h):
  A admits p=1-t, or A admits p=t and r=x=1-t.
Each case includes the same old pins. Before the append only r=1-t is
required in the second case. All old states extend with h=1-p.

Two written knots (p,u,v) and (x,u,v) are a stronger obstruction independent
of r. Setting u=v=s forces p=x=1-s, so (p,x,h) forbids h=1-s. The missing
word on (u,v,h) is mixed, which every faithful stage must admit.

Under old triple faithfulness, this is the only way for the old roster plus
(p,x,h) alone to force a hole on another triple. Losing (u,v,h) at h=t
requires the two old pins to force both p and x to t. If a pin already fixes
one of p,x to t, triple faithfulness forbids forcing the other to match it.
Otherwise forcing either one requires the two pins both to be 1-t and its
supporting triple to be written. The sole-incidence identity above also
covers additional holes that use the introduction.
"""

import argparse
import hashlib
import json
import subprocess
from itertools import combinations, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCOPE = HERE.parent.name
SEAL = "47e9b9bc00743268ea4eabe4e521611ef6acf05d"
FORK = f"research/{SCOPE}/reader/fork.json"
STREAMS = f"artifacts/{SCOPE}/{SCOPE}-E001_free/streams"
P, X = 4, 25
SOURCE_PAIR = (13, 29)
BASE_COUNT = 34


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def stamp(stage):
    return sha(json.dumps(stage, separators=(",", ":")).encode("ascii"))


def sealed(path, sources):
    raw = subprocess.check_output(["git", "show", f"{SEAL}:{path}"], cwd=ROOT)
    sources[path] = sha(raw)
    return json.loads(raw)


def forcing_pairs(stage, name):
    return {tuple(v for v in knot if v != name): i for i, knot in enumerate(stage) if name in knot}


def old_support(stage):
    pay = forcing_pairs(stage, P)
    outside = forcing_pairs(stage, X)
    common = sorted(pay.keys() & outside.keys())
    assert common == [SOURCE_PAIR]
    assert not any({P, X} <= set(knot) for knot in stage)
    ordinals = [pay[SOURCE_PAIR], outside[SOURCE_PAIR]]
    return {"common_old_pairs": common, "pay_pair_4_25_already_held": False,
            "witness_knots": [{"knot": stage[i], "roster_index": i, "upper_birth": i - BASE_COUNT + 1}
                              for i in ordinals]}


def census_sources():
    sources = {}
    fork = sealed(FORK, sources)
    fixed = tuple(map(tuple, fork["stage"]))
    assert len(fixed) == BASE_COUNT + 99 and stamp(fixed) == fork["fork_stage_sha256"]
    rows = [{"through_birth": 99, "ordered_sha256": stamp(fixed), **old_support(fixed)}]
    for stream, next_birth, holder, partner in ((6, 112, 63, 19), (7, 104, 60, 26)):
        tape = sealed(f"{STREAMS}/stream-{stream}/physical.json", sources)
        count = next_birth - 100
        assert tape["group"] == stream and tape["birth_offset"] == 99 and tape["whole_source_stage"] == stamp(fixed)
        before = fixed + tuple(map(tuple, tape["births"][:count]))
        checkpoint = tape["new_accepted_events"][count - 1]
        assert checkpoint["absolute_birth"] == next_birth - 1 and stamp(before) == checkpoint["stage_sha256"]
        intro = tuple(sorted((P, partner, holder)))
        assert [law for law in before if holder in law] == [intro]
        assert not any({X, partner} <= set(law) for law in before)
        target = (*SOURCE_PAIR, holder)
        assert target not in before
        rows.append({"stream_index": stream, "through_birth": next_birth - 1,
                     "ordered_sha256": stamp(before), "holder": holder, "only_holder_knot": intro,
                     "outside_and_intro_partner_already_held": False,
                     "unwritten_triple_forced_missing_by_identity": target,
                     "words_forced_missing_by_identity": ["001", "110"], **old_support(before)})
    return sources, rows


def states(knots, names):
    assignments = (dict(zip(names, row)) for row in product((0, 1), repeat=len(names)))
    return [state for state in assignments if all(0 < sum(state[name] for name in knot) < 3 for knot in knots)]


def word(state, axes):
    return "".join(str(state[name]) for name in axes)


def read(states_, axes):
    return {word(state, axes) for state in states_}


def fragment():
    laws = ("puv", "xuv", "pxh")
    names = "uvhpx"
    full = states(laws, names)
    result = []
    for forbidden, surviving in (("001", "000"), ("110", "111")):
        assert forbidden not in read(full, "uvh") and surviving in read(full, "uvh")
        withdrawals = {}
        for removed in laws:
            proper = states([knot for knot in laws if knot != removed], names)
            witness = next(state for state in proper if word(state, "uvh") == forbidden)
            withdrawals[removed] = word(witness, names)
        result.append({"forbidden_word": forbidden, "surviving_at_same_u_v": surviving,
                       "one_withdrawal_full_states": withdrawals})
    flip = str.maketrans("01", "10")
    for knot in laws:
        low = result[0]["one_withdrawal_full_states"][knot]
        high = result[1]["one_withdrawal_full_states"][knot]
        assert low.translate(flip) == high
    return {"knots": laws, "target_order": "uvh", "full_state_order": names, "signed_checks": result}


def synthetic():
    start, intro, appended = ("abp", "bcx", "prx"), "prh", "pxh"
    assert set("pr") < set(intro) and set("pr") < set(start[-1])
    assert set("ph") < set(appended) and set("ph") < set(intro)
    rosters = (start, start + (intro,), start + (intro, appended))
    names = "abchprx"
    summaries, rows = [], []
    for roster in rosters:
        present = [name for name in names if any(name in knot for knot in roster)]
        models = states(roster, present)
        rows.append(models)
        written = {frozenset(knot) for knot in roster}
        triples = list(combinations(present, 3))
        for triple in triples:
            required = {f"{i:03b}" for i in range(8)}
            if frozenset(triple) in written:
                required -= {"000", "111"}
            assert read(models, triple) == required
        summaries.append({"knots": roster, "states": len(models), "written_with_all_six": len(written),
                          "unwritten_with_all_eight": len(triples) - len(written)})

    base, before, after = rows
    old_names = names.replace("h", "")
    assert read(base, old_names) == read(before, old_names) == read(after, old_names)
    for pair in combinations(old_names, 2):
        pins = read(base, pair)
        for pin, sign in product(pins, (0, 1)):
            old = [state for state in base if word(state, pair) == pin]
            branch_1 = any(state["p"] != sign for state in old)
            branch_2 = [state for state in old if state["p"] == sign and state["r"] != sign]
            pinned_word = f"{pin}{sign}"
            assert (pinned_word in read(before, (*pair, "h"))) == (branch_1 or bool(branch_2))
            assert (pinned_word in read(after, (*pair, "h"))) == (branch_1 or any(state["x"] != sign for state in branch_2))

    reading = "abch"
    pre, post = read(before, reading), read(after, reading)
    assert len(pre) == 16 and pre - post == {"0001", "1110"}
    witnesses = {}
    for lost in sorted(pre - post):
        support = [state for state in before if word(state, reading) == lost]
        mates = [{**state, "h": 1 - state["h"]} for state in support]
        assert support and all(mate in after for mate in mates)
        witnesses[lost] = [{"before": word(state, names), "intact_h_flipped": word(mate, names)}
                           for state, mate in zip(support, mates, strict=True)]
    return {"synthetic": True, "prefixes": summaries, "introduced_on": "pr", "appended_on": "ph",
            "full_state_order": names, "reading": reading, "support_and_mates": witnesses,
            "checked_sole_incident_completion_identity": True}


def run():
    refs, snapshots = census_sources()
    return {"archive_seal": SEAL, "archive_sha256": refs, "outside_25_old_incidence_only": snapshots,
            "abstract_three_knot_obstruction": fragment(), "faithful_synthetic_word_loss": synthetic()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write structural_class.json")
    args = parser.parse_args()
    encoded = (json.dumps(run(), indent=2) + "\n").encode("ascii")
    path = Path(__file__).with_suffix(".json")
    if args.write:
        path.write_bytes(encoded)
    else:
        assert path.read_bytes() == encoded
    print(sha(encoded))


if __name__ == "__main__":
    main()
