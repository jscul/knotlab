"""Select the first accepted marked first draw in the frozen fallback block."""

from collections import Counter
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from pathlib import Path
from random import Random
from runpy import run_path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
GROWTH = ROOT / (
    "experiments/REUSE-GROWN-20261203-001/"
    "REUSE-GROWN-20261203-001-E001_free_births/growth.py"
)
DIRECT = ROOT / (
    "experiments/SECOND-BINDING-20261203-001/"
    "SECOND-BINDING-20261203-001-E001_free_continuations/referee.py"
)
GROWTH_SHA256 = "c65a9038f334be8f11f32e128486fcb94f06481f604f0c72603cdc1319490539"
WORDS_SHA256 = "3f94e53b091df3ce5931947bb7b1ffe05f66de919f245d7081c10d3b652e955f"
DIRECT_SHA256 = "d70acee74cf82fe4991e2cf97842953306d38881fb9b7d195000131f68cb1a9d"
STAGE_SHA256 = "0c0c9e78a3fb8ed2bcd2787e8ba91838b398eee19ae993759e0f2e84cd88545b"
SEED_BASE = 202612040800000
SEED_LIMIT = 100_000
OLD_PROBABILITY = 0.9
REPEAT_MEMBER, REPEAT_LAW, OUTSIDE, GATE_REFUSED, ACCEPTED = range(5)
STATUS = ("repeated_member", "repeated_law", "outside_marked_class", "gate_refused", "accepted")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def file_hash(path):
    return sha256(path.read_bytes()).hexdigest()


@cache
def registered():
    require(file_hash(GROWTH) == GROWTH_SHA256 and file_hash(GROWTH.with_name("gate_words.cpp")) == WORDS_SHA256,
            "The registered packed gate differs from the frozen reader")
    spec = spec_from_file_location("release_shared_fallback_registered", GROWTH)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def direct_reader():
    require(file_hash(DIRECT) == DIRECT_SHA256, "The direct referee differs from the frozen reader")
    return run_path(str(DIRECT))["endpoint_gate"]


def frozen_triplets(stage):
    laws = tuple(map(tuple, stage))
    require(laws and all(len(law) == 3 and all(type(x) is int for x in law)
                         and 0 <= law[0] < law[1] < law[2] for law in laws)
            and len(set(laws)) == len(laws),
            "Expected distinct, ascending triples in the stage's recorded order")
    return laws


def raw_choice(pairs, width, seed):
    rng = Random(seed)
    pair = pairs[rng.randrange(len(pairs))]
    third = rng.randrange(width) if rng.random() < OLD_PROBABILITY else width
    return pair, third, rng


def excluding(offer, held, target, omitted):
    if len(set(offer)) != 3:
        return REPEAT_MEMBER
    if offer in held:
        return REPEAT_LAW
    if target not in offer or omitted in offer:
        return OUTSIDE
    return None


def serial_state(rng):
    version, words, gaussian_cache = rng.getstate()
    return [version, list(words), gaussian_cache]


class ReferenceDraw:
    """Capture the legacy proposer calls, including the names of a repeat."""

    def __init__(self, seed, fresh):
        self.rng = Random(seed)
        self.pair = None
        self.third = fresh

    def choice(self, options):
        self.pair = self.rng.choice(options)
        return self.pair

    def random(self):
        return self.rng.random()

    def randrange(self, stop):
        self.third = self.rng.randrange(stop)
        return self.third


def replay(stage, rows, first_seed, target, omitted, gate_results, selection):
    held = registered().Held(stage)
    for index, a, b, third, status in rows:
        recorded = ReferenceDraw(first_seed + index, held.n)
        proposal = held.draw("pair", OLD_PROBABILITY, recorded)
        offer = tuple(sorted((a, b, third)))
        require(recorded.pair == (a, b) and recorded.third == third,
                f"The issued proposer disagrees with raw seed rank {index}")
        expected = excluding(offer, held.have, target, omitted)
        require(proposal == (None if expected in (REPEAT_MEMBER, REPEAT_LAW) else offer),
                f"The issued proposer disagrees with redraw eligibility at rank {index}")
        if expected is None:
            expected = ACCEPTED if gate_results[offer] else GATE_REFUSED
        require(status == expected, f"The archived rank disposition differs at {index}")
        if status == ACCEPTED:
            require(index == selection["seed_index"]
                    and serial_state(recorded.rng) == selection["rng_state_after_first_draw"],
                    "The selected RNG stream does not resume immediately after its first raw draw")

    example = tuple(selection["offer"]) if selection["offer"] is not None else next(iter(gate_results), None)
    direct = None
    if example is not None:
        result = direct_reader()(stage + (example,))
        require(result["passes"] == gate_results[example], "The direct whole-stage gate disagrees")
        direct = {"offer": list(example), "passes": result["passes"], "reason": result.get("reason")}
    return {"raw_draws_replayed": len(rows), "direct_gate": direct}


