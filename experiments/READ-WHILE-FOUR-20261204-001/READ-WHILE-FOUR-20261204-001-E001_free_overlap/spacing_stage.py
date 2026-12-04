"""Reuse the exact spacing reader with a process-local cache of knot verdicts."""

from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
PREDECESSOR = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
SOURCE = ROOT / "experiments" / PREDECESSOR / (PREDECESSOR + "-E001_independent_start")


def _load(name, filename):
    spec = spec_from_file_location(name, SOURCE / filename)
    module = module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[name]
        raise
    return module


def _load_spacing():
    cover = _load("_read_while_four_predecessor_cover", "cover.py")
    # The predecessor uses an absolute sibling import. Give it its own
    # checked-in cover without replacing another producer's cover module.
    absent = object()
    previous = sys.modules.get("cover", absent)
    sys.modules["cover"] = cover
    try:
        return _load("_read_while_four_predecessor_spacing", "spacing.py")
    finally:
        if previous is absent:
            del sys.modules["cover"]
        else:
            sys.modules["cover"] = previous


_spacing = _load_spacing()
Stage = _spacing.Stage


@lru_cache(maxsize=512)
def _canonical(arity, mask):
    allowed = {format(i, f"0{arity}b") for i in range(1 << arity) if mask & (1 << i)}
    return tuple(_spacing.prior.canonical_check(allowed, arity).items())


class GeometryStage(Stage):
    """Only positive-certificate creation differs from the predecessor."""

    def bond_record(self, scope, allowed):
        arity = len(scope)
        if arity < 3:
            return super().bond_record(scope, dict(allowed))

        mask = 0
        erasure_masks = [0] * arity
        for word, index in allowed.items():
            if not 0 <= index < len(self.reader.states):
                raise ValueError("projection witness index is outside the current stage state bank")
            state = self.reader.states[index]
            projected = "".join("1" if state & (1 << name) else "0" for name in scope)
            if projected != word:
                raise ValueError("projection witness does not realize its recorded word")
            mask |= 1 << int(word, 2)
            for erased in range(arity):
                shadow = word[:erased] + word[erased + 1:]
                erasure_masks[erased] |= 1 << int(shadow, 2)

        canonical = dict(_canonical(arity, mask))
        full_erasure = (1 << (1 << (arity - 1))) - 1
        if canonical["loss_on_erasure"] != all(value == full_erasure for value in erasure_masks):
            raise ValueError("erasure masks disagree with the canonical knot check")
        return {
            "support": self.raw_support(scope),
            "allowed_mask": hex(mask),
            "allowed_words_to_state_index": dict(allowed),
            "erasure_masks": [hex(value) for value in erasure_masks],
            "canonical": canonical,
        }
