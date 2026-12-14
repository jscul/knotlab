"""Replay the recorded histories and the literal withholding control."""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
import json
from pathlib import Path

from law import State


HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESEARCH = STUDY.parent


def read_json(path):
    return json.loads(path.read_text())


def names_mask(names):
    return sum(1 << name for name in names)


@dataclass(frozen=True)
class Row:
    x: int
    y: int
    fresh: tuple[int, ...]
    fresh_mask: int

    @classmethod
    def read(cls, rows):
        for row in rows:
            x, y, *fresh = row
            if len(fresh) == 1:
                fresh = fresh[0]
            assert len(fresh) == len(set(fresh)) == 6
            yield cls(x, y, tuple(fresh), names_mask(fresh))

    def pay(self, state):
        return state.step(self.x, self.y, self.fresh)


def between(counts):
    pairs = previous = 0
    for n in counts:
        pairs += previous * n
        previous += n
    return pairs


@dataclass(frozen=True)
class Actual:
    rows: tuple[Row, ...]
    moves: tuple
    survivor_sides: tuple[tuple[int, ...], ...]
    losses: dict[int, int]
    first_use: dict[int, int]
    timeline: dict[int, list[tuple[int, tuple[int, int]]]]

    @classmethod
    def play(cls, rows, audit=None):
        state = State.seed()
        timeline = {name: [(0, (0, 0))] for part in state.parts for name in part.names}
        moves = []
        survivor_sides = []
        losses = {}
        first_use = {}
        if audit:
            audit.parts(state.parts)
            audit.physical((), state.parts)
        for k, row in enumerate(rows, 1):
            old_id = timeline[row.x][-1][1]
            assert old_id == timeline[row.y][-1][1]
            assert row.x not in first_use and row.y not in first_use
            first_use[row.x] = first_use[row.y] = k
            move = row.pay(state)
            if audit:
                audit.parts(move.parts)
                audit.physical(rows[:k], state.parts)
            moves.append(move)
            sides = tuple(part.name_mask & ~row.fresh_mask for part in move.parts)
            assert sum(sides) == move.old.name_mask ^ (1 << row.x) ^ (1 << row.y)
            survivor_sides.append(tuple(side for side in sides if side))
            lost = between(side.bit_count() for side in sides)
            if lost:
                losses[k] = lost

            # Keep the old identity of the largest child to minimize the number
            # of membership changes recorded in the name histories.
            largest = max(move.parts, key=lambda part: part.name_mask.bit_count())
            for i, part in enumerate(move.parts):
                if part is largest:
                    identity = old_id
                else:
                    identity = (k, i)
                    for name in part.names:
                        if name in timeline:
                            timeline[name].append((k, identity))
                for name in row.fresh:
                    if part.name_mask & (1 << name):
                        assert name not in timeline
                        timeline[name] = [(k, identity)]
        return cls(rows, tuple(moves), tuple(survivor_sides), losses, first_use, timeline)

    def check_changed_parts(self, parts, birth, blocked, omitted):
        """Check that a replay split never splits a common actual part."""
        if len(parts) <= 1:
            return
        found = set()
        for part in parts:
            represented = set()
            for name in part.names:
                if (1 << name) & blocked or self.first_use.get(name, len(self.rows) + 1) <= birth:
                    continue
                history = self.timeline[name]
                if history[0][0] > birth:
                    continue
                cut = bisect_right(history, birth, key=lambda entry: entry[0]) - 1
                represented.add(history[cut][1])
            assert found.isdisjoint(represented), ("replay split a common actual part", omitted, birth)
            found.update(represented)

    def restoration(self, state, birth, blocked=0):
        """Count common surviving old names separated at this actual birth."""
        sides = self.survivor_sides[birth - 1]
        return sum(
            between((part.name_mask & side & ~blocked).bit_count() for side in sides)
            for part in state
        )


def attachment_blocks(links, incidence):
    """Maximal blocks of the physical knot incidences, retaining parallel names."""
    arrival = [-1] * len(incidence)
    pending = []
    blocks = []
    clock = 0

    def visit(v, incoming):
        nonlocal clock
        arrival[v] = low = clock
        clock += 1
        for bond in incidence[v]:
            if bond == incoming:
                continue
            a, b = links[bond]
            other = b if a == v else a
            if arrival[other] == -1:
                pending.append(bond)
                lower = visit(other, bond)
                low = min(low, lower)
                if lower >= arrival[v]:
                    block = []
                    while True:
                        last = pending.pop()
                        block.append(links[last])
                        if last == bond:
                            break
                    blocks.append(block)
            elif arrival[other] < arrival[v]:
                pending.append(bond)
                low = min(low, arrival[other])
        return low

    visit(0, -1)
    assert clock == len(incidence) and not pending
    return blocks


