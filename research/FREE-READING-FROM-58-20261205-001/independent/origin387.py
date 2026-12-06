"""Reconstruct the archived physical and eleven comparison rosters at birth 58."""

from functools import cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREDECESSOR = "ONE-READING-AFTER-46-20261205-001"
sys.path.append(str(ROOT / "research" / PREDECESSOR / "independent"))

from origin385 import MARK as K, OLD_GROUP, OLD_SCIENCE, archived_path, fixed_M, origin as fork_46
from chronology370 import names, replay
from original_domain import originals
from payment381 import audit_layout, matched_N, old
from relations370 import Project, blocked, digest, git_bytes, held, literal_state, mask, obeys, read_at, require, stages, word
from replay379 import native
from retained_originals import Comparison, gate
from score385 import born_clock, omitted_rosters
from source_parent import array_prefix
from support385 import source_support
from transfer381 import ORIGINALS, ORIGINAL_MASK, complete_input_classes, reverse_at


TICKET = HERE.parent.name
PRIOR_SEAL = "cbc4bea80e9ab4d0e4f4deaca4ac8e6234efa93d"
REFERENCE = f"research/{PREDECESSOR}/source58"
MARK = 58
CAP = 47
GROUPS = tuple(range(8))
R = (3, 4, 44, 25)
Q = (3, 4, 18, 25)
WORDS = ("0110", "1001")
LAW = (6, 15, 44)
PAYER = (6, 15)
OLDER = ("intact_ancestor", "omit_M", "older_omit_K", "omit_M_K", "requested_intact", "omit_D", "omit_J")
OLD_WIDTH = 45
OLD_STAGE = "712d99bc2925968fca1e04cba39224b4024c3158a4975f31645f1df57c70f00f"


def scheduled(g):
    require(type(g) is int and g in GROUPS, "A suffix seed is outside the eight registered choices")
    return 202612052387000 + g


def save(name, value, *, compressed=False):
    data = (json.dumps(value, indent=None if compressed else 2, separators=(",", ":") if compressed else None) + "\n").encode()
    packed = gzip.compress(data, mtime=0) if compressed else data
    (HERE / name).write_bytes(packed)
    return {"file": name, "sha256": sha256(packed).hexdigest()}


@cache
def archived_tape(end):
    require(MARK <= end <= 93, "An archival calibration reads beyond its saved authorized scope")
    mother = fixed_M()
    cutoff = end - len(mother["births"])
    loc = archived_path("N", OLD_GROUP)
    blob = git_bytes(OLD_SCIENCE, loc)
    claims = blob.decode("ascii")
    births = tuple(map(tuple, array_prefix(claims, "births", cutoff)))
    rows = array_prefix(claims, "accepted_events", cutoff)
    n_raw = rows[-1]["raw_draw"]
    raw = array_prefix(claims, "raw", n_raw)
    refused = array_prefix(claims, "refusals", sum(row[5] == "rejected" for row in raw))
    seed = 202612052383000 + OLD_GROUP
    checked = replay(mother["stage"], births, raw, refused, seed, 0.9)
    actual = []
    accepted = [row for row in raw if row[5] == "accepted"]
    for i, (k, e, row) in enumerate(zip(births, rows, accepted, strict=True), 1):
        before = mother["stage"] + births[:i - 1]
        payer = tuple(e["held_pair"])
        donors = [j for j, prior in enumerate(before) if set(payer) < set(prior)]
        require(donors and donors == e["payer_roster_indices"] and e["birth"] == e["absolute_birth"] == i + 24
                and e["local_birth"] == i and e["stage_sha256"] == digest(before + (k,)) and tuple(e["knot"]) == k
                and row == [e["raw_draw"], i, list(payer), e["third"], list(k), "accepted", e["gate_reason"]],
                "An archived accepted birth differs in identity, held pair, or raw counter")
        actual.append(payer)
    header = {"revision": OLD_SCIENCE, "tape_sha256": sha256(blob).hexdigest(), "path": loc, "through_birth": end,
              "events_through_stop_sha256": digest(rows), "original_draws_before_stream_6": mother["original_events"]["original_raw_draws"],
              "clock": checked}
    return mother["births"] + births, mother["payers"] + tuple(actual), header


