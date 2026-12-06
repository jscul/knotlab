"""Reconstruct both marked J states from immutable sources strictly through R."""

from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
J = "GROWN-RECURSION-20261205-001J"
J_SEAL = "a60f12fef512fb645a2182d53ef657e3d030c4ff"
J_DIR = f"artifacts/{J}/{J}-E001_unselected"
GROUPS = (4, 5)
CALIBRATED = {
    4: (68, 160, "5807490561c2d735c12bc91c0b6e5f229b262b131a468d01026516d4280f58c8", "184d4e4ad5f823cc2bc9cb80967de7100472a22e690f31be3900ee73c978afe7"),
    5: (49, 144, "ea1c5b5c001ddb167c6d85761bd318410986d13d90ea0e61e26caea7635bf5fb", "ce3ef81b56e7f7de841fc6fa89b1c5a292b2cfabf3f9298a57cf93edca246911"),
}
ROLES = ("physical", "intact", "omit_M", "omit_D", "omit_J", "bare_R", "fresh_true", "fresh_null")
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << 27) - 1
sys.path.append(str(ROOT / "research/GROWN-RECURSION-20261205-001D/independent"))

from pilot394 import spellings
from actual_comparison import taken_step
from chronology370 import names
from original_domain import originals
from payment381 import Ancestry, audit_layout, old
from relations370 import FLIP, Project, blocked, digest, literal_state, read_at, require
from replay379 import native
from replay385 import equal
from retained_originals import Comparison, gate
from source381 import first_M


def locate(group, filename):
    return f"{J_DIR}/streams/group-{group}/{filename}"


def write_output(filename, body, *, zipped=False):
    options = {"separators": (",", ":")} if zipped else {"indent": 2}
    raw = (json.dumps(body, **options) + "\n").encode()
    payload = gzip.compress(raw, mtime=0) if zipped else raw
    (HERE / filename).write_bytes(payload)
    return sha256(payload).hexdigest()


def load(group, name):
    return read_at(J_SEAL, locate(group, name))


def slots(values):
    return tuple(i for i, v in enumerate(values) if v < 27)


def erase(stage, ids):
    return tuple(k for i, k in enumerate(stage) if i not in ids)


def old_sign(target, sign, source, missing):
    lookup = dict(zip(target, sign, strict=True))
    possible = [s for s in missing if all(v not in lookup or lookup[v] == b for v, b in zip(source, s, strict=True))]
    require(len(possible) <= 1, "A target reading has two incompatible signed alignments")
    return next(iter(possible), None)


def change(value, pos):
    return value[:pos] + value[pos].translate(FLIP) + value[pos + 1:]


def mask_of(values):
    return sum(1 << int(w, 2) for w in values)


def models(stage, axes, value):
    with Project(stage) as exact:
        return originals(exact, axes, value)


def bind_event(before, law, age, proposed):
    payer = tuple(proposed["held_pair"])
    require(payer in spellings(before) and law not in before and len(set(law)) == 3,
            "The immutable actual J offer has no held exact payer")
    equal((proposed["birth"], proposed["verdict"], proposed["payer_roster_indices"], proposed["knot"], proposed["third"], proposed["stage_sha256"]),
          (age, "accepted", spellings(before)[payer], law, next(v for v in law if v not in payer), digest(before + (law,))),
          "the nominated current root's actual paid event")
    return payer


def matched_source(before, knot, payer, forbidden):
    present = len(names(before))
    third, = set(knot) - set(payer)
    ranked = sorted(p for p in spellings(before) if p[1] < 27 and not set(p).intersection(forbidden))
    receipts = []
    for a, b in ranked:
        s0, s1 = (a, b, present), (a, present, present + 1)
        p, q = present, present + 1
        null = (third, p, q)
        combined = before
        current = {"rank": len(receipts) + 1, "anchors": (a, b), "private_names": (p, q), "true_knot": knot,
                   "null_knot": null, "drawn_third": third, "tested_gates": {}}
        receipts.append(current)
        for branch, step, pay in (("sponsor_one", s0, (a, b)), ("sponsor_two", s1, (a, p)), ("matched_true", knot, payer), ("matched_neutral", null, (p, q))):
            trial = taken_step(combined, step, pay, gate_check=gate)
            current["tested_gates"][branch] = trial
            if not trial["passes"]:
                break
            if branch in ("sponsor_one", "sponsor_two"):
                combined += (step,)
        else:
            rename = ((p, a, 1), (q, third, 1))
            yes = old.Arm(before + (knot,), combined + (knot,), p, 2, rename)
            no = old.Arm(before, combined + (null,), p, 2, rename)
            cuts = {"bare_R": old.Arm(before, before, p, 0, ()), "fresh_true": yes, "fresh_null": no}
            return cuts, current, receipts
    raise ValueError("The first actual source has no fully lawful private contrast")