def physical_parts(rows):
    """Compute menus from physical incidence, independently of law's updates.

    The equations are the physical complete-menu proof's parity equations on
    the incidences of holders and blocks. A holder excludes its constant
    alternatives. After propagating fixed bits, every residual table supports
    a flip of any two places, so any pair in one residual component can meet.
    """
    alive = {name: 0 for name in range(1, 9)}
    incidence = [[] for _ in range(len(rows) + 1)]
    links = []
    for i, row in enumerate(rows, 1):
        for paid in (row.x, row.y):
            holder = alive.pop(paid)
            incidence[holder].append(len(links))
            incidence[i].append(len(links))
            links.append((holder, i))
        for name in row.fresh:
            assert name not in alive
            alive[name] = i

    holders = [{} for _ in incidence]
    for name, holder in alive.items():
        holders[holder][name] = 1
    block_tables = []
    auxiliary = -1
    for links_in_block in attachment_blocks(links, incidence):
        degrees = Counter(holder for link in links_in_block for holder in link)
        columns = []
        for holder, degree in degrees.items():
            holders[holder][auxiliary] = degree % 2
            columns.append(auxiliary)
            auxiliary -= 1
        block_tables.append((columns, (len(columns) - 1) % 2, set()))

    tables = []
    parities = []
    exclusions = []
    appearances = {}
    for columns, parity, excluded in [
        (holder, 0, {0, sum(1 << i for i, val in enumerate(holder.values()) if val)})
        for holder in holders
    ] + block_tables:
        table = {name: 1 << i for i, name in enumerate(columns)}
        for name in table:
            appearances.setdefault(name, []).append(len(tables))
        tables.append(table)
        parities.append(parity)
        exclusions.append(excluded)

    pending = set(i for i, table in enumerate(tables) if len(table) <= 3)
    while pending:
        i = pending.pop()
        words = (0,)
        for bit in tables[i].values():
            words += tuple(word | bit for word in words)
        allowed = tuple(word for word in words if word.bit_count() % 2 == parities[i] and word not in exclusions[i])
        assert allowed, ("physical table admits no word", i)
        for variable, bit in tables[i].items():
            values = {int(bool(word & bit)) for word in allowed}
            if len(values) == 1:
                value, = values
                assert variable < 0, ("fixed exterior name", variable)
                for j in appearances.pop(variable):
                    removed = tables[j].pop(variable)
                    parities[j] ^= value
                    exclusions[j] = {word ^ (removed if value else 0) for word in exclusions[j] if bool(word & removed) == value}
                    if len(tables[j]) <= 3:
                        pending.add(j)
                break

    remaining = set(range(len(tables)))
    parts = set()
    while remaining:
        to_visit = [remaining.pop()]
        names = set()
        while to_visit:
            for variable in tables[to_visit.pop()]:
                if variable > 0:
                    names.add(variable)
                else:
                    for table in appearances[variable]:
                        if table in remaining:
                            remaining.remove(table)
                            to_visit.append(table)
        if names:
            assert len(names) >= 2
            parts.add(frozenset(names))
    return parts


class PairAudit:
    def __init__(self):
        self.checked = {}
        self.pairs = 0
        self.physical_cuts = 0

    def parts(self, parts):
        for part in parts:
            if id(part) in self.checked:
                continue
            self.checked[id(part)] = part
            for x, y in combinations(part.names, 2):
                assert part.can_meet(x, y), ("replay part is incomplete", x, y)
                self.pairs += 1

    def physical(self, rows, parts, family=None):
        expected = physical_parts(rows)
        if family is not None:
            expected = {part for part in expected if names_mask(part) & family}
        observed = {part.names for part in parts}
        assert observed == expected, ("disagreement with physical complete menus", len(rows), observed ^ expected)
        self.physical_cuts += 1


