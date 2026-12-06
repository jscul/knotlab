"""Replay the fixed repeat comparison through two nominated retained-29 readings."""

from collections import Counter
from contextlib import ExitStack
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPLAY = HERE.parent / "repeat_reading"
CODE_SHA256 = "56ec5c63c8d14225af4f5e5dfc08175b3c412cc63c0efc19c60c1f0b66a56763"
RECEIPT_SHA256 = "deb1c2b45d2e94287b44e84a4172b000afa4068345640dbfe02c5221c7d146ce"
CASES = {74: ((3, 4, 29, 38), (3, 13, 38)), 77: ((3, 4, 29, 44), (3, 13, 44))}
LAST, H_SLOT, G, PAYER = max(CASES), 3, 29, (3, 13)
OLDER_CUTS = ("omit_M", "omit_M_K", "omit_D", "omit_J")


def retained_bytes(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"The established matched preparation has changed: {path.name}")
    return data


retained_bytes(REPLAY / "check.py", CODE_SHA256)
spec = spec_from_file_location("prior_matched_repeat", REPLAY / "check.py")
prior = module_from_spec(spec)
spec.loader.exec_module(prior)
source, transfer, read, require = prior.source, prior.transfer, prior.read, prior.require
WORDS = prior.WORDS


def closed_history():
    donor, formation, origin = prior.reading._closed_prefix()
    ledger, trace = source.request.recorded(prior.SEAL, f"{prior.STREAM}/N.json")
    repeat, mark = source.request.recorded(prior.SEAL, f"{prior.STREAM}/K.json")
    start = prior.reading.M
    base = read.laws_of(donor["base"])
    stage = base + read.laws_of(formation["births"])
    require(read.stamp(stage) == ledger["whole_source_stage"] == prior.reading.STAGE_SHA256
            and ledger["group"] == repeat["group"] == 6 and repeat["terminal_absolute_birth"] == prior.K
            and ledger["accepted_events"][:prior.K - start] == repeat["accepted_events"],
            "The archive does not share the original birth-46 prefix")
    events = ledger["accepted_events"][:LAST - start]
    raw = [row for row in ledger["raw"][:events[-1]["raw_draw"]] if row[5] == "accepted"]
    stages, offers = {start: stage}, {}
    for age, (knot, offer, row) in enumerate(zip(ledger["births"][:LAST - start], events, raw, strict=True), start + 1):
        knot = tuple(knot)
        payer = source.validate_accepted(stage, knot, stage + (knot,), offer, age)
        require(row[:6] == [offer["raw_draw"], offer["local_birth"], list(payer), offer["third"], list(knot), "accepted"],
                "The saved accepted event differs from its actual raw draw")
        stage += (knot,)
        stages[age], offers[age] = stage, offer
    for age, (axes, knot) in CASES.items():
        h = axes[H_SLOT]
        require(tuple(offers[age]["knot"]) == knot and tuple(offers[age]["held_pair"]) == PAYER
                and h in knot and h != G and h >= 27 and h in set().union(*stages[age - 1]),
                "A target no longer uses the nominated already grown distinction")
    require(stages[prior.K][-1] == prior.REPEAT and read.stamp(stages[prior.K]) == repeat["stage_sha256"],
            "The source repeat changes the closed history")
    return base, stages, offers, (*origin, mark, trace)


def replay(stages, offers, previous):
    book = source.old_gates.GateBook()
    arms, _, prep = prior.prepare_repeat(stages[prior.K - 1], stages[prior.K], book)
    expected = previous["matched_preparation"]["choice"]
    require(json.loads(json.dumps(prep["choice"])) == expected, "The replay chose a different private preparation")
    steps, endpoints = [], {}
    capture = set(CASES).union(age - 1 for age in CASES)
    for age in range(prior.K + 1, LAST + 1):
        event, n = offers[age], source.width(stages[age - 1])
        knot, payer = tuple(event["knot"]), tuple(event["held_pair"])
        checked = {}
        for label, arm in arms.items():
            result = arm.retain(book, age, knot, payer, n, require_drawn=True)
            if result is None:
                checked[label] = {"passes": False, "reason": "already_stopped", "first_failure": arm.first_failure}
                continue
            require(result["passes"] == result["drawn_used"] and result["mapped_drawn"] == arm.names(payer),
                    "A retained comparison changed its actual payer")
            checked[label] = result
        require(checked["physical"]["passes"]
                and checked["physical"]["gate"]["ordered_stage_sha256"] == event["stage_sha256"],
                "The saved physical birth does not reproduce")
        steps.append({"birth": age, "actual_knot": knot, "actual_payer": payer, "arms": checked})
        if age in capture:
            endpoints[age] = prior.clone_reached(arms)
    require(json.loads(json.dumps(steps[:len(previous["retained_steps"])])) == previous["retained_steps"],
            "The extended replay diverges before the earlier audited birth 58")
    return endpoints, {"private_preparation": prep, "steps": steps, "first_failures": {k: v.first_failure for k, v in arms.items()},
                       "whole_stage_certificates": book.proofs}


