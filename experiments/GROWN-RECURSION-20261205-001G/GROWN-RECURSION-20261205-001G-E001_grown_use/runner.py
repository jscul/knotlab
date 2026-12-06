"""Complete the sealed shortest-family coverage and price every qualified spelling."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import resource
from subprocess import check_output
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
D = "GROWN-RECURSION-20261205-001D"
D_FAMILY = Path(D) / f"{D}-E001_shortest"
D_ARTIFACT = Path("artifacts") / D_FAMILY / "six"
D_CODE = "d22476d6d8a548c8cefddce3c66db1eebd66f6d6"
D_SCIENCE = "9dcec69ca7c06da7056d8542fc7c4105355b9df0"
DESIGN = Path("research") / TICKET / "preregistration.md"
sys.path.insert(0, str(ROOT / "experiments" / D_FAMILY))
import six as prior


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sealed(commit, path):
    canonical = check_output(["git", "rev-parse", f"{commit}^{{commit}}"], cwd=ROOT, text=True).strip()
    raw = check_output(["git", "show", f"{canonical}:{path.as_posix()}"], cwd=ROOT)
    return raw, {"commit": canonical, "path": path.as_posix(), "sha256": sha256(raw).hexdigest()}


def d_json(relative):
    raw, ref = sealed(D_SCIENCE, D_ARTIFACT / relative)
    return json.loads(raw), ref


def json_format(value):
    return (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json_format(value)
    if path.suffix == ".gz":
        raw = gzip.compress(raw, mtime=0)
    with path.open("xb") as handle:
        handle.write(raw)


def ratio(x):
    return [x.numerator, x.denominator]


def stage_hash(stage):
    return sha256(json.dumps(stage, separators=(",", ":")).encode()).hexdigest()


def pairs(stage):
    """Deduplicate physical payer labels even if several written knots pay."""
    return {pair for knot in stage for pair in combinations(knot, 2)}


def choose(offer):
    return tuple(offer["held_pair"]), offer["third"]


def knot_of(pair, third):
    return tuple(sorted((*pair, third)))


def physical_names(stage):
    return {name for law in stage for name in law}


def introduced_names(originals, births):
    """Build an explicit first upper appearance map from chronological names."""
    first = {}
    seen = set(originals)
    for birth, knot in enumerate(births, 1):
        new = set(knot) - seen
        require(len(new) <= 1, "More than one distinction first appears at the same accepted birth")
        first.update({name: birth for name in new})
        seen.update(new)
    return first


def anchored():
    """Verify the lower originals against both the donor and the signed reader's declaration."""
    source = prior.prefix.inherited("physical").fixed()
    base, writes = tuple(map(tuple, source["base"])), tuple(map(tuple, source["births"]))
    originals = frozenset(physical_names(base))
    original_reference = frozenset(prior.prefix.inherited("receiving").read.ORIGINALS)
    grown = introduced_names(originals, writes)
    require(len(base) == 34 and len(originals) == 27 and originals == original_reference and len(writes) == 58
            and base + writes == tuple(map(tuple, source["stage"])) and set(grown) | originals == physical_names(base + writes)
            and stage_hash(base + writes) == source["reference"]["stage_sha256"],
            "Lower original roster or archived upper chronology changed")
    return source, originals, grown


def exact_raw_route(stage, offers):
    """Independently price the full route by physical pair and present-name sets."""
    stage = tuple(map(tuple, stage))
    trace, factors = [], []
    total = Fraction(1)
    for birth, offer in enumerate(offers, 59):
        pair, third = choose(offer)
        written = tuple(offer["knot"])
        held = pairs(stage)
        names = physical_names(stage)
        fresh = third not in names
        distinct = max(names) + 1 == len(names)
        require(pair in held and len(set(written)) == 3 and written == knot_of(pair, third) and written not in stage
                and distinct and fresh == (birth % 2 == 1) and (not fresh or third == len(names))
                and offer["birth"] == birth and offer["verdict"] == "accepted" and not offer["drawn"]
                and offer["raw_draw"] is None and offer["origin"] == "licensed_alternate",
                "A route is not a legal spelling with the expected clocks")
        chosen = Fraction(1, 10 * len(held)) if fresh else Fraction(9, 10 * len(held) * len(names))
        factors.append({"birth": birth, "payer": pair, "third": third, "knot": written,
                        "distinct_pairs": len(held), "present_names": len(names), "exact_raw_mass": ratio(chosen)})
        trace.append((pair, third))
        total *= chosen
        indices = [i for i, old in enumerate(stage) if set(pair) <= set(old)]
        stage += (written,)
        require(indices == list(offer["payer_roster_indices"]) and stage_hash(stage) == offer["stage_sha256"],
                "Ordered payer occurrences or stage digest changed")
    return trace, factors, total, stage


