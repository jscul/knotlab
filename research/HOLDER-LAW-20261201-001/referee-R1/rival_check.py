"""Independently replay complete first rounds and count exact majority words."""

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from functools import cache
from itertools import combinations, permutations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
CENSUS = ROOT / "research/FORBID-EDITS-20261126-001/starts.json"
G5 = ((1, 4, 7), (2, 5, 8), (0, 4, 8), (0, 5, 7), (0, 3, 6))
C6 = ((0, 3, 6), (1, 3, 6), (1, 4, 8), (1, 5, 7), (2, 4, 8), (2, 5, 7))


def decode_start(entry):
    count, shared, loose = entry
    supports = [[] for _ in range(count)]
    name = 0
    for first, second, multiplicity in shared:
        names = range(name, name + multiplicity)
        supports[first].extend(names)
        supports[second].extend(names)
        name += multiplicity
    for support, multiplicity in zip(supports, loose, strict=True):
        support.extend(range(name, name + multiplicity))
        name += multiplicity
    return tuple(tuple(support) for support in supports)


def holders(supports):
    output = defaultdict(set)
    for index, support in enumerate(supports):
        for name in support:
            output[name].add(index)
    return output


def census_key(supports):
    owners = holders(supports)
    if any(len(held_by) > 2 for held_by in owners.values()):
        return None
    multiplicity = Counter(tuple(sorted(held_by)) for held_by in owners.values() if len(held_by) == 2)
    loose = Counter(next(iter(held_by)) for held_by in owners.values() if len(held_by) == 1)
    return min(
        (
            len(supports),
            tuple(sorted((*sorted((numbering[a], numbering[b])), count)
                         for (a, b), count in multiplicity.items())),
            tuple(loose[numbering.index(i)] for i in range(len(supports))),
        )
        for numbering in permutations(range(len(supports)))
    )


def meetings(supports):
    output = [set() for _ in supports]
    for held_by in holders(supports).values():
        for knot in held_by:
            output[knot].update(held_by - {knot})
    return output


def groups(meets, live):
    witnesses = {knot: meets[knot] for knot in live}
    pairs = {pair for pair in combinations(sorted(live), 2)
             if witnesses[pair[0]] & witnesses[pair[1]]}
    large = []
    for size in range(len(live), 2, -1):
        for group in combinations(sorted(live), size):
            if any(set(group).issubset(prior) for prior in large):
                continue
            if all(pair in pairs for pair in combinations(group, 2)):
                if not set.intersection(*(witnesses[knot] for knot in group)):
                    large.append(group)
    covered = {pair for group in large for pair in combinations(group, 2)}
    return tuple(sorted(large)) + tuple(sorted(pairs - covered))


@dataclass(frozen=True)
class Birth:
    parents: tuple
    loose: tuple
    eligible: tuple
    extra: tuple
    demand: int
    fresh: tuple

    @property
    def support(self):
        return self.loose + self.extra + self.fresh


@dataclass(frozen=True)
class Round:
    status: str
    groups: tuple
    short: tuple
    births: tuple


