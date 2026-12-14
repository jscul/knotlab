"""Search whole-family continuations for new marked types at widths 20, 22 and 24."""

import argparse
from collections import Counter
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parents[1] / "OFFERED-RETURNS-20261214-001/roster"
SPEC = spec_from_file_location("previous_fresh_census_for_reached", PRIOR / "fresh.py")
FRESH = module_from_spec(SPEC)
SPEC.loader.exec_module(FRESH)
C = FRESH.C
TARGETS = frozenset((20, 22, 24))


def baseline():
    return FRESH.reload_candidates(json.loads((PRIOR/"results.json").read_text()))


def step_factors(part, row):
    after = part.advance(row)
    assert after is not None
    children = C.split(after)
    loss = C.birth_loss(part, row, children) if len(children) > 1 else ()
    return children, loss


def replay_omissions(omissions, row, losses, tested=False):
    continued, restored, outcomes = [], [], []
    for cause, before in omissions:
        missing = set(row.pair) - before.names
        if missing:
            if tested:
                outcomes.append({"source": cause, "results": "unavailable", "names": sorted(missing)})
            continue
        after = before.advance(row)
        if after is None:
            if tested:
                outcomes.append({"source": cause, "results": "refused"})
            continue
        continued.append((cause, after))
        # The same named surviving meeting must have been available before and after.
        matches = tuple(w for w in losses if before.offers(w) and after.offers(w))
        if matches:
            restored.append((cause, len(matches), matches[0]))
        if tested:
            outcomes.append({"source": cause, "results": "legal", "restored": len(matches)})
    return tuple(continued), tuple(restored), outcomes


def factor_sizes(parts):
    return sorted(len(p.names) for p in parts)


def full_comparison(root, suffix):
    """Recover all source-35 comparisons on one named physical prefix."""
    parts = root.children
    omitted = ((0, root.acting),)
    for index, row in enumerate(suffix, 1):
        acting, children, continued, restored = FRESH.successor(parts, omitted, row)
        if restored:
            continued.append((index, C.joined(parts)))
        parts = tuple(p for p in parts if p is not acting)+children
        omitted = tuple(continued)
    return acting, children, restored, parts


