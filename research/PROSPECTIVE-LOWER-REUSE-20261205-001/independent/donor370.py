"""Regenerate and independently qualify the first admitted donor in each sealed group."""

from collections import Counter
from functools import cache
from hashlib import sha256
from importlib import import_module
from pathlib import Path
import sys

import networkx as nx

from relations370 import ROOT, digest, git_bytes, read_at, require


OLD_DONOR_CODE = ROOT / "research/REPEAT-FREE-USE-20261204-001/independent"
sys.path.insert(0, str(OLD_DONOR_CODE))
from issued_origin import regenerate, verify_donor_prefixes
from starting_layer import check_irreducible_start
sys.path.pop(0)


PREVIOUS = "REPEAT-FREE-USE-20261204-001"
LEGACY = "d638ecfaf119e9dbc84173e0681dc61e01ac4481"
ARCHIVE = f"artifacts/{PREVIOUS}/{PREVIOUS}-E001_independent_history/growth/origin.json"
PAIR_GROW = Path("research/PAIR-GROW-20261203-001")
REGISTRY = str(PAIR_GROW / "out/iso_h2.json")


def lower_families(group):
    return [202612051370000 + 8 * group + j for j in range(8)]


@cache
def module():
    require((ROOT / PAIR_GROW / "pairgrow.py").read_bytes() == git_bytes(LEGACY, str(PAIR_GROW / "pairgrow.py")),
            "The live historical generator differs from its sealed program")
    preserved = sys.modules.pop("grow", None)
    sys.path.insert(0, str(ROOT / PAIR_GROW))
    try:
        pair = import_module("pairgrow")
    finally:
        sys.path.pop(0)
        sys.modules.pop("grow", None)
        if preserved is not None:
            sys.modules["grow"] = preserved
    require(Path(pair.__file__).resolve() == ROOT / PAIR_GROW / "pairgrow.py"
            and Path(pair.G.__file__).resolve() == ROOT / "research/CHECK-ABOVE-20261203-001/grow.py",
            "Donor replay resolved a different historical engine")
    return pair


def family_graph(roster):
    graph = nx.Graph()
    graph.add_nodes_from(range(27), distinction=True)
    for i, law in enumerate(roster, 27):
        graph.add_node(i, distinction=False)
        graph.add_edges_from((i, x) for x in law)
    degree = sorted(graph.degree(v) for v in range(27))
    return graph, tuple(degree)


@cache
def archives():
    catalogue = read_at(LEGACY, REGISTRY)
    cached = {}
    rows = []
    for category in catalogue["classes"]:
        for name in category:
            file, index = name.rsplit("#", 1)
            if file not in cached:
                cached[file] = read_at(LEGACY, str(PAIR_GROW / file))
            old = cached[file]["rows"][int(index)]
            require(old["thinned"]["strict"] and old["thinned"]["gate"], "The frozen old comparison catalogue changed")
            rows.append((name, tuple(map(tuple, old["thinned list"]))))
    require(len(rows) == catalogue["layers"] == len({name for name, _ in rows}) == 170,
            "The frozen comparison catalogue does not identify 170 rows")
    newest = read_at(LEGACY, ARCHIVE)
    require(newest["passed"] and digest(newest["base"]) == newest["base_sha256"], "The archived later donor cannot calibrate the comparison")
    rows.append((ARCHIVE, tuple(map(tuple, newest["base"]))))
    return tuple(rows)


def matching_refs(roster, references=None):
    current, degrees = family_graph(roster)
    references = archives() if references is None else references
    results = {}
    for name, candidate in references:
        graph, degree = family_graph(candidate)
        if len(candidate) != len(roster) or degrees != degree:
            continue
        if nx.is_isomorphic(current, graph, node_match=lambda a, b: a["distinction"] == b["distinction"]):
            results[name] = True
        else:
            results[name] = False
    return results


