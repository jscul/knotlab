#!/usr/bin/env python3
"""Exact replay of two combinations separated by a transfer."""

import argparse
from dataclasses import dataclass
from fractions import Fraction
from functools import cached_property
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from math import prod
from pathlib import Path
import sys


REPLAY = Path(__file__).resolve().parents[1] / "replay" / "replay.py"
SPEC = spec_from_file_location("combine_again_first_replay", REPLAY)
A = module_from_spec(SPEC)
sys.modules[SPEC.name] = A
SPEC.loader.exec_module(A)
CORE = A.CORE

REPORT = 2
FAMILY_START_SIZES = (2, 1, 1)
Q, P, W, S, T = (tuple(range(i, i + 6)) for i in (39, 45, 87, 93, 117))
STANDARD_TEST = ((39, 40), (41, 42), (43, 51), (44, 57))
UPSTREAM_SUBSTITUTE = STANDARD_TEST[:3] + ((44, 52),)
STANDARD_TRANSFER = ((45, 46), (47, 75), (48, 81), (49, 50))
TRANSFER_SUBSTITUTE = ((45, 46), (47, 48), (49, 50), (75, 81))


def one_word(groups, weights, *, payer=None, bit=0):
    chosen = set()
    for group, w in zip(groups, weights, strict=True):
        free = list(group)
        if payer in free:
            free.remove(payer)
            if bit:
                chosen.add(payer)
                w -= 1
        assert 0 <= w <= len(free)
        chosen.update(free[:w])
    return chosen


