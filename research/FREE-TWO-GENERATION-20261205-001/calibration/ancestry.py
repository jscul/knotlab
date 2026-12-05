"""Reconstruct the known birth-99 source and six paid comparison rosters."""

import argparse
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
OLD = "research/DIRECT-DEEP-REUSE-20261205-001"
REPLAY_SEAL = "1892d54410f291b4dda81eb3b2bc5326ce3a0267"
DONOR_SEAL = "e7901c38b6db53d7c8e4b4181c33341c5aa3dd1b"
SOURCE_SEAL = "ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2"
OUTCOME_SEAL = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
M_AGE, K_AGE, N_AGE = 18, 22, 99
HOLDER = 45
R, R_LOST = (0, 1, 45, 10), ("0111", "1000")
Q, Q_LOST = (0, 1, 6, 10), ("0101", "1010")
RESTORING = {"omit_M_K", "omit_D", "omit_J"}
WORDS = tuple(format(i, "04b") for i in range(16))


def need(condition, detail):
    if not condition:
        raise ValueError(detail)


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def sealed(revision, path, refs, expected=None):
    data = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    digest = sha256(data).hexdigest()
    need(expected is None or expected == digest, f"Archive digest changed for {path}")
    refs[path] = {"revision": revision, "sha256": digest}
    return json.loads(gzip.decompress(data) if path.endswith(".gz") else data)


def mapped(names, border, offset):
    return tuple(n + offset if n >= border else n for n in names)


def pairs(roster):
    return {pair for k in roster for pair in combinations(k, 2)}


def aliases(roster, knot):
    held = pairs(roster)
    return [p for p in combinations(knot, 2) if p in held]


def before_source(base, births, source):
    d_index, j_age = source["source"]["starting_index"], source["founder"]["founder_birth"]
    d, j, m = base[d_index], births[j_age - 1], births[M_AGE - 1]
    layout = source["baseline"]
    pivot = layout["private_names"][0]
    need(d == (1, 11, 21) and j == (20, 27, 28) and m == (3, 7, 28)
         and layout["private_names"] == [30, 31, 32], "Wrong archived source template")
    reduced = base[:d_index] + base[d_index+1:] + births[:M_AGE-1]
    sponsors = tuple(map(tuple, layout["sponsors"]))
    repaid = reduced + (d,) + sponsors
    original = repaid + (m,)
    m_off = repaid + (tuple(layout["substitute"]),)
    template = tuple(map(tuple, source["J_choice"]["template"]))
    g = source["founder"]["grown_name"]
    need(template == ((20, 27, 28), (20, 28, 29)), "Wrong archived J replacement")
    j_off = base + births[:j_age-1] + template + tuple(mapped(k, g, 1) for k in births[j_age:M_AGE])
    states = {"keep_M_K": original, "omit_K": original, "omit_M": m_off, "omit_M_K": m_off,
              "omit_D": reduced + sponsors + (m,), "omit_J": j_off}
    mappings = {arm: (g, 1) if arm == "omit_J" else (pivot, 3) for arm in states}
    return states, mappings


def paid_suffix(arm, stage, mapping, births, accepted, trace):
    introducing = arm == "omit_J"
    rows = trace["steps"] if introducing else trace["reached"]
    need(trace["first_failure"] is None and [r["birth"] for r in rows] == list(range(M_AGE + 1, N_AGE + 1)),
         f"The {arm} history stops or reorders its suffix")
    retained = 0
    for row, knot, event in zip(rows, births[M_AGE:], accepted[M_AGE:], strict=True):
        age = row["birth"]
        draw = tuple(event["held_pair"])
        offer, payer = mapped(knot, *mapping), mapped(draw, *mapping)
        if arm in ("omit_K", "omit_M_K") and age == K_AGE:
            need(row["skips_exact_K"] and stamp(stage) == row["paid_stage_sha256"], "The K-skipped arm changes another prefix")
            continue
        if age == N_AGE:
            off = stage
        if introducing:
            need(row["physical"]["payer"] == list(draw), "The J history changes the real draw")
            recorded, before = row["introducing_comparison"], row["prefix_sha256"]
        else:
            need(row["actual_pair_used"] and row["mapped_actual_pair"] == list(payer), "The saved branch uses a different suffix payer")
            recorded, before = row["check"], row["paid_stage_before_sha256"]
        need(stamp(stage) == before and list(offer) == recorded["offer"] and recorded["passes"] and recorded["gate"]["passes"],
             "The retained paid stage differs from its checked ordered prefix")
        found = aliases(stage, offer)
        need(offer not in stage and payer in found and list(payer) == recorded["funding"]["chosen"]
             and found == list(map(tuple, recorded["funding"]["all"])), "The literal historical held pairs differ")
        stage += (offer,)
        retained += 1
    need(introducing or stamp(stage) == trace["terminal_stage_sha256"], "The paid endpoint digest differs")
    return off, stage, retained


