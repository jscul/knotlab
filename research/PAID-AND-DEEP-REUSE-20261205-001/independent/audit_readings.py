"""Independent literal source and later-use checks for the two registered arms."""

from collections import Counter
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[2] / "research/PROSPECTIVE-LOWER-REUSE-20261205-001/independent"
sys.path.append(str(PRIOR))

from chronology370 import names
from relations370 import (FLIP, Project, literal_state, raw_cut, require, same_input_pair, shape,
                          source_lower_effect)
from science370 import ORIGINALS, complete_inputs
from source370 import new_quartets


def born_holders(base, births):
    """Identify the genuine new distinction of each accepted birth from physical names."""
    live = names(base)
    output = {}
    require(live == set(ORIGINALS), "An undeclared distinction is present in the starting roster")
    for age, law in enumerate(births, 1):
        fresh = set(law) - live
        require(len(fresh) <= 1 and (not fresh or fresh == {len(live)}),
                "An accepted law introduces a skipped or multiple fresh distinction")
        for holder in fresh:
            output[holder] = age
        live.update(fresh)
    return output


def before_birth(births, age):
    require(1 <= age <= len(births), "Source birth is outside the reached prefix")
    return births[:age - 1]


def omit_birth(births, age):
    return before_birth(births, age) + births[age:]


def exact_sources(base, births, *, deep):
    """Yield the exhaustive raw source panel at each reached birth in proposal order.

    Sensitivity to the prior holder's introduction is tested only after it has a
    physical incidence in the source. All literal starting removals retain the
    source write. This function stops at the end of the supplied immutable tape.
    The caller reconciles eligibility and the first funded stop against the
    independently audited payment ledger.
    """
    require(len(births) <= 64, "Enrollment circuit was supplied unissued future births")
    introduced = born_holders(base, births)
    for age, law in enumerate(births, 1):
        candidate_j = sorted((h, introduced[h]) for h in law if h in introduced and introduced[h] < age)
        old = base + before_birth(births, age)
        projected = new_quartets(old, law, ORIGINALS)
        rows, eligible = [], []
        for q in projected["rows"]:
            axes, forbidden = q["axes"], q["forbidden"]
            restored_d = source_lower_effect(base, births, age, axes, forbidden, range(len(base)))
            justified_d = [i for i, result in restored_d.items() if result["both_restored"]]
            restored_j = []
            for holder, j in candidate_j if deep else ():
                erased = births[j - 1]
                reduced = base + omit_birth(births[:age], j)
                with Project(reduced) as query:
                    signed = {w: query.obtain(axes, w) for w in forbidden}
                proofs = {w: literal_state(state, reduced, axes, w, erased) if state is not None else None
                          for w, state in signed.items()}
                restored_j.append({"holder": holder, "birth": j, "erased": erased, "both_restore": all(proofs.values()),
                                   "complete_states": proofs})
            qualified_j = [result for result in restored_j if result["both_restore"]]
            rows.append({**q, "starting_restorations": justified_d, "prior_introductions": restored_j})
            choices = [(i, j) for i in justified_d for j in qualified_j] if deep else [(i, None) for i in justified_d]
            for i, j in choices:
                eligible.append({"birth": age, "law": law, "axes": axes, "forbidden": forbidden, "lower_index": i,
                                 "lower_law": base[i], "signed_lower_source": restored_d[i], "prior_introduction": j})
        yield {"birth": age, "law": law, "physical_prior_introductions": candidate_j, "formations": rows,
               "candidate_rows": eligible, **{k: v for k, v in projected.items() if k != "rows"}}


def physical_cut_rosters(base, births, age, source):
    """All separate single-law omissions with physical use and every other law retained."""
    active, m, d = births[:age], source["birth"], source["lower_index"]
    require(m < age and 0 <= d < len(base), "A selected source or starting law is outside its fixed chronology")
    out = {"omit_M": (base + omit_birth(active, m), active[m - 1]),
           "omit_starting": (base[:d] + base[d + 1:] + active, base[d])}
    if source.get("prior_introduction") is not None:
        earlier = source["prior_introduction"]
        j, g = earlier["birth"], earlier["holder"]
        require(j < m and g in active[m - 1] and active[j - 1] == tuple(earlier["erased"]),
                "The deep-source introduction changed or is not physically used by M")
        out["omit_J"] = (base + omit_birth(active, j), active[j - 1])
    return out