@dataclass(frozen=True)
class Parent:
    rank: int
    branch: prior.Branch
    data: dict
    stage: tuple
    rows: tuple
    source_ref: dict
    stage_ref: dict


def load_parent(source, rank, branch, archived_count):
    folder = Path(f"prefix-{rank:03d}")
    data, src_ref = d_json(folder / "source.json")
    raw, rows_ref = sealed(D_SCIENCE, D_ARTIFACT / folder / "stages.jsonl")
    rows = tuple(map(json.loads, raw.splitlines()))
    spellings, _, mass, stage = exact_raw_route(source["stage"], data["licensed_offers"])
    key = branch.key()
    expected_spells = (choose(branch.first_intro["offer"]), (key[2], branch.first_choice["third"]),
                       choose(branch.second_intro["offer"]), (key[7], branch.second_choice["third"]))
    require(data["prepared_prefix_key"] == prior.normalize(key) and tuple(spellings) == expected_spells
            and data["base_stage_sha256"] == stage_hash(stage) and Fraction(*data["path_raw_mass_through_four"]) == mass == branch.mass
            and tuple(map(tuple, data["fresh_payers"])) == tuple(sorted(pairs(stage))) and len(rows) == archived_count,
            "The archived root or licensed spelling order changed")
    next_fresh = len(physical_names(stage))
    for position, entry in enumerate(rows, 1):
        payer = tuple(data["fresh_payers"][position - 1])
        intro = entry["introduction"]
        require(entry["ordinal"] == position and choose(intro["offer"]) == (payer, next_fresh)
                and tuple(intro["offer"]["knot"]) == knot_of(payer, next_fresh)
                and intro["all_paid"] == (entry["next_use_menu"] is not None)
                and Fraction(*intro["exact_raw_mass"]) == Fraction(1, 10 * len(data["fresh_payers"])),
                "The sealed payer ledger skips an introduction or changes its registered price")
    return Parent(rank, branch, data, stage, rows, src_ref, rows_ref)


