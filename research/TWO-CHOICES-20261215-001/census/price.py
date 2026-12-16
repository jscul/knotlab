#!/usr/bin/env python3
"""Build named counts and exact free-draw probabilities from the tensor scan."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from math import comb, prod
from pathlib import Path
from subprocess import PIPE, Popen
import json


TRIPLES = {7, 11, 13, 14}
KEYS = (
    "all_placements", "some_exact_triple", "every_three", "all_four",
    "raw", "q_legal", "q_then_p_legal", "q_odd_before", "p_odd_before",
    "both_odd_before", "q_single_after", "p_single_after", "both_singles_after",
    "raw_q_legal", "raw_legal", "raw_q_odd_before", "raw_p_odd_before",
    "raw_both_odd_before", "raw_q_single_after", "raw_p_single_after",
    "raw_both_singles_after", "raw_rival", "raw_legal_rival", "raw_matched",
    "both_singles_all_four", "both_singles_no_full",
    "both_singles_no_full_with_rival",
)


def fraction(n, d):
    return Fraction(int(n), int(d))


def bits(flags, count):
    return {i for i in range(count) if flags & (1 << i)}


@dataclass
class Cut:
    index: int
    tables: int
    histories: dict
    mass: dict
    named: Counter = field(default_factory=Counter)
    grouped: Counter = field(default_factory=Counter)
    probability: Counter = field(default_factory=Counter)
    raw_masks: Counter = field(default_factory=Counter)
    transition_histories: dict = field(default_factory=lambda: defaultdict(int))
    transition_mass: dict = field(default_factory=lambda: defaultdict(Fraction))
    state_count: int = 0
    stop_first: Fraction = Fraction()
    stop_second: Fraction = Fraction()
    fresh: Counter = field(default_factory=Counter)

    def state(self, fields):
        self.state_count += 1
        self.state_id, total_eligible = map(int, fields)
        if not total_eligible:
            self.stop_first += self.mass[self.state_id]

    def edge(self, fields):
        child, slots, a, b = map(int, fields)
        self.transition_histories[child] += self.histories[self.state_id] * slots
        self.transition_mass[child] += self.mass[self.state_id] * slots * fraction(a, b)

    def place(self, fields):
        n, packed_masks, sectors, old_q, old_p, rival, qa, qb, pa, pb = map(int, fields)
        masks = bits(packed_masks, 16)
        triple = bool(masks & TRIPLES)
        full = 15 in masks
        every_three = full or TRIPLES <= masks
        raw = every_three and not full
        q_legal = bool(qa)
        legal = bool(pa)
        q_single, p_single = bool(sectors & 12), bool(sectors & 10)
        both = q_single and p_single
        assert legal == bool(sectors)
        assert not legal or q_legal
        assert not both or (old_q and old_p)
        assert not full or both
        categories = (
            True, triple, every_three, full,
            raw, q_legal, legal, old_q, old_p, old_q and old_p,
            q_single, p_single, both,
            raw and q_legal, raw and legal, raw and old_q, raw and old_p,
            raw and old_q and old_p, raw and q_single, raw and p_single,
            raw and both, raw and rival, raw and legal and rival, raw and both and rival,
            both and full, both and not full, both and not full and rival,
        )
        count = n * self.histories[self.state_id]
        weight = n * self.mass[self.state_id] * fraction(qa, qb) * fraction(pa, pb)
        self.raw_masks[str(packed_masks)] += count
        for label, enabled in zip(KEYS, categories, strict=True):
            if enabled:
                self.named[label] += count
                self.grouped[label] += 1
                self.probability[label] += weight

    def outcome(self, tag, fields):
        if tag == "second-stop":
            slots, a, b = map(int, fields)
            self.stop_second += self.mass[self.state_id] * slots * fraction(a, b)
            return
        age, q_slots, qa, qb, p_slots, pa, pb = map(int, fields)
        self.fresh[age] += self.mass[self.state_id] * q_slots * p_slots * fraction(qa, qb) * fraction(pa, pb)

    def receipt(self, complete):
        total = 8 + 4 * self.index
        incoming = sum(self.mass.values())
        assert self.probability["all_placements"] == self.probability["q_then_p_legal"]
        if complete:
            assert self.state_count == self.tables == len(self.histories) == len(self.mass)
            assert self.named["all_placements"] == sum(self.histories.values()) * comb(total, 2) * comb(total - 2, 2)
            assert (self.stop_first + self.stop_second + sum(self.fresh.values())
                    + self.probability["all_placements"] == incoming)
            if self.transition_mass:
                assert sum(self.transition_mass.values()) + self.stop_first == incoming
        sorted_masks = [
            {"masks": sorted(bits(int(mask), 16)), "named_placements": count}
            for mask, count in sorted(self.raw_masks.items(), key=lambda item: int(item[0]))
        ]
        return dict(
            complete=complete, cut=self.index, live_population=total, tables=self.tables,
            histories=sum(self.histories.values()), reach=str(incoming),
            named={k: self.named[k] for k in KEYS},
            grouped={k: self.grouped[k] for k in KEYS},
            free_probability={k: str(self.probability[k]) for k in KEYS},
            old_masks=sorted_masks, prior_stop=str(1 - incoming),
            first_stop=str(self.stop_first), second_stop=str(self.stop_second),
            mixed_second=str(self.fresh[1]), two_fresh_second=str(self.fresh[2]),
        )


def sample(fields):
    label, *numbers = fields
    q1, q2, p1, p2, masks, sectors, odd_q, odd_p, qa, qb, pa, pb, t1, t2 = map(int, numbers)
    return label, dict(
        q=[q1, q2], p=[p1, p2], masks=sorted(bits(masks, 16)),
        parity_sectors=[[s // 2, s % 2] for s in sorted(bits(sectors, 4))],
        q_odd_before=bool(odd_q), p_odd_before=bool(odd_p),
        q_price=str(fraction(qa, qb)), p_price=str(fraction(pa, pb)),
        trial_after_seven=[t1, t2] if sectors & 12 else None,
        q_single=bool(sectors & 12), p_single=bool(sectors & 10), full=bool(sectors & 8),
    )


def run(end):
    binary = Path(__file__).resolve().with_name(".enumerate")
    histories, mass = {0: 1}, {0: Fraction(1)}
    data = dict(named_opening=[], controls={}, cuts=[], raw_examples={})
    with Popen([binary, str(end)], stdout=PIPE, text=True) as replay:
        cut = None
        for line in replay.stdout:
            kind, *values = line.split()
            if kind == "opening":
                first, second, a, b = map(int, values)
                data["named_opening"].append(dict(pair=[first, second], price=str(fraction(a, b))))
            elif kind == "control":
                label, summary = sample(values)
                data["controls"][label] = summary
            elif kind == "cut":
                cut = Cut(*map(int, values), histories, mass)
            elif kind == "state":
                cut.state(values)
            elif kind == "edge":
                cut.edge(values)
            elif kind == "place":
                cut.place(values)
            elif kind == "raw-example":
                label, *numbers = values
                locations = iter(map(int, numbers))
                tape = list(zip(locations, locations, strict=True))
                data["raw_examples"][label] = dict(prior=tape[:-3], q=tape[-3],
                                                  p=tape[-2], rival=tape[-1])
            elif kind in ("fresh", "second-stop"):
                cut.outcome(kind, values)
            elif kind == "complete":
                assert int(values[0]) == cut.index
                data["cuts"].append(cut.receipt(complete=True))
                histories, mass = cut.transition_histories, cut.transition_mass
            elif kind == "match":
                assert cut.named["raw_matched"]
                data["cuts"].append(cut.receipt(complete=False))
                locations = iter(map(int, values))
                data["match"] = list(zip(locations, locations, strict=True))
            else:
                raise ValueError(line)
        assert replay.wait() == 0
    data["named_opening_price"] = str(prod(Fraction(s["price"]) for s in data["named_opening"]))
    original, rival = (data["controls"][k] for k in ("one-companion", "same-second-rival"))
    assert original["trial_after_seven"] == rival["trial_after_seven"] == [50, 81]
    assert original["p"] == rival["p"]
    assert original["masks"] == [0, 7, 14] and not original["full"] and rival["full"]
    assert original["q_single"] and original["p_single"] and rival["q_single"] and rival["p_single"]
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("end", type=int, choices=range(5), default=4, nargs="?")
    args = cli.parse_args()
    print(json.dumps(run(args.end), indent=2))