class Search:
    def __init__(self, catalogue, rank, name_start, rank_start=5, focus=None, first_pair=None, progress=False):
        self.catalogue = catalogue
        self.rank = rank
        self.name_start = name_start
        self.rank_start = rank_start
        self.focus = focus
        self.first_pair = first_pair
        self.progress = progress
        self.statistics = [Counter() for _ in range(rank + 1)]
        self.distribution = [dict() for _ in range(rank + 1)]
        self.representatives = {}

    def run(self, source, history=()):
        root_groups = C.safe_groups(source.acting, source.paid)
        self.visit(source.children, ((0, source.acting),), root_groups, (),
                   history, Fraction(1), 1, self.focus)
        return {"statistics": self.statistics, "target_widths": self.distribution,
                "reached_occurrences": self.representatives}

    def visit(self, parts, omissions, groups, tail, history, weight, tapes, focus):
        level = len(tail)
        row_number = level+1
        stats = self.statistics[level]
        stats["visited_prefixes"] += 1
        stats["named_prefixes"] += tapes
        stats["prefix_probability"] += weight
        if level == self.rank:
            return
        if not omissions:
            stats["no_live_cause_prefixes"] += 1
            stats["no_live_cause_probability"] += weight
            return
        if max(len(p.names) for p in parts) + 4*(self.rank-row_number) < min(TARGETS):
            stats["too_small_prefixes"] += 1
            stats["too_small_probability"] += weight
            return
        name = self.name_start + 6*level
        total = sum(len(p.names) for p in parts)
        at_end = row_number == self.rank
        for part in parts:
            width = len(part.names)
            if focus is not None and not part.names <= focus:
                stats["exterior_allocation_probability"] += weight*Fraction(width,total)
                continue
            record = row_number >= self.rank_start and width in TARGETS
            if at_end and not record:
                stats["terminal_other_width_probability"] += weight*Fraction(width,total)
                continue
            siblings = tuple(p for p in parts if p is not part)
            probability_per_pair = Fraction(2, total*(width-1))
            for pair, count in C.orbits(part, groups):
                if level == 0 and self.first_pair is not None and pair != self.first_pair:
                    continue
                next_weight = weight*count*probability_per_pair
                row = C.R.step(f"family {len(history)+row_number}", pair, name)
                children, loss = step_factors(part, row)
                if record:
                    target = self.distribution[row_number].setdefault(width, Counter())
                    target["payments"] += next_weight
                    target["named_payments"] += tapes*count
                    if loss:
                        target["actual_losses"] += next_weight
                if at_end and not loss:
                    self.statistics[row_number]["tested_final_pairs"] += 1
                    self.statistics[row_number]["tested_final_probability"] += next_weight
                    continue
                continued, restored, outcomes = replay_omissions(omissions, row, loss, record and bool(loss))
                prefix = tail+(row,)
                next_parts = siblings+children
                if record and restored:
                    causes = restored
                    if history:
                        _, _, causes, _ = full_comparison(self.catalogue.entries[0], history+prefix)
                        assert all((len(history)+r, k, w) in causes for r, k, w in restored)
                    number = self.catalogue.read(part, row, children, history+prefix, causes)
                    target["reached_losses"] += next_weight
                    target[f"type {number}"] += next_weight
                    if number not in self.representatives:
                        self.representatives[number] = {
                            "service": row_number, "previous_services": len(history), "acting_width": width,
                            "losses": len(loss), "parts_before": factor_sizes(parts),
                            "parts_after": factor_sizes(next_parts), "tested_omissions": outcomes,
                            "restorations": restored, "family_tape": [C.serial(r) for r in prefix],
                            "representative_orbit_probability": next_weight, "representative_named_tapes": tapes*count,
                        }
                if at_end:
                    self.statistics[row_number]["tested_final_pairs"] += 1
                    self.statistics[row_number]["tested_final_probability"] += next_weight
                    continue
                if restored:
                    continued += ((row_number, C.joined(parts)),)
                remaining = tuple(tuple(n for n in g if n not in pair) for g in groups)
                next_focus = ((focus-set(pair)) | set(row.output)) if focus is not None else None
                self.visit(next_parts, continued, tuple(g for g in remaining if g)+(row.output,),
                           prefix, history, next_weight, tapes*count, next_focus)
                if level == 0 and self.progress:
                    print(f"Completed first pair {pair}", file=sys.stderr, flush=True)


def encode(base, book, previous, search, controls=None):
    return {"physical_prefix": [C.serial(row) for row in base],
            "previous_candidate_count": previous,
            "candidates": [item.describe() for item in book.entries],
            "search": search, "raw_witness_controls": controls or {}}


def check_representatives(base, book, start):
    chosen = {}
    for candidate in book.entries[start:]:
        chosen.setdefault(len(candidate.acting.names), candidate)
    return {candidate.number: C.reject_audit(base, candidate) for candidate in chosen.values()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rank", type=int, default=5)
    parser.add_argument("--first-pair", type=int, nargs=2)
    parser.add_argument("--pair-daughter-only", action="store_true")
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--progress", action="store_true")
    options = parser.parse_args()
    base, catalogue = baseline()
    previous = len(catalogue.entries)
    root = catalogue.entries[0]
    name = base[-1].output[-1]+1
    focus = next(p.names for p in root.children if len(p.names) == 2) if options.pair_daughter_only else None
    experiment = Search(catalogue, options.rank, name, focus=focus,
                        first_pair=tuple(options.first_pair) if options.first_pair else None, progress=options.progress)
    result = experiment.run(root)
    return print(json.dumps(encode(base,catalogue,previous,result,
                                   check_representatives(base, catalogue, previous) if options.raw else None),
                            indent=2,default=str))


if __name__ == "__main__":
    main()
