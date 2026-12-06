"""Exact old-A and named root-payer obstructions before upper spelling work."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22

from paid_native import input_certificate, search, write_output
from readout import cnf, original_projection_obstruction
from role_menu import load_case


def literal(name, value):
    return (name + 1) * (2 * value - 1)


class OriginalChecks:
    def __init__(self, base):
        self.base = base
        n = max(v for row in base for v in row) + 1
        self.guards = tuple(range(n + 1, n + len(base) + 1))
        self.guarded = tuple((-self.guards[i], *clause) for i, knot in enumerate(base) for clause in cnf((knot,)))
        self.root_donors = {
            pair: tuple(i for i, knot in enumerate(base) if set(pair) < set(knot))
            for pair in search.holds(base)
        }
        self.proper = lru_cache(maxsize=2048)(self._projection)
        self.archived_a = lru_cache(maxsize=2048)(self._literal_a)

    def _projection(self, axes):
        return original_projection_obstruction(self.base, axes)

    def _literal_a(self, source):
        axes = tuple(v for v, _ in source.old_pins)
        for forgotten in axes:
            proper = tuple(v for v in axes if v != forgotten)
            witness = self.proper(proper)
            if witness:
                return {"reason": "old_A_proper_projection_blocked_in_lower", "old_axes": axes,
                        "forgotten": forgotten, "certificate": witness}
        anchors = tuple(literal(v, bit) for v, bit in source.old_pins)
        measured_sign = 1 - source.held_sign
        hidden = tuple(sorted({feed.hidden for leaf in source.leaves for feed in leaf.feeds}))
        needs_opposite_hidden = tuple(literal(v, 1 - measured_sign) for v in hidden)
        with Minisat22(bootstrap_with=self.guarded) as old:
            if not old.solve(assumptions=[*self.guards, *anchors]):
                return {"reason": "old_A_intact_signed_word_already_missing", "old_pins": source.old_pins}
        with Minisat22(bootstrap_with=[*self.guarded, needs_opposite_hidden]) as release:
            for cut in source.cuts:
                fixed = [*self.guards[:cut], -self.guards[cut], *self.guards[cut + 1 :], *anchors]
                gone = self.base[cut]
                if not any(release.solve(assumptions=fixed + [literal(v, bit) for v in gone]) for bit in (0, 1)):
                    return {"reason": "old_A_literal_return_impossible_in_every_spelling", "old_pins": source.old_pins,
                            "lower_index": cut, "lower_knot": gone, "required_hidden_opposition": hidden,
                            "hidden_opposite_to": measured_sign, "both_uniform_signs_unsatisfiable": True}
        return None

    def check(self, sources):
        cuts = sources[0].cuts + sources[1].cuts
        for side, source in enumerate(sources):
            for leaf in source.leaves:
                for feed in leaf.feeds:
                    donors = self.root_donors[feed.pair]
                    if len(donors) == 1 and donors[0] in cuts:
                        omit = donors[0]
                        return {"reason": "root_pair_cannot_be_paid_under_this_cut", "side": side,
                                "lower_index": omit, "lower_knot": self.base[omit], "actual_root_payer": feed.pair}
            if source.family == "A":
                obstruction = self.archived_a(source)
                if obstruction:
                    return obstruction | {"side": side}
        return None


def load_index(path, expected_sha256):
    blob = path.read_bytes()
    search.require(search.sha(blob) == expected_sha256, "The issued screening index changed.")
    return json.loads(gzip.decompress(blob))


def measure(index_path, expected_sha256):
    begin = perf_counter()
    index = load_index(index_path, expected_sha256)
    boards = {}
    counts = defaultdict(Counter)
    rows = {}
    for name, row in sorted(index["by_file"].items()):
        path = index_path.parent / name
        if row["stage"] == "older_A_word_blocks":
            rows[name] = row | {"original_index_stage": row["stage"]}
            continue
        document, _ = input_certificate(path, row["sha256"])
        candidate = document["passing_candidates"][0]
        if document["roster_id"] == "stream-2-thinned" and candidate["earlier_hidden_names_intersection"]:
            counts[document["roster_id"]]["separate_zero_step_paid_lane"] += 1
            rows[name] = {"sha256": row["sha256"], "original_index_stage": row["stage"],
                          "stage": "separate_zero_step_paid_lane", "rank": candidate["rank"],
                          "family": candidate["family"], "roster": document["roster_id"],
                          "case_id": candidate["case_id"]}
            continue
        width, base, _ = search.enrollment(document)
        sources, _, _ = load_case(candidate, width, base)
        key = document["base_sha256"]
        if key not in boards:
            boards[key] = OriginalChecks(base)
        obstruction = boards[key].check(sources)
        status = obstruction["reason"] if obstruction else "ready_for_upper_spelling"
        counts[document["roster_id"]][status] += 1
        rows[name] = {"sha256": row["sha256"], "original_index_stage": row["stage"],
                      "stage": status, "rank": candidate["rank"], "family": candidate["family"],
                      "roster": document["roster_id"], "case_id": candidate["case_id"],
                      "certificate": obstruction}
    return {"input_index": str(index_path), "input_index_sha256": expected_sha256,
            "files": len(rows), "additional_scope": "exact necessary earlier A checks and lower-held root payer",
            "counts_only_among_prior_survivors": counts, "by_file": rows, "elapsed_seconds": perf_counter() - begin}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--index-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = measure(args.index, args.index_sha256)
    digest = write_output(args.output, result)
    print(json.dumps({"files": result["files"], "counts": result["counts_only_among_prior_survivors"],
                      "elapsed_seconds": result["elapsed_seconds"], "sha256": digest}))
