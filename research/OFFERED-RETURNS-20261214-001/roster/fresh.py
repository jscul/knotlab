"""Fixed-rank counts, omitting only branches whose counts are already determined."""

import argparse
import json
from collections import Counter
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from sys import stderr


HERE = Path(__file__).resolve().parent
SPEC = spec_from_file_location("offered_census_for_fresh", HERE / "check.py")
C = module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def successor(factors, omissions, row):
    prior = next(p for p in factors if set(row.pair) <= p.names)
    after = prior.advance(row)
    assert after is not None
    children = C.split(after)
    lost = C.birth_loss(prior, row, children) if len(children) > 1 else ()
    alternatives, restored = [], []
    for source, older in omissions:
        following = older.advance(row)
        if following is not None:
            alternatives.append((source, following))
            watches = tuple(pair for pair in lost if older.offers(pair) and following.offers(pair))
            if watches:
                restored.append((source, len(watches), watches[0]))
    return prior, children, alternatives, tuple(restored)


def reload_candidates(ledger):
    base, book = C.seed()
    root, = book.entries
    assert ledger["physical_prefix"] == json.loads(json.dumps([C.serial(row) for row in base]))
    for record in ledger["candidates"][1:]:
        suffix, factors, omissions = [], root.children, ((0, root.acting),)
        for index, named in enumerate(record["correspondence"], 1):
            row = C.R.step(f"family {index}", named["paid"], named["issued"][0])
            assert list(row.output) == named["issued"]
            prior, children, alternatives, restored = successor(factors, omissions, row)
            if restored:
                alternatives.append((index, C.joined(factors)))
            factors = tuple(part for part in factors if part is not prior) + children
            omissions = tuple(alternatives)
            suffix.append(row)
        assert restored == tuple((i, number, tuple(watch)) for i, number, watch in record["replacing_witnesses"])
        assert prior.names == set(record["prepayment_names"]) and prior.count == record["prepayment_missing_count"]
        assert sorted((sorted(p.names) for p in children), key=lambda group: (len(group), group)) == record["resulting_parts"]
        assert book.add(prior, row, children, tuple(suffix), restored) == record["type"]
    return base, book


class FixedRank:
    def __init__(self, root, rank, begin):
        self.root = root
        self.rank = rank
        self.begin = begin
        self.size = len(root.acting.names)
        self.distribution = [Counter() for _ in range(rank+1)]
        self.checked = Counter()
        self.first_hit = None

    def run(self):
        groups = C.safe_groups(self.root.acting, self.root.paid)
        self.visit(0, self.root.children, ((0, self.root.acting),), groups, (), Fraction(1), ())
        for counts in self.distribution:
            assert sum(counts.values()) == 1
        return {"fresh_distribution": self.distribution,
                "fresh_means": [sum(c*mass for c, mass in row.items()) for row in self.distribution],
                "checked": self.checked}

    def visit(self, level, factors, omissions, groups, stock, mass, rows):
        self.checked["visited_prefixes"] += 1
        self.distribution[level][len(stock)] += mass
        if level == self.rank:
            return
        if not stock and (not omissions or max(len(p.names) for p in factors)+4*(self.rank-level-1) < self.size):
            for counts in self.distribution[level+1:]:
                counts[0] += mass
            self.checked["prefixes with all further counts zero"] += 1
            return
        names = sum(len(p.names) for p in factors)
        slot = self.begin + 6*level
        for part in factors:
            size = len(part.names)
            for pair, multiplicity in C.orbits(part, groups):
                outcome_mass = mass*Fraction(2*multiplicity, names*(size-1))
                retained = tuple(copy for copy in stock if copy.isdisjoint(pair))
                same_type = size == self.size and C.matching(part, pair, self.root.acting, self.root.paid.pair) is not None
                if level+1 == self.rank and (not same_type or not omissions):
                    self.distribution[level+1][len(retained)] += outcome_mass
                    self.checked["last services with a predetermined count"] += 1
                    continue

                row = C.R.step(f"test service {level+1}", pair, slot)
                _, children, alternatives, restored = successor(factors, omissions, row)
                if restored:
                    if same_type:
                        descendants = frozenset().union(*(p.names for p in children))
                        assert all(descendants.isdisjoint(copy) for copy in retained)
                        retained += (descendants,)
                        if self.first_hit is None or len(rows) < len(self.first_hit[0])-1:
                            self.first_hit = (rows+(row,), restored)
                    alternatives.append((level+1, C.joined(factors)))
                siblings = tuple(p for p in factors if p is not part)
                remaining = tuple(tuple(n for n in group if n not in pair) for group in groups)
                self.visit(level+1, siblings+children, tuple(alternatives), tuple(g for g in remaining if g)+(row.output,),
                           retained, outcome_mass, rows+(row,))


def raw_return(base, candidate, recorded):
    if recorded is None:
        return None
    rows, causes = recorded
    full = base + candidate.tail + rows
    actual, actual_stop = C.CHECK.raw_tape(full)
    assert actual_stop is None
    controls = []
    for source, restored, watch in causes:
        skip = candidate.paid.role if source == 0 else rows[source-1].role
        without, stop = C.CHECK.raw_tape(full, (skip,))
        assert stop is None
        actual_result = C.CHECK.raw_comparison((actual, actual_stop), len(full), watch)["watch_before_after"]
        withheld_result = C.CHECK.raw_comparison((without, stop), len(full), watch)["watch_before_after"]
        assert actual_result == ["written", "refused"] and withheld_result == ["written", "written"]
        controls.append({"source": source, "number_restored": restored, "watch": watch,
                         "actual": actual_result, "withheld": withheld_result})
    return {"relative_service": len(rows), "matched_family_tape": [C.serial(row) for row in rows], "raw": controls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rank", type=int, default=3)
    parser.add_argument("--types", type=int, nargs="+")
    parser.add_argument("--progress", action="store_true")
    parser.add_argument("--witness", action="store_true")
    options = parser.parse_args()
    ledger = json.loads((HERE / "results.json").read_text())
    base, catalogue = reload_candidates(ledger)
    first_name = base[-1].output[-1] + 1
    numbers = options.types if options.types is not None else range(len(catalogue.entries))
    answer = {}
    for index in numbers:
        source = catalogue.entries[index]
        census = FixedRank(source, options.rank, first_name + 6*len(source.tail))
        result = census.run()
        previous = ledger["fixed_family_restarts"][str(index)]
        for expected, checked in zip(previous, result["fresh_distribution"]):
            assert {int(k): Fraction(v) for k, v in expected["fresh_distribution"].items()} == checked
        if options.rank >= 4 and index == 0:
            assert result["fresh_means"][4] == Fraction(8, 27885)
        if options.witness:
            result["first_return_witness"] = raw_return(base, source, census.first_hit)
        answer[index] = result
        if options.progress:
            print(f"Type {index}: {result['fresh_means'][-1]}, {result['checked']['visited_prefixes']} visited prefixes",
                  file=stderr, flush=True)
    print(json.dumps(answer, indent=2, default=str))


if __name__ == "__main__":
    main()
