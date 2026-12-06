"""Independently rebuild the fixed observed-58 / enumerated-64 twenty-history source."""

from collections import Counter
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
D = "GROWN-RECURSION-20261205-001D"
H = "GROWN-RECURSION-20261205-001H"
I = HERE.parent.name
sys.path.append(str(ROOT / "research" / D / "independent"))

from pilot394 import exact_fraction, fresh_obstruction, raw_mass, spellings
from chronology370 import names, native_pairs
from origin387 import origin
from payment381 import audit_layout, matched_N
from relations370 import FLIP, Project, blocked, digest, git_bytes, held, literal_state, read_at, require, word
from replay385 import equal
from replay379 import native
from retained_originals import Comparison, gate
from six_replay394 import age62_source, branches, check_event
from third394 import MARKERS, original_cohort


D_SCIENCE = "9dcec69ca7c06da7056d8542fc7c4105355b9df0"
H_SCIENCE = "f0071418c3"
H_AMENDMENT = "20b73c0f16"
H_SNAPSHOT = f"artifacts/{H}/{H}-E001_free_after_all_grown/history.json.gz"
H_FORK = f"research/{H}/calibration/fork.json.gz"
H_FORK_SHA256 = "dcbb60d4a406c02716cd5ddbe6787e794d9a1346280d7b72401cc38c6ab2c5a7"
D_FOLDER = f"artifacts/{D}/{D}-E001_shortest/six"
ROOT_HASH = "54bb36cff30a9fb4c5f6ffcf0a19c48ecb4b93377705a046c4c9db413fb5a56e"
MARK, SLOT = 64, 1
W, W_WORDS = (45, 47, 44, 46), ("0100", "1011")
RETAINED = (45, 44, 46)
ROUTES = {"omit_64": "W", "omit_second": "T", "omit_mark": "S", "bare_K": "R", "omit_D": "Q", "omit_J": "Q"}
MOVED = {"omit_64": 47, "omit_second": 46, "omit_mark": 45, "bare_K": 44}
NEUTRAL = {"fresh_null_64": "omit_64", "fresh_null_second": "omit_second", "fresh_null_mark": "omit_mark", "fresh_null": "bare_K"}


def save(filename, body, *, compressed=False):
    payload = (json.dumps(body, indent=None if compressed else 2, separators=(",", ":") if compressed else None) + "\n").encode("utf-8")
    raw = gzip.compress(payload, mtime=0) if compressed else payload
    (HERE / filename).write_bytes(raw)
    return {"path": filename, "sha256": sha256(raw).hexdigest()}


def translated(v, shifts):
    return v + sum(d for start, d in shifts if v >= start)


def make_events(earlier, added, starts):
    for i, ((law, payer, third), e) in enumerate(added, starts):
        check_event(e, earlier, i, law, payer, third)
        earlier += (law,)
    return earlier


@cache
def archive_h():
    h = read_at(H_SCIENCE, H_SNAPSHOT)
    raw = git_bytes(H_SCIENCE, H_FORK)
    require(sha256(raw).hexdigest() == H_FORK_SHA256,
            "The closed H calibration or immutable history identity changes")
    # The H calibration only fixes historical inputs and the already-supplied D prefix.
    return h, json.loads(gzip.decompress(raw))


def arc_lists(d):
    witness = d["full_witness"]
    root = witness["root_rank"]
    file = f"{D_FOLDER}/{witness['journal']}"
    known = [json.loads(line) for line in git_bytes(D_SCIENCE, file).splitlines()]
    last = known[-1]
    require(root == 109 and len(known) == witness["fresh_intro_rank"] == 16 and last["witness"]["new_draws"] == 0,
            "The fixed source is the independently qualified D 109/16 path")
    return last, file


