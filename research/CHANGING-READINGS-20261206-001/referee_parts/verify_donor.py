"""Independent signed original-input census and all-prefix replay on the two real donors."""

from functools import cache
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output
import sys

from pysat.solvers import Cadical195


ROOT = Path(__file__).resolve().parents[3]
GROUP_J = "GROWN-RECURSION-20261205-001J"
FAMILY = "WEIGHTED-PASSING-20261205-001A"
ORIG_BITS = (1 << 27) - 1
B_SEAL = "bb1aa8210f"
B_FAMILY = "CHANGING-READINGS-20261206-001B"
B_DIR = f"experiments/{B_FAMILY}/{B_FAMILY}-E001_separate_parts"
B_REFERENCE = f"artifacts/{B_FAMILY}/{B_FAMILY}-E001_separate_parts/reference_template.json.gz"
CASES = (
    {"name": "J", "source": "da460c2d9ee8286ef9a3f38826939674cb9eb4f8",
     "path": f"artifacts/{GROUP_J}/{GROUP_J}-E001_unselected/donors/group-0.json",
     "roles": (1, 10, 20, 22, 2, 5, 21), "cuts": (6, 7), "anchor": (0, 11)},
    {"name": "weighted-0", "source": "0f709a270c4041c04c4294622c688d5f18342c05",
     "path": f"artifacts/{FAMILY}/{FAMILY}-E001_sampling/families/defensive/root-0.json.gz",
     "roles": (0, 9, 18, 21, 7, 1, 10), "cuts": (5, 2), "anchor": (2, 11)},
)


class GateFailure(ValueError):
    pass


def native_cnf(stage):
    return [[(v + 1) * sign for v in k] for k in stage for sign in (1, -1)]


@cache
def gate(stage):
    laws = set(map(frozenset, stage))
    names = sorted(set().union(*laws))
    assert len(laws) == len(stage)
    columns = [0] * (max(names) + 1)
    witnesses = 0
    with Cadical195(bootstrap_with=native_cnf(stage)) as board:
        for axes in combinations(names, 3):
            written = frozenset(axes) in laws
            for word in ("000", "001", "010", "011")[int(written):]:
                # Globally complementing a legal assignment realizes the opposite sign.
                agreement = (1 << witnesses) - 1
                for v, digit in zip(axes[1:], word[1:], strict=True):
                    difference = columns[v] ^ columns[axes[0]]
                    agreement &= difference if digit == "1" else ~difference
                if agreement:
                    continue
                pin = [(v + 1) * (1 if digit == "1" else -1) for v, digit in zip(axes, word, strict=True)]
                if not board.solve(assumptions=pin):
                    raise GateFailure((axes, word))
                model = set(board.get_model())
                assert set(pin) <= model
                assert all(len({v + 1 in model for v in law}) == 2 for law in stage)
                for v in names:
                    if v + 1 in model:
                        columns[v] |= 1 << witnesses
                witnesses += 1
    return len(tuple(combinations(names, 3)))


def physical(base, sequence):
    stage = base
    sizes = [gate(stage)]
    for payer, third, is_fresh in sequence:
        k = tuple(sorted((*payer, third)))
        assert len(set(k)) == 3 and k not in stage
        assert any(set(payer) <= set(old) for old in stage)
        assert (third not in set().union(*stage)) == is_fresh
        stage += (k,)
        sizes.append(gate(stage))
    return sizes


def old_inputs(base, observed, word):
    """Enumerate every original at a sign by direct elimination of the last nine names."""
    axis = dict(zip(observed, map(int, word), strict=True))
    assert all(x < 18 for x in axis)
    assert all(0 <= x < 9 <= y < 18 <= z < 27 for x, y, z in base)
    for first in range(512):
        if any(((first >> x) & 1) != bit for x, bit in axis.items() if x < 9):
            continue
        for middle in range(512):
            if any(((middle >> (y - 9)) & 1) != bit for y, bit in axis.items() if y >= 9):
                continue
            old = first | (middle << 9)
            zero = one = 0
            for x, y, z in base:
                a, b = (old >> x) & 1, (old >> y) & 1
                if a == b == 0:
                    one |= 1 << (z - 18)
                elif a == b == 1:
                    zero |= 1 << (z - 18)
            if zero & one:
                continue
            free = 511 ^ (zero | one)
            remaining = free
            while True:
                yield old | ((one | remaining) << 18)
                if not remaining:
                    break
                remaining = (remaining - 1) & free


def bits(model, names):
    return "".join(str((model >> v) & 1) for v in names)