@dataclass(frozen=True)
class ProductState:
    outside: tuple
    sectors: frozenset
    families: tuple

    @cached_property
    def groups(self):
        return self.outside + sum((local[0].groups for local in self.families), ())

    @cached_property
    def roles(self):
        return (tuple((-1, i) for i in range(len(self.outside))) +
                tuple((f, i) for f, local in enumerate(self.families)
                      for i in range(len(local[0].groups))))

    @cached_property
    def addresses(self):
        return {n: self.roles[i] for i, g in enumerate(self.groups) for n in g}

    @cached_property
    def live_parities(self):
        return tuple(frozenset(row[len(self.outside) + f] for row in self.sectors)
                     for f in range(len(self.families)))

    def as_literal(self):
        rows = frozenset(
            row[:-3] + sum(pieces, ())
            for row in self.sectors
            for pieces in product(*(self.families[f][b].table.missing
                                    for f, b in enumerate(row[-3:])))
        )
        return CORE.Named(self.groups, CORE.Table(tuple(map(len, self.groups)), rows))

    @cached_property
    def menu(self):
        n = len(self.outside)
        outside_table = CORE.Table(tuple(map(len, self.outside)) + (1, 1, 1), self.sectors)

        def legal(i, j):
            a, x = self.roles[i]
            b, y = self.roles[j]
            if a == b == -1:
                return any(CORE.old_support(outside_table, x, y))
            if a == b:
                return any(any(CORE.old_support(self.families[a][t].table, x, y))
                           for t in self.live_parities[a])
            for row in self.sectors:
                changes = []
                for f, axis in ((a, x), (b, y)):
                    if f < 0:
                        continue
                    prior = n + f
                    bit = row[prior]
                    before, after = self.families[f][bit], self.families[f][1 - bit]
                    if not CORE.one_flip(before.table, after.table, axis):
                        break
                    changes.append((prior, 1 - 2 * bit))
                else:
                    if a == -1:
                        if any(CORE.shift(row, changes + [(x, d)]) in self.sectors for d in (-1, 1)):
                            return True
                    elif CORE.shift(row, changes) in self.sectors:
                        return True
            return False

        return CORE.make_menu(self.groups, legal)

    def spend(self, pair, first):
        f, _ = self.addresses[pair[0]]
        assert f >= 0 and f == self.addresses[pair[1]][0]
        families = list(self.families)
        families[f] = tuple(local.payment(pair, first) for local in families[f])
        local_steps = len(families[f][0].groups) - FAMILY_START_SIZES[f]
        for bit, local in enumerate(families[f]):
            assert all(sum(row) % 2 == (bit + local_steps) % 2 for row in local.table.missing)
        keep = frozenset(s for s in self.sectors
                         if families[f][s[len(self.outside) + f]].table.missing)
        return ProductState(self.outside, keep, tuple(families))

    def response(self, issue):
        f, k = self.addresses[issue[0]]
        assert self.families[f][0].groups[k] == issue
        return sorted({row[k] % 2 for b in self.live_parities[f]
                       for row in self.families[f][b].table.missing})

    def admits_missing(self, ones):
        assert all(n in self.addresses for n in ones)
        outside = tuple(sum(n in ones for n in g) for g in self.outside)
        rows = tuple(tuple(sum(n in ones for n in g) for g in family[0].groups)
                     for family in self.families)
        bits = tuple((sum(weights) + len(family[0].groups) - FAMILY_START_SIZES[f]) % 2
                     for f, (weights, family) in enumerate(zip(rows, self.families, strict=True)))
        return outside + bits in self.sectors and all(
            rows[f] in self.families[f][bit].table.missing for f, bit in enumerate(bits))

    def word(self, sector, choices=()):
        outside = len(self.outside)
        chosen = one_word(self.outside, sector[:outside])
        prescribed = {f: data for f, *data in choices}
        for f, parity in enumerate(sector[outside:]):
            state = self.families[f][parity]
            if f in prescribed:
                row, name, bit = prescribed[f]
            else:
                row, name, bit = min(state.table.missing), None, 0
            assert row in state.table.missing
            chosen.update(one_word(state.groups, row, payer=name, bit=bit))
        assert self.admits_missing(chosen)
        return chosen

    def exchange(self, pair):
        a, b = pair
        f, _ = self.addresses[a]
        assert f == self.addresses[b][0]
        for bit in sorted(self.live_parities[f]):
            family = self.families[f][bit]
            local = CORE.swapped_word(family, pair)
            if local is None:
                continue
            n = len(self.outside)
            sector = min(s for s in self.sectors if s[n + f] == bit)
            full = self.word(sector) - {x for g in family.groups for x in g} | set(local)
            assert self.admits_missing(full)
            assert not self.admits_missing(full.symmetric_difference(pair))
            return dict(pair=pair, preserves=False, missing_witness_ones=sorted(full))
        return dict(pair=pair, preserves=True, missing_witness_ones=None)

    def simultaneous(self, pair):
        """Full missing words with the same setting outside the two payers."""
        a, b = pair
        f, i = self.addresses[a]
        g, j = self.addresses[b]
        assert f != g and f >= 0 and g >= 0
        n = len(self.outside)
        for sector in sorted(self.sectors):
            tf, tg = sector[n + f], sector[n + g]
            changed = CORE.shift(sector, ((n + f, 1 - 2 * tf), (n + g, 1 - 2 * tg)))
            if changed not in self.sectors:
                continue
            moves = []
            for family, role, bit, name in ((f, i, tf, a), (g, j, tg, b)):
                old, new = self.families[family][bit], self.families[family][1 - bit]
                found = next(((row, d) for row in sorted(old.table.missing) for d in (-1, 1)
                              if CORE.shift(row, ((role, d),)) in new.table.missing), None)
                if found is None:
                    break
                row, delta = found
                moves.append((family, row, name, int(delta == -1)))
            if len(moves) != 2:
                continue
            word = self.word(sector, moves)
            other = word.symmetric_difference(pair)
            assert self.admits_missing(other)
            assert not any(self.admits_missing(word.symmetric_difference((payer,))) for payer in pair)
            return dict(common_exterior_ones=sorted(word.difference(pair)), start_ones=sorted(word),
                        end_ones=sorted(other), incoming_parities=sector[-3:],
                        changed_incoming_parities=changed[-3:])
        return None


