"""Replay the intact birth-99 holder and its two other names on fixed inputs."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import islice, product
import json
from pathlib import Path

from pysat.solvers import Glucose4


ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / "artifacts/DIRECT-DEEP-REUSE-20261205-001/DIRECT-DEEP-REUSE-20261205-001-E001_direct"
SEAL = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
FILES = {"donors/group-6.json": "f488b876c23becceb52207185a81ca7a434cd327904b896227c4aff574e4b243",
         "later/group-6.json": "90f277d172dc3993284f0ce2247369e84f25e35b7bc67e66451d17d630938ef1"}
STAGES = {"before": "57ee89c58f935bcd33d7d04bbf05dac7aecfc2938528031673aba79c2c98f8ed",
          "after": "b6ff40d5f36fb2c623f2c02592beac011d4b8c4a999ee0b6cdbb001df18ac7c3"}
BIRTH = 99
AXES = (0, 1, 45, 10)
N = (11, 42, 45)
HOLDER = 45
SIGNS = (("0111", "0101"), ("1000", "1010"))
REAL = tuple(range(27))
INPUT_MASK = (1 << len(REAL)) - 1
FLIP = str.maketrans("01", "10")


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def _stamp(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode("ascii")).hexdigest()


def _word(state, axes):
    return "".join(str(state >> v & 1) for v in axes)


def _pins(axes, word):
    return [v + 1 if sign == "1" else -v - 1 for v, sign in zip(axes, word, strict=True)]


def _mask(law):
    return sum(1 << name for name in law)


def _fits(state, masks):
    return all(state & mask not in (0, mask) for mask in masks)


def _clauses(stage):
    return [[sign * (v + 1) for v in knot] for knot in stage for sign in (1, -1)]


def _state(solver, pins, masks, width):
    if not solver.solve(assumptions=pins):
        return None
    model = solver.get_model()
    _require({abs(lit) for lit in model} == set(range(1, width + 1)), "SAT witness omits a physical name")
    state = sum(1 << (lit - 1) for lit in model if lit > 0)
    _require(_fits(state, masks) and all((state >> (abs(lit) - 1) & 1) == (lit > 0) for lit in pins),
             "SAT witness fails literal replay")
    return state


def _support(clauses, masks, reading, width):
    result = set()
    pins = _pins(AXES, reading)
    with Glucose4(bootstrap_with=clauses) as solver:
        while (state := _state(solver, pins, masks, width)) is not None:
            original = state & INPUT_MASK
            _require(original not in result, "projected blocking repeated an original input")
            result.add(original)
            solver.add_clause([-lit for lit in _pins(REAL, _word(original, REAL))])
    return sorted(result)


def _panel(solver, pins, masks, width):
    result = {}
    for bits in product("01", repeat=3):
        word = "".join(bits)
        state = _state(solver, pins + _pins(N, word), masks, width)
        if state is not None:
            result[word] = state
    return result


def _example(a, b):
    _require((a ^ b) & INPUT_MASK == 0, "example changes an original input")
    difference = a ^ b
    return {"original_input_hex": hex(a & INPUT_MASK), "before_state_hex": hex(a), "after_state_hex": hex(b),
            "before_N_word": _word(a, N), "after_N_word": _word(b, N),
            "changed_names": [i for i in range(difference.bit_length()) if difference >> i & 1]}


def check(base, births):
    """Check the one sealed reading and consume only the prefix through 99."""
    base, births = tuple(map(tuple, base)), tuple(map(tuple, islice(births, BIRTH)))
    before, after = base + births[:-1], base + births
    _require(len(base) == 30 and len(births) == BIRTH and births[-1] == N
             and (_stamp(before), _stamp(after)) == (STAGES["before"], STAGES["after"]),
             "different ordered group-6 prefix")
    width = max(map(max, before)) + 1
    _require({v for k in before for v in k} == set(range(width)) and max(N) < width, "wrong physical width")
    incident = [(i + 1, k) for i, k in enumerate(births[:-1]) if HOLDER in k]
    _require(not any(HOLDER in k for k in base), "holder appears in the donor")
    before_clauses, after_clauses = _clauses(before), _clauses(after)
    prior_masks, later_masks = list(map(_mask, before)), list(map(_mask, after))
    flip = 1 << HOLDER
    flipped_clauses = [[-lit if abs(lit) == HOLDER + 1 else lit for lit in clause] for clause in after_clauses]
    reports, indexed = {}, {}

    with (Glucose4(bootstrap_with=before_clauses) as pre, Glucose4(bootstrap_with=after_clauses) as post,
          Glucose4(bootstrap_with=before_clauses + flipped_clauses) as solo):
        for lost, sibling in SIGNS:
            initials = _support(before_clauses, prior_masks, lost, width)
            _require(len(initials) == 34 and _state(post, _pins(AXES, lost), later_masks, width) is None,
                     "the sealed lost word or original count differs")
            panels, hist, first_solo, first_blocked = [], Counter(), None, None
            losing_sign = lost[AXES.index(HOLDER)]
            opposite = losing_sign.translate(FLIP)
            example = None
            for original in initials:
                origins = _pins(REAL, _word(original, REAL))
                before_units, after_units = origins + _pins(AXES, lost), origins + _pins(AXES, sibling)
                pre_words = _panel(pre, before_units, prior_masks, width)
                post_words = _panel(post, after_units, later_masks, width)
                _require(list(pre_words) == [losing_sign * 3] and post_words, "a signed before/after panel differs")
                direct = _state(solo, before_units, prior_masks, width)
                if direct is not None:
                    _require(_fits(direct ^ flip, later_masks) and _word(direct ^ flip, AXES) == sibling,
                             "solo flip fails literal replay")
                    if first_solo is None:
                        first_solo = _example(direct, direct ^ flip)
                blocks = []
                for birth, law in incident:
                    mates = tuple(v for v in law if v != HOLDER)
                    bad = _state(pre, before_units + _pins(mates, opposite * 2), prior_masks, width)
                    if bad is not None:
                        blocks.append(birth)
                        _require(not _fits(bad ^ flip, later_masks), "a blocked holder flip passes the old knot")
                        if first_blocked is None:
                            first_blocked = {**_example(bad, next(iter(post_words.values()))),
                                             "blocking_birth": birth, "blocking_knot": list(law),
                                             "blocking_word_before": _word(bad, law),
                                             "blocking_word_after_solo": _word(bad ^ flip, law)}
                _require(direct is not None or blocks, "a surviving input has neither a solo nor a blocker")
                if example is None:
                    example = _example(next(iter(pre_words.values())), next(iter(post_words.values())))
                after_42 = sorted({word[1] for word in post_words})
                hist["".join(after_42)] += 1
                panels.append({"original_input_hex": hex(original), "before_losing_N_words": list(pre_words),
                               "after_sibling_N_words": list(post_words), "possible_solo_flip": direct is not None,
                               "blocking_births": blocks, "all_losing_states_solo_flip": not blocks})
            indexed[lost] = {int(row["original_input_hex"], 16): row for row in panels}
            reports[lost] = {"sibling": sibling, "supporting_originals": len(panels), "original_sha256": _stamp(initials),
                             "sibling_42_value_counts": dict(sorted(hist.items())),
                             "sibling_both_partners_fixed_count": hist["0"] + hist["1"],
                             "sibling_42_fixed_to_its_losing_value_count": hist[losing_sign],
                             "originals_with_a_solo_flip": sum(row["possible_solo_flip"] for row in panels),
                             "originals_with_every_losing_state_solo": sum(row["all_losing_states_solo_flip"] for row in panels),
                             "originals_with_a_blocked_full_state": sum(bool(row["blocking_births"]) for row in panels),
                             "panels": panels, "example": example, "first_solo_example": first_solo,
                             "first_blocked_example": first_blocked}

    a, b = (indexed[sign] for sign, _ in SIGNS)
    _require({u ^ INPUT_MASK for u in a} == set(b), "the signed original sets are not complements")
    for u, r in a.items():
        s = b[u ^ INPUT_MASK]
        _require(all(sorted(w.translate(FLIP) for w in r[name]) == s[name]
                     for name in ("before_losing_N_words", "after_sibling_N_words"))
                 and all(r[name] == s[name] for name in ("possible_solo_flip", "blocking_births", "all_losing_states_solo_flip")),
                 "signed port or solo-flip measurements differ under complementation")
    return {"scope": "intact_only", "seal": SEAL, "group": 6, "birth": BIRTH, "axes": list(AXES),
            "N_axes": list(N), "holder": HOLDER, "stage_sha256": STAGES, "physical_width": width,
            "older_holder_knots": [{"birth": i, "knot": list(k)} for i, k in incident],
            "signed_panels_are_complementary": True, "readouts": reports}


def _archive(name):
    raw = (ARCHIVE / name).read_bytes()
    _require(sha256(raw).hexdigest() == FILES[name], "sealed input file changed")
    return json.loads(raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="save the compact deterministic receipt")
    args = parser.parse_args()
    result = check(_archive("donors/group-6.json")["base"], _archive("later/group-6.json")["births"])
    result["source_sha256"] = FILES
    encoded = json.dumps(result, separators=(",", ":"), sort_keys=True) + "\n"
    if args.write:
        path = Path(__file__).with_name("ports.json")
        if path.exists():
            _require(path.read_text() == encoded, "an existing port receipt differs")
        else:
            with path.open("x") as output:
                output.write(encoded)
    print(json.dumps({word: {k: v for k, v in row.items() if k != "panels"}
                      for word, row in result["readouts"].items()}, indent=2))