def step_tables(base, physical_laws, axes, word):
    before, after = set(), set()
    witnesses = {}
    for old in old_inputs(base, axes, word):
        for a, b in product((0, 1), repeat=2):
            model = old | (a << 27) | (b << 28)
            statuses = [len(set(bits(model, row))) == 2 for row in physical_laws]
            if all(statuses[:3]):
                before.add(old)
                if statuses[3]:
                    after.add(old)
                    witnesses.setdefault(bits(model, (27, 28)), hex(model))
    return before, after, witnesses


def local_table(base, laws, pins, out):
    with Cadical195(bootstrap_with=native_cnf(base + tuple(laws))) as board:
        units = [x + 1 if bit else -x - 1 for x, bit in pins]
        return tuple(bit for bit in (0, 1) if board.solve(assumptions=units + [out + 1 if bit else -out - 1]))


def signed_table(stage, axes, fixed=()):
    with Cadical195(bootstrap_with=native_cnf(stage)) as board:
        units = [x + 1 if bit else -x - 1 for x, bit in fixed]
        return tuple("".join(map(str, row)) for row in product((0, 1), repeat=len(axes))
                     if board.solve(assumptions=units + [x + 1 if bit else -x - 1 for x, bit in zip(axes, row, strict=True)]))


def matched_lower_anchor(base, cuts, roles, offer, primary):
    c, p, h, j, u, v, _ = roles
    avoid = {c, p, u, v, h, j}
    anchors = sorted({pair for law in base for pair in combinations(law, 2) if avoid.isdisjoint(pair)})
    adjusted = tuple((tuple(x + 2 if x >= 27 else x for x in pair), value + 2 if value >= 27 else value, fresh)
                     for pair, value, fresh in offer)
    rejected = []
    for anchor in anchors:
        runs = []
        try:
            for role, cut in enumerate(cuts):
                origin = base[:cut] + base[cut + 1:]
                outer = ((anchor, 27, True), ((anchor[0], 27), 28, True))
                third = (h, j)[role]
                runs.append({"true": physical(origin, outer + (((c, p), third, False),) + adjusted),
                             "fresh": physical(origin, outer + (((27, 28), third, False),) + adjusted)})
            for origin in (base, base[:cuts[0]] + base[cuts[0] + 1:], base[:cuts[1]] + base[cuts[1] + 1:]):
                upper_before = origin + tuple(tuple(sorted((*pair, third))) for pair, third, _ in offer[:-1])
                outer = ((anchor, 29, True), ((anchor[0], 29), 30, True))
                physical(upper_before, outer + (offer[-1],))
                physical(upper_before, outer + (((29, 30), 28, False),))
        except GateFailure as fault:
            rejected.append([anchor, fault.args[0]])
            continue
        return {"first_common_anchor": anchor, "earlier_rejections": rejected, "lower_forks": runs,
                "same_as_registered_closing_anchor": anchor == primary}
    return {"first_common_anchor": None, "earlier_rejections": rejected}


