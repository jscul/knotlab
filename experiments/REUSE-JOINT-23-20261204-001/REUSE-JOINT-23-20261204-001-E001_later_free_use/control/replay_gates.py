"""Check exact offer funding and faithful prefixes after the paid private join."""

from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
CASE_SHA = "f64ce5cf9f797b5dd715574153d6311f015de08d00aa58a26061879f948b42f6"
OLD = Path("artifacts/REPEAT-FREE-USE-20261204-001/REPEAT-FREE-USE-20261204-001-E001_independent_history")
CASE = OLD / "readings/candidates" / f"{CASE_SHA}.json"
CONTROL = OLD / "control" / f"birth-0023-holder-0030-{CASE_SHA}"
SELECTION = CONTROL / "selection.json"
CORE = CONTROL / "cores/core-21-full.json"
INDEPENDENT = Path("research/REPEAT-FREE-USE-20261204-001/independent/sealed_control_replay.json")
REFEREE = (ROOT / "experiments/SECOND-BINDING-20261203-001"
           / "SECOND-BINDING-20261203-001-E001_free_continuations/referee.py")
UPSTREAM_USE = 23
CREDITED_CUT = 13
FIRST_PRIVATE = 31
PRIVATE_SPONSOR = 59
FAILED_PREFIXES = {}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(rows):
    return sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def load(path, expected):
    raw = (ROOT / path).read_bytes()
    require(sha256(raw).hexdigest() == expected, f"sealed predecessor changed at {path}")
    return json.loads(raw)


