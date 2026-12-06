"""Demand parents in the same diagonal order as C's bounded top search."""

from collections import Counter
from dataclasses import asdict
import json
from resource import RUSAGE_SELF, getrusage
from time import perf_counter

import search


class ParentChoices:
    def __init__(self, n, base, source, cached_paid):
        self.n = n
        self.base = base
        self.candidates = iter(search.parent_menu(base, source, n))
        self.cached_paid = cached_paid
        self.counts = Counter()
        self.opened = set()
        self.near = {}
        self.kept = []
        self.done = False
        self.result = {"counts": self.counts, "near": self.near, "menu_complete": False}

    def at(self, index):
        if index >= search.BOUNDS["paid_parent_per_side_and_panel"]:
            return None
        while len(self.kept) <= index and not self.done:
            self.step()
        return self.kept[index] if index < len(self.kept) else None

    def __bool__(self):
        return self.at(0) is not None

    def __getitem__(self, index):
        return self.at(index)

    def step(self):
        candidate = next(self.candidates, None)
        if candidate is None:
            self.done = True
            return
        counts = self.counts
        counts["generated_with_role_spelling"] += 1
        if candidate in self.opened:
            counts["reused_exact_parent_spelling"] += 1
            return
        if counts["opened_raw_spelling"] >= search.BOUNDS["raw_parent_per_side_and_panel"]:
            counts["raw_cap_before_menu_end"] += 1
            self.done = True
            return
        self.opened.add(candidate)
        counts["opened_raw_spelling"] += 1
        roles = {f"lower_{i}": (i, None) for i in candidate.cuts}
        roles.update((f"birth_{i}", (None, i)) for i in candidate.ancestors)
        refusal = search.cheap_roles(self.base, candidate.moves, roles)
        if refusal:
            self.refuse(candidate, "payer_or_fresh_gate_refused", refusal)
            return
        raw = search.parent_raw(self.n, self.base, candidate)
        if not raw["passes"]:
            self.refuse(candidate, raw["stage"], raw)
            return
        counts["raw_signed_parent_pass"] += 1
        if counts["used_paid_budget"] >= search.BOUNDS["paid_parent_per_side_and_panel"]:
            counts["raw_positive_after_paid_cap"] += 1
            return
        counts["used_paid_budget"] += 1
        paid = self.cached_paid(candidate, tuple(raw["interventions"].items()), json.dumps(raw["signs"], sort_keys=True))
        if not paid["passes"]:
            self.refuse(candidate, paid["stage"], search.summarize_refusal(paid))
            return
        counts["fully_controlled_parent"] += 1
        self.kept.append((candidate, raw, paid))

    def refuse(self, candidate, stage, detail):
        self.counts[stage] += 1
        self.near.setdefault(stage, {"candidate": asdict(candidate), "detail": detail})

    def close(self, found_top):
        if found_top and not self.done:
            self.result["stopped_on_earliest_verified_top"] = True
            self.result["unevaluated_raw_parent_spellings_within_bound"], self.result["additional_raw_tail"] = (
                self.remainder()
            )
            return
        while not self.done:
            self.step()
        self.result["menu_complete"] = not (
            self.counts["raw_cap_before_menu_end"] or self.counts["raw_positive_after_paid_cap"]
        )

    def remainder(self):
        raw_cap = search.BOUNDS["raw_parent_per_side_and_panel"]
        pending = set()
        for candidate in self.candidates:
            if candidate in pending or candidate in self.opened:
                continue
            if len(pending) + len(self.opened) == raw_cap:
                return len(pending), True
            pending.add(candidate)
        return len(pending), False


def ranked_top(n, base, left, right, pins, sign):
    limit = search.BOUNDS["paid_parent_per_side_and_panel"]
    for diagonal in range(2 * limit - 1):
        for i in range(max(0, diagonal - limit + 1), min(diagonal, limit - 1) + 1):
            j = diagonal - i
            a = left.at(i)
            if a is None:
                continue
            b = right.at(j)
            if b is None:
                continue
            menu = search.top_menu(n, base, (a[0], b[0]), pins, sign)
            for proposal in sorted(menu, key=lambda x: (x["serial_order"], x["tape"][-2:])):
                yield proposal, (i, j)


def replay_ordered(document, bindings):
    began = perf_counter()
    collected = []
    original_parents, original_ranks = search.parent_trials, search.ranked_top

    def assign(n, base, source, cached_paid):
        provider = ParentChoices(n, base, source, cached_paid)
        collected.append(provider)
        return provider, provider.result

    search.parent_trials, search.ranked_top = assign, ranked_top
    try:
        receipt = search.replay_document(document, bindings=bindings)
        top = receipt["paid_top"]
        for provider in collected:
            provider.close(top)
    finally:
        search.parent_trials, search.ranked_top = original_parents, original_ranks
    receipt["ordered_early_witness_stop"] = top
    receipt["elapsed_before_parent_drain_seconds"] = receipt["elapsed_seconds"]
    receipt["elapsed_seconds"] = perf_counter() - began
    receipt["peak_rss_kib"] = getrusage(RUSAGE_SELF).ru_maxrss
    return receipt
