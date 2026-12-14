"""Replay named births using independently reconstructed missing-word factors."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import combinations
from pathlib import Path
from time import perf_counter

from law import Move, Part, State


@dataclass(frozen=True)
class Birth:
    number: int
    x: int
    y: int
    fresh: tuple[int, ...]
    fresh_mask: int
    move: Move
    lineage: int
    old_sizes: tuple[int, ...]
    loss: int
    suppliers: tuple[tuple[int, ...] | None, ...]
    ordinary_pairs: tuple[int, ...]

    def metadata(self, available: int) -> dict:
        return {
            "k": self.number,
            "size": len(self.move.old.names),
            "lineage": self.lineage,
            "loss": self.loss,
            "old_sizes": self.old_sizes,
            "child_sizes": tuple(len(part.names) for part in self.move.parts),
            "suppliers": self.suppliers,
            "ordinary_pairs": self.ordinary_pairs,
            "family_available": available,
        }


class Tape:
    def __init__(self, rows: list[list[int]]):
        state = State.seed()
        lineage = {part: 0 for part in state.parts}
        next_lineage = 1
        self.events: list[Birth] = []
        self.next_birth: dict[Part, Birth] = {}
        for number, (x, y, *fresh) in enumerate(rows, 1):
            move = state.step(x, y, tuple(fresh))
            source = lineage.pop(move.old)
            fresh_mask = sum(1 << name for name in fresh)
            old_sizes = tuple((part.name_mask & ~fresh_mask).bit_count() for part in move.parts)
            loss = sum(left * right for left, right in combinations(old_sizes, 2))
            groups = (move.old.group_of(x), move.old.group_of(y))
            released = set()
            for group, paid, other in zip(groups, (x, y), (y, x)):
                if group is not None and len(group) == 3 and other not in group:
                    pair = group - {paid}
                    matches = [i for i, part in enumerate(move.parts) if part.names == pair]
                    assert len(matches) == 1, (number, pair, matches)
                    released.add(matches[0])
            birth = Birth(
                number, x, y, tuple(fresh), fresh_mask, move, source, old_sizes, loss,
                tuple(tuple(sorted(group)) if group is not None else None for group in groups),
                tuple(sorted(released)),
            )
            self.events.append(birth)
            self.next_birth[move.old] = birth
            inherited = min(
                range(len(move.parts)),
                key=lambda i: (-old_sizes[i], min(move.parts[i].names)),
            )
            for i, part in enumerate(move.parts):
                lineage[part] = source if i == inherited else next_lineage
                next_lineage += i != inherited

        self.family_size: dict[Part, int] = {}
        for birth in reversed(self.events):
            self.family_size[birth.move.old] = 1 + sum(
                self.family_size.get(part, 0) for part in birth.move.parts
            )

    def available(self, prime: Birth) -> int:
        return self.family_size[prime.move.old] - 1

    def family(self, prime: Birth):
        waiting = []

        def enqueue(piece: Part, label: int) -> None:
            event = self.next_birth.get(piece)
            if event is not None:
                heappush(waiting, (event.number, label, event))

        for label, part in enumerate(prime.move.parts):
            enqueue(part, label)
        while waiting:
            _, label, birth = heappop(waiting)
            yield label, birth
            for piece in birth.move.parts:
                enqueue(piece, label)


@dataclass(eq=False)
class ReplayPart:
    members: set[Part] = field(default_factory=set)
    by_label: Counter = field(default_factory=Counter)
    count: int = 0


@dataclass(frozen=True)
class Common:
    mask: int
    label: int
    replay_part: ReplayPart | None


class Overlaps:
    """Maintain the projection of the common names into the two partitions."""

    def __init__(self, prime: Birth):
        old = prime.move.old
        self.state = State.from_parts((old,))
        self.replay = {old: ReplayPart()}
        self.factual: dict[Part, Common] = {}
        self.whole = self.direct = self.names = 0
        for label, part in enumerate(prime.move.parts):
            self.add(part, part.name_mask & ~prime.fresh_mask, label)
        assert self.direct == self.whole == prime.loss

    def add(self, factual_part: Part, names: int, label: int) -> ReplayPart | None:
        target = None
        if names:
            sample_name = (names & -names).bit_length() - 1
            replay_part = self.state.part_of(sample_name)
            assert replay_part is not None and names & ~replay_part.name_mask == 0, (
                "replay partition is finer than factual", sample_name, label,
            )
            target = self.replay[replay_part]
            count = names.bit_count()
            self.whole += count * target.count
            self.direct += count * (target.count - target.by_label[label])
            self.names += count
            target.count += count
            target.by_label[label] += count
            target.members.add(factual_part)
        self.factual[factual_part] = Common(names, label, target)
        return target

    def remove(self, factual_part: Part) -> Common:
        record = self.factual.pop(factual_part)
        target = record.replay_part
        if target is not None:
            count = record.mask.bit_count()
            target.count -= count
            target.by_label[record.label] -= count
            target.members.remove(factual_part)
            self.whole -= count * target.count
            self.direct -= count * (target.count - target.by_label[record.label])
            self.names -= count
        return record

    def advance(self, birth: Birth, label: int, kept: bool) -> int:
        record = self.remove(birth.move.old)
        assert label == record.label
        input_mask = (1 << birth.x) | (1 << birth.y)
        assert kept == (record.mask & input_mask == input_mask)
        if kept:
            alternate = self.state.step(birth.x, birth.y, birth.fresh)
            old_target = self.replay.pop(alternate.old)
            assert old_target is record.replay_part
            if len(alternate.parts) == 1:
                self.replay[alternate.parts[0]] = old_target
            else:
                for part in alternate.parts:
                    self.replay[part] = ReplayPart()
                for part in tuple(old_target.members):
                    current = self.remove(part)
                    self.add(part, current.mask, current.label)

        new_common = record.mask | (birth.fresh_mask if kept else 0)
        transfer = 0
        prior_counts: Counter = Counter()
        for piece in birth.move.parts:
            target = self.add(piece, new_common & piece.name_mask, label)
            if kept and birth.loss and target is not None:
                old = (record.mask & piece.name_mask).bit_count()
                transfer += old * prior_counts[target]
                prior_counts[target] += old
        return transfer

    def pairs_of_label(self, label: int) -> int:
        return sum(
            part.by_label[label] * (part.count - part.by_label[label])
            for part in self.replay.values()
        )


def snapshot(overlaps: Overlaps, side_acted: list[int | None]) -> dict:
    return {
        "kdir": overlaps.direct,
        "K": overlaps.whole,
        "common": overlaps.names,
        "all_sides_acted": all(birth is not None for birth in side_acted),
    }


def replay(tape: Tape, prime: Birth, horizon: int | None, *, heal=False, trace=False) -> dict:
    overlaps = Overlaps(prime)
    withheld = prime.fresh_mask
    withheld_births = 0
    first_user = None
    first = [None] * len(prime.move.parts)
    first_kept = first.copy()
    redemption = {}
    if heal:
        for label, piece in enumerate(prime.move.parts):
            if len(piece.names) == 2:
                redemption[label] = {
                    "names": sorted(piece.names),
                    "ordinary": label in prime.ordinary_pairs,
                    "initial_pairs": overlaps.pairs_of_label(label),
                    "redeemed": None,
                    "vanished_before_redemption": None,
                    "post_redemption_join": None,
                }

    cuts = {}
    transfers = {}
    depth_transfer_families = {}
    emptied_birth = emptied_at = emptying = None
    last = prime.number
    family = 0
    by_birth = {last: snapshot(overlaps, first)} if trace else None

    for label, birth in tape.family(prime):
        prior = overlaps.direct
        skipped = bool(withheld & ((1 << birth.x) | (1 << birth.y)))
        if skipped:
            withheld |= birth.fresh_mask
            withheld_births += 1
            if first_user is None:
                first_user = birth.number
        if first[label] is None:
            first[label] = birth.number
        if not skipped and first_kept[label] is None:
            first_kept[label] = birth.number

        release = redemption.get(label)
        if release is not None and release["redeemed"] is None:
            assert list(sorted((birth.x, birth.y))) == release["names"]
            release["before"] = overlaps.pairs_of_label(label)
            release["redeemed"] = birth.number
            release["redeemed_family"] = family + 1
            release["redemption_kept"] = not skipped
            release["triple_intact"] = overlaps.state.part_of(birth.x).group_of(birth.x)
            group = release["triple_intact"]
            release["triple_intact"] = sorted(group) if group is not None else None

        transfer = overlaps.advance(birth, label, not skipped)
        family += 1
        last = birth.number
        if prior and not overlaps.direct and emptied_birth is None:
            emptied_birth, emptied_at = last, family
            emptying = "used up" if skipped else "healed"
        assert prior or not overlaps.direct, (prime.number, last, "direct set returned")
        if transfer:
            transfers[last] = transfer
            depth_transfer_families[last] = family
        if family in (60, 120, 240):
            cuts[family] = snapshot(overlaps, first)
        if by_birth is not None:
            by_birth[last] = snapshot(overlaps, first)

        for which, release in redemption.items():
            paired = overlaps.pairs_of_label(which)
            if release["redeemed"] == last:
                fresh = overlaps.state.part_of(birth.fresh[0])
                release["isolated_fresh"] = fresh is not None and fresh.name_mask == birth.fresh_mask
                release["after"] = paired
            if release["ordinary"]:
                if release["redeemed"] is None and not paired:
                    if release["vanished_before_redemption"] is None:
                        release["vanished_before_redemption"] = last
                if release["redeemed"] is not None and paired:
                    if release["post_redemption_join"] is None:
                        release["post_redemption_join"] = last

        if family == horizon:
            break

    assert family == min(tape.available(prime), horizon if horizon is not None else family)
    outcome = prime.metadata(tape.available(prime))
    outcome.update({
        "fam": family,
        "last": last,
        "kdir0": prime.loss,
        "at": cuts,
        "emptied": emptied_at,
        "emptied_birth": emptied_birth,
        "how": emptying,
        "withheld_followups": withheld_births,
        "first_user": first_user,
        "side_first_births": first,
        "side_first_kept_births": first_kept,
        "transfers": transfers,
        "transfer_family_steps": depth_transfer_families,
        "final": snapshot(overlaps, first),
    })
    if heal:
        outcome["redemptions"] = redemption
    if trace:
        outcome["by_birth"] = by_birth
    return outcome


def summarized(rows: list[dict]) -> dict:
    return {
        "rows": len(rows),
        "whole_positive": [sum(row["at"].get(cut, {}).get("K", 0) > 0 for row in rows)
                           for cut in (60, 120, 240)],
        "direct_positive": [sum(row["at"].get(cut, {}).get("kdir", 0) > 0 for row in rows)
                            for cut in (60, 120, 240)],
        "transfers": sum(len(row["transfers"]) for row in rows),
        "emptied": Counter(row["how"] for row in rows if row["how"] is not None),
    }


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("input", type=Path)
    args.add_argument("--output", type=Path)
    args.add_argument("--recorded", action="store_true")
    args.add_argument("--healing", action="store_true")
    args.add_argument("--chain", action="store_true", help="follow every factual loss for at most 240 family births")
    args.add_argument("--scan", action="store_true")
    args.add_argument("--number", type=int, action="append")
    args.add_argument("--pilot", type=int)
    config = args.parse_args()

    started = perf_counter()
    raw = json.loads(config.input.read_text())
    rows = list(raw["actual_rows"].values()) if config.recorded else raw["rows"]
    tape = Tape(rows)
    baseline_time = perf_counter() - started
    manifest = {
        "input": str(config.input),
        "weighting": raw.get("weighting"),
        "seed": raw.get("seed"),
        "recorded": config.recorded,
        "healing": config.healing,
        "pilot_per_kind": config.pilot,
        "births": len(tape.events),
        "baseline_seconds": baseline_time,
        "losses": {birth.number: birth.loss for birth in tape.events if birth.loss},
    }
    if "losses" in raw:
        assert manifest["losses"] == {int(i): value for i, value in raw["losses"].items()}

    loss_primes = [birth for birth in tape.events if birth.loss]
    control_primes = [birth for birth in tape.events if not birth.loss][::4]
    closed_losses = [birth for birth in loss_primes if tape.available(birth) >= 240]
    closed_controls = [birth for birth in control_primes if tape.available(birth) >= 240]
    pair_primes = [birth for birth in loss_primes if any(len(part.names) == 2
                   for part in birth.move.parts)]
    ordinary_double_primes = [birth for birth in pair_primes if len(birth.ordinary_pairs) == 2]
    manifest.update({
        "baseline_cohorts": {
            "losses": len(loss_primes),
            "closed_losses": len(closed_losses),
            "controls": len(control_primes),
            "closed_controls": len(closed_controls),
            "closed_controls_splitting_fresh": sum(len(birth.move.parts) > 1 for birth in closed_controls),
            "pair_releases": len(pair_primes),
            "ordinary_double_releases": [
                [birth.number, [tape.next_birth[piece].number if piece in tape.next_birth else None
                 for i, piece in enumerate(birth.move.parts) if i in birth.ordinary_pairs]]
                for birth in ordinary_double_primes
            ],
        },
    })

    if not config.scan:
        if config.number is not None:
            kinds = {"selected": [tape.events[number - 1] for number in config.number]}
        elif config.recorded:
            kinds = {"recorded_losses": loss_primes}
        elif config.healing:
            kinds = {"pair_losses": pair_primes}
        elif config.chain:
            kinds = {"loss": loss_primes}
        else:
            kinds = {"loss": closed_losses, "control": closed_controls}
        horizon = None if config.healing or config.recorded else 240
        manifest["results"] = {}
        manifest["summary"] = {}
        for kind, primes in kinds.items():
            if config.pilot is not None:
                primes = primes[:config.pilot]
            outcomes = [replay(tape, prime, horizon, heal=config.healing, trace=config.recorded)
                        for prime in primes]
            if config.chain:
                names = ("k", "fam", "last", "first_user", "transfers", "transfer_family_steps")
                manifest["results"][kind] = [{name: row[name] for name in names} for row in outcomes]
            else:
                manifest["results"][kind] = outcomes
            manifest["summary"][kind] = summarized(outcomes)
    manifest["seconds"] = perf_counter() - started

    if config.output is not None:
        with config.output.open("x") as output:
            json.dump(manifest, output, separators=(",", ":"))
            output.write("\n")
    quiet = {name: manifest[name] for name in (
        "seed", "births", "baseline_cohorts", "baseline_seconds", "seconds",
    )}
    if "summary" in manifest:
        quiet["summary"] = manifest["summary"]
    print(json.dumps(quiet))


if __name__ == "__main__":
    main()