def check_loss(base, births, age, source, panel, representative):
    """Verify causal exclusivity and exact same-start survival in all required cuts."""
    axes, slot = panel["axes"], panel["slot"]
    source_axes, old_missing = source["axes"], source["forbidden"]
    signs = [representative, representative.translate(FLIP)]
    actual = base + births[:age]
    require(all(w in panel["before"] and w not in panel["after"] for w in signs), "The signed target loss is incomplete")
    cuts = {label: raw_cut(source_axes, old_missing, axes, signs, erased, stage)
            for label, (stage, erased) in physical_cut_rosters(base, births, age, source).items()}
    cohorts = {w: complete_inputs(actual[:-1], actual, axes, w, slot) for w in signs}
    count_keys = ("inputs_before", "surviving_inputs", "erased_inputs")
    require(all(cohorts[signs[0]][k] == cohorts[signs[1]][k] for k in count_keys), "The two signs have different exact original cohort sizes")
    for w in signs:
        twin = same_input_pair(actual[:-1], actual, ORIGINALS, axes, w, cohorts[w]["sibling"])
        require(bool(twin["same_retained_values_and_opposite_holder"]) == bool(cohorts[w]["surviving_inputs"]),
                "An exact original cohort disagrees with the independent two-copy solve")
    after = panel["after"]
    both_live = all(cohorts[w]["surviving_inputs"] for w in signs)
    two_cut = both_live and all(cuts[k]["only_via_old_relation"] for k in ("omit_M", "omit_starting"))
    raw = both_live and all(cut["only_via_old_relation"] for cut in cuts.values())
    all_survive = all(cohorts[w]["all_supports_survive"] for w in signs)
    canonical = len(panel["before"]) == 16 and len(after) == 14 and all(shape(after, 4).values())
    direct = panel["holder"] in actual[-1]
    return {"birth": age, "law": actual[-1], "holder": panel["holder"], "slot": slot, "axes": axes, "signed_loss": signs,
            "signed_cuts": cuts, "exact_input_cohorts": cohorts, "new_canonical_16_to_14": canonical,
            "holder_in_actual_offer": direct, "all_survive_on_both_signs": all_survive,
            "raw_two_cut_same_input": two_cut, "raw_strict_and_same_input": raw,
            "raw_strong": bool(raw and all_survive and canonical and direct)}


def later_readings(base, births, source, *, reject_nonterminal_stop=True):
    """Read all old grown holders on every supplied age and exactly audit every loss.

    The caller supplies exactly the sealed accepted prefix for each enrolled run.
    The separate paid replay identifies whether any raw strong case paid, and
    checks the resulting stop against this ordered independent census.
    """
    first = source["birth"]
    limit_ok = first < len(births) if reject_nonterminal_stop else first <= len(births)
    require(0 < first <= 64 and limit_ok and len(births) <= first + 96, "Later replay is outside the declared formation-following window")
    axes = tuple(source["axes"])
    lower = set(ORIGINALS)
    counts = Counter()
    history, losses = [], []
    for age in range(first + 1, len(births) + 1):
        pre, post = base + births[:age - 1], base + births[:age]
        old_holders = sorted(names(pre) - lower)
        fresh = set(post[-1]) - names(pre)
        readings = []
        counts["accepted_births"] += 1
        counts["fresh_births"] += bool(fresh)
        with Project(pre) as prior, Project(post) as current:
            for holder in old_holders:
                for slot in range(4):
                    target = axes[:slot] + (holder,) + axes[slot + 1:]
                    before, after = list(prior.table(target)), list(current.table(target))
                    missing = sorted(set(before) - set(after))
                    require(set(after) <= set(before) and (not fresh or not missing), "An actual birth violates monotonicity on an older reading")
                    require(sorted(w.translate(FLIP) for w in missing) == missing, "An unconditioned loss lacks its complement")
                    reps = [w for w in missing if w < w.translate(FLIP)]
                    readings.append({"holder": holder, "slot": slot, "axes": target, "before": before, "after": after,
                                     "newly_lost_representatives": reps})
        for panel in readings:
            for missing in panel["newly_lost_representatives"]:
                loss = check_loss(base, births, age, source, panel, missing)
                losses.append(loss)
                cuts = loss["signed_cuts"]
                n_restore = sum(r["both_restore"] for r in cuts.values())
                n_exclusive = sum(r["only_via_old_relation"] for r in cuts.values())
                counts["lost_complementary_pairs"] += 1
                counts[f"{n_restore}_restoring_cuts"] += 1
                counts[f"{n_exclusive}_exclusive_restoring_cuts"] += 1
                counts["signed_cut_queries"] += 2 * len(cuts)
                counts["direct_holder_losses"] += loss["holder_in_actual_offer"]
                counts["new_canonical_losses"] += loss["new_canonical_16_to_14"]
                counts["raw_two_cut_with_surviving_signed_inputs"] += loss["raw_two_cut_same_input"]
                counts["raw_strict_with_surviving_signed_inputs"] += loss["raw_strict_and_same_input"]
                counts["raw_strong_losses"] += loss["raw_strong"]
        counts["all_later_readings"] += len(readings)
        history.append({"birth": age, "law": post[-1], "fresh": sorted(fresh), "old_holder_count": len(old_holders),
                        "readings": readings})
    return {"formation_birth": first, "terminal_birth": len(births), "counts": dict(counts), "later_prefixes": history,
            "all_losses": losses}
