"""Check the stronger seven-unreversed grade on the archived native one-step win."""

from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path

from pysat.solvers import Glucose3

from zero_step_job import OUT, clauses, enforce, write_output


PAIR = "232665-562068"
NATIVE_SHA = "5c022d5fc271e184622f7c09150cf18ce51a030fd76a20b3d49654d508a45d6e"
SOURCE_SHA = "53b53b56c05a776db07edc6be8bf605282746371fe78882c89fc57ad5fcc2c01"


def read(path, expected):
    raw = path.read_bytes()
    enforce(sha256(raw).hexdigest() == expected, "The archived one-step baseline changed")
    return json.loads(gzip.decompress(raw))


def value(model, names):
    return tuple(model >> v & 1 for v in names)


def realizes(model, roster):
    return all(len(set(value(model, k))) == 2 for k in roster)


def missing_words(roster, axes):
    unknown = set()
    with Glucose3(bootstrap_with=clauses(roster)) as board:
        for rank in range(1 << len(axes)):
            word = format(rank, f"0{len(axes)}b")
            query = [(v+1) if bit == "1" else -(v+1) for v, bit in zip(axes, word, strict=True)]
            if not board.solve(assumptions=query):
                unknown.add(word)
    return unknown


def replay():
    folder = OUT.parent
    source = read(folder / f"sample_distance_stream-2-thinned-full-{PAIR}.json.gz", SOURCE_SHA)
    paid = read(folder / "paid_native" / f"stream-2-thinned-{PAIR}.json.gz", NATIVE_SHA)
    nominated, = source["passing_candidates"]
    row, = paid["results"]
    enforce(paid["paid_top"] and row["case_id"] == nominated["case_id"], "The paid winner is not the enrolled one-step spell")
    winner = row["top"]["winner"]
    proposal, raw = winner["proposal"], winner["raw"]
    base = tuple(map(tuple, source["base"]))
    older = [[(f["lower_index"], f["hidden"]) for leaf in parent["first_joins"] for f in leaf["feeds"]] for parent in nominated["parents"]]
    held = [v for side in older for _, v in side]
    shared = nominated["shared_public"][0]
    touches = [(i, x, y) for _, x in older[0] for _, y in older[1] for i, knot in enumerate(base) if {x, y} <= set(knot)]
    enforce(len(set(held)) == 8 and shared not in held and touches, "The archived winner is not at minimum one step")

    built = list(base)
    live = set(range(source["n"]))
    for payer, third, fresh in proposal["tape"]:
        enforce(any(set(payer) <= set(k) for k in built), "The physical winning history lost its actual payer")
        enforce(third == max(live)+1 if fresh else third in live, "An earlier physical name changed its status")
        built.append(tuple(sorted((*payer, third))))
        live.add(third)
    reading = tuple(proposal["axes"])
    before, after = tuple(built[:-1]), tuple(built)
    earlier_missing, later_missing = missing_words(before, reading), missing_words(after, reading)
    enforce(not earlier_missing and later_missing == set(proposal["losses"]), "The direct projected words disagree")
    enforce(winner["paid"]["passes"] and winner["independent"]["passes"], "The earlier paid verdict cannot be sustained")

    checks = []
    for signed in raw["signs"]:
        before_code, after_code = (int(signed[k], 16) for k in ("before", "after_sibling"))
        original = (1 << source["n"]) - 1
        enforce(before_code & original == after_code & original and realizes(before_code, before) and realizes(after_code, after), "The recorded sibling is not fixed at the complete original")
        enforce(signed["distinct_fixed_original_four_to_three"]["passes"], "The retained separate four-to-three test fails")
        cuts = []
        for lower, hidden in [r for side in older for r in side]:
            model = int(signed["cuts"][f"lower_{lower}"]["crossed"], 16)
            enforce(realizes(model, after[:lower] + after[lower+1:]) and not realizes(model, (base[lower],)), "A purported cut assignment was not released by that physical cut")
            flips = [v for v in held if value(before_code, (v,)) != value(model, (v,))]
            enforce(flips == [hidden], "A strong cut changed a second hidden role")
            enforce("".join(map(str, value(model, reading))) == signed["word"], "A strong cut did not restore the actual lost measured word")
            cuts.append({"lower_index": lower, "own_hidden": hidden, "complete_restored_state_hex": hex(model)})
        checks.append({"word": signed["word"], "hidden_original_order": held, "intact_hidden_values": value(before_code, held),
                       "own_hidden_flips_and_all_seven_unchanged": cuts})
    return {"sample_draw": nominated["rank"], "source_sha256": SOURCE_SHA, "native_paid_receipt_sha256": NATIVE_SHA,
            "base_sha256": source["base_sha256"], "exact_steps_apart": 1, "steps_avoiding_shared_measured_original": 1,
            "cross_parent_co_knotted_pair_witnesses": touches, "proper_projection_word_counts": {"before": 1 << len(reading), "after": (1 << len(reading))-2},
            "independent_native_upper_payers_checked": len(proposal["tape"]), "all_sixteen_strong_cut_states": checks, "new_growth_draws": 0}


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    print(write_output(args.output, replay()))