def compare(source, base):
    c, p, h, j, u, v, z = source["roles"]
    da, db = source["cuts"]
    assert set(base[da]) == {c, p, h} and set(base[db]) == {c, p, j}
    assert len(set(source["roles"])) == 7
    offer = (((c, z), 27, True), ((u, h), 27, False), ((v, j), 28, True), ((c, 27), 28, False))
    upper = tuple(tuple(sorted((*pair, third))) for pair, third, _ in offer)
    assert set(upper[0]) & set(upper[1]) == {27}
    assert not set(upper[2]) & (set(upper[0]) | set(upper[1]))
    assert {27, 28}.issubset(upper[3])
    matched_lower = matched_lower_anchor(base, (da, db), source["roles"], offer, source["anchor"])
    prefix = base
    masses = []
    for pair, third, is_fresh in offer:
        n = len(set().union(*prefix))
        pairs = {held for row in prefix for held in combinations(row, 2)}
        masses.append(Fraction(1, 10 * len(pairs)) if is_fresh else Fraction(9, 10 * n * len(pairs)))
        prefix += (tuple(sorted((*pair, third))),)
    original_signs = {}
    receipt = []
    for role, cut in ((None, None), (0, da), (1, db)):
        origin = base if cut is None else base[:cut] + base[cut + 1:]
        control = source["anchor"]
        prefixes = {"all": physical(origin, offer), "isolated_A": physical(origin, offer[:2]), "isolated_B": physical(origin, offer[2:3])}
        aux = ((control, 29, True), ((control[0], 29), 30, True))
        prefix = origin + upper[:3]
        prefixes["close_true"] = physical(prefix, aux + (offer[-1],))
        prefixes["close_fresh"] = physical(prefix, aux + (((29, 30), 28, False),))
        axes = (c, p, u, v)
        pre_table = signed_table(prefix, axes)
        post_table = signed_table(prefix + upper[3:], axes)
        lost = tuple(word for word in pre_table if word not in post_table)
        assert len(pre_table) == 16 and lost == (("0011", "1100") if cut is None else ())
        counts = []
        for word in ("0011", "1100"):
            before, after, full_outputs = step_tables(origin, upper, axes, word)
            t = int(word[0])
            if cut is None:
                fixed = ((c, t), (p, t))
                pairs = {"00", "01", "10", "11"}
                assert set(signed_table(prefix, (u, v), fixed)) == set(signed_table(prefix, (27, 28), fixed)) == pairs
                assert set(signed_table(prefix + upper[3:], (u, v), fixed)) == pairs - {str(1 - t) * 2}
                assert set(signed_table(prefix + upper[3:], (27, 28), fixed)) == pairs - {str(t) * 2}
            for i, (private, operand, laws) in enumerate(((u, 27, upper[:2]), (v, 28, upper[2:3]))):
                found = local_table(origin, laws, ((c, t), (p, t), (private, 1 - t)), operand)
                assert found == ((0, 1) if i == role else (t,))
            if role is None:
                assert before and not after and not full_outputs
            else:
                assert after and set(full_outputs) == {str(1 - t) + str(t) if role == 0 else str(t) + str(1 - t)}
                assert all(bits(old, base[cut]) in ("000", "111") for old in after)
            chosen = before if role is None else after
            original_signs[role, word] = chosen
            counts.append({"word": word, "complete_originals_before": len(before), "complete_originals_after": len(after),
                           "representative_post_models": full_outputs,
                           "conditioned_original_set_sha256": sha256(b"".join(x.to_bytes(4, "little") for x in sorted(chosen))).hexdigest()})
        assert {n ^ ORIG_BITS for n in original_signs[role, "0011"]} == original_signs[role, "1100"]
        receipt.append({"cut_index": cut, "full_measured_counts": [len(pre_table), len(post_table)],
                        "counts": counts, "checked_ternary_projections_by_stage": prefixes})
    for a, b in combinations((None, 0, 1), 2):
        for sign in ("0011", "1100"):
            assert not (original_signs[a, sign] & original_signs[b, sign])
    return {"cut_receipts": receipt, "extra_lower_comparison": matched_lower, "native_four_offer_masses": list(map(str, masses)),
            "native_four_offer_probability": str(masses[0] * masses[1] * masses[2] * masses[3])}


def run():
    data = []
    for source in CASES:
        raw = check_output(["git", "show", source["source"] + ":" + source["path"]], cwd=ROOT)
        donor = json.loads(gzip.decompress(raw) if source["path"].endswith("gz") else raw)
        base = tuple(tuple(k) for k in (donor["real_start"] if "real_start" in donor else donor["base"]))
        data.append({"source": source, "source_bytes_sha256": sha256(raw).hexdigest(), "results": compare(source, base)})
    return data


def wide_comparison(Write, cuts_to_events, compare_event):
    # Copy an already legal four-birth preparation and permute its four observed
    # roles. The three disjoint final originals groups supply the expected width.
    identifiers = {symbol: i for i, symbol in enumerate("cpuvhjklzmABCDEFGHIJKLMNOPQ")}
    labels = ("cph", "cpj", "uhk", "vjl", "czm",
              "cuA", "cuB", "pAC", "vBD", "cEF", "cEG", "pAG", "vBH", "GcH", "IJK", "LMN", "OPQ")
    base = tuple(tuple(sorted(identifiers[x] for x in row)) for row in labels)
    writes = (Write((0,8),27), Write((2,4),27), Write((3,5),28), Write((0,27),28))
    sequence = tuple((w.payer, w.third, i in (0,2)) for i, w in enumerate(writes))
    events = cuts_to_events(base, writes)
    result = compare_event(base, events, parts=((1,2),(3,)), joined=(27,28), axes=(0,1,2,3), private_outputs=(2,3))
    assert result["passes"] and result["exact_16_to_14"] is False and tuple(result["selected_lower_indices"]) == (0,1)
    assert tuple(result["all_new_missing_words"]) == ("0011", "1100")
    assert set(result["before"]) - set(result["after"]) == {"0011", "1100"}
    assert len(result["before"]) == 14 and len(result["after"]) == 12
    assert all(len({w[:i] + w[i+1:] for w in result["after"]}) == 8 for i in range(4))
    anchor = tuple(result["backgrounds"][-1]["matched_controls"][-1]["close"]["first_common_anchor"])
    for index in (None, 0, 1):
        origin = base if index is None else base[:index] + base[index + 1:]
        for branch in (sequence, sequence[:2], sequence[2:3]):
            physical(origin, branch)
        before = origin + tuple(w.knot for w in writes[:3])
        outer = ((anchor, 29, True), ((anchor[0], 29), 30, True))
        physical(before, outer + (sequence[-1],))
        physical(before, outer + (((29, 30), 28, False),))
        for sign in ("0011", "1100"):
            t = int(sign[0])
            hold = ((0,t), (1,t))
            pair = str(1-t) * 2
            earlier = signed_table(before, (2,3), hold)
            later = signed_table(before + (writes[-1].knot,), (2,3), hold)
            assert set(earlier) - set(later) == ({pair} if index is None else set())
    return {"population": "supplied lawful calibration", "lower_symbol_lookup": list(identifiers), "lower_knots": labels,
            "paid_steps": [(w.payer, w.third) for w in writes], "old_missing": ["0101","1010"], "new_missing": ["0011","1100"],
            "before_after": [14,12], "joint_private_before_after_at_common_setting": [4,3],
            "three_coordinate_word_counts_after": [8,8,8,8], "common_anchor": anchor, "released_observer": "complete"}