@cache
def referee():
    spec = spec_from_file_location("archived_replay_gate", REFEREE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rename(name):
    """Reserve 31 through 59 for the paid private construction."""
    return name if name < FIRST_PRIVATE else name + PRIVATE_SPONSOR - FIRST_PRIVATE + 1


def members(laws):
    return {name for law in laws for name in law}


def replacement_stage(context, cut):
    """Keep the genuine prefix through 22 and replace the genuine use at 23."""
    require(cut in (None, context["credited_cut"]), "the supplied private stage has no certificate for that cut")
    lower = tuple(law for i, law in enumerate(context["base"]) if i != cut)
    return lower + context["births"][:-1] + context["copied_laws"] + context["paid_laws"]


def source():
    """Read the sealed birth-23 case and both previously checked replacement stages."""
    independent_sha = "0974cd64d54c8fa68fa4fbd751cc4906cf928b4275122bdb5f8102344ba05047"
    independent = load(INDEPENDENT, independent_sha)
    hashes = independent["checked_science_files"]
    actual = load(CASE, CASE_SHA)
    selected = load(SELECTION, hashes[str(SELECTION)])
    core = load(CORE, hashes[str(CORE)])
    base, births = (tuple(map(tuple, actual[key])) for key in ("base", "births"))
    source_laws = base + births[:actual["source_birth"]]
    selection = selected["selected"]
    paid = tuple(tuple(row["law"]) for row in selection["paid_chain"])
    copied = tuple(map(tuple, core["private_laws"]))
    private_map = {int(old): new for old, new in core["fresh_name_map"].items()}
    support = tuple(actual["support"])
    require(len(base) == 32 and len(births) == UPSTREAM_USE and actual["use"] == UPSTREAM_USE
            and births[-1] == (5, 24, 30) and members(base + births) == set(range(FIRST_PRIVATE))
            and base[CREDITED_CUT] == (3, 14, 22) and actual["qualifying_raw_cut_indices"] == [CREDITED_CUT]
            and digest(base + births) == actual["complete_stage_sha256"], "unexpected genuine source prefix")
    require(actual["source_birth"] == 21 and support == (3, 6, 22) and selected["matched"]
            and selection["order"] == core["order"] == "full" and core["structural_eligible"]
            and tuple(core["source_indices"]) == tuple(range(len(source_laws)))
            and digest(source_laws) == actual["source_stage_sha256"] == core["source_digest"]
            and members(copied) & set(range(FIRST_PRIVATE)) == set(support)
            and members(copied) - set(support) == set(range(FIRST_PRIVATE, PRIVATE_SPONSOR))
            and copied == tuple(tuple(sorted(private_map.get(name, name) for name in law)) for law in source_laws)
            and selection["q"] == private_map[30] == 58 and selection["h"] == PRIVATE_SPONSOR
            and paid == ((5, 24, 59), (5, 58, 59), (5, 24, 58)), "unexpected private source or paid replacement")
    checks = {row["cut"]: row for row in selection["intact_and_credited_contexts"]}
    verified = {row["starting_cut"]: row for row in independent["registered_whole_stage_and_paid_gates"]}
    require(set(checks) == set(verified) == {None, CREDITED_CUT}, "missing intact or cut predecessor certificate")
    context = {
        "base": base, "births": births, "copied_laws": copied, "paid_laws": paid,
        "support": support, "anchors": tuple(zip(actual["anchors"], actual["licensed_signs"], strict=True)),
        "credited_cut": CREDITED_CUT, "private_holder": selection["q"], "private_sponsor": selection["h"],
        "upstream": {"case_sha256": CASE_SHA, "core_sha256": hashes[str(CORE)],
                     "selection_sha256": hashes[str(SELECTION)], "independent_sha256": independent_sha,
                     "science_seal": independent["science_seal"]},
    }
    certificates = {}
    for cut in (None, CREDITED_CUT):
        check, verify = checks[cut], verified[cut]
        prefixes = verify["certified_prefixes"]
        require(check["passes"] and verify["supplied_gate"]["passes"]
                and tuple(tuple(row["proposal"]) for row in verify["offers"]) == paid
                and all(row["existing_sponsor_knots"] and row["whole_gate"]["passes"] for row in verify["offers"])
                and prefixes["verified_written_additions"] == len(copied) + len(paid)
                and prefixes["endpoint_gate"]["passes"]
                and digest(replacement_stage(context, cut)) == check["private_post_sha256"],
                "the replacement stage failed its predecessor certificate")
        certificates[cut] = {"stage_sha256": check["private_post_sha256"], "endpoint": prefixes["endpoint_gate"],
                             "written_additions_certified": prefixes["verified_written_additions"],
                             "supplied_copied_knots": len(copied), "funded_paid_offers": len(paid)}
    context["certificates"] = certificates
    return context


def mapped_offers(rows):
    offers = []
    for birth, row in enumerate(rows, UPSTREAM_USE + 1):
        law = tuple(sorted(row["law"] if "law" in row else row["knot"]))
        pair = tuple(sorted(row["held_pair"]))
        third = row["third"]
        require(row["birth"] == birth and row.get("verdict", "accepted") == "accepted"
                and len(law) == 3 and len(pair) == 2 and tuple(sorted((*pair, third))) == law
                and len(set(law)) == 3 and min(law) >= 0
                and ("knot" not in row or tuple(sorted(row["knot"])) == law),
                f"expected the consecutive accepted offer at birth {birth}")
        offers.append({"birth": birth, "raw_draw": row.get("raw_draw"),
                       "raw_law": law, "raw_held_pair": pair, "raw_third": third,
                       "law": tuple(map(rename, law)), "held_pair": tuple(map(rename, pair)), "third": rename(third)})
    return offers


def replay_funding(stage, offers):
    """Only the recorded held pair can fund an offer."""
    present, names = set(stage), members(stage)
    sponsor = {pair: law for law in stage for pair in combinations(law, 2)}
    checked = []
    for offer in offers:
        law, pair = offer["law"], offer["held_pair"]
        fresh = tuple(sorted(set(law) - names))
        reason = None
        if law in present:
            reason = "duplicate written knot"
        elif pair not in sponsor:
            reason = "the recorded offered pair is no longer held"
        elif fresh and (fresh != (max(names) + 1,) or fresh != (offer["third"],)):
            reason = "the recorded third is not the next fresh name"
        checked.append({**offer, "fresh": fresh, "recorded_pair_witness": sponsor.get(pair),
                        "all_held_pairs": [p for p in combinations(law, 2) if p in sponsor],
                        "funded": reason is None, "reason": reason})
        if reason is not None:
            break
        present.add(law)
        names.update(law)
        for p in combinations(law, 2):
            sponsor.setdefault(p, law)
    return checked


def replay_faithfulness(stage, laws, inherited_endpoint):
    """Use exact endpoint and prefix certificates; locate the first failing prefix."""
    failures = FAILED_PREFIXES.get(stage, {})
    for prefix, proof in failures.items():
        if laws[:len(prefix)] == prefix:
            return proof
    gate = referee()
    checked = {0: {"passes": True, "endpoint": inherited_endpoint, "all_prefixes": None}}

    def through(length):
        if length not in checked:
            suffix = laws[:length]
            endpoint = gate.endpoint_gate(stage + suffix)
            prefixes = gate.certified_prefixes(stage, suffix, endpoint) if endpoint["passes"] else None
            passed = prefixes is not None and prefixes["prefixes_certified"] == length
            checked[length] = {"passes": passed, "endpoint": endpoint, "all_prefixes": prefixes}
        return checked[length]["passes"]

    good = 0
    probe = min(1, len(laws))
    while probe and through(probe):
        good = probe
        if probe == len(laws):
            break
        probe = min(2 * probe, len(laws))
    bad = probe if probe > good else None
    if bad is not None:
        # Every cumulative prefix remains invalid once it contains a failed prefix.
        while bad - good > 1:
            middle = (bad + good) // 2
            if through(middle):
                good = middle
            else:
                bad = middle
    proof = {"prefixes_certified": good, "last_passing_certificate": checked[good],
             "first_failure": {"suffix_index": bad, **checked[bad]} if bad is not None else None}
    if bad is not None:
        failures[laws[:bad]] = proof
        FAILED_PREFIXES[stage] = failures
    return proof


def check_gates(context, later_offers, cut):
    """Replay consecutive accepted offers in the WITH-private-join stage."""
    stage = replacement_stage(context, cut)
    certificate = context["certificates"][cut]
    require(digest(stage) == certificate["stage_sha256"], "the supplied replacement stage has changed")
    offers = mapped_offers(later_offers)
    funding = replay_funding(stage, offers)
    funded = tuple(row["law"] for row in funding if row["funded"])
    first_unfunded = next((row for row in funding if not row["funded"]), None)
    faithful = replay_faithfulness(stage, funded, certificate["endpoint"])
    first_unfaithful = faithful["first_failure"]
    if first_unfaithful is not None:
        first_unfaithful = {**first_unfaithful, "birth": UPSTREAM_USE + first_unfaithful["suffix_index"]}
    stop = first_unfaithful or first_unfunded
    certified = faithful["prefixes_certified"]
    return {
        "passes": stop is None, "cut": cut, "upstream_certificate": certificate,
        "requested_offers": len(offers), "funding_checks": funding, "funded_laws": len(funded),
        "funded_with_fresh_name": sum(row["funded"] and bool(row["fresh"]) for row in funding),
        "faithful": faithful, "first_unfunded_offer": first_unfunded, "first_unfaithful_prefix": first_unfaithful,
        "first_failure_birth": stop["birth"] if stop is not None else None,
        "last_certified_stage_sha256": digest(stage + funded[:certified]),
    }


def endpoint_material(context, births):
    """Place the fixed private names after the intact raw endpoint."""
    births = tuple(tuple(law) for law in births)
    require(births[:UPSTREAM_USE] == context["births"], "the intact endpoint has a different birth-23 prefix")
    raw_max = max(members(context["base"] + births))
    offset = raw_max - FIRST_PRIVATE + 1
    remap = {name: name + offset for name in range(FIRST_PRIVATE, PRIVATE_SPONSOR + 1)}
    return {"copied_laws": tuple(tuple(remap.get(name, name) for name in law) for law in context["copied_laws"]),
            "paid_laws": tuple(tuple(remap.get(name, name) for name in law) for law in context["paid_laws"]),
            "q": remap[context["private_holder"]], "h": remap[context["private_sponsor"]], "raw_max": raw_max}


def check_endpoint_placement(context, births, cut, omit23=False):
    """Check a fixed placement and its three offers on one supplied raw stage."""
    require(cut in (None, context["credited_cut"]), "the supplied raw stage has an unregistered cut")
    births = tuple(tuple(law) for law in births)
    material = endpoint_material(context, births)
    q, h = material["q"], material["h"]
    copied, paid = material["copied_laws"], material["paid_laws"]
    raw = tuple(law for i, law in enumerate(context["base"]) if i != cut) + tuple(
        law for birth, law in enumerate(births, 1) if not (omit23 and birth == UPSTREAM_USE))
    gate = referee()
    receipt = {"passes": False, "cut": cut, "omit23": omit23, "supplied_through_birth": len(births),
               "raw_stage_sha256": digest(raw), "supplied_gate": None, "q": q, "h": h,
               "raw_max": material["raw_max"], "copied_laws": len(copied), "paid_offers": [],
               "first_failure": None}
    written = set(raw)
    for index, law in enumerate(copied, 1):
        if law in written:
            return {**receipt, "first_failure": {"phase": "copied prefix", "index": index, "law": law,
                                                  "reason": "duplicate written knot"}}
        written.add(law)
    current = raw + copied
    receipt["supplied_stage_sha256"] = digest(current)
    receipt["supplied_gate"] = gate.endpoint_gate(current)
    if not receipt["supplied_gate"]["passes"]:
        return {**receipt, "first_failure": {"phase": "supplied stage", "gate": receipt["supplied_gate"]}}
    offers = [{"law": law, "held_pair": pair, "third": third}
              for law, pair, third in zip(paid, ((5, 24), (5, h), (5, q)), (h, q, 24), strict=True)]
    for index, offer in enumerate(replay_funding(current, offers), 1):
        receipt["paid_offers"].append({"offer_index": index, **offer})
        check = receipt["paid_offers"][-1]
        if not offer["funded"]:
            return {**receipt, "first_failure": {"phase": "paid offer funding", **check}}
        current += (offer["law"],)
        check["gate"] = gate.endpoint_gate(current)
        if not check["gate"]["passes"]:
            return {**receipt, "first_failure": {"phase": "paid offer gate", **check}}
    require(len(receipt["paid_offers"]) == 3, "the fixed paid sequence is incomplete")
    return {**receipt, "passes": True, "post_stage_sha256": digest(current)}
