"""Reproduce control calibration on three previously archived uses."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter

from controls import EQUAL, NAE, PRIOR, ROOT, WORDS, _prior, test_use


HERE = Path(__file__).resolve().parent
ARCHIVES = ROOT / "artifacts" / PRIOR.parent.name / PRIOR.name
RECEIPT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "growth/calibration.json"
CONTROLS_DIGEST = "1b3c3422384ba0d24dfefdd6253255f92f14aa9e87d66825c0e3ffc5ae567970"
START_FILES = {
    "grown": ROOT / "research/PAIR-GROW-20261203-001/out/h2_P6_r0_pair_s_k0_R20_11.json",
    "plain": ROOT / "research/CHECK-ABOVE-20261203-001/out/k2_supplied.json",
}
FIXTURES = (
    ("h0029", 86, 27, "ascending", [1, 15, 16, 17, 23, 24], [14, 17],
     "off_catalogue/plain86_original_pair.json"),
    ("h0078", 228, 37, "descending", [4, 8, 13, 14, 16], [3, 10, 22, 31, 32],
     "off_catalogue/grown228_paid_pair.json"),
    ("h1227", 268, 33, "ascending", [8, 10, 15, 18, 21, 23, 24, 26], [16],
     "alternate_weight/h1227_ascending.json"),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def file_digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def check_whole_assignments(base, births, use, output, result):
    witness_count = 0
    private = result["private"]
    before = list(map(tuple, private["added_comparator_laws"]))
    join = tuple(result["join"])
    original_names = {x for law in base + births[:use] for x in law} - {output}
    mask = sum(1 << x for x in original_names)
    valid = _prior().independent.valid_state
    for index, words in result["panel"]["deletion_witnesses"].items():
        lower = int(index)
        reduced = base[:lower] + base[lower + 1:] + before
        require(tuple(words) == EQUAL, "Fixture lacks an equal-word orientation")
        for word, proof in words.items():
            match = private["release_matches"][index][word]
            released = int(proof["current_hex"], 16)
            extension = int(match["whole_extension_hex"], 16)
            require(match["whole_before"] and not match["whole_after"]
                    and match["support_ports_before"] and not match["support_ports_after"]
                    and not ((released ^ extension) & mask)
                    and (extension >> output) & 1 == int(word[0])
                    and valid(extension, reduced) and not valid(extension, (join,)),
                    "A reported comparator extension changes a fixed name or fails raw replay")
            witness_count += 1
    return witness_count


def replay():
    started = perf_counter()
    frozen = HERE / "controls.py"
    require(file_digest(frozen) == CONTROLS_DIGEST, "The frozen matcher digest has changed")
    panels = ARCHIVES / "off_catalogue/panels.json"
    old_panels = read_json(panels)["cases"]
    source_files = {panels, HERE / "control_fixture.py", frozen, *START_FILES.values()}
    source_files.update(PRIOR / name for name in (
        "off_catalogue.py", "b06_comparison.py", "off_witness_check.py", "referee.py",
        "starts.py", "job.py", "growth.py", "gate_words.cpp",
    ))
    observations = []
    prior = _prior()
    for case, use, output, order, support, releases, reference in FIXTURES:
        saved_control = ARCHIVES / reference
        old = read_json(saved_control)
        candidate_path = ARCHIVES / "candidates" / (case + ".json")
        source_files.update((saved_control, candidate_path))
        if case == "h1227":
            row, base, births, detail, first = prior.alternate.case_data(case)
            require(first == use and detail["output"] == output, "Alternate archive identifies a different use")
            archived_releases = old["original_necessary"]
            archived_private = old["comparator_necessary"]
        else:
            row, base, births, detail = prior.off.read_case(case)
            require(detail["output"] == output, "Archive identifies a different output")
            archived_use = next(event for event in old_panels[case]["events"] if event["birth"] == use)
            archived_releases = next(panel["needed_start"] for panel in archived_use["panels"]
                                     if panel["support"] == support)
            archived_private = old["deletion_panel"]["needed_start"]
        require(archived_releases == releases and not archived_private and old["support"] == support
                and old["births_sha256"] == row["births_sha256"], f"Historical evidence differs for {case}")
        start = read_json(START_FILES[row["start"]])["rows"][0]
        require(start["run"] == 0 and list(map(tuple, start["thinned list"])) == base,
                f"Starting laws disagree with the archived row for {case}")

        result = test_use(base, births, output, use, order, support=support)
        require(result["candidate"] and result["verified"] and not result["unresolved"],
                f"Calibrated use failed for {case}: {result['reason']}")
        private = result["private"]
        actual_panel, private_panel = result["panel"], private["panel"]
        actual_prefixes = result["actual_prefixes"]
        private_prefixes = private["written_prefixes"]
        private_count = len(private["added_comparator_laws"]) + 1
        whole = check_whole_assignments(base, births, use, output, result)
        require(actual_panel["needed_start"] == releases and not private_panel["needed_start"]
                and actual_panel["before"] == private_panel["before"] == WORDS
                and actual_panel["after"] == private_panel["after"] == NAE
                and actual_panel["equal_word_checks"] == private_panel["equal_word_checks"] == len(base) * len(EQUAL)
                and actual_prefixes["end_gate"] and actual_prefixes["prefixes_certified"] == use
                and private_prefixes["end_gate"] and private_prefixes["prefixes_certified"] == private_count
                and all(private["gates"].values())
                and whole == private["whole_releases_preserved"] == len(releases) * len(EQUAL),
                f"Frozen control did not reproduce the required release, prefix or whole-word checks for {case}")
        observations.append({
            "case": case, "use": use, "output": output, "order": order, "support": support,
            "births_sha256": row["births_sha256"],
            "historical_control": str(saved_control.relative_to(ROOT)),
            "expected_releases": releases, "observed_releases": actual_panel["needed_start"],
            "expected_private_releases": archived_private, "observed_private_releases": private_panel["needed_start"],
            "individual_deletions_per_panel": len(base),
            "equal_word_queries_per_panel": actual_panel["equal_word_checks"],
            "actual_prefixes": actual_prefixes, "private_prefixes": private_prefixes,
            "expected_private_prefixes": private_count, "private_pre_post_gates": private["gates"],
            "expected_whole_matches": len(releases) * len(EQUAL), "observed_whole_matches": whole,
            "comparator_template": private["template"], "seconds": result["seconds"],
        })

    _, base, births, _ = prior.off.read_case("h0029")
    inputs = (base, births, 27, 86, "ascending")
    support = FIXTURES[0][4]
    ambiguous = test_use(*inputs, support=[])
    exact = test_use(*inputs, support=support, max_boundary_words=40)
    limited = test_use(*inputs, support=support, max_boundary_words=39)
    require(not ambiguous["candidate"] and "does not determine" in ambiguous["reason"],
            "An ambiguous supplied support was not refused")
    require(exact["verified"] and exact["intact_function"]["reachable"] == 40,
            "Projection blocking failed to exhaust the 40 realized words")
    require(limited["candidate"] and limited["unresolved"] and limited["private"] is None
            and not limited["intact_function"]["exhaustive"]
            and limited["intact_function"]["reachable_lower_bound"] == 40,
            "The capped domain was not marked unresolved before private comparison")
    require(file_digest(frozen) == CONTROLS_DIGEST, "The matcher changed during calibration")
    return {
        "verified": True,
        "source_file_sha256": {str(path.relative_to(ROOT)): file_digest(path) for path in sorted(source_files)},
        "cases": observations,
        "guard_checks": {
            "ambiguous_support": {"candidate": ambiguous["candidate"], "reason": ambiguous["reason"],
                                  "seconds": ambiguous["seconds"]},
            "exact_boundary_at_40": {"verified": exact["verified"], "reachable": exact["intact_function"]["reachable"],
                                     "seconds": exact["seconds"]},
            "boundary_limit_at_39": {"candidate": limited["candidate"], "unresolved": limited["unresolved"],
                                     "private_tested": limited["private"] is not None,
                                     "domain": limited["intact_function"], "seconds": limited["seconds"]},
        },
        "seconds": round(perf_counter() - started, 6),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write the receipt once")
    args = parser.parse_args()
    report = json.dumps(replay(), indent=2) + "\n"
    if args.write:
        with RECEIPT.open("x") as target:
            target.write(report)
    print(report, end="")


if __name__ == "__main__":
    main()
