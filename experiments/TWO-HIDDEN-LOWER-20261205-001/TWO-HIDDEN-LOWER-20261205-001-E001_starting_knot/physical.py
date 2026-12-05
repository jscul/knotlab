"""Read visible original words after independent birth-27 offers on holder 27."""
import argparse
from collections import Counter, defaultdict
from contextlib import ExitStack
from copy import deepcopy
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "INDIRECT-27-20261205-001"
ARCHIVE = ROOT / "artifacts" / PREVIOUS / f"{PREVIOUS}-E001_next_birth"
UPSTREAM_REVISION = "ce573abb76ac5201f32819f10da67f024e2948a3"
START_SHA = "a547cf2b18db4c6cc2e3bbac9eac2274a021b5a154576a99306ff5687da6c21a"
RESULT_SHA = "947a6de43d1b79f50b6d34006b7493853dddc33a0200cc30e45f14dee9a3fd25"
FINAL_GATE_SHA = "a8614699030c5bdb385ff16244d2d17cbfeae078a8d617dcba7b7b347c1c7168"
STAGE26_SHA = "1b3003b78b1039d49dc1bf1f6366903b5b19fec084b8c2610caceca69328160b"
GATE_CODE = (ROOT / "experiments/IMMEDIATE-JOINT-23-20261204-001"
             / "IMMEDIATE-JOINT-23-20261204-001-E001_one_birth/offers/word_gate.py")
J, L = (5, 27, 30), (0, 10, 30)
ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1
REAL = tuple(range(31))
REAL_MASK = (1 << len(REAL)) - 1
OFFER_CAP = 200
FLIP = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_archived(name, digest):
    path = ARCHIVE / name
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, f"Archived source differs at {path}")
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def word(state, axes):
    return "".join(str(state >> name & 1) for name in axes)


def input_words(width):
    return tuple("".join(row) for row in product("01", repeat=width))


def literals(axes, signs):
    return [name + 1 if bit == "1" else -name - 1 for name, bit in zip(axes, signs, strict=True)]


def law_masks(laws):
    return tuple(sum(1 << name for name in law) for law in laws)


def obeys(state, masks):
    return all(state & mask not in (0, mask) for mask in masks)


def clauses(laws):
    return [[sign * (name + 1) for name in law] for law in laws for sign in (1, -1)]


def snapshot(state, axes):
    if state is None:
        return None
    return {"actual_state_hex": hex(state), "starting_input_hex": hex(state & ORIGINAL_MASK),
            "visible_word": word(state, axes), "hidden_word_27_30": word(state, (27, 30))}


class Projection:
    """Existentially project every name outside the requested observable."""

    def __init__(self, stack, stage, solver=Cadical195):
        self.names = set().union(*stage)
        self.masks = law_masks(stage)
        self.sat = stack.enter_context(solver(bootstrap_with=clauses(stage)))

    def read(self, axes, signs):
        if not self.sat.solve(assumptions=literals(axes, signs)):
            return None
        model = set(self.sat.get_model())
        require(all(name + 1 in model or -name - 1 in model for name in self.names | set(axes)),
                "A SAT witness failed to assign some active or observed name")
        state = sum(1 << (lit - 1) for lit in model if lit > 0 and lit <= len(REAL))
        require(state <= REAL_MASK and word(state, axes) == signs and obeys(state, self.masks),
                "The literal full witness violates its stage or requested word")
        return state

    def table(self, axes):
        rows = {signs: self.read(axes, signs) for signs in input_words(len(axes))}
        permitted = [signs for signs, state in rows.items() if state is not None]
        require(sorted(signs.translate(FLIP) for signs in permitted) == permitted,
                "The unpinned visible projection disagrees under complementation")
        return rows


def public_table(rows, axes):
    allowed = [signs for signs, state in rows.items() if state is not None]
    return {"allowed": allowed, "availability_mask": sum(1 << int(signs, 2) for signs in allowed),
            "witnesses": {signs: snapshot(rows[signs], axes) for signs in allowed}}