def compact(data):
    # This separately invokes the released frequency observer with no supplied roles.
    for filename in ("reading.py", "observer.py", "shortest.py"):
        file = B_DIR + "/" + filename
        assert (ROOT / file).read_bytes() == check_output(["git", "show", B_SEAL + ":" + file], cwd=ROOT)
    sys.path.insert(0, str(ROOT / B_DIR))
    from observer import evaluate
    from reading import compare as compare_event
    from shortest import Write, cuts_to_events
    ref = check_output(["git", "show", B_SEAL + ":" + B_REFERENCE], cwd=ROOT)
    assert sha256(ref).hexdigest() == "a2e6e7e0b2c083759b1f30e0c1e421870bf89a674f65332b3719e0f4380c8428"
    compacted = []
    for item in data:
        src, got = item["source"], item["results"]
        raw = check_output(["git", "show", src["source"] + ":" + src["path"]], cwd=ROOT)
        donor = json.loads(gzip.decompress(raw) if src["path"].endswith("gz") else raw)
        base = tuple(tuple(k) for k in (donor["real_start"] if "real_start" in donor else donor["base"]))
        c, p, h, j, u, v, z = src["roles"]
        writes = tuple(Write(tuple(sorted(pair)), third) for pair, third in (((c,z),27), ((u,h),27), ((v,j),28), ((c,27),28)))
        events = cuts_to_events(base, writes)
        observed = evaluate(base, events[:-1], events[-1])
        cert = observed["certificate"]
        assert observed["status"] == "qualified" and tuple(cert["axes"]) == (c,p,u,v)
        assert tuple(cert["selected_lower_indices"]) == src["cuts"] and cert["exact_16_to_14"]
        cohorts = [{"lower_index": r["cut_index"], "counts_and_hashes": r["counts"]} for r in got["cut_receipts"]]
        compacted.append({"name": src["name"], "lower_source": {k: src[k] for k in ("source", "path")},
                          "lower_bytes_sha256": item["source_bytes_sha256"], "two_lower_knots": [base[i] for i in src["cuts"]],
                          "four_paid_writes": [(w.payer, w.third) for w in writes], "actual_upper_sampling": "available; enumerated",
                          "axes": (c, p, u, v), "private_measured": (u, v), "joined": (27, 28), "upper_parts": ((1,2),(3,)),
                          "lost": ("0011", "1100"), "background": (c, p), "original_input_census": cohorts,
                          "registered_common_closing_anchor": src["anchor"],
                          "additional_all_five_common_anchor": got["extra_lower_comparison"]["first_common_anchor"],
                          "additional_control_earlier_failed_anchors": got["extra_lower_comparison"]["earlier_rejections"],
                          "native_first_four_raw_masses": got["native_four_offer_masses"],
                          "native_first_four_raw_probability": got["native_four_offer_probability"],
                          "unassisted_observer": {"status": observed["status"], "distinct_tables": observed["distinct_read_tables"]}})
    assert all(row["native_first_four_raw_probability"] == "27/105255987200000" for row in compacted)
    return {"independent_inputs": compacted, "measured_256_lower_frame_lower_bound_from_one_member": str(Fraction(27, 105255987200000) / 256),
            "frame_lower_mass": "1/256", "registered_observer_commit": check_output(["git", "rev-parse", B_SEAL], cwd=ROOT).decode().strip(),
            "J_producer_gzip_sha256": sha256(ref).hexdigest(), "strictly_wider_table_control": wide_comparison(Write, cuts_to_events, compare_event),
            "new_growth_draws": 0}


if __name__ == "__main__":
    result = run()
    print(json.dumps(compact(result) if "--compact" in sys.argv else result, indent=2))