def factor(source):
    outside = source.groups[:-4]
    local_groups = (source.groups[-4:-2], (source.groups[-2],), (source.groups[-1],))
    assert local_groups == ((tuple(range(27, 33)), tuple(range(33, 39))), (Q,), (P,))
    sectors = frozenset(row[:-4] + ((row[-4] + row[-3]) % 2, row[-2] % 2, row[-1] % 2)
                        for row in source.table.missing)
    families = tuple(tuple(CORE.Named(groups, CORE.Table((6,) * len(groups), frozenset(
        row for row in product(range(1, 6), repeat=len(groups)) if sum(row) % 2 == bit)))
                           for bit in (0, 1)) for groups in local_groups)
    state = ProductState(outside, sectors, families)
    assert source == state.as_literal()
    assert CORE.direct_menu(source) == state.menu
    return state


def original(state, arm):
    payers = ((5, 19 if arm[0] == "C" else 21), (11, 20 if arm[1] == "C" else 22),
              (15, 16), (17, 18))
    history = []
    companions = None
    for k, pair in enumerate(payers):
        if k == 2:
            companions = [n for n in (19, 20) if n in state.axis]
        state, rec = A.spend_named(state, pair, 27 + 6 * k)
        history.append(dict(issued_start=27 + 6 * k, **rec))
    return factor(state), history, companions


def price_steps(initial, tape, first, *, allow_last_refusal=False):
    state = initial
    records = []
    named, origin = Fraction(1), Fraction(1)
    named_leaving, origin_leaving = Fraction(), Fraction()
    for k, pair in enumerate(tape):
        next_name = first + 6 * k
        rec = A.draw(state.menu, pair)
        n, o = Fraction(rec["named"]), Fraction(rec["origin"])
        after = state.spend(pair, next_name)
        assert bool(n) == bool(o) == bool(after.sectors)
        records.append(dict(issued_start=next_name, named_prefix=str(named), origin_prefix=str(origin), **rec))
        named_leaving += named * (1 - n)
        origin_leaving += origin * (1 - o)
        named *= n
        origin *= o
        if not n:
            assert allow_last_refusal and k == len(tape) - 1 and all(rec["partners"])
            break
        state = after
    assert named + named_leaving == origin + origin_leaving == 1
    return state, dict(named=str(named), origin=str(origin), named_first_departure=str(named_leaving),
                       origin_first_departure=str(origin_leaving), steps=records)


def solo(state, issue, next_name):
    tape = (issue[:2], issue[2:4], (issue[4], next_name), (issue[5], next_name + 6))
    _, report = price_steps(state, tape, next_name, allow_last_refusal=True)
    response = state.response(issue)
    odd = 1 in response
    assert bool(Fraction(report["origin"])) == odd
    assert [p["slots"] for p in report["steps"]] == [15, 6, 12, 6 * odd]
    return dict(parities=response, last_pair=tape[-1], **report)


def transfer_control(state, mode):
    observations = {}
    for bit, family in enumerate(state.families[REPORT]):
        nonempty = [i for i, g in enumerate(family.groups) if g]
        assert tuple(len(family.groups[i]) for i in nonempty) == (5, 5, 6, 6)
        for i, issue in zip(nonempty[-2:], (W, S), strict=True):
            assert family.groups[i] == issue
        actual = {tuple(row[i] for i in nonempty) for row in family.table.missing}
        locked = 2 if mode == "transfer_substitute" else 3
        expected = {r for r in product(range(1, 5), range(1, 5), range(1, 6), range(1, 6))
                    if sum(r) % 2 == bit and (bit or r[locked] % 2 == 0)}
        assert actual == expected
        observations[bit] = dict(terminal_weight_rows=len(actual),
                                 W=sorted({row[2] for row in actual}), S=sorted({row[3] for row in actual}))
    return observations