def signed_root(before, after, cfg, source_arms):
    axis, old_axis = tuple(cfg["R"]), tuple(cfg["Q"])
    excluded, old_excluded = tuple(cfg["R_words"]), tuple(cfg["Q_words"])
    h_slot = cfg["replaced_slot"]
    with Project(before) as left, Project(after) as right:
        pre, post = left.table(axis), right.table(axis)
    require(len(pre) == 16 and len(post) == 14 and sorted(pre.keys() - post.keys()) == list(excluded),
            "The sealed actual R did not create the nominated complementary loss")
    native(axis, post, h_slot)
    witnesses = {}
    for value in excluded:
        q_value = old_sign(axis, value, old_axis, old_excluded)
        equal(cfg["alignment"][value], {"R": value, "Q": q_value}, "the actual original substitution aligns these exact Q/R signs")
        inception = models(before, axis, value)
        sibling = change(value, h_slot)
        present = models(after, axis, sibling)
        require(inception and inception.keys() <= present.keys(), "An inherited R word loses a complete original input")
        record = {"source_Q_sign": q_value, "pre_inputs": len(inception), "complete_original_sibling_states": {
            hex(u): {"before": hex(x), "after": hex(present[u])} for u, x in sorted(inception.items())}, "literal": {}}
        for label, ancestral, sign in (("omit_D", old_axis, q_value), ("omit_J", old_axis, q_value), ("bare_R", axis, value), ("fresh_null", axis, value)):
            branch = source_arms[label]
            roster = branch.bare
            hit = models(roster, axis, value)
            with Project(roster, blocked(ancestral, (sign,))) as q:
                require(hit and q.obtain(axis, value) is None, "The R source allows a signed bypass or no genuine return")
            erased, = set(after) - set(roster)
            record["literal"][label] = {hex(u): {"real": literal_state(x, roster, axis, value, erased), "paid": hex(branch.lift(x))} for u, x in sorted(hit.items())}
        require(record["literal"]["bare_R"].keys() == record["literal"]["fresh_null"].keys(), "The matched neutral root changes the original cohort")
        witnesses[value] = record
    return {"axes": axis, "lost": excluded, "complete_allowed": sorted(post), "signed": witnesses}