def qualifiers(source, originals, parent, row, new):
    """Return distinct qualified spellings from a single pre-offer menu."""
    menu = row["next_use_menu"]
    if menu is None:
        require(not row.get("witness") and not row.get("witnesses"), "An unpaid introduction has a winning closure")
        return []
    intro = row["introduction"]["offer"]
    choices = menu["qualified"]
    close_keys = [(tuple(c["payer"]), c["third"]) for c in choices]
    require(len(close_keys) == len(set(close_keys)), "The menu repeats a physical offer")
    witnesses = row["witnesses"] if new else ([row["witness"]] if row["witness"] else [])
    by_spelling = {choose(w["closing_offer"]): w for w in witnesses}
    require(set(by_spelling) == set(close_keys) and len(witnesses) == len(by_spelling),
            "A full signed spelling does not have exactly one ordinary chronological replay")
    after_intro = parent.stage + (tuple(intro["knot"]),)
    n, p = len(physical_names(after_intro)), len(pairs(after_intro))
    denominator = 10 * p * n
    require(menu["width"] == n and menu["distinct_held_pairs"] == p and menu["pre_stage_sha256"] == stage_hash(after_intro)
            and Fraction(*menu["exact_raw_mass"]) == Fraction(9 * len(choices), denominator),
            "The complete next menu has a different raw denominator")
    if not choices:
        return []
    origin = introduced_names(originals, [*source["births"], *(o["knot"] for o in parent.data["licensed_offers"]), intro["knot"]])
    result = []
    for choice, spell in zip(choices, close_keys, strict=True):
        witness = by_spelling[spell]
        mark, closing = witness["mark"], witness["closing_offer"]
        final = tuple(closing["knot"])
        require(choice["physical"] and choice["all_seventeen"] and not witness["observed_mark"] and witness["new_draws"] == 0
                and not mark["observed_draw"] and set(mark["axes"]) <= origin.keys() and len(set(mark["axes"])) == 4
                and origin[mark["holder"]] == 63 and mark["holder"] in final,
                "A qualified spelling lacks its exact paid history, later holder, or fully grown reading")
        reading_keys = {(panel["holder"], panel["slot"], tuple(panel["axes"]), tuple(sorted(panel["lost"])))
                        for panel in choice["panels"] if panel["raw_primary"]}
        reading = (mark["holder"], mark["slot"], tuple(mark["axes"]), tuple(sorted(mark["words"])))
        require(reading_keys and reading == min(reading_keys), "The deterministic reading differs from the earliest eligible panel")
        offers = [*parent.data["licensed_offers"], intro, closing]
        path, steps, mass, _ = exact_raw_route(source["stage"], offers)
        expected = Fraction(*parent.data["path_raw_mass_through_four"]) * Fraction(*row["introduction"]["exact_raw_mass"]) * Fraction(9, denominator)
        require(expected == mass and (new or mass == Fraction(*row["certified_stop_path_raw_mass"])),
                "Literal six-spelling raw price disagrees with the menu or D certificate")
        require(set(final) <= originals | origin.keys(), "A final knot contains an unregistered physical distinction")
        final_origins = [{"name": name, "kind": "lower_original"} if name in originals else
                         {"name": name, "kind": "upper_grown", "first_upper_birth": origin[name]} for name in final]
        result.append({"prefix_rank": parent.rank, "fresh_intro_rank": row["ordinal"], "from_D_seal": not new,
                       "spelling_identity": path, "steps": steps, "raw_mass": ratio(mass), "law": final, "payer": spell[0],
                       "third": spell[1], "mark": mark, "participant_origins": final_origins,
                       "upper_grown_participants": sum(name in origin for name in final),
                       "upper_grown_payer_participants": sum(name in origin for name in spell[0]),
                       "qualifying_panels": sorted(reading_keys)})
    return result


def d_coverage():
    sealed_stop, stop_ref = d_json(Path("stop.json"))
    seal, branches = prior.paths()
    require(sealed_stop["seals"] == prior.bindings(D_CODE) and sealed_stop["new_draws"] == 0
            and sealed_stop["stop_reason"] == "verified_witness" and len(sealed_stop["scanned_roots"]) == len(branches) == 109
            and sealed_stop["full_witness"]["root_rank"] == 109 and sealed_stop["full_witness"]["fresh_intro_rank"] == 16
            and all(r["complete"] for r in sealed_stop["scanned_roots"][:-1]) and not sealed_stop["scanned_roots"][-1]["complete"]
            and sum(r["offered_fresh_payers"] for r in sealed_stop["scanned_roots"]) == 19862,
            "D did not cover the intended ordered prefix of the registered census")
    return branches, sealed_stop, {"depth_four": seal, "D_stop": stop_ref, "D_code": sealed_stop["seals"]}


