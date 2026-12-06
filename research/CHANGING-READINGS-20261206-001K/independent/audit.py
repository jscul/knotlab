"""Replay the sealed five-birth candidate independently of its detector."""

from hashlib import sha256
from fractions import Fraction
from itertools import combinations, product
import gzip
import json
from pathlib import Path
from subprocess import check_output
import sys

from pysat.solvers import Cadical195


ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "research/CHANGING-READINGS-20261206-001/referee_parts"
sys.path.insert(0, str(OLD))
from verify_donor import gate, native_cnf


J = "GROWN-RECURSION-20261205-001J"
K = "CHANGING-READINGS-20261206-001K"
J_SEAL = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
J_PATH = f"artifacts/{J}/{J}-E001_unselected/donors/group-0.json"
K_PATH = f"artifacts/{K}/{K}-E001_private_readings/reading.json.gz"
SOURCE_HASH = "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
CANDIDATE_HASH = "c5596d1985d6e852e9b7bbc535035064047e1f250b0b36b4e9e3ca0c4a8b7e74"
STEPS = (((0,11),27,True), ((0,27),28,True), ((1,10),29,True), ((1,29),30,True), ((11,27),29,False))
CUTS = (5, 1)
Q = (11,21,28,30)
JOIN = (27,29)
PRIVATE = (28,30)
ANCHOR = (2,9)
ALL = ("00","01","10","11")


def signed_models(stage, axes, fixed=()):
    observed = {}
    units = [v + 1 if bit else -v - 1 for v, bit in fixed]
    with Cadical195(bootstrap_with=native_cnf(stage)) as board:
        for word in product((0,1), repeat=len(axes)):
            literals = [v + 1 if bit else -v - 1 for v, bit in zip(axes, word, strict=True)]
            if not board.solve(assumptions=units + literals):
                continue
            model = set(board.get_model())
            assert set(units + literals) <= model
            integer = sum(1 << (x-1) for x in model if x > 0)
            assert all(len({(integer >> v) & 1 for v in row}) == 2 for row in stage)
            observed["".join(map(str, word))] = hex(integer)
    return observed


def replay(base, sequence):
    """Reassign isolated fresh names to their chronological local next integer."""
    start = sorted(set().union(*base))
    transform = {v: v for v in start}
    stage = base
    out = []
    gate(stage)
    for real_pair, real_third, fresh in sequence:
        assert (real_third not in transform) == fresh
        if fresh:
            transform[real_third] = max(transform.values()) + 1
        pair = tuple(sorted(transform[v] for v in real_pair))
        third = transform[real_third]
        row = tuple(sorted((*pair, third)))
        donors = [i for i, old in enumerate(stage) if set(pair) <= set(old)]
        assert donors and len(set(row)) == 3 and row not in stage
        stage += (row,)
        out.append({"real_payer": real_pair, "real_third": real_third, "local_payer": pair, "local_third": third,
                    "fresh": fresh, "actual_donor_indices_in_local_roster": donors, "exact_ternary_projections": gate(stage)})
    return out


def signed_case(origin, role, upper):
    before = origin + upper[:-1]
    after = origin + upper
    all_before, all_after = signed_models(before, Q), signed_models(after, Q)
    expected_losses = {"0011","1100"} if role is None else set()
    assert len(all_before) == 16 and set(all_before) - set(all_after) == expected_losses
    signed = []
    for t in (0,1):
        opposite = 1-t
        common = ((11,t),(21,t))
        lost = common + ((28,opposite),(30,opposite))
        own = []
        for side, (stage, observer, operand) in enumerate(zip((origin + upper[:2], origin + upper[2:4]), PRIVATE, JOIN, strict=True)):
            models = signed_models(stage, (operand,), common + ((observer, opposite),))
            assert set(models) == ({"0","1"} if role == side else {str(t)})
            own.append(models)
        joint_before = signed_models(before, JOIN, lost)
        joint_after = signed_models(after, JOIN, lost)
        if role is None:
            assert set(joint_before) == {str(t)*2} and not joint_after
        else:
            restored_pair = str(opposite) + str(t) if role == 0 else str(t) + str(opposite)
            assert set(joint_after) == {restored_pair}
            omitted = ((0,11,21), (1,11,21))[role]
            assert all(len({(int(model,16) >> v) & 1 for v in omitted}) == 1 for model in joint_after.values())
        products = [signed_models(stage, PRIVATE, common) for stage in (before, after)]
        assert set(products[0]) == set(ALL)
        assert set(products[1]) == (set(ALL) - {str(opposite)*2} if role is None else set(ALL))
        signed.append({"fixed_11_21": str(t)*2, "measured_word": str(t)*2 + str(opposite)*2,
                       "isolated_own_operand_models": own, "full_lost_word_preclose_models_by_operand_pair": joint_before,
                       "full_lost_word_postclose_models_by_operand_pair": joint_after,
                       "full_private_measurement_words_before_after": [list(q) for q in products]})
    return {"before": list(all_before), "after": list(all_after), "signs": signed}