def literal(actual, withheld, audit=None):
    row = actual.rows[withheld - 1]
    replay = State.from_parts((actual.moves[withheld - 1].old,))
    family = actual.moves[withheld - 1].old.name_mask | row.fresh_mask
    end = min((actual.first_use.get(name, len(actual.rows) + 1) for name in row.fresh))
    links = {}
    retained = 0
    if audit:
        audit.physical(actual.rows[:withheld - 1], replay.parts, family)
    for k in range(withheld + 1, end):
        row = actual.rows[k - 1]
        if not ((1 << row.x) & family):
            assert not ((1 << row.y) & family)
        else:
            assert (1 << row.y) & family
            family |= row.fresh_mask
            move = row.pay(replay)
            retained += 1
            actual.check_changed_parts(move.parts, k, 0, withheld)
            if audit:
                audit.parts(move.parts)
            if k in actual.losses:
                restored = actual.restoration(move.parts, k)
                if restored:
                    links[k] = restored
        if audit:
            audit.physical(actual.rows[:withheld - 1] + actual.rows[withheld:k], replay.parts, family)
    return {"first_use": end if end <= len(actual.rows) else None, "retained_family_births": retained, "links": links}


def with_users(actual, withheld, audit):
    move = actual.moves[withheld - 1]
    replay = State.from_parts((move.old,))
    if audit:
        audit.parts(replay.parts)
    labels = [part.name_mask for part in move.parts]
    blocked = actual.rows[withheld - 1].fresh_mask
    family = move.old.name_mask | blocked
    common = move.old.name_mask & ~((1 << actual.rows[withheld - 1].x) | (1 << actual.rows[withheld - 1].y))
    later = []
    withheld_rows = [withheld]
    transfers = {}
    trajectory = {withheld: {"direct": actual.losses[withheld], "whole": actual.losses[withheld]}}
    actual_parts = {id(part): part for part in move.parts}
    physical_rows = list(actual.rows[:withheld - 1])
    if audit:
        audit.physical(physical_rows, replay.parts, family)
    for k in range(withheld + 1, len(actual.rows) + 1):
        row = actual.rows[k - 1]
        act_move = actual.moves[k - 1]
        if id(act_move.old) in actual_parts:
            later.append(k)
            del actual_parts[id(act_move.old)]
            actual_parts.update((id(part), part) for part in act_move.parts)
            paid = (1 << row.x) | (1 << row.y)
            family |= row.fresh_mask
            label, = (i for i, names in enumerate(labels) if names & paid == paid)
            labels[label] = (labels[label] ^ paid) | row.fresh_mask
            common &= ~paid
            if paid & blocked:
                blocked |= row.fresh_mask
                withheld_rows.append(k)
            else:
                cmp_move = row.pay(replay)
                common |= row.fresh_mask
                actual.check_changed_parts(cmp_move.parts, k, blocked, withheld)
                if audit:
                    audit.parts(cmp_move.parts)
                if k in actual.losses:
                    transfer = actual.restoration(cmp_move.parts, k, blocked)
                    if transfer:
                        transfers[k] = transfer
        if audit:
            if withheld_rows[-1] != k:
                physical_rows.append(row)
            audit.physical(physical_rows, replay.parts, family)

        direct = sum(
            between((part.name_mask & names & common).bit_count() for names in labels)
            for part in replay.parts
        )
        whole = sum(
            between((part.name_mask & current.name_mask & common).bit_count() for current in actual_parts.values())
            for part in replay.parts
        )
        assert 0 <= direct <= whole, (withheld, k, direct, whole)
        assert trajectory[k - 1]["direct"] != 0 or direct == 0, ("direct set reappeared", withheld, k)
        trajectory[k] = {"direct": direct, "whole": whole, "common": common.bit_count()}
    return {"family_births": later, "withheld_births": withheld_rows, "trajectory": trajectory, "transfers": transfers}