def calibrate():
    begin = perf_counter()
    branches, stop, binding = d_coverage()
    source, originals, grown = anchored()
    start = perf_counter()
    first = load_parent(source, 1, branches[0], 184)
    first_qualified = [q for row in first.rows for q in qualifiers(source, originals, first, row, False)]
    elapsed_first = perf_counter() - start
    start = perf_counter()
    terminal = load_parent(source, 109, branches[-1], 16)
    known, = [q for row in terminal.rows for q in qualifiers(source, originals, terminal, row, False)]
    elapsed_last = perf_counter() - start
    require(not first_qualified and known["law"] == (4, 26, 47) and known["payer"] == (4, 26)
            and known["upper_grown_participants"] == 1 and known["raw_mass"] == stop["verified_first_stop_raw_mass"],
            "The archive calibration changed its only known positive or the measured first root")
    native_time = first.data["setup_seconds"] + sum(r["seconds"] for r in first.rows)
    scored = terminal.rows[-1]
    return {"mode": "closed_D_calibration", "new_introductions": 0, "new_draws": 0, "binding": binding,
            "originals": sorted(originals), "actual_upper_introductions": grown, "known_qualifier": known,
            "first_roster": {"refs": [first.source_ref, first.stage_ref], "archived_introductions": len(first.rows),
                             "archived_menu_and_setup_seconds": native_time, "read_and_verify_seconds": elapsed_first},
            "terminal_roster": {"refs": [terminal.source_ref, terminal.stage_ref], "archived_introductions": len(terminal.rows),
                                "read_and_verify_seconds": elapsed_last, "known_positive_archived_score_seconds": scored["seconds"]},
            "total_seconds": perf_counter() - begin}


def bind_g(design, code):
    require(design and code, "G requires the activated design and implementation seals before unseen menus")
    design_text, design_ref = sealed(design, DESIGN)
    source, code_ref = sealed(code, HERE.relative_to(ROOT) / "runner.py")
    require(design_text == (ROOT / DESIGN).read_bytes() and source == Path(__file__).read_bytes(),
            "The executing source or preregistration differs from its seal")
    check_output(["git", "merge-base", "--is-ancestor", design, code], cwd=ROOT)
    check_output(["git", "merge-base", "--is-ancestor", D_SCIENCE, design], cwd=ROOT)
    return {"design": design_ref, "code": code_ref}


def new_rows(source, parent):
    root = prior.prefix.Prefix.source_58()
    require(root.source["reference"] == source["reference"], "A different observed source is in use")
    reader, offers = prior.licensed_root(root, parent.branch)
    require(reader.stage == parent.stage and prior.normalize(offers) == parent.data["licensed_offers"],
            "Ordinary chronological replay did not reproduce the last D source")
    tester = prior.FifthStage(reader)
    payers = sorted(tester.held)
    require(payers == list(map(tuple, parent.data["fresh_payers"])) and len(payers) - len(parent.rows) == 168,
            "The archived stopping point does not leave 168 fresh spellings")
    for i, payer in enumerate(payers[len(parent.rows):], len(parent.rows) + 1):
        start = perf_counter()
        intro = prior.prefix.Prefix.fresh(tester, payer)
        menu = tester.menu(intro) if intro["all_paid"] else None
        witnesses = [tester.witness(intro, choice) for choice in menu["qualified"]] if menu is not None else []
        yield {"ordinal": i, "introduction": intro, "next_use_menu": menu, "witnesses": witnesses,
               "seconds": perf_counter() - start}


def distinct_combinations(qualified):
    raw_keys = {tuple((tuple(pair), third) for pair, third in r["spelling_identity"]) for r in qualified}
    require(len(raw_keys) == len(qualified), "One exact raw route was counted more than once")
    law_keys = {tuple(tuple(step["knot"]) for step in r["steps"]) for r in qualified}
    final_spellings = {(tuple(r["law"]), tuple(r["payer"]), r["third"]) for r in qualified}
    final_laws = {tuple(r["law"]) for r in qualified}
    return {"payer_labelled_routes": len(raw_keys), "law_only_routes": len(law_keys),
            "extra_payer_alias_routes": len(raw_keys) - len(law_keys), "distinct_final_spellings": len(final_spellings),
            "distinct_final_laws": len(final_laws)}


