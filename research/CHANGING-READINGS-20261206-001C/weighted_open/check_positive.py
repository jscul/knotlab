"""Independently replay the signed full-state evidence for qualified PPS keys."""

from itertools import combinations, product
from pysat.solvers import Cadical195

from frame import HERE, detached_inputs, digest, match_source, require
from regrade import read_file, write_once


def clauses(stage):
    for knot in stage:
        yield [v + 1 for v in knot]
        yield [-v - 1 for v in knot]


def pins(names, word):
    return [(v + 1) if value == "1" else -(v + 1) for v, value in zip(names, word, strict=True)]


def projected(stage, names, fixed=()):
    allowed = []
    with Cadical195(bootstrap_with=clauses(stage)) as board:
        for bits in product("01", repeat=len(names)):
            assigned = "".join(bits)
            if board.solve(assumptions=[*fixed, *pins(names, assigned)]):
                allowed.append(assigned)
    return allowed


def word(state, names):
    return "".join(str(state >> v & 1) for v in names)


def holds(stage, state):
    return all(word(state, law) not in {"000", "111"} for law in stage)


def whole_stage(stage):
    written = set(stage)
    names = sorted({v for law in stage for v in law})
    with Cadical195(bootstrap_with=clauses(stage)) as board:
        # Global complementation proves the other half of every triple table.
        for axes in combinations(names, 3):
            observed = tuple(board.solve(assumptions=pins(axes, w)) for w in ("000", "001", "010", "011"))
            require(observed == (axes not in written, True, True, True), f"Required triple word missing on {axes}")
    return len(names) * (len(names) - 1) * (len(names) - 2) // 6


def faithful(base, events):
    stage = list(base)
    available = {v for law in stage for v in law}
    equal_checks = 0
    with Cadical195(bootstrap_with=clauses(stage)) as board:
        for event in events:
            law, payer = tuple(event["knot"]), set(event["held_pair"])
            require(law not in stage and any(payer <= set(k) for k in stage), "One actual pair is unpaid in the fixed replay")
            if set(law) <= available:
                require(board.solve(assumptions=pins(law, "000")), "An old write was already missing an equal word")
                equal_checks += 1
            available.update(law)
            stage.append(law)
            for clause in clauses([law]):
                board.add_clause(clause)
    # The final stage supplies all words required on triples not written later.
    # The checks immediately before each old write supply both equal words earlier.
    checked = whole_stage(stage)
    return {"prefixes_certified": 1 + len(events), "before_old_writes_equal_checks": equal_checks,
            "terminal_triples_checked": checked, "stage_sha256": digest(stage)}


def spell(law, pair):
    return {"knot": law, "held_pair": pair}


