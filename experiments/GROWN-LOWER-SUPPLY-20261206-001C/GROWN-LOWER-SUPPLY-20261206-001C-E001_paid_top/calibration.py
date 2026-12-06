"""Replay only the archived two-copy positive and tiny lower-projection controls."""

from hashlib import sha256
import json
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from paid_top import PRIOR, controls
from check import fixture
from readout import original_projection_obstruction, parent_raw, top_raw
from role_menu import Feed, Leaf, Source, enrollment, load_case, parent_menu, top_menu
from verify_top import verify


def local_source(mapping, index):
    pins = tuple(sorted((mapping[n], bit) for n, bit in ((0, 0), (2, 0), (3, 1), (5, 1), (7, 1), (11, 0))))
    leaves = tuple(Leaf(tuple(mapping[i] for i in public), "00", tuple(Feed(mapping[m], mapping[h], d + 31 * index) for m, h, d in row))
                   for public, row in (((0, 11), ((3, 21, 5), (7, 19, 10))), ((2, 11), ((5, 22, 3), (7, 18, 9)))))
    return Source("C", f"archived-C-{index}", None, pins, pins, leaves)


def as_screen_parent(source):
    return {"family": source.family, "parent_id": source.parent_id, "replaced_original": None,
            "original_pins": source.pins, "old_original_pins": source.old_pins, "output_value_at_canonical_signed_pins": source.held_sign,
            "first_joins": tuple({"public": leaf.public, "word": leaf.word,
                                  "feeds": tuple({"measured": f.measured, "hidden": f.hidden, "lower_index": f.lower_index} for f in leaf.feeds)}
                                 for leaf in source.leaves)}


def run_calibration():
    base, prior_tape, _, _, _, _, maps = fixture()
    archived_path = PRIOR / "two_copies.json"
    old = json.loads(archived_path.read_bytes())
    bindings = {"path": str(archived_path), "sha256": sha256(archived_path.read_bytes()).hexdigest()}
    left, right = tuple(local_source(mapping, side) for side, mapping in enumerate(maps))
    n, mask = 53, (1 << 53) - 1
    pins = dict(left.pins) | dict(right.pins)
    first = int(old["signed"][0]["fixed_original"], 16)
    cut_witnesses = []
    for index in left.cuts + right.cuts:
        for key in (key for key in old["signed"][0]["repairs"] if key == f"lower_{index}"):
            witness, = old["signed"][0]["repairs"][key].values()
            value = int(witness, 16) & mask
            cut_witnesses.append({"lower_index": index, "states_hex": (hex(value), hex(mask ^ value))})
    record = {"rank": 1, "case_id": "archived_copies", "family": "CC", "shared_public": (11, 0), "signed_original_pins": tuple(sorted(pins.items())),
              "relative_sign": 1, "signed_output_values": [[0, 0], [1, 1]], "complete_originals_hex": (hex(first), hex(first ^ mask)),
              "cut_originals_hex": cut_witnesses, "parents": tuple(map(as_screen_parent, (left, right)))}
    base_hash = sha256(json.dumps(base, separators=(",", ":")).encode()).hexdigest()
    screen = {"n": n, "base": base, "base_sha256": base_hash, "passing_candidates": (record,)}
    width, enrolled, (passed,) = enrollment(screen)
    admitted, signed, _ = load_case(passed, width, enrolled)
    assert admitted == (left, right) and signed == pins
    before = perf_counter()
    left_branch, right_branch = tuple(next(parent_menu(base, source, n)) for source in admitted)
    assert left_branch.moves == prior_tape[:10]
    sampled_parent = parent_raw(n, base, left_branch)
    parent_raw_seconds = perf_counter() - before
    assert sampled_parent["passes"]
    before = perf_counter()
    parent = controls(n, base, left_branch.moves, left_branch.axes, sampled_parent["signs"], sampled_parent["interventions"], preferred=((4, 12),))
    parent_seconds = perf_counter() - before
    assert parent["passes"]
    top = next(r for r in top_menu(n, base, (left_branch, right_branch), signed, left.held_sign) if r["tape"] == prior_tape)
    assert original_projection_obstruction(base, tuple(sorted(signed))) is None
    before = perf_counter()
    exact = top_raw(n, base, top, (11, 0))
    signed_seconds = perf_counter() - before
    assert exact["passes"] and exact["width_above_both_parent_readings"] and exact["measured_grown_same_original"]
    before = perf_counter()
    paid = controls(n, base, prior_tape, top["axes"], exact["signs"], exact["interventions"], preferred=((4, 12),))
    paid_seconds = perf_counter() - before
    assert paid["passes"]
    before = perf_counter()
    independent = verify(n, base, top, exact)
    verify_seconds = perf_counter() - before
    assert independent["passes"]
    synthetic = original_projection_obstruction(((0, 1, 3), (0, 1, 4), (2, 3, 4)), (0, 1, 2))
    assert synthetic and synthetic["missing"] == "001" and synthetic["method"] == "whole_original_projection_sat"
    tiny = original_projection_obstruction(base, base[0])
    assert tiny and tiny["method"] == "contained_original_knot" and tiny["missing"] == "000"
    def counts(check):
        return {name: len(check[name]) for name in ("final_forks", "earlier_forks", "nested_forks")}
    return {"prior_closed_inputs": bindings, "calibration_only": True, "new_growth_draws": 0, "new_physical_chronologies": 0,
            "original_width": n, "parent": counts(parent), "top": counts(paid), "signed_table": exact["table"], "independent": independent,
            "synthetic_original_projection_refusal": synthetic, "written_original_projection_refusal": tiny,
            "parent_raw_seconds": parent_raw_seconds, "parent_paid_seconds": parent_seconds, "top_raw_seconds": signed_seconds,
            "top_paid_seconds": paid_seconds, "independent_seconds": verify_seconds, "peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss}


if __name__ == "__main__":
    print(json.dumps(run_calibration(), indent=2))
