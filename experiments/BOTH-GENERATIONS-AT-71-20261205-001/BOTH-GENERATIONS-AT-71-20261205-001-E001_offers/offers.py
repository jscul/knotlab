"""Read the sealed physical stage at 71 and register its payer-labelled offers."""

from collections import Counter, defaultdict
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
PREVIOUS = "REQUEST-AND-FURTHER-USE-20261205-001"
PREVIOUS_FAMILY = Path(PREVIOUS) / f"{PREVIOUS}-E001_two_tests"
BRANCHES = Path("experiments") / PREVIOUS_FAMILY / "branches.py"
CODE_SEAL = "26ae6d9941b86ff7fbf46e8e8e016c25e1862bd6"
PHYSICAL_SEAL = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
GROUP = 2
BIRTH_OFFSET = 51
STAGE_BIRTH = 71
HOLDER = 46
REGISTER = ROOT / "research" / TICKET / "offer_register/register.json"


@cache
def predecessor():
    path = ROOT / BRANCHES
    sealed = check_output(["git", "show", f"{CODE_SEAL}:{BRANCHES.as_posix()}"], cwd=ROOT)
    if path.read_bytes() != sealed:
        raise ValueError("The inherited birth-51 origin code differs from its seal")
    spec = spec_from_file_location("_birth_71_prior_branches", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _absolute(event, local, offset):
    return {**event, "birth": offset + local, "absolute_birth": offset + local,
            "local_birth": local, "birth_offset": offset}


def origin():
    """Return donor, births, events and ordered stage through birth 71 only.

    ``birth`` and ``absolute_birth`` count from the original donor. Each event
    also retains the ``local_birth`` and ``raw_draw`` of its own seed's stream.
    Its ``birth_offset`` is 0 in the old history and 51 in the group-2 suffix.
    """
    previous = predecessor()
    engine = previous.registered()
    parent = previous.origin()
    path = Path("artifacts") / PREVIOUS_FAMILY / f"physical/group-{GROUP}.json"
    sealed = previous._sealed_bytes(path, PHYSICAL_SEAL)
    text = sealed.decode("ascii")
    count = STAGE_BIRTH - BIRTH_OFFSET
    seed = previous.SEED_START + GROUP
    engine.require(parent["reference"]["birth"] == BIRTH_OFFSET == previous.BIRTH_OFFSET
                   and text.startswith(f'{{"seed":{seed},'), "The group-2 archive starts with a different source or seed")

    laws = tuple(map(tuple, previous._array_prefix(text, "births", count)))
    accepted = previous._array_prefix(text, "accepted_events", count)
    raw = previous._array_prefix(text, "raw", accepted[-1]["raw_draw"])
    raw_accepted = (row for row in raw if row[5] == "accepted")

    events = [_absolute(event, i, 0) for i, event in enumerate(parent["events"], 1)]
    stage = parent["stage"]
    first_holding = None
    for i, (law, event, row) in enumerate(zip(laws, accepted, raw_accepted, strict=True), 1):
        age = BIRTH_OFFSET + i
        pair = tuple(event["held_pair"])
        payers = [j for j, old in enumerate(stage) if set(pair) < set(old)]
        draw = event["raw_draw"]
        width = max(map(max, stage)) + 1
        accepted_offer = [draw, i, list(pair), event["third"], list(law), "accepted", event["gate_reason"]]
        engine.require(event["birth"] == event["local_birth"] == i and event["absolute_birth"] == age
                       and event["verdict"] == "accepted" and tuple(event["knot"]) == law
                       and law not in stage and max(law) <= width and tuple(sorted((*pair, event["third"]))) == law
                       and payers and event["payer_roster_indices"] == payers and row == raw[draw - 1] == accepted_offer,
                       f"The archived offer or exact payer differs at birth {age}")
        if HOLDER in law and first_holding is None:
            first_holding = age
        stage += (law,)
        engine.require(event["stage_sha256"] == engine.digest(stage), f"The archived stage differs at birth {age}")
        events.append(_absolute(event, i, BIRTH_OFFSET))

    engine.require(first_holding == STAGE_BIRTH and not any(HOLDER in law for law in parent["stage"])
                   and HOLDER == max(map(max, stage)), "Holder 46 was not introduced by the designated birth 71")
    births = parent["births"] + laws
    reference = {
        "origin": parent["reference"],
        "physical": previous._reference(path, PHYSICAL_SEAL, sealed),
        "group": GROUP, "seed": seed, "birth_offset": BIRTH_OFFSET, "birth": STAGE_BIRTH,
        "accepted_suffix": count, "raw_offer_prefix": len(raw), "raw_prefix_sha256": engine.digest(raw),
        "events_sha256": engine.digest(events), "stage_sha256": engine.digest(stage),
    }
    return {"donor": parent["donor"], "births": births, "events": tuple(events), "stage": stage,
            "origin": parent["reference"], "birth_offset": BIRTH_OFFSET, "terminal_birth": STAGE_BIRTH,
            "reference": reference}


def offers(stage):
    """Enumerate absent knots containing 46 on every eligible ordered payer."""
    stage = tuple(map(tuple, stage))
    written = set(stage)
    names = sorted(set().union(*stage))
    if HOLDER not in names:
        raise ValueError("The candidate roster must already hold distinction 46")
    donors = defaultdict(list)
    for i, law in enumerate(stage):
        for pair in combinations(law, 2):
            donors[pair].append(i)

    candidates = []
    for payer in donors:
        thirds = names if HOLDER in payer else (HOLDER,)
        for third in thirds:
            if third in payer:
                continue
            knot = tuple(sorted((*payer, third)))
            if knot not in written:
                candidates.append((knot, payer, third))
    return [{"rank": rank, "knot": knot, "payer": payer, "third": third, "payer_roster_indices": donors[payer]}
            for rank, (knot, payer, third) in enumerate(sorted(candidates), 1)]


def register():
    engine = predecessor().registered()
    source = origin()
    table = offers(source["stage"])
    aliases = Counter(row["knot"] for row in table)
    engine.require(len(table) == 280 and len(aliases) == 261, "The registered 280 offers for 261 knots differ")
    return {
        "ticket": TICKET, "reference": source["reference"], "holder": HOLDER, "holder_birth": STAGE_BIRTH,
        "holder_introduction": source["events"][-1],
        "order": ["lexicographic knot", "lexicographic payer"],
        "offers_count": len(table), "distinct_knots": len(aliases),
        "knots_by_payer_multiplicity": dict(sorted(Counter(aliases.values()).items())),
        "offers_sha256": engine.digest(table), "offers": table,
        "fresh_third": {
            "clauses": ["a or b or z", "not a or not b or not z"],
            "extension": "For each allowed old state, assign the fresh distinction z the value opposite a. Both clauses hold for either value of b.",
            "projection": "Restricting any extended state preserves every old law. The allowed relation on the old distinctions is therefore unchanged.",
        },
    }


if __name__ == "__main__":
    result = register()
    engine = predecessor().registered()
    if REGISTER.exists():
        engine.require(engine.read(REGISTER) == json.loads(engine.encode(result)), "The frozen offer register differs")
    else:
        engine.write_record(REGISTER, result)
    print(json.dumps({key: result[key] for key in ("offers_count", "distinct_knots", "knots_by_payer_multiplicity",
                                                   "offers_sha256")}))
