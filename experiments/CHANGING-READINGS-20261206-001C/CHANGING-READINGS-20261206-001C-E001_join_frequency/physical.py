"""One ordinary held-pair upper tape, independent of any reading observer."""

from functools import cache
from hashlib import sha256
from random import Random
from subprocess import check_output
import sys

from frame_audit import ROOT, digest, require


CODE = "302855e22f2bd07fb4302f42680576de656d3e0d"
PHYSICAL = "experiments/WEIGHTED-PASSING-20261205-001A/WEIGHTED-PASSING-20261205-001A-E001_sampling"


@cache
def inherited_gate():
    """Bind the same native writer and whole-stage gate used by the released growth law."""
    source = f"{PHYSICAL}/stages.py"
    blob = check_output(["git", "show", f"{CODE}:{source}"], cwd=ROOT)
    require((ROOT / source).read_bytes() == blob, "The declared archived physical writer changed")
    location = str(ROOT / PHYSICAL)
    sys.path.insert(0, location)
    try:
        import stages
        physical_reader, _, native = stages.predecessors()
        require(str(stages.__file__) == str(ROOT / source), "A different installed module shadowed the sealed native writer")
        return native.Held, physical_reader.logic.gate_book, stages.Participant._physical_write, sha256(blob).hexdigest()
    finally:
        sys.path.remove(location)


class NativeStage:
    """Expose only the physical state needed by the registered gate."""

    def __init__(self, lower):
        held, bank, test, pointer = inherited_gate()
        self.base = tuple(map(tuple, lower))
        require({v for law in self.base for v in law} == set(range(27)), "The initial roster is not the fixed 27-name lower")
        self._physical = held(self.base)
        self._gate_book = bank()
        self._test = test
        self.adapter_sha256 = pointer
        require(self._gate_book.check(self.base)["passes"], "The ordinary frame includes an illegal lower stage")
        self.raw, self.accepted = [], []

    @property
    def width(self):
        return self._physical.n

    @property
    def pairs(self):
        return self._physical.pairs

    def offer(self, payer, third):
        pair = tuple(payer)
        require(pair in self._physical.fans and 0 <= third <= self.width, "A raw offer is outside the current held pairs and third support")
        knot = tuple(sorted((*pair, third)))
        position, birth = len(self.raw) + 1, len(self.accepted) + 1
        if third in pair or knot in self._physical.have:
            verdict, reason = "repeat", None
        else:
            previous = tuple(self._physical.knots)
            passed, reason = self._test(self, knot, third)
            verdict = "accepted" if passed else "rejected"
            if passed:
                payers = [i for i, law in enumerate(previous) if pair[0] in law and pair[1] in law]
                require(payers, "An accepted spelling lacked its actual paying pair")
                self.accepted.append({"raw_draw": position, "birth": birth, "held_pair": list(pair), "third": third,
                                      "knot": list(knot), "verdict": verdict, "gate_reason": reason,
                                      "payer_roster_indices": payers, "stage_sha256": digest(tuple(self._physical.knots))})
        event = [position, birth, list(pair), third, list(knot), verdict, reason]
        self.raw.append(event)
        return event


def ordinary_tape(lower, seed, accepted_cap, raw_cap):
    """Draw the entire fixed horizon before invoking any outcome classifier."""
    state = NativeStage(lower)
    require(type(seed) is int and 0 <= seed < 2 ** 128 and accepted_cap > 0 and raw_cap >= accepted_cap, "The upper draw scope is invalid")
    generator = Random(seed)
    for _ in range(raw_cap):
        pair = state.pairs[generator.randrange(len(state.pairs))]
        third = generator.randrange(state.width) if generator.randrange(10) < 9 else state.width
        state.offer(pair, third)
        if len(state.accepted) == accepted_cap:
            break
    clock = "accepted_cap" if len(state.accepted) == accepted_cap else "raw_cap"
    require(len(state.raw) == raw_cap or len(state.accepted) == accepted_cap, "The native frame stopped before either fixed horizon")
    return {"seed": seed, "native_law": {"payer": "uniform_distinct_held_pairs", "old": [9, 10], "fresh": [1, 10]},
            "physical_authority": {"seal": CODE, "stages_sha256": state.adapter_sha256},
            "accepted_cap": accepted_cap, "raw_cap": raw_cap, "terminal_clock": clock,
            "base_sha256": digest(state.base), "raw_count": len(state.raw), "accepted_count": len(state.accepted),
            "raw_sha256": digest(state.raw), "accepted_sha256": digest(state.accepted), "raw": state.raw, "accepted_events": state.accepted,
            "terminal_real_stage_sha256": digest(tuple(state._physical.knots)), "rng_cursor_sha256": digest(generator.getstate())}