def bits(state, axes):
    return "".join(str((state >> n) & 1) for n in axes)


def mixed(state, knot):
    return bits(state, knot) not in ("000", "111")


def witnesses(records, stage, axes, required_q=None):
    for word, encoded in records.items():
        state = int(encoded, 16)
        need(0 <= state < (1 << (1+max(map(max, stage)))) and bits(state, axes) == word
             and all(mixed(state, k) for k in stage) and (required_q is None or bits(state, required_q) not in Q_LOST),
             "A sealed witness does not satisfy its signed roster")


def signed_source(arm, endpoint, bare, paid, mapping, erased):
    result = {}
    for phase, raw_stage, paid_stage in zip(("before", "after"), bare, paid, strict=True):
        result[phase] = {}
        for key, axes in (("target", R), ("Q", Q)):
            row = endpoint[phase][key]
            raw, restricted = row["raw"], row["raw_Q_reimposed"]
            paid_axes, paid_q = mapped(axes, *mapping), mapped(Q, *mapping)
            need(raw.keys() == row["paid"].keys() == row["canonical_lifts"].keys()
                 and restricted.keys() == row["paid_Q_reimposed"].keys(), "A paid projection changes an archived word set")
            for tag, stage, names, blocker in (("raw", raw_stage, axes, None), ("raw_Q_reimposed", raw_stage, axes, Q),
                                              ("paid", paid_stage, paid_axes, None), ("paid_Q_reimposed", paid_stage, paid_axes, paid_q),
                                              ("canonical_lifts", paid_stage, paid_axes, None)):
                witnesses(row[tag], stage, names, blocker)
            physical_names = tuple(range(58))
            need(all(bits(int(state, 16), mapped(physical_names, *mapping)) == bits(int(raw[word], 16), physical_names)
                     for word, state in row["canonical_lifts"].items()), "A complete lifted state changes a real distinction")
            result[phase][key] = {"missing": [w for w in WORDS if w not in raw],
                                  "missing_when_Q_reimposed": [w for w in WORDS if w not in restricted]}
    before, after = result["before"]["target"], result["after"]["target"]
    should_restore = arm in RESTORING
    want_after = [] if should_restore else list(R_LOST)
    need(before["missing"] == before["missing_when_Q_reimposed"] == [] and after["missing"] == want_after
         and after["missing_when_Q_reimposed"] == list(R_LOST), "The fixed source does not have its required signed dependencies")
    restored = endpoint["signed_restorations"]
    if should_restore:
        need(list(restored) == list(R_LOST) and [r["Q_word"] for r in restored.values()] == list(Q_LOST)
             and all(not r["Q_bypass"] for r in restored.values()), "An ancestral omission has a bypass at the fixed source")
        for word, state in restored.items():
            raw = int(state["raw"], 16)
            paid_state = int(state["paid"], 16)
            need(all(not mixed(raw, law) for law in erased) and bits(raw, Q) == state["Q_word"]
                 and state["raw"] == endpoint["after"]["target"]["raw"][word]
                 and state["paid"] == endpoint["after"]["target"]["canonical_lifts"][word]
                 and bits(paid_state, mapped(Q, *mapping)) == state["Q_word"], "A signed restoration fails its fixed-state removal or lift")
    else:
        need(not restored, "An earlier single source omission revives the fixed reading")
    return result


