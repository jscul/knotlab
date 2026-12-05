"""Read only the issued offer 1244 on its sealed parent and its two single omissions."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import gzip
import json

from pysat.solvers import Glucose4

from pre_use import HERE, ROOT, ORIGINAL_MASK, Q, SOURCE, SOURCE_SHA, checked_model, clauses, raw_states, word


R = (3, 22, 28)
H = 27
T = (5, 27, 30)
PARTNERS = (5, 30)
FAMILY = ROOT / "artifacts/SURVIVING-INPUT-25-20261205-001/SURVIVING-INPUT-25-20261205-001-E001_fixed_input"


def checked_file(path, digest):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest, path
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def inputs(states):
    groups = defaultdict(list)
    for state in states:
        groups[state & ORIGINAL_MASK].append(state)
    return groups


def holder_signs(states):
    return "".join(sorted({word(s, (H,)) for s in states}))


def by_input(pre, post, all_post, retained=None):
    before = inputs(pre)
    after = inputs(post)
    counts = Counter()
    whole_loss = Counter()
    direct = []
    for original, old_group in sorted(before.items()):
        values = holder_signs(old_group)
        new_group = after.get(original, [])
        new_values = holder_signs(new_group)
        counts[values + " to " + (new_values or "empty")] += 1
        if not new_values:
            whole_loss["survives_elsewhere" if original in all_post else "no_post_state_anywhere"] += 1
        if values == "01" and new_values in ("0", "1"):
            winning, = new_values
            losing = str(1 - int(winning))
            d = {word(s, PARTNERS) for s in old_group}
            assert d == {losing * 2}
            # Moreover for this particular offer, 28 is absent. Thus locking
            # its two partners holds on the full original input, even when the
            # value at 28 is forgotten, by independence through birth 24.
            post_state = min(new_group)
            lost_state = post_state ^ (1 << H)
            assert lost_state in old_group and lost_state & ORIGINAL_MASK == original
            assert word(lost_state, T) == losing * 3 and word(post_state, T) == losing + winning + losing
            direct.append((original, lost_state, post_state))
    result = {"distinct_original_inputs_before": len(before), "distinct_original_inputs_after": len(after),
              "changes_in_allowed_holder_signs_by_input": dict(sorted(counts.items())),
              "for_inputs_absent_from_the_post_sector": dict(sorted(whole_loss.items())),
              "number_resolved_with_a_one_name_change_witness": len(direct)}
    if direct:
        u, a, b = direct[0]
        result["one_resolving_input"] = {
            "original_hex": hex(u), "all_bits_except_27_identical": (a ^ b) == (1 << H),
            "lost_pre_state": hex(a), "sibling_post_state": hex(b),
            "earlier_partner_values_on_this_input_in_order_5_30": word(a, PARTNERS),
            "pre_5_27_30": word(a, T), "post_5_27_30": word(b, T)}
    if retained is not None:
        result["retained_3_22_28"] = retained
    return result


def cut_restorations(laws, erased, retained):
    """Complete partition of all post states restoring the lost new word in this cut."""
    lost = str(1 - int(retained[0]))
    pin_names = R + (H,)
    pin_word = retained + lost
    units = [(n + 1) * (1 if b == "1" else -1) for n, b in zip(pin_names, pin_word, strict=True)]
    counts = defaultdict(list)
    with Glucose4(bootstrap_with=clauses(laws)) as solver:
        while solver.solve(assumptions=units):
            state = checked_model(solver, laws)
            assert word(state, pin_names) == pin_word and len(set(word(state, erased))) == 1
            counts[(word(state, Q), word(state, PARTNERS))].append(state)
            solver.add_clause([-v for v in solver.get_model()])
    restored = []
    for (q, partners), states in sorted(counts.items()):
        state = min(states)
        restored.append({"old_quartet": q, "old_forbidden": q in ("0001", "1110"),
                         "partners_5_30": partners, "number_of_complete_raw_states": len(states),
                         "number_of_distinct_original_inputs": len(inputs(states)),
                         "example_original": hex(state & ORIGINAL_MASK), "example_full_state": hex(state)})
    all_states = [s for states in counts.values() for s in states]
    by_q = {q: len(inputs(s for (w, _), rows in counts.items() if q == w for s in rows))
            for q in sorted({q for q, p in counts})}
    assert set(by_q) == {retained + "0", retained + "1"}
    return {"new_word": pin_word, "number_of_complete_restorations": len(all_states),
            "distinct_originals_union": len(inputs(all_states)), "distinct_originals_by_old_word": by_q,
            "all_restorations_by_old_quartet_and_partner_values": restored}


def pair_at_fixed_inputs(pre, post):
    before, after = inputs(pre), inputs(post)
    four = {"00", "01", "10", "11"}
    counts = Counter()
    examples = {}
    for original, earlier in sorted(before.items()):
        pre_table = {word(s, (27, 30)) for s in earlier}
        later = after.get(original, [])
        post_table = {word(s, (27, 30)) for s in later}
        sign = str(original >> 5 & 1)
        assert post_table == pre_table - {sign + sign}
        if pre_table != four:
            continue
        assert not any(word(s, R) in ("000", "111") for s in earlier)
        counts[sign] += 1
        if sign not in examples:
            examples[sign] = {"original_hex": hex(original),
                              "pre": {w: hex(min(s for s in earlier if word(s, (27, 30)) == w))
                                      for w in sorted(pre_table)},
                              "post": {w: hex(min(s for s in later if word(s, (27, 30)) == w))
                                       for w in sorted(post_table)}}
    return {"fixed_offer_rank": 1244, "measured_pair": [27, 30], "from_four_words_to_three_by_value_of_5": dict(counts),
            "examples": examples, "any_overlap_with_the_two_measured_sectors": False,
            "reading": "On these complete original inputs both individual signs stay available for each "
                       "of 27 and 30. When 30 equals original 5 after the scored birth, 27 must differ. "
                       "This identifies a place to test a future natural use that excludes 27. No subsequent "
                       "law or offer is evaluated."}


def check_partner_source(base, births):
    # Two cases on distinction 8 in the derivation in nearest.md. These
    # particular earlier laws suffice, independently of the remaining laws.
    starting_indices = (4, 6, 13, 16, 27, 29)
    birth_numbers = (1, 2, 6, 8, 9, 10, 11, 16, 21, 24)
    earlier = [base[i] for i in starting_indices] + [births[i - 1] for i in birth_numbers]
    with Glucose4(bootstrap_with=clauses(earlier)) as solver:
        for x, h in ((0, 1), (1, 0)):
            observed = {3: x, 22: x, 28: x, 27: h}
            for name in PARTNERS:
                a = [(k + 1) * (1 if s else -1) for k, s in observed.items()]
                assert solver.solve(assumptions=a + [(name + 1) * (1 if h else -1)])
                assert not solver.solve(assumptions=a + [(name + 1) * (1 if x else -1)])


def check_two_quartets(pre, post):
    five = Q + (H,)
    possible = ["".join(parts) for parts in product("01", repeat=5)]
    for states, size in ((pre, 28), (post, 26)):
        old = {word(s, Q) for s in states}
        new = {word(s, R + (H,)) for s in states}
        joint = {word(s, five) for s in states}
        predicted = {w for w in possible if w[:4] in old and w[:3] + w[4] in new}
        assert joint == predicted and len(joint) == size
    assert {word(s, Q) for s in post} == {word(s, R + (H,)) for s in post}
    for s, pair in ((0x800c1ff, "01"), (0x100c3ff, "10")):
        assert s in post and word(s, (24, H)) == pair


def written_payers(laws):
    written = {tuple(sorted(law)) for law in laws}
    held = {pair for law in written for pair in combinations(law, 2)}
    aliases = {}
    for a, b in combinations((v for v in range(30) if v != 27), 2):
        candidate = (a, b, 30)
        if candidate in written:
            continue
        payers = held.intersection(combinations(candidate, 2))
        if payers:
            aliases[candidate] = payers
    return aliases


def main():
    old = checked_file(SOURCE, SOURCE_SHA)
    target = checked_file(FAMILY / "losses/r1244-h27-s3-0001-fixed.json.gz",
                          "cd4b083a76f8b0d59b84f931d63fe331a4f5d41c9d3dd62acba96b2e0785ce5d")
    actual = checked_file(FAMILY / "losses/r1244-h27-s3-0001-actual.json.gz",
                          "2bb2fe9eb101744e5ce02fbdec52a06e60105b7031b4fb9fcb2282745bcbcdf5")
    assert target["passes"] and target["arm_rank"] == 1244 and tuple(target["knot"]) == T
    assert tuple(target["axes"]) == R + (H,) and actual["outcome"] == "both_cut_release_with_bypass"
    base, births = old["base"], old["births"]
    assert (base[13], births[22], births[23]) == ([3,14,22], [5,24,30], [5,22,28])
    check_partner_source(base, births)
    laws = base + births
    pre = raw_states(laws)
    post = [s for s in pre if len(set(word(s, T))) == 2]
    check_two_quartets(pre, post)
    earlier_menu = written_payers(laws)
    current_menu = written_payers(laws + [T])
    assert len(current_menu) == 200 and current_menu == earlier_menu
    all_post = set(inputs(post))
    cuts = {"omit_birth24": (laws[:-1], births[-1]),
            "omit_starting_knot13": (base[:13] + base[14:] + births, base[13])}
    result = {"offer_rank": 1244, "new_law": T, "old_quartet": Q, "new_quartet": R + (H,),
              "all_original_inputs_without_conditioning_the_retained_triple": by_input(pre, post, all_post),
              "at_measured_triples": {}, "signed_complete_cut_partitions": {}}
    for sector, lost in (("000", "1"), ("111", "0")):
        prev = [s for s in pre if word(s, R) == sector]
        next_states = [s for s in post if word(s, R) == sector]
        selected = [s for s in prev if word(s, (H,)) == lost]
        assert selected and {word(s, PARTNERS) for s in selected} == {lost * 2}
        assert not any(word(s, (H,)) == lost for s in next_states)
        result["at_measured_triples"][sector] = by_input(prev, next_states, all_post, sector)
        result["signed_complete_cut_partitions"][sector] = {
            tag: cut_restorations(before + [T], erased, sector)
            for tag, (before, erased) in cuts.items()}
    receipt = HERE / "nearest.json"
    payload = json.dumps(result, indent=2) + "\n"
    if receipt.exists():
        assert receipt.read_text() == payload
    else:
        receipt.write_text(payload)
    print(sha256(payload.encode()).hexdigest())
    pair = HERE / "partner_reading.json"
    pair_data = json.dumps(pair_at_fixed_inputs(pre, post), indent=2) + "\n"
    if pair.exists():
        assert pair.read_text() == pair_data
    else:
        pair.write_text(pair_data)
    print(sha256(pair_data.encode()).hexdigest())


if __name__ == "__main__":
    main()