def gate_type():
    spec = spec_from_file_location("hidden_lower_offers_word_gate", GATE_CODE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.WordGate


def source():
    start = read_archived("start.json.gz", START_SHA)
    result = read_archived("result.json", RESULT_SHA)
    issued = read_archived("actual/rank-004.json.gz", FINAL_GATE_SHA)
    base, through25 = tuple(map(tuple, start["base"])), tuple(map(tuple, start["births"]))
    births = through25 + (L,)
    stage = base + births
    gate = issued["gate"]
    require(len(base) == 32 and len(through25) == 25 and through25[-1] == J
            and issued["rank"] == result["witness"]["rank"] == 4
            and tuple(issued["knot"]) == tuple(result["witness"]["knot"]) == L
            and tuple(map(tuple, result["recorded_births"])) == births and stamp(stage) == STAGE26_SHA
            and len(stage) == len(set(stage)) and set().union(*stage) == set(REAL)
            and gate["passes"] and gate["base_sha256"] == stamp(stage[:-1])
            and gate["certificate"]["stage_sha256"] == STAGE26_SHA, "Wrong sealed 32+26 physical prefix")
    return base, births, stage, gate


def all_donors(roster):
    donors = defaultdict(list)
    for index, law in roster:
        record = {"origin": "start" if index < 32 else "birth",
                  "index": index if index < 32 else index - 31, "knot": list(law)}
        for pair in combinations(law, 2):
            donors[pair].append(record)
    return donors


def aliases(law, donors):
    return [{"held_pair": list(pair), "third": next(name for name in law if name not in pair),
             "donors": donors[pair]} for pair in combinations(law, 2) if pair in donors]


class Physical:
    """Immutable source menu and exact one-offer physics with all hidden values free."""

    def __init__(self):
        self.base, self.births, self.stage, self.source_gate = source()
        self._donors = all_donors(enumerate(self.stage))
        rows = []
        written = set(self.stage)
        for a, b in combinations(ORIGINALS, 2):
            law = (a, b, 27)
            payments = aliases(law, self._donors)
            if law not in written and payments:
                rows.append({"rank": len(rows) + 1, "knot": list(law), "aliases": payments,
                             "visible": sorted({0, 5, 10, a, b})})
        self.menu_size = len(rows)
        self._menu = tuple(rows[:OFFER_CAP])
        require(self.menu_size == 166 and sum(len(row["aliases"]) for row in self._menu) == 197,
                "Unexpected size or alias count in the sealed one-birth menu")
        self._gate = gate_type()(self.stage)
        self._issued = {}

    def baseline(self):
        return {"source_revision": UPSTREAM_REVISION, "stage_sha256": STAGE26_SHA, "J": J, "L": L,
                "original_names": ORIGINALS, "hidden_names": (27, 30), "whole_menu_size": self.menu_size,
                "offers_within_cap": len(self._menu), "paying_aliases": sum(len(row["aliases"]) for row in self._menu),
                "nominee_order_sha256": stamp(self._menu), "cap": OFFER_CAP}

    def offers(self):
        return deepcopy(self._menu)

    def _nominee(self, row):
        rank = row["rank"]
        require(type(rank) is int and 1 <= rank <= len(self._menu) and self._menu[rank - 1] == row,
                "The nominated offer does not match the recorded order and aliases")
        return rank, tuple(row["knot"])

    def gate(self, row):
        rank, law = self._nominee(row)
        if rank not in self._issued:
            require(rank == len(self._issued) + 1, "Offers must be gated in increasing rank")
            self._issued[rank] = self._gate.check(law)
        return deepcopy(self._issued[rank])

    def verify_gate(self, row, receipt):
        _, law = self._nominee(row)
        return self._gate.verify(law, receipt)

    def funding(self, law):
        def current(omit):
            retained = [(i, knot) for i, knot in enumerate(self.stage) if i != omit]
            ways = aliases(law, all_donors(retained))
            return {"funded": bool(ways), "aliases": ways, "parent_sha256": stamp([knot for _, knot in retained])}

        return {"actual": current(None), "omit_J": current(56), "omit_L": current(57),
                "omit_starting": [{"index": i, **current(i)} for i in range(len(self.base))]}

    def score(self, row):
        """Score one already lawful branch. A loss is tested independently in each cut."""
        rank, law = self._nominee(row)
        require(self._issued.get(rank, {}).get("passes") is True, "The observation requires a passing actual gate")
        visible = tuple(row["visible"])
        require(set(visible) <= set(ORIGINALS), "The visible reading contains a grown distinction")
        post_stage = self.stage + (law,)
        with ExitStack() as stack:
            pre_projection = Projection(stack, self.stage)
            post_projection = Projection(stack, post_stage)
            before, after = pre_projection.table(visible), post_projection.table(visible)
            before_word = public_table(before, visible)
            after_word = public_table(after, visible)
            require(set(after_word["allowed"]) <= set(before_word["allowed"]), "The added law created a visible word")
            losses = [signs for signs in before_word["allowed"]
                      if after[signs] is None and signs < signs.translate(FLIP)]
            actual_law_words = {"before": public_table(pre_projection.table(law), law)["allowed"],
                                "after": public_table(post_projection.table(law), law)["allowed"]}
            require(actual_law_words["before"] == list(input_words(3))
                    and actual_law_words["after"] == list(input_words(3))[1:-1],
                    "The literal visible law does not agree with the eight-to-six actual gate")

            loss_records, finalists, nearest = [], [], {}
            stats = Counter()
            if losses:
                cut_projections = {
                    i: Projection(stack, post_stage[:i] + post_stage[i + 1:])
                    for i in (*range(32), 56, 57)
                }
            for signs in losses:
                other = signs.translate(FLIP)
                pair = (signs, other)
                remove_M = cut_record(pre_projection, visible, pair, law, "birth", 27, known=before)
                require(remove_M["both_restored"], "A newly lost word has no restoration on omitting the new law")
                earlier = {
                    "omit_J": cut_record(cut_projections[56], visible, pair, J, "birth", 25),
                    "omit_L": cut_record(cut_projections[57], visible, pair, L, "birth", 26),
                }
                starting = [cut_record(cut_projections[i], visible, pair, old, "start", i)
                            for i, old in enumerate(self.base)]
                old_releases = [record for record in earlier.values() if record["both_restored"]]
                lower_releases = [record for record in starting if record["both_restored"]]
                counts = (len(old_releases), len(lower_releases))
                outcome = ("earlier_and_starting" if all(counts) else "earlier_only" if counts[0]
                           else "starting_only" if counts[1] else "neither_earlier_nor_starting")
                lost = {
                    "word": signs, "complement": other, "cuts": {"omit_M": remove_M, **earlier},
                    "starting_cuts": starting, "outcome": outcome,
                    "earlier_births_restoring": [record["index"] for record in old_releases],
                    "starting_indices_restoring": [record["index"] for record in lower_releases],
                }
                loss_records.append(lost)
                stats[outcome] += 1
                stats["birth25_restored_pairs"] += int(earlier["omit_J"]["both_restored"])
                stats["birth26_restored_pairs"] += int(earlier["omit_L"]["both_restored"])
                stats["starting_restored_word_index_pairs"] += len(lower_releases)
                stats["lost_complementary_pairs"] += 1
                if outcome not in nearest or counts > nearest[outcome][0]:
                    nearest[outcome] = counts, lost
                for old in old_releases:
                    for lower in lower_releases:
                        b, i = old["index"], lower["index"]
                        finalists.append({
                            "arm_rank": rank, "rank": rank, "knot": law, "visible": list(visible),
                            "word": signs, "complement": other, "earlier_birth": b, "starting_index": i,
                            "earlier_knot": old["knot"], "starting_knot": lower["knot"],
                            "other_earlier_births_restoring": [k for k in lost["earlier_births_restoring"] if k != b],
                            "witnesses": {"omit_M": remove_M["witnesses"], "omit_earlier": old["witnesses"],
                                          "omit_starting": lower["witnesses"]},
                            "complete_stage_sha256": stamp(post_stage),
                        })
        verify_finalists(post_stage, visible, finalists)
        counts = {category: stats[category] for category in (
            "lost_complementary_pairs", "earlier_and_starting", "earlier_only", "starting_only",
            "neither_earlier_nor_starting", "birth25_restored_pairs", "birth26_restored_pairs",
            "starting_restored_word_index_pairs"
        )}
        return {
            "rank": rank, "knot": law, "visible": list(visible), "before": before_word, "after": after_word,
            "losses": loss_records, "finalists": finalists, "finalist_count": len(finalists),
            "counts": counts, "nearest": {kind: info[1] for kind, info in nearest.items()},
            "funding": self.funding(law), "actual_offer_words": actual_law_words,
            "parent_sha256": STAGE26_SHA, "complete_stage_sha256": stamp(post_stage),
        }


def cut_record(projection, axes, target, clause, origin, index, *, known=None):
    """Record both choices in one pure omission, with a full state for a release."""
    results = {signs: projection.read(axes, signs) if known is None else known[signs] for signs in target}
    present = [signs for signs, state in results.items() if state is not None]
    require(len(present) in (0, 2), "The single omission disagrees under complement")
    removed, = law_masks((clause,))
    require(all(not obeys(results[signs], (removed,)) for signs in present),
            "A restored word has a witness satisfying the law said to exclude it")
    return {"origin": origin, "index": index, "knot": clause, "restored_words": present,
            "both_restored": len(present) == 2, "witnesses": {signs: snapshot(results[signs], axes) for signs in present}}


def verify_finalists(post, axes, finalists):
    """Replay exclusions and all issued positive states using an independent solver."""
    if not finalists:
        return
    by_cut = defaultdict(dict)
    words = set()
    for finalist in finalists:
        words.update((finalist["word"], finalist["complement"]))
        for index, key in (
            (len(post) - 1, "omit_M"), (32 + finalist["earlier_birth"] - 1, "omit_earlier"),
            (finalist["starting_index"], "omit_starting"),
        ):
            by_cut[index].update(finalist["witnesses"][key])
    with Minisat22(bootstrap_with=clauses(post)) as solver:
        for signs in sorted(words):
            require(not solver.solve(assumptions=literals(axes, signs)), "Independent backend admits an intact lost word")
    for index, witnesses in by_cut.items():
        with Minisat22(bootstrap_with=clauses(post[:index] + post[index + 1:])) as solver:
            for signs, witness in witnesses.items():
                state = int(witness["actual_state_hex"], 16)
                require(word(state, axes) == signs and solver.solve(assumptions=literals(REAL, word(state, REAL))),
                        "The whole literal cut state does not replay")


def calibrate():
    """Replay the known predecessor and a planted positive without opening any real M."""
    source = Physical()
    t0 = perf_counter()
    require(gate_type()(source.stage[:-1]).verify(L, source.source_gate)["passes"],
            "The archived birth-26 gate failed replay")
    archived_gate_seconds = perf_counter() - t0
    older_axes = (0, 5, 10, 27)
    old_loss = ("0101", "1010")
    repeats = 35
    t0 = perf_counter()
    for _ in range(repeats):
        with ExitStack() as stack:
            before = Projection(stack, source.stage[:-1]).table(older_axes)
            after = Projection(stack, source.stage).table(older_axes)
            require(all(state is not None for state in before.values())
                    and tuple(signs for signs, state in after.items() if state is None) == old_loss,
                    "Wrong archived projection through the earlier two births")
            cut_J = Projection(stack, source.stage[:56] + source.stage[57:])
            require(cut_record(cut_J, older_axes, old_loss, J, "birth", 25)["both_restored"],
                    "The archived omission of J failed")
            require(all(not cut_record(Projection(stack, source.stage[:i] + source.stage[i + 1:]),
                                       older_axes, old_loss, law, "start", i)["both_restored"]
                        for i, law in enumerate(source.base)), "The archived bare two-birth restriction is not preserved")
    archived_panel_seconds = (perf_counter() - t0) / repeats

    # K forces 3=1, then (3,4,5) forces 4=0 and (0,4,30) forces
    # 30=1. The new M forces 27=1. With 5=1, J excludes the word.
    K = (1, 2, 3)
    R1, R2 = (3, 4, 5), (0, 4, 30)
    plant = (1, 2, 27)
    active = set().union(*((K, R1, R2, J, L, plant)))
    filler = tuple(law for law in combinations((i for i in REAL if i not in active), 3)
                   if len({i % 2 for i in law}) == 2)[:53]
    require(len(filler) == 53, "Synthetic background roster is incomplete")
    toy = Physical.__new__(Physical)
    toy.base = (K,) + filler[:31]
    toy.births = (R1, R2) + filler[31:] + (J, L)
    toy.stage = toy.base + toy.births
    toy._donors = all_donors(enumerate(toy.stage))
    row = {"rank": 1, "knot": list(plant), "aliases": aliases(plant, toy._donors), "visible": [0, 1, 2, 5, 10]}
    toy._menu = (row,)
    # Gate legality is deliberately out of scope for the planted semantic fixture.
    toy._issued = {1: {"passes": True}}
    planted = toy.score(row)
    matches = [item for item in planted["finalists"] if item["word"] == "00011"]
    require([(item["earlier_birth"], item["starting_index"]) for item in matches] == [(25, 0)]
            and matches[0]["complement"] == "11100" and not planted["funding"]["omit_starting"][0]["funded"],
            "The planted earlier-and-lower full-word release or its funding distinction failed")
    return {
        "source": source.baseline(), "archive_stage26_gate_replayed": True, "archive_lost_words": old_loss,
        "archive_lower_releases": 0, "archive_gate_replay_seconds": round(archived_gate_seconds, 6),
        "archive_seconds_per_complete_word_cut_panel": round(archived_panel_seconds, 6),
        "planted_lost_words": [matches[0]["word"], matches[0]["complement"]],
        "planted_earlier_birth": matches[0]["earlier_birth"], "planted_starting_index": matches[0]["starting_index"],
        "planted_starting_cut_keeps_payment": False, "new_real_offers_scored": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibrate", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(calibrate(), sort_keys=True))