def checked_attempt(sealed, expected_seed):
    require(sealed["record"]["seed"] == expected_seed, "An earlier donor attempt was skipped or reseeded")
    full, units, finished, kept = regenerate(module(), expected_seed)
    archive = sealed["record"]
    require(tuple(map(tuple, archive["knots list"])) == full and archive["units"] == units and archive["finished"] == finished,
            "The accepted lower births for one donor seed fail their independent regeneration")
    if not finished:
        require(not sealed["qualified"] and sealed["reason"] == "unfinished", "An unfinished donor was enrolled")
        return {"seed": expected_seed, "qualifies": False, "reason": "unfinished"}
    require(tuple(map(tuple, archive["thinned list"])) == kept and tuple(k for k in full if k in set(kept)) == kept,
            "The selected lower thinning changes the relative order of literal source laws")
    known = {v for k in kept for v in k}
    semantic = check_irreducible_start(kept, require_strict=False) if known == set(range(27)) else {"passes_frozen_origin_conditions": False}
    # The inherited generator uses three older untyped comparisons before the larger typed archive.
    legacy_equivalence = []
    current, _ = family_graph(kept)
    for row in sealed["isomorphism"]:
        source = read_at(LEGACY, row["path"], row["sha256"])["rows"][row["row"]]
        earlier, _ = family_graph(tuple(map(tuple, source["thinned list"])))
        same = nx.is_isomorphic(current, earlier)
        require(same == row["isomorphic"], "One inherited donor comparison changes its literal archived isomorphism")
        legacy_equivalence.append(same)
    eligible_prior = semantic["passes_frozen_origin_conditions"] and not any(legacy_equivalence)
    exact_matches = matching_refs(kept) if eligible_prior else {}
    eligible = eligible_prior and not any(exact_matches.values())
    require(sealed["qualified"] == eligible, "The taped donor eligibility differs from exact projected readings and archive equivalence")
    if "full_archive_comparison" in sealed:
        given = sealed["full_archive_comparison"]
        require(given["archived_rosters"] == 171 and given["inequivalent"] == (not any(exact_matches.values()))
                and {r["label"]: r["isomorphic"] for r in given["incidence_checks"]} == exact_matches,
                "Archive comparisons have changed their typed equivalence decisions")
    prefix = None
    if eligible:
        # Verify the chronological full construction in addition to the thinned roster.
        prefix = verify_donor_prefixes(full, sealed["retained_prefix_check"])
    return {"seed": expected_seed, "qualifies": eligible, "grown_count": len(full), "thinned_count": len(kept),
            "full_growth_sha256": digest(full), "thinned_sha256": digest(kept), "loaded_comparators": len(archives()),
            "archive_matches": [name for name, matches in exact_matches.items() if matches], "independent_semantics": semantic,
            "independent_chronological_growth": prefix}


def audit(sealed, group, design, implementation):
    ordered = lower_families(group)
    require(sealed["group"] == group and sealed["authority"]["design"] == design and sealed["authority"]["code"] == implementation
            and sealed["authority"]["growth"]["donor_seeds"] == ordered and len(sealed["attempts"]) == sealed["seed_count"]
            and 1 <= sealed["seed_count"] <= len(ordered), "A donor body is outside the registered seed group or its prefix")
    for path, expected in sealed["engine_sha256"].items():
        data = git_bytes(LEGACY, path)
        require(sha256(data).hexdigest() == expected and (ROOT / path).read_bytes() == data,
                f"The exact archived donor kernel changed at {path}")
    for reference in sealed["reference_archives"]:
        key = reference["path"]
        revision = "a54ecc190db7e4d11c69a4ea1675b208819b76ff" if "/REUSE-LOWER-QUARTET-20261205-001/" in key else LEGACY
        require(sha256(git_bytes(revision, key)).hexdigest() == reference["sha256"], "A source file in the 171 comparison rosters diverges")
    evaluated = []
    for i, candidate in enumerate(sealed["attempts"]):
        require(candidate["index"] == i, "The donor order has a skipped candidate")
        row = checked_attempt(candidate, ordered[i])
        evaluated.append(row)
        if row["qualifies"]:
            require(i + 1 == len(sealed["attempts"]) and sealed["outcome"] == "selected" and sealed["seed"] == ordered[i]
                    and sealed["base"] == candidate["record"]["thinned list"] and row["thinned_sha256"] == sealed["base_sha256"],
                    "The first eligible source did not end the donor selection")
            return {"group": group, "selected_seed": ordered[i], "independent_attempts": evaluated,
                    "lower_roster_sha256": row["thinned_sha256"]}
    require(len(evaluated) == len(ordered) and sealed["outcome"] == "exhausted" and sealed["base"] is None,
            "A donor group stopped before the first eligible sample or cap")
    return {"group": group, "selected_seed": None, "independent_attempts": evaluated}
