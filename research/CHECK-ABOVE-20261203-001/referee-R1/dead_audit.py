"""Recount certificates and realisations from stored birth orders."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from statistics import median
from time import monotonic


HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
P6 = ((0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 3, 7), (1, 4, 8), (2, 5, 6))
POOL = tuple(product(range(9), range(9, 18), range(18, 27)))
INDEX = {knot: i for i, knot in enumerate(POOL)}
LIFTS_PER_WORD = 4**9
ALL_LIFTS = (1 << LIFTS_PER_WORD) - 1
ALL_CROSSINGS = (1 << len(P6)) - 1
MAIN = {1, 101, 111, 112, 113, 114}
MARGINS = "grow_pair_all_gate_c1_qu_f_r_1"


def bit(word, position):
    return word >> position & 1


def nae(word, knot):
    a, b, c = knot
    return (bit(word, a) ^ bit(word, b)) or (bit(word, a) ^ bit(word, c))


def block_triple(knot):
    return tuple(member // 3 for member in knot)


def read_json(path):
    return json.loads(path.read_text())


def minority_mask(member):
    """In the base-four index, digit zero makes the block constant."""
    block, place = divmod(member, 3)
    width = 4**block
    period = max(8, 4 * width)
    pattern = ((1 << width) - 1) << (width * (place + 1))
    if width == 1:
        pattern |= pattern << 4
    return int.from_bytes(
        pattern.to_bytes(period // 8, "little") * (LIFTS_PER_WORD // period),
        "little",
    )


def lift_word(word, lift_index):
    lower = 0
    for block in range(9):
        digit = lift_index >> (2 * block) & 3
        block_bits = 7 if bit(word, block) else 0
        if digit:
            block_bits ^= 1 << (digit - 1)
        lower |= block_bits << (3 * block)
    return lower


class Reader:
    """Exact enumeration by majority word and global bit complement."""

    def __init__(self):
        self.allowed = []
        self.tests = []
        self.pass_masks = []
        self.minority = [minority_mask(member) for member in range(27)]
        relative_masks = []
        for a, b, c in POOL:
            x, y, z = (self.minority[member] for member in (a, b, c))
            relative_masks.append(tuple(
                (x ^ y ^ (ALL_LIFTS if pattern & 1 else 0))
                | (x ^ z ^ (ALL_LIFTS if pattern & 2 else 0))
                for pattern in range(4)
            ))
        for word in range(256):
            crossing_failures = sum(1 << i for i, knot in enumerate(P6) if not nae(word, knot))
            if crossing_failures:
                self.tests.append((word, crossing_failures))
            else:
                self.allowed.append(word)
            masks = []
            for (a, b, c), cases in zip(POOL, relative_masks):
                x, y, z = (bit(word, member // 3) for member in (a, b, c))
                masks.append(cases[(x ^ y) + 2 * (x ^ z)])
            self.pass_masks.append(masks)
        self.tests.sort(key=lambda row: row[1].bit_count(), reverse=True)
        assert len(self.allowed) == 63
        for word in (0, 63, 125, 255):
            for rank in (0, 1, 4, 1234, LIFTS_PER_WORD - 1):
                lower = lift_word(word, rank)
                for i, knot in enumerate(POOL):
                    assert bit(self.pass_masks[word][i], rank) == nae(lower, knot)

    def survivors(self, word, stage):
        live = ALL_LIFTS
        masks = self.pass_masks[word]
        for i in stage:
            live &= masks[i]
            if not live:
                break
        return live

    def allowed_survivors(self, stage):
        return [self.survivors(word, stage) for word in self.allowed]

    def unbound(self, stage):
        still_to_check = ALL_CROSSINGS
        for word, failed_crossings in self.tests:
            new_crossings = failed_crossings & still_to_check
            if new_crossings and self.survivors(word, stage):
                still_to_check ^= new_crossings
                if not still_to_check:
                    break
        return [list(knot) for i, knot in enumerate(P6) if not bit(still_to_check, i)]

    def additions(self, stage, alive):
        """A knot fails a word iff all its members agree across every survivor."""
        if not all(alive):
            raise ValueError("Certificate requires all upper states to be realised")
        inadmissible = set()
        for word, live in zip(self.allowed, alive):
            shared_readings = defaultdict(lambda: ([], [], []))
            for member, minority in enumerate(self.minority):
                # Restrict each member's truth function to this word's survivors.
                signature = (minority ^ live if bit(word, member // 3) else minority) & live
                shared_readings[signature][member // 9].append(member)
            for groups in shared_readings.values():
                inadmissible.update(INDEX[knot] for knot in product(*groups))
        held = set(stage)
        assert not (held & inadmissible)
        return [i for i in range(len(POOL)) if i not in held and i not in inadmissible]

    def certificate(self, stage, alive=None):
        stage = list(stage)
        if alive is None:
            alive = self.allowed_survivors(stage)
        additions = self.additions(stage, alive)
        unbound = self.unbound(stage + additions)
        return len(additions), unbound

    def first_dead(self, stage):
        lo, hi = 1, len(stage)
        while lo < hi:
            mid = (lo + hi) // 2
            if self.certificate(stage[:mid])[1]:
                hi = mid
            else:
                lo = mid + 1
        return lo


def stage_of(row):
    stage = [INDEX[tuple(knot)] for knot in row["knots list"]]
    assert len(stage) == len(set(stage)) == row["births"] + 1
    return stage


def bound_count(unbound):
    return len(P6) - len(unbound)


def near_loss(alive):
    counts = [live.bit_count() for live in alive]
    return {
        "fewest lifts": min(counts),
        "states with one lift": 2 * counts.count(1),
        "states with two lifts": 2 * counts.count(2),
    }


def check_stage(reader, row, stored=None):
    stage = stage_of(row)
    result = {"run": row["run"], "stop": row["stop"]}
    if row["stop"] == "finished":
        assert all(reader.allowed_survivors(stage))
        assert not reader.unbound(stage)
        return result
    n_additions, unbound = reader.certificate(stage)
    result.update({
        "knots": len(stage),
        "dead by the certificate": bool(unbound),
        "admissible knots": n_additions,
        "crossings bound with all of them": bound_count(unbound),
    })
    if unbound:
        claimed = (stored or {}).get("first dead prefix")
        d = claimed or reader.first_dead(stage)
        before_live = reader.allowed_survivors(stage[:d - 1])
        first_live = reader.allowed_survivors(stage[:d])
        first_additions, first_unbound = reader.certificate(stage[:d], first_live)
        before_additions, before_unbound = reader.certificate(stage[:d - 1], before_live)
        assert first_unbound and not before_unbound, (row["run"], d, claimed)
        result.update({
            "first dead prefix": d,
            "off the crossings in it": sum(block_triple(POOL[i]) not in P6 for i in stage[:d]),
            "crossings bound in it": bound_count(reader.unbound(stage[:d])),
        })
        first = {
            "admissible knots at first dead prefix": first_additions,
            "admissible knots before first dead prefix": before_additions,
            "crossings unbound with all admissible knots at first dead prefix": first_unbound,
            "lifts before first dead prefix": near_loss(before_live),
            "lifts at first dead prefix": near_loss(first_live),
        }
    else:
        first = {}
    if stored:
        assert result == stored, (result, stored)
    return result | first


def read_stages(reader, smoke, use_crossing_first):
    files = [(f, OUT / f.name.replace("_dead", "")) for f in sorted(OUT.glob("grow_*_dead.json"))]
    if use_crossing_first:
        files.extend(
            (None, f) for f in sorted(OUT.glob("grow_*_all_gate_c1_q0_f_r_*.json"))
            if f.stem.split("_")[-1].isdigit()
        )
    groups = {"main": [], "stored": [], "crossing first": []}
    reports = {}
    for source, growth in files:
        rows = read_json(growth)["rows"]
        stored = {r["run"]: r for r in read_json(source)} if source else {}
        if source:
            assert len(stored) == len(rows)
        report = []
        for row in rows[:1] if smoke else rows:
            checked = check_stage(reader, row, stored[row["run"]] if source else None)
            report.append(checked)
        print(growth.stem, len(report), flush=True)
        reports[growth.name] = report
        groups["stored" if source else "crossing first"].extend(report)
        if int(growth.stem.split("_")[-1]) in MAIN:
            groups["main"].extend(report)
    groups["all"] = groups["stored"] + groups["crossing first"]
    return reports, {key: totals(rows) for key, rows in groups.items()}


def totals(rows):
    stuck = [row for row in rows if row["stop"] == "stuck"]
    assert all(row["stop"] in ("stuck", "finished") for row in rows)
    dead = [row for row in stuck if row["dead by the certificate"]]
    sizes = [row["first dead prefix"] for row in dead]
    return {
        "runs": len(rows),
        "finished": len(rows) - len(stuck),
        "stuck": len(stuck),
        "certified dead": len(dead),
        "first dead prefix min median max": [min(sizes), median(sizes), max(sizes)] if sizes else [],
        "crossings bound at the first dead prefix": dict(sorted(
            Counter(row["crossings bound in it"] for row in dead).items()
        )),
        "fewest lifts before the first dead prefix": dict(sorted(
            Counter(row["lifts before first dead prefix"]["fewest lifts"] for row in dead).items()
        )),
        "fewest lifts at the first dead prefix": dict(sorted(
            Counter(row["lifts at first dead prefix"]["fewest lifts"] for row in dead).items()
        )),
    }


def margins_and_last_lifts(reader, smoke):
    growth = read_json(OUT / f"{MARGINS}.json")["rows"]
    margins = read_json(OUT / f"{MARGINS}_margin.json")
    last_lifts = read_json(OUT / "last_lifts.json")
    extra = []
    for row, margin, last in zip(growth, margins, last_lifts, strict=True):
        stage = stage_of(row)
        live = [ALL_LIFTS] * len(reader.allowed)
        trace = []
        d = margin["first dead prefix"]
        fewest_before_death = []
        for size, i in enumerate(stage, 1):
            live = [survivors & reader.pass_masks[word][i] for word, survivors in zip(reader.allowed, live)]
            counts = [survivors.bit_count() for survivors in live]
            summary = {
                "size": size,
                "fewest lifts": min(counts),
                "states with at most 4": 2 * sum(count <= 4 for count in counts),
                "constant lifts alive": 2 * sum(alive & 1 for alive in live),
            }
            assert summary["fewest lifts"] > 0
            if size > 1:
                trace.append(summary)
            if d - 2 <= size <= d:
                fewest_before_death.append(summary | near_loss(live))
            if size == d:
                last_check = singleton_lifts(reader, row, stage[:d], live)
                assert all(last_check[key] == value for key, value in last.items()), (last_check, last)
        assert {"run": row["run"], "stop": row["stop"], "first dead prefix": d, "trace": trace} == margin
        extra.append({
            "trace rows compared": len(trace),
            "trace at 20 and 40 knots": [entry for entry in trace if entry["size"] in (20, 40)],
            "trace from two before through the first dead prefix": fewest_before_death,
            **last_check,
        })
        print("realisation trace and last lifts", row["run"], len(trace), flush=True)
        if smoke:
            break
    return extra


def singleton_lifts(reader, row, stage, live):
    singleton = [(word, alive.bit_length() - 1)
                 for word, alive in zip(reader.allowed, live) if alive.bit_count() == 1]
    lower_words = [lift_word(word, lift_index) for word, lift_index in singleton]
    complement = (1 << 27) - 1
    assert all(nae(lower, knot) == nae(lower ^ complement, knot) for lower in lower_words for knot in POOL)
    nonconstant = sorted(
        sum((lift_index >> (2 * block) & 3) != 0 for block in range(9))
        for _, lift_index in singleton
        for _ in range(2)
    )
    count = 2 * len(singleton)
    single_kept = [sum(nae(word, knot) for knot in POOL) for word in lower_words]
    kept = [i for i, knot in enumerate(POOL) if all(nae(word, knot) for word in lower_words)]
    all_admissible = len(reader.additions(stage, live))
    return {
        "run": row["run"],
        "first dead prefix": len(stage),
        "states with one lift left": count,
        "blocks not constant in those lifts": nonconstant,
        "knots breaking none of them": len(kept),
        "729 * 0.75^m": round(729 * 0.75**count, 1),
        "admissible knots at the first dead prefix (dead.py)": all_admissible,
        "complement pairs of singleton lifts": len(singleton),
        "729 * 0.75 per complement pair": round(729 * 0.75**len(singleton), 2),
        "knots kept by each complement pair": single_kept,
        "crossings unbound when all knots kept by singleton lifts are held": reader.unbound(kept),
        "knots kept by all singleton lifts but rejected by states with multiple lifts":
            len(kept) - len(stage) - all_admissible,
    }


def cores(reader, smoke):
    growth = read_json(OUT / f"{MARGINS}.json")["rows"]
    stored = read_json(OUT / f"{MARGINS}_core.json")
    for row, expected in zip(growth[:1] if smoke else growth, stored):
        stage = stage_of(row)[:expected["dead prefix"]]
        for i in reversed(range(len(stage))):
            remaining = stage[:i] + stage[i + 1:]
            if reader.certificate(remaining)[1]:
                stage = remaining
        for i in range(len(stage)):
            assert not reader.certificate(stage[:i] + stage[i + 1:])[1]
        n_additions, unbound = reader.certificate(stage)
        core = [POOL[i] for i in stage]
        assert {
            "run": row["run"],
            "dead prefix": expected["dead prefix"],
            "least dead part": [list(knot) for knot in core],
            "on a crossing": [block_triple(knot) in P6 for knot in core],
            "blocks": [list(block_triple(knot)) for knot in core],
            "crossings never bound": unbound,
            "admissible knots": n_additions,
        } == expected
        print("newest-first deletion and single deletions", row["run"], len(core), flush=True)
    return stored[:1] if smoke else stored


def refusal_with_multiple_realisations(reader):
    stage = [INDEX[knot] for knot in ((0, 12, 18), (0, 13, 19), (1, 12, 19), (1, 13, 18))]
    before = reader.allowed_survivors(stage[:-1])
    after = reader.allowed_survivors(stage)
    assert all(before)
    lost = [alive.bit_count() for alive, remaining in zip(before, after) if not remaining]
    assert lost and min(lost) > 1
    return {
        "knots in order": [list(POOL[i]) for i in stage],
        "upper states lost at the fourth knot": 2 * len(lost),
        "realisations per lost upper state before the fourth knot": sorted(set(lost)),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--smoke", action="store_true", help="read the first run of each arm and the first trace and core")
    cli.add_argument("--crossing-first", action="store_true", help="also read the unbounded crossing-first arms")
    args = cli.parse_args()
    started = monotonic()
    reader = Reader()
    setup = monotonic()
    stages, tally = read_stages(reader, args.smoke, args.crossing_first)
    after_stages = monotonic()
    margins = margins_and_last_lifts(reader, args.smoke)
    after_margins = monotonic()
    core = cores(reader, args.smoke)
    refusal = refusal_with_multiple_realisations(reader)
    report = {
        "allowed upper states": 2 * len(reader.allowed),
        "allowed upper states before imposing any crossings": 512,
        "possible lower realisations of each upper state": LIFTS_PER_WORD,
        "possible knots": len(POOL),
        "stage groups": tally,
        "stages by raw birth order file": stages,
        "margin and last-lift checks": margins,
        "newest-first deletion checks": core,
        "one refusal with multiple realisations per lost state": refusal,
        "seconds": {
            "setup": round(setup - started, 2),
            "certificates": round(after_stages - setup, 2),
            "margins": round(after_margins - after_stages, 2),
            "deletions and refusal witness": round(monotonic() - after_margins, 2),
        },
    }
    print(json.dumps({key: report[key] for key in ("stage groups", "seconds")}, indent=2), flush=True)
    if not args.smoke:
        (HERE / "dead_counts.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