def check(data):
    base, prior, joining = detached_inputs(data["input"])
    base = tuple(map(tuple, base))
    history = tuple(prior) + (joining,)
    grown = tuple(tuple(e["knot"]) for e in history)
    before, after = base + grown[:-1], base + grown
    cert = data["score"]["result"]["certificate"]
    axes, outputs, losses = cert["axes"], cert["joined"], cert["signed_lost_words"]
    cut_indices = cert["selected_lower_indices"]
    require(projected(before, axes) == cert["before"] and projected(after, axes) == cert["after"], "Projected quartet disagrees")
    require(len(cert["before"]) == 16 and len(cert["after"]) == 14 and set(cert["before"]) - set(cert["after"]) == set(losses),
            "This issued witness claims an exact signed 16 to 14 change")
    for i in range(4):
        require(len({w[:i] + w[i+1:] for w in cert["after"]}) == 8, "A proper projection is constrained")
    terminal = faithful(base, history)
    third, = set(grown[-1]) - set(outputs)
    context = next(r for r in cert["backgrounds"] if r["loss"] == losses and any(m["close"]["passes"] for m in r.get("matched_controls", [])))
    match = next(m["close"] for m in context["matched_controls"] if m["close"]["passes"] and m["lower_indices"] == cut_indices)
    fixed, reads = cert["fixed_names"], cert["own_measured_names"]
    parts = tuple(tuple(history[i-1] for i in births) for births in cert["part_births"])
    laws = tuple(tuple(tuple(e["knot"]) for e in p) for p in parts)
    isolated = [faithful(base, p) for p in parts]
    no_earlier_joint = all(not (set(outputs) <= set(k)) for k in before)
    require(no_earlier_joint and set(cert["part_births"][0]).isdisjoint(cert["part_births"][1]), "Parts were already joined")
    restored = []
    for role, cut in enumerate(cut_indices):
        cut_base = base[:cut] + base[cut+1:]
        cut_after = cut_base + grown
        cut_receipt = next(r for r in context["lower_attribution"]["cut_matches"][role] if r["lower_index"] == cut)
        signed = []
        for index, lost in enumerate(losses):
            background = context["fixed_word"] if index == 0 else context["complement_fixed_word"]
            own_bit = background[fixed.index(third)]
            for i, (read, writes, operand) in enumerate(zip(reads, laws, outputs, strict=True)):
                pinned = pins(fixed, background) + pins([read], lost[axes.index(read)])
                require(projected(base + writes, [operand], pinned) == [own_bit], "Intact isolated input is not forced")
                opened = projected(cut_base + writes, [operand], pinned)
                require((str(1 - int(own_bit)) in opened if i == role else opened == [own_bit]), "Isolated lower specificity failed")
            fixed_read = pins(fixed, background) + pins(axes, lost)
            permitted = projected(cut_after, outputs, fixed_read)
            expected = [own_bit, own_bit]
            expected[role] = str(1 - int(own_bit))
            state = int(cut_receipt["joint_returns"][lost], 16)
            require(permitted == ["".join(expected)] and holds(cut_after, state) and not holds([base[cut]], state)
                    and word(state, axes) == lost and word(state, fixed) == background, "Issued full return uses the wrong signed state")
            signed.append({"missing_word": lost, "restored_outputs": permitted, "full_state_hex": hex(state)})
        restored.append({"lower_index": cut, "lower_knot": base[cut], "signed": signed, "literal": faithful(cut_base, history)})

    match_rows = []
    last = match["attempts"][-1]["arms"]
    offer_third = joining["third"]
    for title, start in [("intact", base)] + [(f"omit_{cut}", base[:cut] + base[cut+1:]) for cut in cut_indices]:
        arm = last[title]
        a, b = match["first_common_anchor"]
        p, q = arm["private"]
        sponsor = (spell((a, b, p), (a, b)), spell((a, p, q), (a, p)))
        true = history[:-1] + sponsor + (joining,)
        neutral = history[:-1] + sponsor + (spell((offer_third, p, q), (p, q)),)
        recorded = tuple(map(tuple, arm["true_stage"])), tuple(map(tuple, arm["neutral_stage"]))
        require(recorded == tuple(start + tuple(tuple(x["knot"]) for x in e) for e in (true, neutral)), "Matched rosters differ")
        require(arm["projection_lift"] == [[p, a, 1], [q, offer_third, 1]], "Unrecognized private extension")
        require([projected(recorded[1], axes), projected(recorded[0], axes)] == match["references"][title], "Matched projections differ")
        match_rows.append({"arm": title, "true": faithful(start, true), "neutral": faithful(start, neutral)})
    _, tape = match_source(data["input"]["case"], data["input"]["source"])
    actual = tape["raw"][joining["raw_draw"] - 1]
    require(actual[2:5] != [joining["held_pair"], joining["third"], joining["knot"]], "The synthetic grade was an actual draw")
    return {"case": data["case"], "axes": axes, "lost_words": losses, "source_parts": cert["part_births"],
            "isolated": isolated, "physical": terminal, "paid_lower_controls": restored, "paid_private_controls": match_rows,
            "private_anchor": match["first_common_anchor"], "actual_archived_raw_offer": actual,
            "hypothetical": joining, "new_draws": 0, "solver": "Cadical195"}


if __name__ == "__main__":
    report, checksum = read_file(HERE / "result.json.gz")
    rows = []
    for case, result in report["unique_results"].items():
        if result["status"] == "qualified":
            data, checksum_case = read_file(HERE / "cases" / (case + ".json.gz"))
            require(checksum_case == result["sha256"], "Changed case receipt")
            rows.append(check(data))
    destination = HERE / "qualified_replay.json.gz"
    payload = {"reconciled_result_sha256": checksum, "rows": rows}
    if destination.is_file():
        issued, checksum = read_file(destination)
        require(digest(issued) == digest(payload), "The existing positive replay changed")
    else:
        checksum = write_once(destination, payload)
    print(checksum)