def source_cohorts(case, births):
    current, omissions = omitted_rosters(case, births)
    result = {}
    for tag, cut_label in (("immediate", "immediate"), ("D", "omit_D"), ("J", "omit_J")):
        roster, gone = omissions[cut_label]
        result[tag] = {}
        for s in WORDS:
            with Project(roster) as cut:
                sources = originals(cut, R, s)
            witnesses = {hex(u): literal_state(v, roster, R, s, gone[0]) for u, v in sorted(sources.items())}
            around, through, q_without_r, sibling_keeps_original = {}, {}, {}, []
            if tag != "immediate":
                with Project(roster) as cut:
                    q_without_r = originals(cut, Q, s)
                with Project(roster, blocked(Q, WORDS)) as cut:
                    around = originals(cut, R, s)
                through = {u: v for u, v in sources.items() if word(v, Q) == s}
                require(set(sources) == set(around) | set(through) and set(around).isdisjoint(through),
                        "An older source is counted under the wrong Q word")
            else:
                with Project(current) as actual:
                    sibling_keeps_original = [hex(u) for u in sorted(sources)
                                              if actual.obtain(R, reverse_at(s, 2), held(ORIGINALS, word(u, ORIGINALS))) is not None]
            result[tag][s] = {"restores_R": witnesses, "after_reimposing_Q": [hex(u) for u in sorted(around)],
                              "restores_R_and_Q": [hex(u) for u in sorted(through)],
                              "all_Q_originals": [hex(u) for u in sorted(q_without_r)],
                              "same_original_intact_R_sibling": sibling_keeps_original}
        a, b = (result[tag][s]["restores_R"] for s in WORDS)
        require({int(u, 16) ^ ORIGINAL_MASK for u in a} == {int(u, 16) for u in b}, "Signed source cohort fails bit complementation")
    return result


def compare_archived_cohort(computed, issued):
    for tag, source_name in (("immediate", "immediate_58"), ("D", "starting_D"), ("J", "introducing_J")):
        for s, our in computed[tag].items():
            got = issued[source_name][s]
            require(set(our["restores_R"]) == set(got["open"]["originals"]), "An issued source restores different original identities")
            if tag == "immediate":
                require(set(our["same_original_intact_R_sibling"]) == set(got["same_intact_original_sibling"]["originals"]),
                        "The R sibling has a different complete original domain")
            else:
                for k, l in (("restores_R_and_Q", "through_Q"), ("after_reimposing_Q", "Q_reimposed"),
                             ("all_Q_originals", "older_Q_without_R58_pinned")):
                    require(set(our[k]) == set(got[l]["originals"]), "A conditional ancestral source has different complete Q identities")


def single_flip(stage, opening, local):
    """Ask whether the full raw state can change only 44 on each returning original."""
    pre = stage[:-1]
    partner_pairs = tuple(tuple(v for v in k if v != 44) for k in pre if 44 in k)
    demand = tuple(c for pair in partner_pairs for c in blocked(pair, ("00", "11")))
    out = {}
    for s in WORDS:
        pairs = {}
        with Project(pre, demand) as before:
            for hex_input in opening["immediate"][s]["restores_R"]:
                ident = int(hex_input, 16)
                state = before.obtain(R, s, held(ORIGINALS, word(ident, ORIGINALS)))
                if state is None:
                    pairs[hex_input] = None
                    continue
                paired = state ^ (1 << 44)
                lift_off, lift_on = local["fresh_null"].lift(state), local["fresh_true"].lift(paired)
                require(state & ORIGINAL_MASK == paired & ORIGINAL_MASK == ident
                        and word(paired, R) == reverse_at(s, 2) and obeys(paired, tuple(map(mask, stage)))
                        and obeys(lift_off, tuple(map(mask, local["fresh_null"].paid)))
                        and obeys(lift_on, tuple(map(mask, local["fresh_true"].paid))),
                        "A single-distinction source flip fails the intact stage or a paid lift")
                pairs[hex_input] = {"before": hex(state), "after": hex(paired)}
        out[s] = {"complete_original_inputs": len(pairs), "alone_flip_possible": sum(v is not None for v in pairs.values()), "all": pairs}
    require(len({v["alone_flip_possible"] for v in out.values()}) == 1, "Full single-flip feasibility breaks complementation")
    return {"pre_source_incident_partner_pairs": partner_pairs, "signs": out}