def _scan(stage, first_seed, seed_limit, target, omitted):
    names = {x for law in stage for x in law}
    width = len(names)
    require(names == set(range(width)) and target in names and omitted in names and target != omitted,
            "The fallback needs both named distinctions and contiguous held names")
    require(type(seed_limit) is int and seed_limit > 0, "Expected a positive seed limit")
    pairs = sorted({pair for law in stage for pair in combinations(law, 2)})
    held = set(stage)
    gate_results = {}
    gate_checks = []
    rows = []
    counts = Counter()
    bank = None
    selection = {name: None for name in ("seed", "seed_index", "offer", "held_pair", "third",
                                         "rng_state_after_first_draw")}

    for index in range(seed_limit):
        seed = first_seed + index
        pair, third, rng = raw_choice(pairs, width, seed)
        offer = tuple(sorted((*pair, third)))
        status = excluding(offer, held, target, omitted)
        if status is None:
            if offer not in gate_results:
                if bank is None:
                    gate = registered()
                    bank = gate.ModelBank(8431, gate._base_witnesses(stage), len(stage))
                passes, _ = bank.check(stage + (offer,), width + int(third == width), Counter())
                gate_results[offer] = passes
                gate_checks.append([index, list(offer), passes])
            status = ACCEPTED if gate_results[offer] else GATE_REFUSED
        rows.append([index, *pair, third, status])
        counts[STATUS[status]] += 1
        if status == ACCEPTED:
            selection.update(seed=seed, seed_index=index, offer=list(offer), held_pair=list(pair), third=third,
                             rng_state_after_first_draw=serial_state(rng))
            break

    passed = [] if selection["seed_index"] is None else [selection["seed_index"]]
    require(len(rows) == (seed_limit if not passed else passed[0] + 1), "The first-pass stop accounting differs")
    stage_hash = digest(stage)
    all_counts = {name: counts[name] for name in STATUS}
    rows_hash = digest(rows)
    summary = {
        **selection, "status": "selected" if passed else "exhausted",
        "stage_sha256": stage_hash, "seeds_tested": len(rows), "seed_limit": seed_limit,
        "counts": all_counts, "raw_ranks_sha256": rows_hash, "distinct_gates_checked": len(gate_results),
    }
    ledger = {
        "stage_sha256": stage_hash, "stage_knots": len(stage), "stage_names": width,
        "target": target, "omitted": omitted, "old_third_probability": OLD_PROBABILITY,
        "held_pairs": len(pairs), "held_pairs_sha256": digest(pairs),
        "first_seed": first_seed, "seed_limit": seed_limit, "seeds_tested": len(rows),
        "rank_columns": ["seed_index", "held_pair_a", "held_pair_b", "third", "status_code"],
        "status_codes": list(STATUS), "counts": all_counts, "passed_seed_indices": passed,
        "raw_ranks": rows, "raw_ranks_sha256": rows_hash, "distinct_gate_checks": gate_checks,
        "distinct_gate_checks_sha256": digest(gate_checks),
        "replay": replay(stage, rows, first_seed, target, omitted, gate_results, selection),
        "code_sha256": {
            "ranker": file_hash(Path(__file__)), "generator": GROWTH_SHA256,
            "packed_gate": WORDS_SHA256, "direct_gate": DIRECT_SHA256,
        },
    }
    return summary, ledger


def select(stage):
    """Return the first passing rank, or a finite null, after the natural window is exhausted."""
    laws = frozen_triplets(stage)
    require(digest(laws) == STAGE_SHA256, "The fallback must start at the unaltered sealed birth-875 stage")
    return _scan(laws, SEED_BASE, SEED_LIMIT, 126, 27)


def calibrate():
    """Exercise first-pass and exhausted-prefix paths on an unrelated synthetic stage."""
    stage = ((0, 1, 2),)
    started = perf_counter()
    summary, ledger = _scan(stage, 31_000, 200, 2, 0)
    winner = summary["seed_index"]
    require(winner is not None and winner > 0 and summary["offer"] == [1, 2, 3]
            and ledger["passed_seed_indices"] == [winner] and len(ledger["raw_ranks"]) == winner + 1,
            "The synthetic selected rank failed")
    prefix, prefix_ledger = _scan(stage, 31_000, winner, 2, 0)
    require(prefix["status"] == "exhausted" and prefix["offer"] is None
            and prefix_ledger["raw_ranks"] == ledger["raw_ranks"][:-1],
            "The synthetic exhausted prefix differs from the lower ranks")
    return {"selected_rank": winner, "tested_through_pass": len(ledger["raw_ranks"]),
            "tested_on_exhaustion": len(prefix_ledger["raw_ranks"]), "counts": ledger["counts"],
            "seconds": round(perf_counter() - started, 6)}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
