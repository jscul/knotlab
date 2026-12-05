"""Independently reconstruct the birth-71 prefix and unscored offer register."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOWER_SCOPE = "PAIRED-SOURCE-GROWTH-20261205-001"
PREFIX_SCOPE = "REQUEST-AND-FURTHER-USE-20261205-001"
SOURCE_PATHS = (
    ("89ea3155a063b30952846670e4765a7aa3dd2ad2", f"artifacts/{LOWER_SCOPE}/{LOWER_SCOPE}-E001_free/donors/group-1.json"),
    ("55734fa180593362cf7ee8ef0c31ce4f3a72f5ad", f"artifacts/{LOWER_SCOPE}/{LOWER_SCOPE}-E001_free/later/group-1.json"),
    ("1bf063ebf602413cba3251bb4f72175bc6d577b6", f"artifacts/{PREFIX_SCOPE}/{PREFIX_SCOPE}-E001_two_tests/physical/group-2.json"),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def archive(seal, path):
    blob = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return blob, {"path": path, "revision": seal, "sha256": sha256(blob).hexdigest()}


def first_rows(blob, key, count):
    _, delimiter, body = blob.partition(f'"{key}":['.encode("ascii"))
    require(delimiter, f"Missing archive array {key}")
    data, stop = body.decode("ascii"), 0
    decoder = json.JSONDecoder()
    for row in range(count):
        if row:
            require(data[stop] == ",", f"Archived array {key} ends too early")
            stop += 1
        value, stop = decoder.raw_decode(data, stop)
        yield value


def paying_laws(stage, pair):
    a, b = pair
    return [position for position, law in enumerate(stage) if a in law and b in law]


def accumulate(stage, archive_blob, count, offset):
    laws = tuple(tuple(row) for row in first_rows(archive_blob, "births", count))
    events = []
    for local, (law, event) in enumerate(zip(laws, first_rows(archive_blob, "accepted_events", count), strict=True), 1):
        absolute = offset + local
        pair = event["held_pair"]
        require(event["birth"] == local and event["verdict"] == "accepted" and event["knot"] == list(law)
                and tuple(sorted([*pair, event["third"]])) == law and law not in stage
                and event["payer_roster_indices"] == paying_laws(stage, pair) != [],
                f"Archived offer or payer mismatch at birth {absolute}")
        stage.append(law)
        require(event["stage_sha256"] == digest(stage), f"Archived stage hash mismatch at birth {absolute}")
        events.append(event | {"birth": absolute, "absolute_birth": absolute, "local_birth": local, "birth_offset": offset})
    return events


def verify_group_2_draws(stage, tape, events):
    rng = Random(202612052376002)
    local = 1
    for expected_draw, row in enumerate(tape, 1):
        draw, accepted_position, held_pair, third, knot, verdict, reason = row
        pairs = sorted({pair for law in stage for pair in combinations(law, 2)})
        payer = pairs[rng.randrange(len(pairs))]
        width = max(v for law in stage for v in law) + 1
        sampled = rng.randrange(width) if rng.random() < 0.9 else width
        offered = tuple(sorted((*payer, sampled)))
        repeated = sampled in payer or offered in stage
        require((draw, accepted_position, tuple(held_pair), third, tuple(knot))
                == (expected_draw, local, payer, sampled, offered) and (verdict == "repeat") == repeated,
                f"Physical proposal reconstruction failed on raw draw {draw}")
        if verdict == "accepted":
            event = events[local - 1]
            require(event["raw_draw"] == draw and event["knot"] == knot and event["gate_reason"] == reason,
                    f"Reconstructed raw draw {draw} differs from its accepted event")
            stage.append(offered)
            local += 1
    require(local == len(events) + 1 and tape[-1][0] == events[-1]["raw_draw"], "The raw tape goes past the fixed prefix")
    return stage


def expected_register(stage):
    holder = 46
    names = set().union(*stage)
    candidate_knots = sorted(tuple(sorted((a, b, holder))) for a, b in combinations(sorted(names - {holder}), 2))
    rows = []
    for knot in candidate_knots:
        if knot in stage:
            continue
        for payer in combinations(knot, 2):
            if indices := paying_laws(stage, payer):
                third, = set(knot) - set(payer)
                rows.append({"rank": len(rows) + 1, "knot": list(knot), "payer": list(payer), "third": third,
                             "payer_roster_indices": indices})
    return rows


def verify():
    register = json.loads((HERE / "register.json").read_bytes())
    (donor_raw, donor), (old_raw, old), (new_raw, new) = [archive(seal, path) for seal, path in SOURCE_PATHS]
    stage = [tuple(law) for law in json.loads(donor_raw)["base"]]
    initial = accumulate(stage, old_raw, 51, 0)
    through_51 = stage.copy()
    suffix = accumulate(stage, new_raw, 20, 51)
    tape = list(first_rows(new_raw, "raw", suffix[-1]["raw_draw"]))
    require(verify_group_2_draws(through_51.copy(), tape, suffix) == stage, "The raw and accepted prefixes differ")

    parent = {"donor": donor, "history": old, "birth": 51, "stage_sha256": digest(through_51)}
    source = {"origin": parent, "physical": new, "group": 2, "seed": 202612052376002, "birth_offset": 51, "birth": 71,
              "accepted_suffix": 20, "raw_offer_prefix": len(tape), "raw_prefix_sha256": digest(tape),
              "events_sha256": digest(initial + suffix), "stage_sha256": digest(stage)}
    require(register["reference"] == source and register["holder_introduction"] == suffix[-1]
            and 46 in stage[-1] and all(46 not in law for law in stage[:-1]), "The stage-71 source reference or introduction differs")

    expected = expected_register(stage)
    payer_counts = Counter(tuple(row["knot"]) for row in expected)
    multiplicities = {str(count): amount for count, amount in Counter(payer_counts.values()).items()}
    require(expected == register["offers"] and digest(expected) == register["offers_sha256"],
            "The candidate roster, rank, exact payer, or SHA-256 differs")
    require(len(expected) == register["offers_count"] == 280 and len(payer_counts) == register["distinct_knots"] == 261
            and register["knots_by_payer_multiplicity"] == multiplicities, "The offer, knot or payer-multiplicity count differs")
    require(all(len({a, b, 1-a}) == 2 for a, b in product((0, 1), repeat=2)), "The stated lift of a fresh third fails")
    return {"accepted_births": source["birth"], "suffix_raw_offers_checked": len(tape), "offers_count": len(expected),
            "distinct_knots": len(payer_counts), "knots_by_payer_multiplicity": multiplicities,
            "stage_sha256": digest(stage), "offers_sha256": digest(expected)}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
