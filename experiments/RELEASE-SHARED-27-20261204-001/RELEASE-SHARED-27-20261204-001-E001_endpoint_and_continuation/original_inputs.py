"""Read holder 126 on fixed original input identities before and after the free marked birth."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
PAST = "FOLLOW-HOLDER-126-20261204-001"
PAST_FAMILY = PAST + "-E001_next_reading"
ARCHIVE = ROOT / "artifacts" / PAST / PAST_FAMILY
sys.path.append(str(ROOT / "experiments" / PAST / PAST_FAMILY))
from cohorts import clauses, full_state, marker, pins_for, read_pinned, valid

HOLDER = 126
AT_875 = "01fbff96c0c7c963b26aa0ff988eab2a9a90fea0ba9f940508edba8238a356d2"
HISTORY_SHA = "ca9c0afe2b35a5863daa1f0e220ac8347dcfe18c4c1316b323d3573dcd4e49f5"
SIGNS = ("absent", "only_0", "only_1", "both")


def original_words():
    saved = json.loads(gzip.decompress(read_pinned(ARCHIVE / "inputs/all_inputs.json.gz", AT_875)))
    cohort = {w: (initial, marker((lost0, lost1), 875)) for w, initial, lost0, lost1, _ in saved}
    if len(cohort) != 826 or sum(a == 3 for a, _ in cohort.values()) != 326 or sum(b == 3 for _, b in cohort.values()) != 230:
        raise ValueError("The original word identities no longer match the sealed 326 and 230 cohorts")
    return cohort


def signs(sat, pins):
    return sum(1 << bit for bit in (0, 1)
               if sat.solve(assumptions=[*pins, HOLDER + 1 if bit else -HOLDER - 1]))


def configure_conflict(sat, partners, width):
    """Find a state where setting the holder to either sign violates an incident knot."""
    for bit in (0, 1):
        choices = []
        for i, pair in enumerate(partners):
            ask = width + 1 + bit * len(partners) + i
            choices.append(ask)
            for name in pair:
                sat.add_clause([-ask, name + 1 if bit else -name - 1])
        sat.add_clause(choices)


def conflicting_pairs(state, partners):
    return {str(bit): [list(pair) for pair in partners if all(((state >> v) & 1) == bit for v in pair)]
            for bit in (0, 1)}


def stage_projection(stage, cohort):
    incident = [law for law in stage if HOLDER in law]
    other = [law for law in stage if HOLDER not in law]
    partners = [tuple(v for v in law if v != HOLDER) for law in incident]
    width = 1 + max(name for law in stage for name in law)
    samples = {}
    observed = {}
    with (Glucose4(bootstrap_with=clauses(stage)) as actual, Glucose4(bootstrap_with=clauses(other)) as rest,
          Glucose4(bootstrap_with=clauses(other)) as solo, Glucose4(bootstrap_with=clauses(other)) as conflicts):
        for a, b in partners:
            solo.add_clause([a + 1, b + 1])
            solo.add_clause([-a - 1, -b - 1])
        configure_conflict(conflicts, partners, width)
        for word in cohort:
            pins = pins_for(word)
            mask = signs(actual, pins)
            feasible = rest.solve(assumptions=pins)
            if mask and not feasible:
                raise ValueError("Removing incident laws lost an original word")
            single_flip = feasible and solo.solve(assumptions=[*pins, -HOLDER - 1])
            if single_flip and mask != 3:
                raise ValueError("A valid single flip did not give both signs")
            if single_flip and "solo" not in samples:
                state = full_state(solo, width)
                other_state = state ^ (1 << HOLDER)
                if not valid(state, stage) or not valid(other_state, stage):
                    raise ValueError("The complete solo pair did not satisfy the stage")
                samples["solo"] = {"word": hex(word), "state_0": hex(state), "state_1": hex(other_state)}
            if mask == 3 and not single_flip and "coordinated" not in samples:
                states = []
                for bit in (0, 1):
                    if not actual.solve(assumptions=[*pins, HOLDER + 1 if bit else -HOLDER - 1]):
                        raise ValueError("Unable to recover an opposing full state")
                    states.append(full_state(actual, width))
                if not all(valid(w, stage) for w in states):
                    raise ValueError("The coordinated pair failed replay")
                samples["coordinated"] = {"word": hex(word), "states": list(map(hex, states)),
                                          "changed_names_in_this_pair": [v for v in range(width) if ((states[0] ^ states[1]) >> v) & 1]}
            incompatible = feasible and conflicts.solve(assumptions=pins)
            if incompatible and "no_holder_extension" not in samples:
                state = full_state(conflicts, width)
                bad = conflicting_pairs(state, partners)
                if not valid(state, other) or not all(bad.values()) or valid(state, stage) or valid(state ^ (1 << HOLDER), stage):
                    raise ValueError("The other-name assignment has a holder extension")
                samples["no_holder_extension"] = {"word": hex(word), "other_names_state_126_bit_ignored": hex(state),
                                                 "all_equal_partner_pairs_by_sign": bad}
            if feasible and not mask and not incompatible:
                raise ValueError("A whole lost input did not exhibit incompatible demands on 126")
            observed[word] = [mask, bool(single_flip), bool(feasible), bool(incompatible)]
    def counts(words):
        rows = [observed[w] for w in words]
        return {**{s: sum(row[0] == i for row in rows) for i, s in enumerate(SIGNS)},
                "feasible": sum(bool(row[0]) for row in rows), "solo_flip": sum(row[1] for row in rows),
                "both_values_require_a_companion_change": sum(row[0] == 3 and not row[1] for row in rows),
                "input_admitted_without_incident_knots": sum(row[2] for row in rows),
                "some_other_state_has_no_extension": sum(row[3] for row in rows),
                "entire_original_input_excluded_by_incident_knots": sum(row[2] and not row[0] for row in rows)}
    return observed, {
        "incident_knots": incident, "all_826": counts(cohort),
        "open_326_at_275": counts(w for w, (a, b) in cohort.items() if a == 3),
        "open_230_at_875": counts(w for w, (a, b) in cohort.items() if b == 3), "examples": samples,
    }


def sealed(path, revision):
    raw = subprocess.check_output(["git", "show", f"{revision}:{path.relative_to(ROOT)}"], cwd=ROOT)
    if path.read_bytes() != raw:
        raise ValueError("History differs from committed seal")
    return json.loads(raw), sha256(raw).hexdigest()


def transitions(before, after, words):
    return {f"{SIGNS[a]} to {SIGNS[b]}": n
            for (a, b), n in sorted(Counter((before[w][0], after[w][0]) for w in words).items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("pilot", "milestone", "followup"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    source = json.loads(read_pinned(ARCHIVE / "growth/history.json", HISTORY_SHA))
    cohort = original_words()
    if args.kind == "pilot":
        row, summary = stage_projection(source["base"] + source["births"], cohort)
        assert all(row[w][0] == b for w, (_, b) in cohort.items())
        assert summary["all_826"]["some_other_state_has_no_extension"] == 0
        print("Sealed 875 projection and both initial cohorts verified", summary["all_826"])
        return
    if not args.revision:
        parser.error("Pass the committed history revision")
    h, h_sha = sealed(OUT / "stream" / (args.kind + ".json"), args.revision)
    base, births = h["base"], h["births"]
    if base != source["base"] or births[:875] != source["births"]:
        raise ValueError("The marked branch does not extend the saved stage")
    milestone = h["milestone_birth"]
    if not (HOLDER in births[milestone-1] and 27 not in births[milestone-1]):
        raise ValueError("The marked birth fails its inclusion rule")
    endpoint = len(births)
    points = {875, milestone-1, milestone, endpoint}
    det, use = h.get("determined_at"), h.get("use")
    first_later_incidence = next((i for i, law in enumerate(births[milestone:], milestone + 1)
                                 if HOLDER in law), None)
    for birth in (det, use, first_later_incidence):
        if birth is not None:
            points.update((birth-1, birth))
    observations, summaries = {}, {}
    for step in sorted(points):
        observations[step], summaries[step] = stage_projection(base + births[:step], cohort)
    if any(observations[875][w][0] != b for w, (_, b) in cohort.items()):
        raise ValueError("The absolute starting domain changed")
    for a, b in zip(sorted(points), sorted(points)[1:]):
        if any(observations[b][w][0] & ~observations[a][w][0] for w in cohort):
            raise ValueError("A later prefix gained an original input or sign")
    if args.kind == "followup":
        if det is None and summaries[endpoint]["all_826"]["both"] == 0:
            raise ValueError("Projected end contradicts continuing ambiguity")
        if det is not None and (summaries[det]["all_826"]["both"] or not summaries[det-1]["all_826"]["both"]):
            raise ValueError("Determination was not at the reported threshold")
    result = {
        "source_sha256": h_sha, "branch": h["branch"], "milestone_birth": milestone, "endpoint": endpoint,
        "determined_at": det, "use": use, "stages": summaries,
        "first_later_incidence": first_later_incidence,
        "milestone_transition_all": transitions(observations[milestone-1], observations[milestone], cohort),
        "followup_transition_230": transitions(observations[milestone], observations[endpoint],
                                                [w for w, (a,b) in cohort.items() if b == 3]),
    }
    if first_later_incidence is not None:
        result["first_later_incidence_transitions"] = transitions(
            observations[first_later_incidence - 1], observations[first_later_incidence], cohort)
    if args.kind == "followup":
        out = OUT / "inputs"
        out.mkdir(exist_ok=True, parents=True)
        steps = sorted(points)
        result["ledger"] = {"stages": steps, "columns": ["mask", "solo", "feasible_without_126_knots",
                                                          "some_other_state_has_no_126_extension"]}
        rows = [[w, *cohort[w], [observations[k][w] for k in steps]] for w in sorted(cohort)]
        data = json.dumps(rows, separators=(",", ":")).encode()
        (out / "words.json.gz").write_bytes(gzip.compress(data,mtime=0))
        result["ledger"]["sha256_uncompressed"] = sha256(data).hexdigest()
        (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
        lines = ["Originally open at 275. Hexadecimal input, name 0 least significant.",
                 "Each numbered column gives the possible values of 126. A dash means the word has disappeared.",
                 "Solo means 126 can flip at the endpoint with all other names held fixed.", "",
                 "Original     " + " ".join(f"{k:>8}" for k in steps) + "   Solo at end"]
        labels = ("-", "0", "1", "both")
        for w, a, b, stages in rows:
            if a == 3:
                statuses = " ".join(f"{labels[row[0]]:>8}" for row in stages)
                solo = ("yes" if stages[-1][1] else "no") if stages[-1][0] == 3 else "-"
                lines.append(f"0x{w:07x}    {statuses}   {solo}")
        (out / "original_326.txt").write_text("\n".join(lines) + "\n")
    print(json.dumps({"milestone": milestone, "end": endpoint, "stages":
                      {k: v["all_826"] for k,v in summaries.items()}}))


if __name__ == "__main__":
    main()