def recorded_tapes(limit=None):
    earlier = RESEARCH / "DELAYED-VISITS-20261213-001/advanced/results.json"
    longer = RESEARCH / "CARRY-CAUSES-20261213-001/replay/recharge.json"
    short_rows = tuple(Row.read(read_json(earlier)["3"]["advanced"]["input_rows"].values()))
    long_rows = tuple(Row.read(read_json(longer)["actual_rows"].values()))
    assert len(short_rows) == 35 and len(long_rows) == 83 and short_rows == long_rows[:35]
    if limit is not None:
        long_rows = long_rows[:limit]
    audit = PairAudit()
    actual = Actual.play(long_rows, audit)
    actual_pairs = audit.pairs
    single = {h: literal(actual, h, audit) for h in actual.losses}
    literal_pairs = audit.pairs - actual_pairs
    with_builders = {h: with_users(actual, h, audit) for h in actual.losses}
    if limit is None:
        expected = {16: 608, 25: 608, 32: 368, 35: 20, 54: 608, 63: 608, 70: 368, 80: 20}
        assert actual.losses == expected, actual.losses
        assert {h: {k: n for k, n in single[h]["links"].items() if k <= 35} for h in (16, 25, 32)} == {
            16: {25: 84, 32: 36, 35: 20}, 25: {32: 36, 35: 20}, 32: {35: 20},
        }
        retained_35 = with_builders[35]
        assert retained_35["transfers"] == {54: 84, 63: 84, 70: 36, 80: 20}
        assert single[35]["links"] == {54: 84, 63: 84, 70: 36} and single[35]["first_use"] == 71
        assert [retained_35["trajectory"][k]["direct"] for k in (35, 43, 83)] == [20, 60, 480]
        saved = read_json(STUDY / "results/task1.json")
        for h, replay in with_builders.items():
            for k, count in saved[str(h)]["kdir_by_birth"].items():
                assert replay["trajectory"][int(k)]["direct"] == count, (h, k, count)
            for k, count in saved[str(h)]["transfers"].items():
                assert replay["transfers"][int(k)] == count, (h, k, count)
    return {
        "births": len(long_rows),
        "losses": actual.losses,
        "literal": single,
        "with_users": with_builders,
        "physical_cuts": audit.physical_cuts,
        "within_part_pairs": {"actual": actual_pairs, "literal": literal_pairs, "with_users": audit.pairs - actual_pairs - literal_pairs},
    }


def control_comparisons(seed, count=None):
    paths = STUDY / "results"
    sample = read_json(paths / "tapes" / f"tape_name_{seed}.json")
    actual = Actual.play(tuple(Row.read(sample["rows"])))
    assert {str(k): n for k, n in actual.losses.items()} == sample["losses"], seed
    loss_reference = {
        row["k"]: row for row in read_json(paths / f"task3_name_{seed}_1500.json")["rows"]
    }
    control_reference = {
        row["k"]: row for row in read_json(paths / f"control_{seed}_1500.json")
    }
    control = tuple(k for k in range(1, len(actual.rows) + 1) if k not in actual.losses)[::4]
    assert control == tuple(control_reference), (seed, len(control), len(control_reference))
    saved_differences = []
    result = {"loss": {}, "control": {}}
    for arm, candidates, reference in (
        ("loss", tuple(actual.losses), loss_reference),
        ("control", control, control_reference),
    ):
        for h in candidates[:count]:
            info = literal(actual, h)
            info["size"] = actual.moves[h - 1].old.name_mask.bit_count()
            result[arm][h] = info
            expected = reference[h]
            expected_end = expected["lit_end"]
            expected_links = expected["lit"]
            observed_end = info["first_use"] - 1 if info["first_use"] is not None else len(actual.rows)
            observed_links = {str(k - 1): n for k, n in info["links"].items()} if arm == "loss" else len(info["links"])
            if observed_end != expected_end or observed_links != expected_links:
                saved_differences.append({"arm": arm, "birth": h, "observed_end": observed_end,
                                          "observed_links": observed_links, "archived_end": expected_end,
                                          "archived_links": expected_links})
    result["saved_differences"] = saved_differences
    return result


def literal_summary(by_seed):
    result = {}
    for arm in ("loss", "control"):
        tally = Counter()
        for study in by_seed.values():
            for row in study[arm].values():
                tally["replays"] += 1
                tally["family_births_replayed"] += row["retained_family_births"]
                if row["first_use"] is not None:
                    tally["closed"] += 1
                    tally["links"] += len(row["links"])
        result[arm] = dict(tally)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--short-prefix", type=int)
    parser.add_argument("--literal-seeds", type=int, nargs="*", default=[])
    parser.add_argument("--literal-per-arm", type=int)
    parser.add_argument("--literal-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {}
    if not args.literal_only:
        result["short_tapes"] = recorded_tapes(args.short_prefix)
    if args.literal_seeds:
        by_seed = {seed: control_comparisons(seed, args.literal_per_arm) for seed in args.literal_seeds}
        result["literal_by_seed"] = by_seed
        result["literal_summary"] = literal_summary(by_seed)
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        assert args.output.resolve() == HERE / "short_results.json"
        args.output.write_text(rendered)
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