def fixed_exteriors(before, after):
    """Keep all 46 old non-P names at one setting while varying descendants."""
    receipts = {}
    incoming_axis = len(before.outside) + REPORT
    old_live = set(before.addresses).difference(P)
    for bit in sorted(before.live_parities[REPORT]):
        sector = min(row for row in before.sectors if row[incoming_axis] == bit)
        original = before.word(sector)
        earlier = old_live.intersection(original)
        outputs = {}
        for label, issue in (("S", S), ("W", W)):
            f, i = after.addresses[issue[0]]
            table = after.families[f][bit].table
            examples = {}
            for response in sorted({row[i] % 2 for row in table.missing}):
                row = min(row for row in table.missing if row[i] % 2 == response)
                word = after.word(sector, ((f, row, None, 0),))
                assert word.intersection(old_live) == earlier
                examples[response] = sorted(word.difference(old_live))
            outputs[label] = examples
        receipts[bit] = dict(unchanged_old_ones=sorted(earlier), P_ones=sorted(original.intersection(P)),
                             descendant_witnesses=outputs)
    return receipts


def trial(state, pair):
    result = A.draw(state.menu, pair)
    first, second = pair
    left = next(g for g in state.groups if first in g)
    right = next(g for g in state.groups if second in g)
    assert len(left) == len(right) == 6
    assert {state.menu.record((a, b))[0] for a, b in product(left, right)} == {Fraction(result["named"])}
    witness = state.simultaneous(pair)
    offered = bool(Fraction(result["named"]))
    assert bool(witness) == offered
    assert result["slots"] == 36 * offered
    return dict(witness=witness, **result)


def sequence(cases):
    records = sum((case["steps"] for case in cases), [])
    n = prod(Fraction(r["named"]) for r in cases)
    o = prod(Fraction(r["origin"]) for r in cases)
    departures = {"named": Fraction(), "origin": Fraction()}
    prefix = {"named": Fraction(1), "origin": Fraction(1)}
    for rec in records:
        for tag in prefix:
            rate = Fraction(rec[tag])
            departures[tag] += prefix[tag] * (1 - rate)
            prefix[tag] *= rate
    assert n + departures["named"] == o + departures["origin"] == 1
    return dict(named=str(n), origin=str(o),
                named_first_departure=str(departures["named"]),
                origin_first_departure=str(departures["origin"]))