def summarize(qualified):
    reporting = {}
    for category in range(4):
        group = [r for r in qualified if r["upper_grown_participants"] == category]
        reporting[category] = {**distinct_combinations(group), "raw_mass": ratio(sum((Fraction(*r["raw_mass"]) for r in group), Fraction())),
                               "payer_origin_counts": dict(Counter(r["upper_grown_payer_participants"] for r in group))}
    crossed = {}
    for result in qualified:
        key = tuple(result["law"]), tuple(result["payer"]), result["third"]
        count, mass = crossed.get(key, (0, Fraction()))
        crossed[key] = count + 1, mass + Fraction(*result["raw_mass"])
    return {**distinct_combinations(qualified), "by_number_of_upper_grown_final_participants": reporting,
            "total_exact_raw_mass": ratio(sum((Fraction(*r["raw_mass"]) for r in qualified), Fraction())),
            "by_final_spelling": [{"law": law, "payer": payer, "third": third, "path_count": count, "raw_mass": ratio(mass)}
                                  for (law, payer, third), (count, mass) in sorted(crossed.items())],
            "fully_grown_knot_and_reading": any(r["upper_grown_participants"] == 3 for r in qualified)}


def full(design, code, output):
    start = perf_counter()
    own_binding = bind_g(design, code)
    branches, stop, d_binding = d_coverage()
    source, originals, grown = anchored()
    binding = {**own_binding, **d_binding, "observed_source_58": source["reference"]}
    require(not output.exists(), "Choose a new G artifact directory")
    output.mkdir(parents=True)
    write(output / "binding.json", binding)
    archived, inventory, parent = [], [], None
    all_archived = perf_counter()
    for stat, branch in zip(stop["scanned_roots"], branches, strict=True):
        rank = stat["rank"]
        parent = load_parent(source, rank, branch, stat["offered_fresh_payers"])
        qualified = [q for row in parent.rows for q in qualifiers(source, originals, parent, row, False)]
        archived.extend(qualified)
        inventory.append({"root_rank": rank, "archived_introductions": len(parent.rows), "expected_introductions": len(parent.data["fresh_payers"]),
                          "archived_qualifiers": len(qualified), "sealed_source": parent.source_ref, "sealed_stages": parent.stage_ref})
    require(len(archived) == 1 and archived[0]["raw_mass"] == stop["qualified_raw_mass_in_reached_menus"]
            and parent is not None and parent.rank == 109, "D coverage is not reconciled at its stopping point")
    elapsed_archived = perf_counter() - all_archived
    new, paid, physical = [], 0, 0
    all_new = perf_counter()
    with (output / "new-introductions.jsonl.gz").open("xb") as journal:
        with gzip.GzipFile(fileobj=journal, mode="wb", mtime=0, filename="") as compressed:
            for row in new_rows(source, parent):
                new.append(row)
                paid += row["introduction"]["all_paid"]
                physical += row["introduction"]["physical_legal"]
                compressed.write(json_format(row))
    require([r["ordinal"] for r in new] == list(range(17, 185)), "The G continuation skipped a remaining fresh payer")
    found = [q for row in new for q in qualifiers(source, originals, parent, row, True)]
    complete = archived + found
    summary = summarize(complete)
    require(sum(r["expected_introductions"] for r in inventory) == 20030
            and sum(r["archived_introductions"] for r in inventory) + len(new) == 20030,
            "The union of sealed and newly tested introductions is not complete")
    result = {"complete": True, "new_draws": 0, "reported_histories_are_observed": False, "binding": binding,
              "originals": sorted(originals), "actual_upper_introductions": grown, "covered_roots": inventory,
              "total_introductions": 20030, "archived_introductions": 19862, "new_introductions": len(new),
              "new_physically_legal_introductions": physical, "new_fully_paid_introductions": paid,
              "archived_qualifiers": len(archived), "new_qualifiers": len(found), "summary": summary,
              "qualifiers": complete, "elapsed_seconds": {"sealed_D_validation": elapsed_archived,
                                                          "remaining_ordered_menus": perf_counter() - all_new,
                                                          "total": perf_counter() - start}}
    write(output / "result.json", result)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--design-seal")
    parser.add_argument("--code-seal")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    if args.calibrate:
        require(not args.design_seal and not args.code_seal and not args.output.exists(),
                "A calibration is a separate closed-archive operation")
        write(args.output, calibrate())
    else:
        full(args.design_seal, args.code_seal, args.output)


if __name__ == "__main__":
    main()