@cache
def origin():
    before = fork_46()
    births, payers, replayed = archived_tape(MARK)
    base = before["base"]
    stage = base + births
    require((len(base), len(births), len(names(stage))) == (34, MARK, OLD_WIDTH) and set(names(base)) == set(ORIGINALS)
            and births[:K] == before["births"] and payers[:K] == before["payers"]
            and births[-1] == LAW and payers[-1] == PAYER and digest(stage) == OLD_STAGE
            and born_clock(base, births)[44] == 56 and before["source"]["axes"] == Q,
            "The next study does not originate at the genuine sealed birth 58")
    older = {label: before["roots"][label].clone() for label in OLDER}
    progress = []
    for age, (k, draw) in enumerate(zip(births[K:], payers[K:], strict=True), K + 1):
        row = {label: a.write(age, k, draw, exact=True) for label, a in older.items()}
        require(all(v["uses_recorded_payer"] for v in row.values()), "The saved source no longer has every ancestral comparison lawfully paid")
        progress.append({"birth": age, "knot": k, "physical_payer": draw, "older_paid": row})
    local, sponsor = matched_N(stage[:-1], LAW, PAYER, before["source"], before["repeated"], R)
    require(local and len(sponsor["ranked"]) == 40 and len(sponsor["attempts"]) == 2
            and sponsor["attempts"][0]["anchors"] == (0, 2) and not sponsor["attempts"][0]["written"][0]["passes"]
            and sponsor["first_success"]["anchors"] == (0, 10) and sponsor["first_success"]["actual_third"] == 44,
            "The first lawful source-only matched comparison differs")
    roots = older | {"physical": Comparison(old.Arm(stage, stage, 0, 0, ())),
                     "bare_K": Comparison(local["omit_N"]), "framed_true": Comparison(local["fresh_true"]),
                     "framed_neutral": Comparison(local["fresh_null"])}
    require(len(roots) == 11 and all(gate(arm.arm.paid)["passes"] for arm in roots.values()),
            "There is a missing whole-stage gate in one of the eleven initial roles")
    root_validity = {k: audit_layout(a.arm) for k, a in roots.items()}
    shape = stages(stage[:-1], LAW, R)
    require(len(shape["before"]) == 16 and tuple(shape["newly_lost"]) == WORDS and len(shape["after"]) == 14
            and all(shape["after_shape"].values()), "The enrolled source is not a full complementary 16-to-14 narrowing")
    knot = native(R, shape["after"], 2)
    cohorts = complete_input_classes(stage[:-1], stage, R, WORDS, 2, None)
    require(all(c["counts"] == {"same": 12} for c in cohorts.values()), "The marked source does not preserve all 12 prior originals per sign")
    source_record = read_at(PRIOR_SEAL, f"{REFERENCE}/result.json")["evidence"]
    matching = source_record["preparation"]
    require(source_record["fixed_stage_sha256"] == OLD_STAGE and source_record["source"]["N_third"] == 44
            and matching["rank"] == 2 and matching["anchors"] == [0, 10] and matching["private_names"] == [45, 46]
            and matching["drawn_third"] == 44 and matching["true_knot"] == list(LAW) and matching["null_knot"] == [44, 45, 46],
            "The sealed prototype matches a different birth or preserves the wrong third")
    full = before | {"births": births, "payers": payers, "stage": stage, "roots": roots,
                     "R": R, "R_words": WORDS, "retained_grown": 44}
    opening = source_cohorts(full, births)
    sealed_model = read_at(PRIOR_SEAL, f"{REFERENCE}/evidence.json.gz")["prefixes"][0]["signed"]
    compare_archived_cohort(opening, sealed_model)
    for s in WORDS:
        require(len(opening["immediate"][s]["restores_R"]) == len(opening["immediate"][s]["same_original_intact_R_sibling"]) == 12
                and len(opening["D"][s]["restores_R_and_Q"]) == 1 and len(opening["J"][s]["restores_R_and_Q"]) == 2
                and not any(opening[x][s]["after_reimposing_Q"] for x in ("D", "J")),
                "The exact source-only complete-original diagnosis differs")
    supports = source_support(base, births, before["source"], before["repeated"], R, WORDS)
    require(all(len(row["all_three"]) == 2 for row in supports["by_slot"].values()),
            "This fork retains the impossibility of the old birth-46 source")
    ev = {"archived_source_revision": PRIOR_SEAL, "actual_b58_roster_sha256": OLD_STAGE, "physical": replayed,
          "marked_holder_born_at": 56, "through_b58_ancestral_payments": progress, "marked_relation": shape, "native_K1_K3": knot,
          "source_sibling_cohorts": cohorts, "matched_preparation": sponsor, "eleven_root_lifts_and_gates": root_validity,
          "signed_source_complete_originals": opening, "compatible_retained_words": supports,
          "literal_complete_pairs_flipping_only_44": single_flip(stage, opening, local)}
    return full | {"origin_evidence": ev}


if __name__ == "__main__":
    print(save("source58_referee.json.gz", origin()["origin_evidence"], compressed=True))
