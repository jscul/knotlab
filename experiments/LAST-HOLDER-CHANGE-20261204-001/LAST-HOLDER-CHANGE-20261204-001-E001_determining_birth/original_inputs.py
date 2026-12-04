"""Account for each original input before and after the new knot on 55, 60 and 74."""

from collections import Counter
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "inputs"
OLD = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
SOURCE = ROOT / "artifacts" / OLD / (OLD + "-E001_independent_start") / "growth/selection.json"
EXPECTED = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
DIRECT = ROOT / "research" / OLD / "independent/short_bond_audit.py"
HOLDER = 27
ADDED = (55, 60, 74)
ORIGINALS = list(range(27))
ALL_NAMES_MASK = (1 << len(ORIGINALS)) - 1
MIXED = 0b01111110


def rosters():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != EXPECTED:
        raise ValueError("the archived history differs")
    history = json.loads(raw)
    births, initial = history["births"], history["base"]
    if history["case"] != "h0009" or tuple(births[363]) != ADDED or history["holder"] != HOLDER:
        raise ValueError("unexpected history or determining birth")
    return initial, initial + births[:363]


def clauses_for(laws):
    clauses = []
    for knot in laws:
        clause = [v + 1 for v in knot]
        clauses.extend((clause, [-v for v in clause]))
    return clauses


def symmetry_half(initial):
    spec = spec_from_file_location("original_word_enumerator", DIRECT)
    direct = module_from_spec(spec)
    spec.loader.exec_module(direct)
    names, words = direct.enumerate_states(initial, holder=0)
    if names != ORIGINALS or len(words) != len(set(words)) or any(w & 1 for w in words):
        raise ValueError("the complementary half does not use the original input roster")
    return sorted(words)


def two_signs(masks, permitted):
    return sum(1 << sign for sign, mask in enumerate(masks) if mask & permitted)


def complement_table(mask):
    return sum(1 << (7 - word) for word in range(8) if mask & (1 << word))


def compute(initial, old, holder, added, out, source_sha):
    half = symmetry_half(initial)
    boundary_pins = [[v + 1 if bit else -(v + 1) for v, bit in zip(added, word, strict=True)]
                     for word in product((0, 1), repeat=3)]
    sat_knots = clauses_for(old)
    extra = clauses_for([added])
    before_after = Counter()
    controls = {"forbid_000_only": Counter(), "forbid_111_only": Counter()}
    ambiguous_shapes = Counter()
    boundary_pairs = set()
    rows = []
    width = max(v for knot in old for v in knot) + 1
    gates = (width + 1, width + 2)
    with Minisat22(bootstrap_with=sat_knots) as pre, Minisat22(bootstrap_with=sat_knots) as actual:
        for g, clause in zip(gates, extra, strict=True):
            actual.add_clause([-g, *clause])
        for raw in half:
            pins = [v + 1 if raw & (1 << v) else -(v + 1) for v in ORIGINALS]
            masks = []
            for sign in (0, 1):
                with_holder = pins + [holder + 1 if sign else -(holder + 1)]
                if not pre.solve(assumptions=with_holder):
                    masks.append(0)
                    continue
                mask = sum(1 << word for word, test in enumerate(boundary_pins)
                           if pre.solve(assumptions=with_holder + test))
                if not mask:
                    raise ValueError("a feasible holder sign has no realizable boundary word")
                for permitted, enabled in ((0xfe, (gates[0], -gates[1])), (0x7f, (-gates[0], gates[1])),
                                           (MIXED, gates)):
                    if actual.solve(assumptions=[*with_holder, *enabled]) != bool(mask & permitted):
                        raise ValueError("an independent literal-clause query disagrees with filtering the boundary words")
                masks.append(mask)
            for word, pair in ((raw, masks), (raw ^ ALL_NAMES_MASK, [complement_table(masks[1]), complement_table(masks[0])])):
                before, after = two_signs(pair, 255), two_signs(pair, MIXED)
                before_after[before, after] += 1
                controls["forbid_000_only"][before, two_signs(pair, 0xfe)] += 1
                controls["forbid_111_only"][before, two_signs(pair, 0x7f)] += 1
                if before:
                    rows.append((word, *pair))
                if before == 3:
                    ambiguous_shapes[tuple(pair)] += 1
                    boundary_pairs.update((i, j) for i in range(8) if pair[0] & (1 << i)
                                          for j in range(8) if pair[1] & (1 << j))
    if len(half) * 2 != sum(before_after.values()):
        raise ValueError("unaccounted original input word")
    out.mkdir(exist_ok=True, parents=True)
    encoded = json.dumps(sorted(rows), separators=(",", ":")).encode()
    (out / "words.json.gz").write_bytes(gzip.compress(encoded, mtime=0))
    def counts(counter):
        return [{"old_holder_mask": i, "new_holder_mask": j, "original_words": n}
                for (i, j), n in sorted(counter.items())]

    summary = {
        "selection_sha256": source_sha, "holder": holder, "added": added,
        "originals": ORIGINALS, "all_original_words_count": 1 << len(ORIGINALS),
        "starting_layer_words": 2 * len(half), "before_words": len(rows),
        "after_words": sum(n for (i, j), n in before_after.items() if j),
        "before_ambiguous": sum(n for (i, j), n in before_after.items() if i == 3),
        "after_ambiguous": sum(n for (i, j), n in before_after.items() if j == 3),
        "resolved_ambiguous": sum(n for (i, j), n in before_after.items() if i == 3 and j in (1, 2)),
        "discarded_ambiguous": before_after[3, 0], "discarded_formerly_unique": before_after[1, 0] + before_after[2, 0],
        "before_after": counts(before_after), "one_clause_controls": {k: counts(v) for k, v in controls.items()},
        "boundary_word_pairs": sorted(boundary_pairs), "boundary_word_pair_count": len(boundary_pairs),
        "ambiguous_word_classes": [{"holder0_triple_mask": a, "holder1_triple_mask": b, "original_words": n}
                                   for (a, b), n in sorted(ambiguous_shapes.items())],
        "listed_words": "All old-reachable original inputs. Each row gives the input as a raw bit mask (name 0 is least significant), then the masks of possible triple words for holder 0 and holder 1. The triple is read in order 55,60,74 with 55 most significant. Zero mask means no completion. Holder mask values 1, 2, 3 mean only 0, only 1, or both.",
        "words_uncompressed_sha256": sha256(encoded).hexdigest(),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k in ("starting_layer_words", "before_words", "after_words", "before_ambiguous", "after_ambiguous", "resolved_ambiguous", "discarded_ambiguous", "discarded_formerly_unique", "boundary_word_pair_count", "before_after")}, indent=2))


if __name__ == "__main__":
    compute(*rosters(), HOLDER, ADDED, OUT, EXPECTED)