def projected_originals(stage, axes, word, n):
    originals = {}
    with ExitStack() as layers:
        solver = read.Projection(layers, stage, (1 << n) - 1)
        while (model := solver.read(axes, word)) is not None:
            given = model & read.ORIGINAL_MASK
            require(given not in originals, "The same complete original input was counted twice")
            originals[given] = model
            solver.sat.add_clause([-v for v in read.literals(read.ORIGINALS, read.bits(given, read.ORIGINALS))])
    return originals


def fixed_holder_cohort(inputs, solver, axis, word, paid_true=None, null=None, real_n=None):
    h, rows, counts = axis[H_SLOT], [], Counter()
    old_pair = word[2:]
    flipped_29 = old_pair[0].translate(read.FLIP) + old_pair[1]
    for original, before in sorted(inputs.items()):
        origins = read.literals(read.ORIGINALS, read.bits(original, read.ORIGINALS))
        states = {}
        for bits in ("00", "01", "10", "11"):
            found = solver.read_units(origins + read.literals((G, h), bits))
            if found is not None:
                require(found & read.ORIGINAL_MASK == original, "A complete original changed during the projected query")
                states[bits] = found
        require(old_pair not in states, "The nominated lost word survives on one of its supporting originals")
        if flipped_29 in states:
            classification = "same_h_forces_changed_29"
        elif states:
            classification = "same_original_requires_changed_h"
        else:
            classification = "original_disappears"
        counts[classification] += 1
        row = {"original": hex(original), "start_with_lost_word": hex(before),
               "intact_after_by_29_then_h": {k: hex(v) for k, v in states.items()}, "class": classification}
        for name, arm, model in (("neutral_lift", null, before), ("true_lift", paid_true, states.get(flipped_29))):
            if arm is None or model is None:
                continue
            lifted = arm.lift(model)
            require(read.bits(lifted, arm.names(range(real_n))) == read.bits(model, range(real_n))
                    and transfer.deep.law_holds(lifted, arm.stage), "The fixed-real witness has no private extension")
            row[name] = hex(lifted)
        rows.append(row)
    return {"input_count": len(inputs), "class_counts": dict(counts), "rows": rows}


def verify_complements(smaller, larger):
    def by_original(rows):
        return {int(row["original"], 16): (row["class"], set(row["intact_after_by_29_then_h"])) for row in rows}

    expected = {original ^ read.ORIGINAL_MASK: (cls, {word.translate(read.FLIP) for word in words})
                for original, (cls, words) in by_original(smaller).items()}
    require(expected == by_original(larger), "The two signs do not carry complementary original and holder values")