def complete_round(supports, take="MET", ration="FLOOR0", treatment="STALL",
                   choice="OLDEST", selected=None, no_offshoot=False):
    held = holders(supports)
    shared = {name for name, held_by in held.items() if len(held_by) >= 2}
    loose = {
        knot: sorted(set(support) - shared, reverse=take == "Q")
        for knot, support in enumerate(supports)
    }
    live = {knot for knot, pool in loose.items() if pool}
    meets = meetings(supports)
    proposed = groups(meets, live)
    owing = Counter(knot for group in proposed for knot in group)
    short = {knot for knot in live if owing[knot] > len(loose[knot])}
    if not live:
        return Round("closed", proposed, (), ())
    if short and treatment == "STALL":
        return Round("stall", proposed, tuple(sorted(short)), ())
    kept = [group for group in proposed if not short.intersection(group)]
    spent = Counter(knot for group in kept for knot in group)
    proposals = kept[:]
    if not no_offshoot:
        proposals.extend(
            (knot,) for knot in sorted(live)
            if knot not in short or treatment == "CANCEL-OFFSHOOT"
            for _ in range(len(loose[knot]) - spent[knot])
        )
    start_count = len(supports)
    offshoot_number = Counter()
    records = []
    for index, family in enumerate(proposals):
        paid = tuple(loose[parent].pop(0) for parent in family)
        parent_holdings = set().union(*(supports[parent] for parent in family))
        candidates = ()
        extra = ()
        if take == "Q" and len(family) == 1:
            candidates = tuple(sorted(parent_holdings & shared))
        if take == "PARENT-SHARED":
            candidates = tuple(sorted(parent_holdings & shared))
        if (take == "MET" or (take == "MET-OFFSHOOTS" and len(family) == 1)
                or (take == "MET-JOINS" and len(family) > 1)):
            common = set.intersection(*(meets[parent] for parent in family))
            nearby = set().union(*(supports[witness] for witness in common))
            candidates = tuple(sorted((nearby & shared) - parent_holdings))
        if take == "CARRY":
            # The recorded first-round clause, where every start knot has no parents.
            candidates = tuple(sorted(parent_holdings & shared))
            for parent in family:
                source = sorted(set(supports[parent]) & shared)
                if source and source[0] not in extra:
                    extra += (source[0],)
        elif candidates:
            first = family[0]
            if selected is not None:
                name = selected.get(index, candidates[0])
                if name not in candidates:
                    raise ValueError("An explicit take must be eligible at the start of the round")
            elif choice == "BY-COUNT":
                name = candidates[len(supports[first]) % len(candidates)]
            elif choice == "IN-TURN":
                name = candidates[offshoot_number[first] % len(candidates)] if len(family) == 1 else candidates[0]
            else:
                name = candidates[-1] if choice == "NEWEST" else candidates[0]
            extra = (name,)
        if len(family) == 1:
            offshoot_number[family[0]] += 1
        records.append((family, paid, candidates, extra))
    draft = supports + tuple(paid + extra for _, paid, _, extra in records)
    waiting = {knot for knot in short if loose[knot] and treatment == "CANCEL-WAIT"}
    demand = Counter(
        knot for group in groups(meetings(draft), waiting | set(range(start_count, len(draft))))
        for knot in group
    )
    fresh_name = max(held) + 1
    births = []
    for knot, (family, paid, candidates, extra) in enumerate(records, start_count):
        floor = 3 - len(paid) - len(extra)
        ordinary = max(demand[knot], floor, 1)
        if ration == "FLOOR0" or (ration == "JOIN-FLOOR" and len(family) >= 3):
            fresh_count = max(0, floor)
        elif ration == "FLOOR1":
            fresh_count = max(1, floor)
        elif ration == "CAP-3":
            fresh_count = min(3, ordinary)
        elif ration == "ONE-FEWER":
            fresh_count = min(ordinary, max(0, floor, ordinary - 1))
        elif ration in {"ORD", "JOIN-FLOOR"}:
            fresh_count = ordinary
        else:
            raise ValueError(ration)
        fresh = tuple(range(fresh_name, fresh_name + fresh_count))
        fresh_name += fresh_count
        births.append(Birth(family, paid, candidates, extra, demand[knot], fresh))
    return Round("funded" if births else "waiting", proposed, tuple(sorted(short)), tuple(births))