def public_pairs(roster, mapping):
    inverse = {v: i for i, v in enumerate(mapped(range(58), *mapping))}
    return {tuple(inverse[n] for n in pair) for pair in pairs(roster) if all(n in inverse for n in pair)}


def run():
    refs = {}
    old = sealed(REPLAY_SEAL, f"{OLD}/independent_payments/paired_source_replay.json.gz", refs)
    linked = old["refs"]
    donor, formation, history = (sealed(rev, linked[key]["path"], refs, linked[key]["sha256"])
                                 for key, rev in (("donor", DONOR_SEAL), ("paid_source", SOURCE_SEAL), ("outcome", OUTCOME_SEAL)))
    raw_ledger = sealed(REPLAY_SEAL, f"{OLD}/near_99/replay.json", refs)
    lower = sealed(REPLAY_SEAL, f"{OLD}/near_99_paid/receipt.json", refs)
    ports = sealed(REPLAY_SEAL, f"{OLD}/near_99/ports.json", refs)
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, history["births"][:N_AGE]))
    events = history["accepted_events"][:N_AGE]
    full = base + births
    n = births[-1]
    decision = formation["source_decision"]
    m, k, d, j = births[M_AGE-1], births[K_AGE-1], base[decision["source"]["starting_index"]], births[decision["founder"]["founder_birth"]-1]
    draw = tuple(events[-1]["held_pair"])
    need(len(base) == 30 and len(births) == 99 and len(full) == len(set(full)) and max(map(max, full)) == 57
         and tuple(old["target"]) == R and tuple(old["source"]) == Q and tuple(old["lost"]) == R_LOST
         and tuple(old["old_excluded"]) == Q_LOST and n == (11, 42, 45) and draw == (42, 45)
         and events[-1]["third"] == 11 and draw == tuple(old["actual_final_pair"]) and HOLDER in draw
         and stamp(full) == events[-1]["stage_sha256"] and stamp(full[:-1]) == events[-2]["stage_sha256"],
         "Wrong fixed physical stage or source draw")
    introductions = [i for i, knot in enumerate(births, 1) if HOLDER in knot]
    need(introductions[0] == 62 and events[61]["gate_reason"] == "fresh", "Holder 45 was not an earlier grown distinction")
    need(aliases(full[:-1], n) == [draw] and {i+1-len(base): knot for i, knot in enumerate(full[:-1]) if set(draw) <= set(knot)}
         == {70: (16, 42, 45)}, "The fixed source has a different earlier payer")

    erased = {"keep_M_K": (), "omit_M": (m,), "omit_K": (k,), "omit_M_K": (m, k), "omit_D": (d,), "omit_J": (j,)}
    stages, mappings = before_source(base, births, decision)
    menus = {"source_off": pairs(full[:-1]), "source_on": pairs(full)}
    common = {name: set(menu) for name, menu in menus.items()}
    arms = {}
    for arm, start in stages.items():
        mapping = mappings[arm]
        off, on, retained = paid_suffix(arm, start, mapping, births, events, old["chronologies"][arm])
        literal_on = tuple(knot for knot in full if knot not in erased[arm])
        need(old["actual_pair_held_and_used"][arm] and old["endpoint"][arm]["lawful"] and
             aliases(off, mapped(n, *mapping)) == [mapped(draw, *mapping)], "The source is not paid on its sole payer in this arm")
        projections = signed_source(arm, old["endpoint"][arm], (literal_on[:-1], literal_on), (off, on), mapping, erased[arm])
        pairs_by_state = {"source_off": public_pairs(off, mapping), "source_on": public_pairs(on, mapping)}
        state_rows = {}
        for name, stage, available in (("source_off", off, pairs_by_state["source_off"]), ("source_on", on, pairs_by_state["source_on"])):
            common[name] &= available
            state_rows[name] = {"stage_sha256": stamp(stage), "public_payer_count": len(available),
                                "missing_physical_pairs": sorted(menus[name] - available),
                                "extra_public_pairs": sorted(available - menus[name])}
        arms[arm] = {"retained_with_actual_payer": retained, "mapped_99_knot": mapped(n, *mapping),
                     "mapped_99_payer": mapped(draw, *mapping), **state_rows, "signed_tables": projections}

    before_pairs, after_pairs = common["source_off"], common["source_on"]
    excluded = set(Q + R + m + k + d + j + n)
    anchor_menu = [p for p in sorted(before_pairs) if max(p) < 27 and not excluded.intersection(p)]
    need((len(menus["source_off"]), len(menus["source_on"]), len(before_pairs), len(after_pairs), len(anchor_menu))
         == (247, 249, 243, 245, 45) and after_pairs - before_pairs == {(11, 42), (11, 45)}, "Wrong public funding menu")
    actual_allowed = [w for w in WORDS if w not in R_LOST]
    need(len(actual_allowed) == 14 and all(len({w[:i] + w[i+1:] for w in actual_allowed}) == 8 for i in range(4)),
         "The fixed 14-word source fails a proper projection")
    originals = {}
    for sign in R_LOST:
        counted = old["original_support"][sign]
        independent = ports["readouts"][sign]
        stored = sorted(int(r["original_input_hex"], 16) for r in independent["panels"])
        need(len(set(stored)) == len(stored) == counted["support"] == counted["survives"] == 34
             and counted["input_sha256"] == counted["survivor_sha256"] == stamp(stored) == independent["original_sha256"],
             "The independent exact original cohorts agree neither before nor after")
        originals[sign] = counted

    unpaid, = raw_ledger["real_chronology_after_double_omission"]["unpaid_at"]
    earlier_d = lower["chronology"][14]
    literal_m_before20 = base + births[:M_AGE-1] + births[M_AGE:19]
    literal_d_before15 = tuple(knot for knot in base if knot != d) + births[:14]
    need(unpaid["birth"] == 20 and unpaid["drawn"] == [3, 28] and all(not r["donors"] for r in unpaid["donors"])
         and not aliases(literal_m_before20, births[19]) and (3, 28) in aliases(base + births[:19], births[19])
         and earlier_d["birth"] == 15 and earlier_d["actual"]["payer"] == [1, 21]
         and earlier_d["lower_prefix"]["payer"] == [13, 21] and earlier_d["lower_prefix"]["passes"]
         and aliases(literal_d_before15, births[14]) == [(13, 21)], "Wrong archived raw/paid funding contrast")
    return {"archives": refs, "birth": N_AGE, "physical_before_sha256": stamp(full[:-1]), "physical_after_sha256": stamp(full),
            "known_source": {"M": m, "K": k, "D": d, "J": j, "N": n, "Q": Q, "Q_lost": Q_LOST, "R": R, "R_lost": R_LOST,
                             "holder": HOLDER, "holder_introduced_at": introductions[0], "drawn_payer": draw, "drawn_third": 11,
                             "payer_donor_birth": 70, "payer_donor": (16, 42, 45), "original_support": originals,
                             "historical_source_choice": "retrospective", "new_outcomes_read": 0},
            "paid_ancestry": arms, "common_payments": {"source_off": sorted(before_pairs), "source_on_additions": sorted(after_pairs-before_pairs),
                                                        "physical_only_off": sorted(menus["source_off"]-before_pairs),
                                                        "physical_only_on": sorted(menus["source_on"]-after_pairs),
                                                        "physical_on_unavailable_to_off": sorted(menus["source_on"]-before_pairs),
                                                        "B376_style_disjoint_original_anchors": anchor_menu},
            "chronology_qualifications": {"literal_double_omission_first_unpaid": unpaid,
                                           "D_pre_M_alternative": {"birth": 15, "drawn": [1, 21], "paid": [13, 21]}}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    result = run()
    encoded = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode("ascii")
    if opts.write:
        path = Path(__file__).with_suffix(".json")
        if path.exists():
            need(path.read_bytes() == encoded, "The ancestry calibration receipt differs")
        else:
            with path.open("xb") as out:
                out.write(encoded)
    print(f"Birth-99 ancestry receipt SHA-256 {sha256(encoded).hexdigest()}")