def check_case(base, age, pre, post, paid_pre, paid_post):
    axes, knot = CASES[age]
    n, h = source.width(post), axes[H_SLOT]
    names = (1 << n) - 1
    with ExitStack() as layers:
        previous = read.Projection(layers, pre, names)
        actual = read.Projection(layers, post, names)
        before, after = read.table_mask(previous.table(axes)), read.table_mask(actual.table(axes))
        canonical = transfer.score.native.verified(tuple(read.listed(after)), H_SLOT)
        require(before == read.FULL and tuple(read.listed(before ^ after)) == WORDS and canonical["is_knot"],
                "The nominated target does not lose precisely the archived signs")
        q_tables = {}
        for phase, stage, arms in (("before", pre, paid_pre), ("after", post, paid_post)):
            snapshot = prior.proof_snapshot(base, stage, arms)
            q_tables[phase] = transfer.signed_tables(snapshot, axes, WORDS, prior.CONFIG)
            for name in OLDER_CUTS:
                q_tables[phase][name]["paid_reached"] = None
        signatures = prior.mode_presence(q_tables["after"])
        expected = {name: {"open": list(WORDS), "R_only": [], "Q_only": list(WORDS)}
                    if name in ("bare_K", "fresh_null", "omit_M_K") else {"open": [], "R_only": [], "Q_only": []}
                    for name in signatures}
        require(signatures == expected, "The retained-29 source and deletion signatures differ")
        raw_K = source.paired.erased(post, (len(base) + prior.K - 1,))
        from_intact, from_cut = {}, {}
        for word in WORDS:
            ordinary = transfer.score.cohort(pre, post, names, axes, word, H_SLOT, G)
            supported = {row["original_input"]: int(row["before"], 16) for row in ordinary["rows"]}
            at_K_cut = projected_originals(raw_K, axes, word, n)
            in_true = paid_post["fresh_true"]
            in_null = paid_post["fresh_null"]
            in_bare = paid_post["bare_K"]
            for arm, real in ((in_true, post), (in_null, raw_K), (in_bare, raw_K)):
                if arm is not None:
                    transfer.layout_proof(arm, post, real)
            for copy in (in_null, in_bare):
                if copy is not None:
                    issued = projected_originals(copy.stage, copy.names(axes), word, n + len(copy.private_bits))
                    require(set(issued) == set(at_K_cut), "The matched paid omission changes the exact restored originals")
            paid_siblings = None
            if in_true is not None:
                p0 = paid_pre["fresh_true"]
                require(p0 is not None, "A stopped private true comparison later restarted")
                paid_siblings = transfer.score.cohort(p0.stage, in_true.stage, (1 << (n + len(in_true.private_bits))) - 1,
                                                       in_true.names(axes), word, H_SLOT, in_true.names((G,))[0])
                require([(v["original_input"], v["class"]) for v in ordinary["rows"]] ==
                        [(v["original_input"], v["class"]) for v in paid_siblings["rows"]],
                        "The private true history changes the intact fixed-original sibling classes")
            from_intact[word] = {"siblings": ordinary, "matched_siblings": paid_siblings,
                                 "fixed_old_holder": fixed_holder_cohort(supported, actual, axes, word)}
            from_cut[word] = fixed_holder_cohort(at_K_cut, actual, axes, word, in_true, in_null, n)
    verify_complements(*(from_intact[word]["fixed_old_holder"]["rows"] for word in WORDS))
    verify_complements(*(from_cut[word]["rows"] for word in WORDS))
    return {"birth": age, "knot": knot, "payer": PAYER, "target": axes, "holder": h, "retained_grown": G,
            "signs": WORDS, "native": canonical, "intact_pre_loss": from_intact, "restored_by_K_omission_after": from_cut,
            "cut_signatures": signatures, "raw_and_paid_tables": q_tables}


def run():
    previous = json.loads(gzip.decompress(retained_bytes(REPLAY / "result.json.gz", RECEIPT_SHA256)))
    base, stages, offers, refs = closed_history()
    endpoints, timeline = replay(stages, offers, previous)
    cases = [check_case(base, age, stages[age - 1], stages[age], endpoints[age - 1], endpoints[age]) for age in CASES]
    return {"input_seal": prior.SEAL, "references": refs, "inherited_preparation_sha256": RECEIPT_SHA256,
            "stream": 6, "marked_repeat": prior.K, "through": LAST, "registered_intermediate": None,
            "physical_draws_added": 0, "literal_older_cuts": OLDER_CUTS, "paid_replay": timeline, "cases": cases}


if __name__ == "__main__":
    result = run()
    (HERE / "result.json.gz").write_bytes(gzip.compress((json.dumps(result, indent=2) + "\n").encode(), mtime=0))
    for case in result["cases"]:
        print(case["birth"], {sign: row["siblings"]["signed_counts"] for sign, row in case["intact_pre_loss"].items()},
              {sign: row["class_counts"] for sign, row in case["restored_by_K_omission_after"].items()})
    print("First payment or whole-stage refusals:", result["paid_replay"]["first_failures"])