def fixed_inputs(base, upper):
    """Keep one complete original and its complement in every pre/post SAT query."""
    receipts = []
    for original in (511, ((1 << 27)-1) ^ 511):
        assert all(len({(original >> v) & 1 for v in row}) == 2 for row in base)
        fixed = tuple((i, (original >> i) & 1) for i in range(27))
        before = base + upper[:-1]
        after = base + upper
        reads = [signed_models(stage, PRIVATE, fixed) for stage in (before, after)]
        first = signed_models(base + upper[:2], (27,28), fixed)
        second = signed_models(base + upper[2:4], (29,30), fixed)
        combined = [signed_models(stage, (27,28,29,30), fixed) for stage in (before, after)]
        assert set(combined[0]) == {a+b for a,b in product(first, second)}
        assert len(first) == len(second) == 3 and len(combined[0]) == 9 and len(combined[1]) == 5
        t = (original >> 11) & 1
        assert set(reads[0]) == set(ALL) and set(reads[1]) == set(ALL) - {str(1-t)*2}
        receipts.append({"complete_original_hex": hex(original), "word_on_11_21": str(t)*2,
                         "private_measurements_before_after": reads, "separate_operand_and_read_words": [list(first),list(second)],
                         "full_four_upper_words_before_after": [list(x) for x in combined]})
    return receipts


def matched_closing(origin, upper):
    before = origin + upper[:-1]
    private = ((ANCHOR,31,True), ((2,31),32,True))
    true = private + (STEPS[-1],)
    neutral = private + (((31,32),29,False),)
    runs = [replay(before, arm) for arm in (true,neutral)]
    stages = [before + tuple(tuple(sorted((*pair,third))) for pair,third,_ in arm) for arm in (true,neutral)]
    for stage, public in zip(stages, (before + upper[-1:], before), strict=True):
        assert set(signed_models(stage, Q)) == set(signed_models(public, Q))
    return {"anchor": ANCHOR, "true": runs[0], "fresh": runs[1],
            "all_public_completion_lift": "31=1-bit(2), 32=1-bit(29)"}


def matched_lower(origin, lower_third):
    # The public original pair (11,21) is held in the other designated D.
    # Insert private names first, then replay all four real growing names with a two-place shift.
    private = ((ANCHOR,27,True), ((2,27),28,True))
    future = tuple((tuple(v+2 if v>=27 else v for v in pair), third+2 if third>=27 else third, fresh)
                   for pair,third,fresh in STEPS)
    arms = (private + (((11,21),lower_third,False),) + future, private + (((27,28),lower_third,False),) + future)
    return {"true": replay(origin,arms[0]), "fresh": replay(origin,arms[1]),
            "all_public_completion_lift": f"27=1-bit(2), 28=1-bit({lower_third})"}


def run():
    blob = check_output(["git","show",J_SEAL+":"+J_PATH], cwd=ROOT)
    offered = (ROOT / K_PATH).read_bytes()
    assert sha256(blob).hexdigest() == SOURCE_HASH and sha256(offered).hexdigest() == CANDIDATE_HASH
    base = tuple(map(tuple,json.loads(blob)["base"]))
    recorded = json.loads(gzip.decompress(offered))["first"]
    assert tuple(map(tuple,recorded["base"])) == base
    assert [(tuple(e["held_pair"]),e["third"]) for e in recorded["events"]] == [(p,v) for p,v,_ in STEPS]
    assert recorded["rank"] == 7 and all(event["drawn"] is False for event in recorded["events"])
    assert tuple(recorded["read"]["selected_lower_indices"]) == CUTS
    assert (base[CUTS[0]],base[CUTS[1]]) == ((0,11,21),(1,11,21))
    upper = tuple(tuple(sorted((*pair,third))) for pair,third,_ in STEPS)
    original_parts = [{v for k in part for v in k if v<27} for part in (upper[:2],upper[2:4])]
    assert original_parts == [{0,11},{1,10}] and set(upper[0]) & set(upper[1]) == {0,27}
    assert set(upper[2]) & set(upper[3]) == {1,29}
    assert not set().union(*upper[:2]) & set().union(*upper[2:4])
    prefix = base
    native_probability = Fraction(1)
    raw_payments = []
    for i, (pair, third, fresh) in enumerate(STEPS):
        available = {payer for law in prefix for payer in combinations(law, 2)}
        width = len(set().union(*prefix))
        chance = Fraction(1,10*len(available)) if fresh else Fraction(9,10*width*len(available))
        assert tuple(pair) in available
        native_probability *= chance
        raw_payments.append({"distinct_held_pairs":len(available),"width":width,"one_raw_draw_probability":str(chance)})
        prefix += (upper[i],)
    assert native_probability == Fraction(1,1125150208000000)
    cases = []
    for role, cut in ((None,None),(0,CUTS[0]),(1,CUTS[1])):
        origin = base if cut is None else base[:cut] + base[cut+1:]
        data = {"omitted_start_index": cut, "physical": replay(origin,STEPS),
                "separate_upper_parts": [replay(origin,STEPS[:2]),replay(origin,STEPS[2:4])],
                "signed_comparison": signed_case(origin,role,upper), "matched_closing": matched_closing(origin,upper)}
        if cut is not None:
            data["additional_matched_lower"] = matched_lower(origin,(0,1)[role])
        cases.append(data)
    return {"source_commit":J_SEAL,"source_path":J_PATH,"source_sha256":SOURCE_HASH,
            "compared_candidate":K_PATH,"compared_sha256":CANDIDATE_HASH,
            "formation_inputs":list(map(sorted,original_parts)), "earlier_joint_upper_uses":0,
            "shared_names_of_designated_lower_knots":sorted(set(base[5]) & set(base[1])),
            "conditional_reference_five_raw_probability":str(native_probability),"raw_offers":raw_payments,
            "physical_cases":cases,"fixed_complete_originals":fixed_inputs(base,upper),"new_growth_draws":0}


if __name__ == "__main__":
    print(json.dumps(run(),separators=(",",":")))
