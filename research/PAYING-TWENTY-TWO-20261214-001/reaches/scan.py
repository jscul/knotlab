"""Exact named-pair census after the undivided moves from the prepared 22."""

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
OLDER = HERE.parents[1]/"AFTER-TWENTY-20261214-001"


def load(path, label):
    spec = spec_from_file_location(label,path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


D = load(OLDER/"reached/discover.py","cut_124_earlier_census")
C,FRESH = D.C,D.FRESH


def record_rows(record):
    return tuple(C.R.step(f"family {i}",item["paid"],item["issued"][0])
                 for i,item in enumerate(record["correspondence"],1))


def preexisting():
    previous = json.loads((OLDER/"reached/reachable.json").read_text())
    alternatives = json.loads((OLDER/"ranks/remaining.json").read_text())
    assert len(previous["candidates"]) == 126
    assert [row["record"]["type"] for row in alternatives["new"]] == list(range(127,133))
    return previous, alternatives


def prefix(root, initial_rows):
    actual = root.children
    counterfactual = root.acting
    mass = Fraction(1)
    for row in initial_rows:
        actor = next(p for p in actual if set(row.pair)<=p.names)
        factor = Fraction(2,sum(len(p.names) for p in actual)*(len(actor.names)-1))
        daughters, losses = D.step_factors(actor,row)
        assert not losses
        actual = tuple(p for p in actual if p is not actor)+daughters
        counterfactual = counterfactual.advance(row)
        assert counterfactual is not None
        mass *= factor
    return actual,counterfactual,mass


def actual_candidate(root, record):
    rows = record_rows(record)
    factors = root.children
    for row in rows:
        actor = next(p for p in factors if set(row.pair)<=p.names)
        children,losses = D.step_factors(actor,row)
        factors = tuple(p for p in factors if p is not actor)+children
    assert actor.count == record["prepayment_missing_count"] and losses
    return C.Candidate(record["type"],actor,rows[-1],children,rows,tuple(record["replacing_witnesses"]))


def complete_baseline(previous, alternatives):
    repeat = load(OLDER/"repeat/tape.py","larger_cut_baseline_marks")
    advanced = replace(repeat.candidate("G24"),number=126)
    omega = replace(repeat.candidate("guardCross20"),number=133)
    return [*previous["candidates"],advanced.describe(),*(x["record"] for x in alternatives["new"]),omega.describe()]


def set_groups(names, makers):
    subsets = defaultdict(list)
    for name in sorted(names):
        subsets[makers[name]].append(name)
    return tuple(tuple(g) for g in subsets.values())


def check_groups(groups, actual, withheld):
    assert set().union(*map(set,groups)) == actual.names
    assert actual.names <= withheld.names
    for group in groups:
        for other in group[1:]:
            assert C.READER.exchangeable(actual.diagram,actual.missing,group[0],other)
            assert C.READER.exchangeable(withheld.diagram,withheld.missing,group[0],other)


def restores(prior, later, loss):
    return tuple(pair for pair in loss if prior.offers(pair) and later.offers(pair))


class KnownMarks:
    """Only prepayment tables of width 26 can match a scored payment."""

    def __init__(self, root, earlier):
        self.buckets = defaultdict(list)
        self.added = []
        for record in earlier:
            if len(record["prepayment_names"]) == 26:
                candidate = actual_candidate(root,record)
                self.buckets[candidate.acting.count].append(candidate)

    def classify(self, pre, ending, daughters, suffix, witnesses):
        assert len(pre.names) == 26 and witnesses
        for earlier in self.buckets[pre.count]:
            if C.matching(pre,ending.pair,earlier.acting,earlier.paid.pair) is not None:
                return earlier.number
        number = 134+len(self.added)
        match = C.Candidate(number,pre,ending,daughters,suffix,((0,len(witnesses),witnesses[0]),))
        self.added.append(match)
        self.buckets[pre.count].append(match)
        return number


def raw_mask_control(base, suffix, watch, restored, original_losses):
    named = base+suffix
    actual = C.CHECK.raw_tape(named)
    alt = C.CHECK.raw_tape(named,("f",))
    assert actual[1] is None and alt[1] is None
    x = C.CHECK.raw_comparison(actual,len(named),watch)["watch_before_after"]
    y = C.CHECK.raw_comparison(alt,len(named),watch)["watch_before_after"]
    assert x == ["written","refused"]
    if restored:
        assert y == ["written","written"]
    else:
        assert y != ["written","written"]
    return {"family_rows":[C.serial(r) for r in suffix],"watch":watch,"actual":x,"withheld_35":y,
            "physical_lost_meetings":len(original_losses)}


def first_orbits_at_cut(pre,prior,groups,initial,old_cases):
    # Confirm the old saved grouping of named undivided moves independently.
    check_groups(groups,pre,prior)
    expected = {tuple(item["pair"]):item for item in old_cases}
    direct = set()
    for pair in combinations(sorted(pre.names),2):
        row = C.R.step("family 6",pair,initial)
        children, losses = D.step_factors(pre,row)
        if len(children) == 1:
            assert not losses
            direct.add(pair)

    grouped = set()
    group_index = {n:group for group in groups for n in group}
    for pair,status in expected.items():
        if status["physical_loss"]:
            continue
        assert status["kind"] is None and not status["restored"] and status["offspring"] == [26,[]]
        block1,block2 = (group_index[n] for n in pair)
        choices = set(combinations(block1,2)) if block1==block2 else {
            tuple(sorted((a,b))) for a in block1 for b in block2}
        assert len(choices)==status["choices"] and grouped.isdisjoint(choices)
        grouped.update(choices)
    assert direct == grouped and len(direct)==75
    return sorted(direct)


def search(base, root, before, original_cut, records, limit=None, raw=False, progress=False):
    tail = record_rows(before)[:-1]
    parts, omitted, mass = prefix(root,tail)
    pre = next(p for p in parts if len(p.names)==22)
    assert sorted(pre.names) == before["prepayment_names"] and pre.count == before["prepayment_missing_count"]
    assert mass == Fraction(original_cut["weight_exact_named_prefix"])
    initial = before["correspondence"][-1]["issued"][0]
    supplier = {n:i for i,row in enumerate(base+tail) for n in row.output}
    first_groups = set_groups(pre.names,supplier)
    assert sorted(map(len,first_groups))==[4,6,6,6]
    prepared = first_orbits_at_cut(pre,omitted,first_groups,initial,original_cut["cases"])
    family_size = sum(len(p.names) for p in parts)
    first_chance = Fraction(2,family_size*(len(pre.names)-1))
    assert first_chance == Fraction(original_cut["one_pair"]) == Fraction(1,399)
    second_chance = Fraction(2,(family_size+4)*25)
    assert second_chance == Fraction(1,525)
    one_named_route = mass*first_chance*second_chance
    baseline = KnownMarks(root,records)
    totals = Counter()
    per_first = []
    scope,example_bad,raw_witnesses = defaultdict(Counter),None,{}
    for pair in prepared[:limit]:
        first = C.R.step("family 6",pair,initial)
        (actor,), none = D.step_factors(pre,first)
        assert not none
        alt = omitted.advance(first)
        assert alt is not None
        first_receipt = set(first.output)
        groups = set_groups(actor.names,supplier|dict.fromkeys(first.output,len(base+tail)))
        check_groups(groups,actor,alt)
        counts = Counter()
        for second,multiplicity in C.orbits(actor,groups):
            row = C.R.step("family 7",second,initial+6)
            children,loss = D.step_factors(actor,row)
            old_made = len(set(second)&first_receipt)
            status = scope[old_made]
            counts["representatives"] += 1
            counts["named_choices"] += multiplicity
            status["named_choices"] += multiplicity
            withheld = alt.advance(row)
            if withheld is None:
                key = "unavailable" if not set(second)<=alt.names else "refused on omission"
                counts[key] += multiplicity
                status[key] += multiplicity
            if not loss:
                continue
            counts["losing_payments"] += multiplicity
            status["losing_payments"] += multiplicity
            successful = restores(alt,withheld,loss) if withheld is not None else ()
            if not successful:
                if example_bad is None and withheld is not None:
                    example_bad = tail+(first,row),loss
                continue
            counts["reached_payments"] += multiplicity
            status["reached_payments"] += multiplicity
            number = baseline.classify(actor,row,children,tail+(first,row),successful)
            counts[f"type {number}"] += multiplicity
        assert counts["named_choices"]==325
        per_first.append({"first":C.serial(first),"prepayment_missing_count_at_26":actor.count,"counts":counts})
        totals.update(counts)
        if progress and (len(per_first)%10==0 or len(per_first)==limit):
            print(f"Processed {len(per_first)} named first choices.",file=sys.stderr,flush=True)
    number_done = min(limit,len(prepared)) if limit is not None else len(prepared)
    assert totals["named_choices"] == 325*number_done
    for made,expected_n in enumerate((comb(20,2),20*6,comb(6,2))):
        assert scope[made]["named_choices"]==expected_n*number_done
    if raw:
        for candidate in baseline.added:
            _,_,watch = candidate.causes[0]
            lost = C.birth_loss(candidate.acting,candidate.paid,candidate.children)
            raw_witnesses[candidate.number] = raw_mask_control(base,candidate.tail,watch,True,lost)
        if example_bad:
            suffix,losses = example_bad
            raw_witnesses["loss without a link"] = raw_mask_control(base,suffix,losses[0],False,losses)
    return baseline.added, {
        "frozen_named_prefix_probability":mass, "first_pair_probability":first_chance,
        "second_pair_probability":second_chance, "one_named_route_probability":one_named_route,
        "conditional_on_cut_probability_of_covered_choices":first_chance*second_chance*totals["named_choices"],
        "probability_from_35_of_each_type":{k:one_named_route*m for k,m in totals.items() if k.startswith("type ")},
        "named_first_choices":number_done, "totals":totals, "by_number_of_inputs_from_first_receipt":scope,
        "first_payments":per_first, "raw_controls":raw_witnesses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit",type=int)
    parser.add_argument("--raw",action="store_true")
    parser.add_argument("--full-baseline",action="store_true")
    parser.add_argument("--progress",action="store_true")
    options = parser.parse_args()
    previous, saved = preexisting()
    base, initial = C.seed()
    ordered = previous["candidates"]
    entry = ordered[124]
    cut = next(x for x in saved["cuts"] if x["mark"]==124)
    found, events = search(base,initial.entries[0],entry,cut,ordered,options.limit,options.raw,options.progress)
    if options.full_baseline:
        ordered = complete_baseline(previous,saved)
        assert len(ordered)==134
        assert all(len(candidate["prepayment_names"])!=26 for candidate in ordered[126:])
    data = {"physical_prefix":[C.serial(row) for row in base], "baseline_size":134,
            "candidates":[*ordered,*(m.describe() for m in found)], "discovery":events}
    print(json.dumps(data,indent=2,default=str))


if __name__ == "__main__":
    main()