@cache
def opening():
    h, _ = archive_h()
    shown = h["origin"]
    earlier = origin()
    stop = read_at(D_SCIENCE, f"{D_FOLDER}/stop.json")
    item = stop["seals"]["four_birth_receipt"]
    d = read_at(item["commit"], item["path"], item["sha256"])
    order = branches(d)
    src = read_at(D_SCIENCE, f"{D_FOLDER}/prefix-109/source.json")
    key, first, second = order[-1]
    at62, arms62, settings, mass4 = age62_source(earlier, d, key, first, second, src)
    record, source_path = arc_lists(stop)
    use = record["witness"]
    pair0, p1 = tuple(record["introduction"]["offer"]["held_pair"]), tuple(use["closing_offer"]["held_pair"])
    k0, k1 = tuple(record["introduction"]["offer"]["knot"]), tuple(use["closing_offer"]["knot"])
    require((k0, k1, pair0, p1) == ((1, 19, 47), (4, 26, 47), (1, 19), (4, 26)), "The closed sample's licensed final two writes change")
    at63 = at62 + (k0,)
    actual = make_events(at62, [((k0, pair0, 47), record["introduction"]["offer"]), ((k1, p1, 47), use["closing_offer"])], 63)
    need = actual[-2:]
    equal(need, (k0, k1), "the two actual physical memberships in the enumerated 63 and 64 writes")
    arms = {MARKERS.get(name, name): arm.clone() for name, arm in arms62.items()}
    paid = {}
    for age, law, pair in ((63, k0, pair0), (64, k1, p1)):
        rows = {label: a.write(age, law, pair, exact=True) for label, a in arms.items()}
        require(all(v["passes"] for v in rows.values()), "A licensed source was prepared without every old payment")
        paid[age] = rows
    prepared, trace = matched_N(at63, k1, p1, earlier["source"], earlier["repeated"], W)
    require(prepared is not None, "The native first common private pair fails the newest sixty-four comparison")
    success = trace["first_success"]
    equal((success["rank"], success["anchors"], len(names(at63)), success["actual_third"]), (2, (0, 10), 48, 47),
          "registered first paid local preparation with unchanged third at 64")
    require(len(trace["attempts"]) == 2 and trace["attempts"][0]["anchors"] == (0, 2) and not trace["attempts"][0]["written"][0]["passes"],
            "The source-only first refused sponsor is absent")
    arms |= {name: Comparison(prepared[name0]) for name, name0 in (("omit_64", "omit_N"), ("fresh_true_64", "fresh_true"), ("fresh_null_64", "fresh_null"))}
    lower, births = earlier["base"], actual[len(earlier["base"]):]
    equal((tuple(map(tuple, shown["base"])), tuple(map(tuple, shown["births"])), tuple(map(tuple, shown["stage"]))), (lower, births, actual),
          "the full original layer, observed 58 and only six licensed historic suffix writes")
    require(len(lower) == 34 and len(arms) == 20 and names(lower) == set(range(27)) and digest(actual) == ROOT_HASH
            and len(names(actual)) == 48 and native_pairs(actual) and len(native_pairs(actual)) == 188
            and shown["root_rank"] == 109 and shown["fresh_payer_rank"] == 16
            and len(shown["events"]) == MARK and sum(r.get("raw_draw") is None for r in shown["events"]) == 6,
            "A source setup changes the root identity, current width or original membership")
    aligned = {s: {"W": s, **settings["alignment"][t]} for s, t in zip(W_WORDS, settings["words"], strict=True)}
    axes = settings["axes"] | {"W": W}
    equal((aligned, axes), (shown["configuration"]["alignment"], {k: shown["configuration"][k] for k in axes}),
          "all six ancestral signed conditions on the complete archived source")
    projections = {}
    for label, a in arms.items():
        peer = shown["layouts"][label]
        roster = a.arm
        cut = set(shown["cuts"][label])
        require(roster.bare == tuple(k for i, k in enumerate(actual) if i not in cut)
                and roster.names(tuple(sorted(names(actual)))) == tuple(translated(v, peer["shifts"]) for v in sorted(names(actual)))
                and roster.paid == tuple(map(tuple, peer["roster"])) and gate(roster.paid)["passes"],
                "A reconstructed control changes the literal exception, private name map or complete whole stage")
        projections[label] = audit_layout(roster)
    with Project(at63) as before, Project(actual) as after:
        earlier_words, current_words = before.table(W), after.table(W)
    require(len(earlier_words) == 16 and len(current_words) == 14 and sorted(earlier_words.keys() - current_words.keys()) == list(W_WORDS),
            "Birth 64 does not establish the stated all-grown reading")
    strength = native(W, current_words, SLOT)
    mass = mass4
    for stage, pair in ((at62, pair0), (at63, p1)):
        mass *= Fraction(*raw_mass(stage, pair, 47)["raw_mass"])
    equal(exact_fraction(mass), stop["verified_first_stop_raw_mass"], "conditional raw source path from the observed 58")
    config = {"axes": axes, "alignment": aligned, "words": W_WORDS, "slot": SLOT, "retained": RETAINED}
    return {"stage": actual, "base": lower, "births": births, "arms": arms, "configuration": config, "preparation": trace,
            "source_D_licence": source_path, "source_payments": paid, "proof_projected_layouts": projections,
            "signed_root_shape": {"allowances": sorted(current_words), "lost": W_WORDS, "canonical": strength}, "six_path_raw_mass": exact_fraction(mass)}