@cache
def full_truth(width):
    domain = (1 << (1 << width)) - 1
    variables = tuple((domain // ((1 << (1 << index)) + 1)) << (1 << index)
                      for index in range(width))
    return domain, variables


def set_bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def dotword(word, names):
    return sum(((word >> name) & 1) << index for index, name in enumerate(names))


def majority_word(word, blocks):
    return sum((dotword(word, block).bit_count() >= 2) << (2 - index)
               for index, block in enumerate(blocks))


def brute_counts(supports, blocks, width, drop=None):
    counts = [0] * 8
    for word in range(1 << width):
        if all(index == drop or 0 < dotword(word, support).bit_count() < len(support)
               for index, support in enumerate(supports)):
            counts[majority_word(word, blocks)] += 1
    return counts


def strict_search(supports, start_count, audit=False, witnesses=False):
    names = sorted({name for support in supports for name in support})
    width = max(names) + 1
    encodings_per_state = 1 << (width - len(names))
    domain, bit = full_truth(width)
    constraints = []
    coheld = set()
    for support in supports:
        all_zero = all_one = domain
        for name in support:
            all_zero &= domain ^ bit[name]
            all_one &= bit[name]
        constraints.append(domain ^ (all_zero | all_one))
        coheld.update(combinations(sorted(support), 2))
    allowed = domain
    for constraint in constraints:
        allowed &= constraint
    blocks = []
    for block in combinations(names, 3):
        if any(pair in coheld for pair in combinations(block, 2)):
            continue
        a, b, c = (bit[name] for name in block)
        positive = (a & b) | (a & c) | (b & c)
        name_mask = sum(1 << name for name in block)
        blocks.append((block, name_mask, positive))
    results = []
    crossing = {}
    for i, (first, fi, fp) in enumerate(blocks):
        for j in range(i + 1, len(blocks)):
            second, sj, sp = blocks[j]
            if fi & sj:
                continue
            pair_positive = allowed & fp & sp
            for third, tk, tp in blocks[j + 1:]:
                if (fi | sj) & tk or pair_positive & tp:
                    continue
                roster = (first, second, third)
                positive = (fp, sp, tp)
                counts = []
                for code in range(8):
                    matching = allowed
                    for index, mask in enumerate(positive):
                        matching &= mask if code & (4 >> index) else domain ^ mask
                    counts.append(matching.bit_count() // encodings_per_state)
                if counts[0] or counts[7] or not all(counts[1:7]):
                    continue
                for block, mask in zip(roster, positive, strict=True):
                    if block not in crossing:
                        pos = list(set_bits(allowed & mask))
                        neg = list(set_bits(allowed & (domain ^ mask)))
                        opposed = {}
                        for law, support in enumerate(supports):
                            seen = {dotword(word, support): word for word in pos}
                            for word in neg:
                                projected = dotword(word, support)
                                if projected in seen:
                                    opposed[law] = (word, seen[projected])
                                    break
                        crossing[block] = opposed
                if any(len(crossing[block]) < len(supports) for block in roster):
                    continue
                deleted = []
                equal_words = domain ^ (fp | sp | tp)
                for i_drop in range(len(constraints)):
                    matching = equal_words & (domain ^ constraints[i_drop])
                    for law, constraint in enumerate(constraints):
                        if law != i_drop:
                            matching &= constraint
                    deleted.append(matching.bit_count() // encodings_per_state)
                if audit:
                    assert brute_counts(supports, roster, width) == [
                        count * encodings_per_state for count in counts
                    ]
                    for drop, size in enumerate(deleted):
                        profile = brute_counts(supports, roster, width, drop)
                        assert profile[0] == profile[7] == size * encodings_per_state
                result = {
                    "blocks": roster,
                    "allowed counts 000 through 111": counts,
                    "000 counts deleting one knot in order": deleted,
                    "every law needed": all(deleted),
                    "a birth needed": any(deleted[start_count:]),
                }
                if witnesses:
                    result["crossing witnesses by block then law, majority 0 then 1"] = [
                        list(crossing[block].values()) for block in roster
                    ]
                results.append(result)
    record = {"distinctions": len(names), "states": allowed.bit_count() // encodings_per_state,
              "strict blocks before single-knot control": len(blocks), "strict triples": results}
    if audit:
        words = list(set_bits(allowed))
        record["projected knot counts"] = [
            len({dotword(word, support) for word in words}) for support in supports
        ]
        record["expected knot counts"] = [2 ** len(support) - 2 for support in supports]
    return record


def read_round(supports, rule, audit, witnesses=False):
    round_record = complete_round(supports, **rule)
    grown = supports + tuple(birth.support for birth in round_record.births)
    return {
        "law": rule, "round": asdict(round_record), "supports": grown,
        "reading": strict_search(grown, len(supports), audit=audit, witnesses=witnesses),
    }


def controls(census, end):
    indices = {
        (count, tuple(map(tuple, pairs)), tuple(loose)): index
        for index, (count, pairs, loose) in enumerate(census)
    }
    report = {}
    for label, stage in [("G5", G5), ("C6", C6)][:end]:
        report[label] = {"built": strict_search(stage, len(stage), audit=True), "predecessors": []}
        for i, removed in enumerate(stage):
            predecessor = stage[:i] + stage[i + 1:]
            index = indices.get(census_key(predecessor))
            row = {
                "removed knot": removed, "census index": index, "supports": predecessor,
                "holdings": {name: sorted(held_by) for name, held_by in holders(predecessor).items()},
                "states on fixed nine distinctions": sum(brute_counts(predecessor, ((0,1,2),(3,4,5),(6,7,8)), 9)),
                "strict reading with only distinctions held in predecessor":
                    strict_search(predecessor, len(predecessor), audit=True),
            }
            if index is not None or (label == "C6" and i == 0):
                row["round controls"] = [
                    read_round(predecessor, {"take": take, "ration": ration, "choice": choice}, audit=True)
                    for take, ration, choice in [
                        ("Q", "ORD", "OLDEST"), ("Q", "ORD", "NEWEST"),
                        ("MET", "ORD", "OLDEST"), ("MET", "FLOOR0", "OLDEST"),
                        ("CARRY", "FLOOR0", "OLDEST"), ("NONE", "FLOOR0", "OLDEST"),
                    ]
                ]
            if index is not None:
                row["literal census entry"] = census[index]
                row["census supports"] = decode_start(census[index])
                row["census replay"] = [
                    read_round(row["census supports"], {"take": "MET", "ration": ration, "choice": "OLDEST"}, audit=True)
                    for ration in ["FLOOR0", "FLOOR1", "CAP-3", "ONE-FEWER"]
                ]
            report[label]["predecessors"].append(row)
    return report


def contrasts(census, end):
    records = []
    for index, treatment in [(61, "CANCEL-WAIT"), (165, "CANCEL-WAIT"),
                             (2030, "CANCEL-WAIT"), (1119, "CANCEL-OFFSHOOT")][:end]:
        supports = decode_start(census[index])
        rounds = []
        for take, ration in [
            ("MET", "FLOOR0"), ("MET", "FLOOR1"), ("MET-JOINS", "FLOOR0"),
            ("MET-OFFSHOOTS", "FLOOR0"), ("NONE", "FLOOR0"), ("CARRY", "FLOOR0"),
            ("Q", "FLOOR0"), ("Q", "ORD"),
        ]:
            rule = {"take": take, "ration": ration, "treatment": treatment}
            rounds.append(read_round(supports, rule, audit=True,
                                     witnesses=take == "MET" and ration == "FLOOR0"))
        if index == 2030:
            for take, ration in [
                ("MET", "FLOOR0"), ("MET", "FLOOR1"), ("CARRY", "FLOOR0"), ("NONE", "FLOOR0"),
            ]:
                rule = {"take": take, "ration": ration, "treatment": treatment, "no_offshoot": True}
                rounds.append(read_round(supports, rule, audit=True))
            for name in (0, 2, 3):
                rule = {"take": "PARENT-SHARED", "ration": "FLOOR0", "treatment": treatment,
                        "no_offshoot": True, "selected": {0: name}}
                rounds.append(read_round(supports, rule, audit=True))
        record = {"census index": index, "literal census entry": census[index],
                  "start supports": supports, "start reading": strict_search(supports, len(supports), audit=True),
                  "rounds": rounds}
        if index == 1119:
            grown = rounds[0]["supports"]
            assert grown[-1] == (11, 0, 12)
            record["replace only the offshoot take"] = [
                {"take": name, "reading": strict_search(grown[:-1] + ((11, name, 12),),
                                                        len(supports), audit=True)}
                for name in (3, 4)
            ]
        if index == 2030:
            rule = {"take": "MET", "ration": "FLOOR0", "treatment": treatment, "no_offshoot": True}
            grown = next(round_data["supports"] for round_data in rounds if round_data["law"] == rule)
            reduced = supports[:-1]
            record["omit dispensable founder before vs after growth"] = {
                "founder": supports[-1],
                "before": read_round(reduced, rule, audit=True),
                "after": strict_search(reduced + grown[len(supports):], len(reduced), audit=True),
            }
        records.append(record)
    return records


def sweep(census, args):
    counts = Counter()
    hits = []
    rule = {key: getattr(args, key) for key in ("take", "ration", "treatment", "choice", "no_offshoot")}
    for index in range(args.begin, min(args.end, len(census))):
        supports = decode_start(census[index])
        counts["census starts"] += 1
        round_record = complete_round(supports, **rule)
        counts[round_record.status] += 1
        if not round_record.births:
            continue
        outside_take = any(set(birth.extra) - set().union(*(supports[p] for p in birth.parents))
                           for birth in round_record.births)
        counts["funded with an outside take"] += outside_take
        grown = supports + tuple(birth.support for birth in round_record.births)
        if max(map(max, grown)) >= args.cap:
            counts["not read, above cap"] += 1
            continue
        if max(map(max, grown)) < 8:
            counts["excluded, fewer than nine distinctions"] += 1
            continue
        counts["stages read"] += 1
        counts["stages read with an outside take"] += outside_take
        result = strict_search(grown, len(supports))
        if result["strict triples"]:
            counts["stages with strict triples"] += 1
            counts["strict triples"] += len(result["strict triples"])
            counts["strict triples with a birth needed"] += sum(
                hit["a birth needed"] for hit in result["strict triples"]
            )
            counts["strict triples with every law needed"] += sum(
                hit["every law needed"] for hit in result["strict triples"]
            )
            hits.append({"census index": index, "literal census entry": census[index],
                         "outside take": outside_take,
                         **read_round(supports, rule, audit=True)})
            if args.first_all and any(hit["every law needed"] for hit in result["strict triples"]):
                break
    return {"law": rule, "cap": args.cap, "begin": args.begin, "end requested": args.end,
            "counts": counts, "hits": hits}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["controls", "contrasts", "sweep"])
    parser.add_argument("--take", default="MET",
                        choices=["MET", "MET-JOINS", "MET-OFFSHOOTS", "Q", "CARRY", "NONE"])
    parser.add_argument("--ration", default="FLOOR0")
    parser.add_argument("--treatment", default="STALL")
    parser.add_argument("--choice", default="OLDEST", choices=["OLDEST", "NEWEST", "BY-COUNT", "IN-TURN"])
    parser.add_argument("--cap", type=int, default=12)
    parser.add_argument("--begin", type=int, default=0)
    parser.add_argument("--end", type=int, default=7075)
    parser.add_argument("--first-all", action="store_true")
    parser.add_argument("--no-offshoot", action="store_true")
    args = parser.parse_args()
    census = json.loads(CENSUS.read_text())
    assert len(census) == 7075
    if args.mode == "controls":
        result = controls(census, args.end)
    elif args.mode == "contrasts":
        result = contrasts(census, args.end)
    else:
        result = sweep(census, args)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