@cache
def build_origin(group):
    age, draw, gatehash, receipt_hash = CALIBRATED[group]
    issued = read_at(J_SEAL, locate(group, "receiving-source.json.gz"), receipt_hash)
    m, r, selected = (load(group, p) for p in ("M.json", "R.json", "source-readings.json.gz"))
    lower = read_at(J_SEAL, f"{J_DIR}/donors/group-{group}.json")
    cfg, base, births = issued["configuration"], tuple(map(tuple, issued["base"])), tuple(map(tuple, issued["births"]))
    actual = base + births
    n0 = len(base)
    require(names(base) == set(ORIGINALS) and base == tuple(map(tuple, lower["base"])) and actual == tuple(map(tuple, issued["stage"]))
            and issued["birth"] == r["terminal_birth"] == age and cfg["M"] == m["terminal_birth"] and digest(actual) == gatehash,
            "One conditional state starts on the wrong layer, actual R age or roster")
    mark = issued["marker"]
    rec = r["accepted_events"]
    require(issued["events"] == rec and r["births"] == issued["births"] and r["decision"] == selected["R"] == mark
            and m["decision"] == selected["M"] and rec[-1]["raw_draw"] == draw == len(r["raw"])
            and m["accepted_events"] == rec[:cfg["M"]] and r["raw"][draw - 1][5] == "accepted",
            "The R source is not the archived first actual marked acceptance")
    menu = load(group, "R-menus.json.gz")
    ties = [x for x in menu["raw_to_menu"] if x["qualified_choice"]]
    require(len(ties) == 1 and ties[0]["raw_draw"] == draw and ties[0]["next_birth"] == age,
            "The actual source cohort skips a prior recorded mark or chooses a later draw")
    pairs = tuple(bind_event(base + births[:i], k, i + 1, rec[i]) for i, k in enumerate(births))
    m_age, j_age, idx = cfg["M"], cfg["J"], cfg["D_index"]
    init, roots, first_receipt = first_M(base, births[:m_age], pairs[:m_age])
    equal((init["axes"], init["forbidden"], init["lower_index"], init["prior_introduction"]["birth"], init["prior_introduction"]["holder"], init["lower_law"]),
          (cfg["Q"], cfg["Q_words"], idx, j_age, m["decision"]["g"], cfg["D"]), "the independently replayed prior original reading and lower omissions")
    holder, slot, g_age = mark["holder"], mark["slot"], mark["holder_birth"]
    require(m_age < g_age < age and holder == cfg["source_holder"] == cfg["R"][slot] and holder in births[g_age - 1]
            and holder not in names(base + births[:g_age - 1]) and holder in births[-1]
            and tuple(cfg["R"]) == tuple(v if i != slot else holder for i, v in enumerate(cfg["Q"])),
            "The source holder was not grown, strictly older than its mark, or the measured place changed")
    ancestral = Ancestry(base, births[:m_age], init, roots)
    retained, fallback = [], []
    for b, (knot, pair) in enumerate(zip(births[m_age:], pairs[m_age:], strict=True), m_age + 1):
        if b == age:
            earlier = {r: a.clone() for r, a in ancestral.references.items()}
            step = {k: a.append(b, knot, pair, force_drawn=True) for k, a in earlier.items()}
            require(all(x["passes"] for x in step.values()), "A just-qualified R cannot retain its own exact payer")
        saved = ancestral.retain(b, knot, pair)
        retained.append(saved)
        for role in ("intact", "omit_M", "omit_D", "omit_J"):
            r0 = saved["original_references"][role]
            require(r0["passes"], "A bound source inherits a refused ancestral comparison")
            if not r0["drew_actual"]:
                fallback.append({"birth": b, "role": role, "actual": pair, "used": r0["payer"]})
    require(ancestral.request is None and cfg["frozen_D_route"] == {"kind": "baseline_lower", "requested_pair": None, "trigger_birth": None},
            "One published R source uses a different frozen D treatment")
    cuts = {"physical": (), "intact": (), "omit_M": (n0 + m_age - 1,), "omit_D": (idx,), "omit_J": (n0 + j_age - 1,),
            "bare_R": (len(actual) - 1,), "fresh_true": (), "fresh_null": (len(actual) - 1,)}
    equal(cuts, issued["cuts"], "the eight literal physical and inherited omission rosters")
    protected = set(cfg["Q"] + cfg["R"]) | set(births[-1]) | {v for k in ("omit_M", "omit_D", "omit_J") for v in actual[cuts[k][0]]}
    local, chosen, prepare = matched_source(actual[:-1], births[-1], pairs[-1], protected)
    equal({k: chosen[k] for k in issued["matched_local"]}, issued["matched_local"], "first active anchors, actual third and required source-time true/neutral fork")
    arms = {"physical": old.Arm(actual, actual, len(names(actual)), 0, ()), **{k: a.arm for k, a in ancestral.references.items()}, **local}
    layout_proofs = {}
    for role in ROLES:
        a, archive = arms[role], issued["paid"][role]
        equal(archive, issued["paid_layouts"][role], "the sealed variants agree on all paid laws and private tags")
        name_map = [v + sum(d for pivot, d in archive["shifts"] if v >= pivot) for v in sorted(names(actual))]
        require(a.bare == erase(actual, cuts[role]) and tuple(map(tuple, archive["roster"])) == a.paid
                and tuple(name_map) == a.names(sorted(names(actual))) and tuple(map(tuple, archive["private_bits"])) == a.private_bits
                and gate(a.paid)["passes"], "One reconstructed eight-history receiving root changes a law, remapping, lift or whole-stage gate")
        layout_proofs[role] = audit_layout(a)
    expected = [{"birth": 12, "role": "omit_M", "actual": (22, 28), "used": (3, 28)}] if group == 4 else []
    equal(fallback, expected, "historic payers were not retroactively replaced by exact or convenient options")
    lower = roots["baseline"]["lower_chronology"]
    older_fallbacks = [q for q in lower["old_draws"] if q["actual_cut_payer"] != q["drawn"]]
    require(not older_fallbacks and lower["M_payer_in_both_genuine_comparisons"] == pairs[m_age - 1],
            "An unknown alias before R was omitted from the source-specific exact-history sensitivity")
    proof = {"reference": {"revision": J_SEAL, "receiving_source_sha256": receipt_hash, "roster_sha256": gatehash},
             "source_group": group, "logical_birth": age, "actual_J_raw_draw": draw, "base_size": n0, "initial_names": len(names(actual)),
             "configuration": cfg, "events_sha256": digest(rec), "first_at_M": first_receipt["selected"], "all_payers_before_or_at_R_exact": not fallback,
             "fallbacks": fallback, "source_two_signs": signed_root(actual[:-1], actual, cfg, arms), "private_preparation": prepare,
             "full_projection_gate_and_lifts": layout_proofs, "paid_history_sha256": digest(retained)}
    return {"stage": actual, "base": base, "births": births, "events": rec, "mark": mark, "configuration": cfg, "arms": arms, "cuts": cuts, "proof": proof}


if __name__ == "__main__":
    proofs = [build_origin(g)["proof"] for g in GROUPS]
    print(write_output("origins402.json.gz", {"sources": proofs, "new_draws": 0}, zipped=True))
    print([(q["source_group"], q["logical_birth"], q["all_payers_before_or_at_R_exact"]) for q in proofs])