def fixed_source_returns(case):
    config = case["configuration"]
    by_word = {}
    for s in W_WORDS:
        restore = {}
        for role, read in ROUTES.items():
            physical = case["arms"][role].arm.bare
            real = original_cohort(physical, W, s)
            require(all(word(v, config["axes"][read]) == config["alignment"][s][read] for v in real.values()),
                    "The signed archived source admits an earlier word bypass")
            with Project(physical, blocked(config["axes"][read], (config["alignment"][s][read],))) as q:
                require(q.obtain(W, s) is None, "An alternate complete state bypasses a signed source")
            restore[role] = {hex(u): literal_state(v, physical, W, s) for u, v in sorted(real.items())}
        equal([len(restore[name]) for name in ROUTES], [26, 21, 85, 8, 1, 1], "complete original source cohorts")
        by_word[s] = restore
    return by_word


def fresh_status(case, payer, *, physical_exact=False, crosscheck_all=False):
    old = case["stage"]
    n = len(names(old))
    law = (*payer, n)
    fresh = {role: a.clone() for role, a in case["arms"].items()}
    evidence, counts = {}, Counter()
    for role, a in fresh.items():
        stage = a.arm.paid
        native_law, native_pair = a.arm.names(law), a.arm.names(payer)
        donors = spellings(stage).get(native_pair, [])
        blocked_pairs = fresh_obstruction(stage, native_pair) if donors else []
        succeeds = bool(donors and not blocked_pairs)
        if crosscheck_all or (physical_exact and role == "physical"):
            exact = a.write(65, law, payer, exact=True)
            require(exact["passes"] == succeeds, "Fresh whole-stage solver disagrees with core ternary outside-name test")
            counts["SAT_gate_checks"] += bool(donors)
        elif succeeds:
            a.arm = a.arm.append(law)
        evidence[role] = {"mapped_knot": native_law, "mapped_payer": native_pair, "passes": succeeds,
                          "donor_indices": donors, "obstructions": blocked_pairs}
    return law, fresh, evidence, counts


def already_calibrated_fresh(case):
    totals = Counter()
    rows = []
    for payer in sorted(native_pairs(case["stage"])):
        law, _, findings, _ = fresh_status(case, payer)
        totals.update(fresh_held=1, fresh_physical=findings["physical"]["passes"],
                      fresh_all_twenty=all(v["passes"] for v in findings.values()))
        rows.append({"payer": payer, "knot": law, "physical": findings["physical"]["passes"], "all_paid": all(v["passes"] for v in findings.values()),
                     "failed_roles": [k for k, v in findings.items() if not v["passes"]]})
    equal(totals, {"fresh_held": 188, "fresh_physical": 185, "fresh_all_twenty": 174}, "the already published H source-only fresh pair census")
    return totals, rows


if __name__ == "__main__":
    case = opening()
    statuses, rows = already_calibrated_fresh(case)
    original = fixed_source_returns(case)
    proof = {k: v for k, v in case.items() if k != "arms"}
    print(save("source64_referee.json.gz", {"H_science": H_SCIENCE, "H_amendment": H_AMENDMENT, "source": proof,
                                           "fresh_already_calibrated": statuses, "fresh_pairs": rows,
                                           "archived_ancestral_originals": original, "new_random_draws": 0}, compressed=True))
    print(dict(statuses))