def run_case(ready, arm, third, mode, base_price, *, pilot=False):
    upstream = UPSTREAM_SUBSTITUTE if mode == "upstream_substitute" else STANDARD_TEST
    after_q, q_record = price_steps(ready, upstream, 51)
    assert sum(map(len, after_q.groups)) == 52
    predicted_p = arm == "OO" or mode == "upstream_substitute"
    P_test = solo(after_q, P, 75)
    assert (1 in P_test["parities"]) == predicted_p
    transfer = TRANSFER_SUBSTITUTE if mode == "transfer_substitute" else STANDARD_TRANSFER
    after_transfer, transfer_record = price_steps(after_q, transfer, 75)
    assert sum(map(len, after_transfer.groups)) == 68
    assert not set(P).intersection(after_transfer.addresses)
    assert after_transfer.sectors == after_q.sectors
    transfer_slices = transfer_control(after_transfer, mode)
    S68_test = solo(after_transfer, S, 99)
    if mode != "transfer_substitute":
        assert S68_test["parities"] == P_test["parities"]
    assert after_transfer.response(W) == ([0] if not predicted_p and mode == "transfer_substitute" else [0, 1])
    if pilot:
        assert predicted_p
        assert CORE.direct_menu(ready.as_literal()) == ready.menu
    crossed, crosses = price_steps(after_transfer, ((27, 33), (28, 34)), 99)
    payer = (99, 29 if third == "C" else 105)
    exchange = crossed.exchange((payer[1], 31))
    assert exchange["preserves"] == (third == "C")
    after_third, third_record = price_steps(crossed, (payer, (31, 32)), 111)
    assert sum(map(len, after_third.groups)) == 84
    assert after_transfer.sectors == after_third.sectors
    assert not set(P).intersection(after_third.addresses)
    final_solos = {label: solo(after_third, issue, 123)
                   for label, issue in (("S", S), ("T", T), ("W", W))}
    assert final_solos["S"]["parities"] == S68_test["parities"]
    assert final_solos["W"]["parities"] == after_transfer.response(W)
    assert (1 in final_solos["T"]["parities"]) == (third == "O")
    st, wt = trial(after_third, (S[0], T[0])), trial(after_third, (W[0], T[0]))
    if mode != "transfer_substitute":
        assert bool(Fraction(st["named"])) == (predicted_p and third == "O")
    continuation = sequence((q_record, transfer_record, crosses, third_record))
    for result in (st, wt):
        result["from_36"] = {tag: str(Fraction(continuation[tag]) * Fraction(result[tag]))
                              for tag in ("named", "origin")}
        result["from_seed_with_named_preparation"] = {
            tag: str(base_price * Fraction(result["from_36"][tag])) for tag in ("named", "origin")}
        for tag in ("named", "origin"):
            never_trial = Fraction(continuation[f"{tag}_first_departure"])
            never_trial += Fraction(continuation[tag]) * (1 - Fraction(result[tag]))
            assert never_trial + Fraction(result["from_36"][tag]) == 1
            result[f"{tag}_first_departure_from_36"] = str(never_trial)
    return dict(Q=q_record, P_at_52=P_test, transfer=transfer_record,
                fixed_exterior_transfer=transfer_slices, fixed_exterior_witnesses=fixed_exteriors(after_q, after_transfer),
                S_at_68=S68_test, new_crosses=crosses,
                third_choice=third_record, third_exchange=exchange,
                third_companions=[n for n in (29, 30) if n in after_third.addresses],
                final_solos=final_solos, trials={"ST": st, "WT": wt},
                prefix_from_36=continuation,
                named_prefix_from_seed=str(base_price * Fraction(continuation["named"])),
                from_seed_named_preparation_and_origin_prefix=str(base_price * Fraction(continuation["origin"])))


def run(pilot):
    initial, from_seed = A.start()
    initial_price = prod(Fraction(r["named"]) for r in from_seed)
    report = dict(opening=from_seed, opening_price=str(initial_price), preparations={}, results={})
    arms = ("OO",) if pilot else ("CC", "CO", "OC", "OO")
    modes = ("regular",) if pilot else ("regular", "upstream_substitute", "transfer_substitute")
    options = ("O",) if pilot else ("C", "O")
    for arm in arms:
        ready, early, companions = original(initial, arm)
        base = initial_price * prod(Fraction(rec["named"]) for rec in early)
        report["preparations"][arm] = dict(steps=early, remaining_companions=companions,
                                          named_price_from_seed=str(base))
        for mode in modes:
            for third in options:
                report["results"][f"{arm}{third}/{mode}"] = run_case(
                    ready, arm, third, mode, base, pilot=pilot)
    if not pilot:
        passing = {f"{mode}/{label}": [
            key.split("/")[0] for key, row in report["results"].items()
            if key.endswith("/" + mode) and Fraction(row["trials"][label]["named"])]
            for mode in modes for label in ("ST", "WT")}
        assert passing["regular/ST"] == ["OOO"]
        report["regular_pivotal_ST"] = [
            dict(choice=k + 1, refused="OOO"[:k] + "C" + "OOO"[k + 1:], offered="OOO")
            for k in range(3)]
        report["trial_offered"] = passing
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--pilot", action="store_true")
    args = cli.parse_args()
    print(json.dumps(run(args.pilot), indent=2 if args.pilot else None))
