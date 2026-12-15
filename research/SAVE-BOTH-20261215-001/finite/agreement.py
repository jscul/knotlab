"""Replay substitutions around two openings and their named watches."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import prod
from pathlib import Path
import sys

RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "SPEND-AND-RENEW-20261215-001" / "finite"))
from restart import SEED_TO_EVEN, family_window, home, law, meeting, pay

# Dense factors become expensive before the model's usual width bound. The
# full Boolean table checker handles these cases without changing the law.
law.LIMIT = min(law.LIMIT, 12)


def design(rounds, burn_watch=True, delayed=False, exhaust_t=False, shortened=0):
    tape = []

    def append(pair, tag):
        rank = 1 + len(tape)
        issue = law.six(rank)
        tape.append({"pair": tuple(pair), "issue": issue, "rank": rank, "tag": tag})
        return issue

    def triple(names, tag):
        return tuple(append(names[i:i+2], f"{tag}{1+i//2}") for i in (0,2,4))

    for i, pair in enumerate(SEED_TO_EVEN, 1):
        start = append(pair, f"seed_{i}")
    openings = []
    for i in range(rounds):
        s,t,d = triple(start, f"round_{i}_outer_")
        a,b,c = triple(s, f"round_{i}_inner_")
        short_j = None
        if i < shortened:
            short_j = append((a[5], b[5]), f"round_{i}_short_cross")
            append((b[4], short_j[0]), f"round_{i}_short_second")
            append((b[3], short_j[1]), f"round_{i}_short_third")
        w = append((a[0], t[0]), f"opening_{i}")
        rank = len(tape)
        openings.append({"rank": rank, "watch": (d[0], t[3]), "rival": t[1:3], "s": s, "a": a,
                         "b": b, "c": c, "t": t, "d": d, "w": w, "short_j": short_j})
        if delayed and 0 < i < rounds-1:
            old = openings[i-1]
            append((old["a"][1], old["t"][1]), f"delayed_old_gate_{i-1}")
            if exhaust_t == "late":
                append((old["t"][2], old["t"][5]), f"spend_last_old_t_{i-1}")
        if i+1 < rounds:
            triple(w, f"round_{i}_retire_")
            if burn_watch:
                append(t[3:5], f"pay_old_watch_{i}")
            if exhaust_t == "early":
                append((t[2], t[5]), f"early_spend_old_t_{i}")
        start = d
    return tape, openings


def old_losses(before_part, next_state, pair):
    old_survivors = set(before_part.names).difference(pair)
    remaining = [len(old_survivors.intersection(part.names)) for part in next_state]
    return len(old_survivors)*(len(old_survivors)-1)//2 - sum(n*(n-1)//2 for n in remaining)


def actual_replay(tape):
    states = [(law.seed_part(),)]
    for step in tape:
        before = states[-1]
        part = home(before, step["pair"][0])
        c, v = len(part.names), sum(len(p.names) for p in before)
        after = pay(before, step["pair"], step["rank"])
        states.append(after)
        step.update(acting_part=c, global_size=v, price=Fraction(2,v*(c-1)),
                    parts_after=sorted(len(p.names) for p in after), old_losses=old_losses(part,after,step["pair"]))
    return states


def alternate(tape, states, source, target, pair, first_watch, second_watch, find_loss=False, words=None):
    branch = states[source-1]
    before_part = home(branch,tape[source-1]["pair"][0])
    first, other_losses, different_watch = None,None,None
    target_before = None
    for step in tape[source-1:target]:
        rank = step["rank"]
        inputs = pair if rank == source else step["pair"]
        status = meeting(branch, inputs)
        if status != "offered":
            return {"outcome": f"{status} payment", "stopped_at": rank, "first_watch": first}
        if rank == target:
            target_before = meeting(branch, second_watch)
        try:
            branch = pay(branch, inputs, rank)
        except law.TooBig as e:
            if words is not None:
                words.fallbacks += 1
                return words.compare(source,target,pair,first_watch,second_watch,find_loss,
                                     initial_loss_state=(other_losses,different_watch) if other_losses is not None else None)
            return {"outcome":"unresolved width", "stopped_at":rank, "width":str(e), "first_watch":first}
        if rank == source:
            first = meeting(branch,first_watch) if first_watch is not None else None
            other_losses = old_losses(before_part,branch,pair)
            if other_losses and find_loss:
                different_watch = next((p for p in combinations(sorted(set(before_part.names).difference(pair)),2)
                                        if meeting(branch,p) == "refused" and meeting(states[source],p) == "offered"
                                        and set(p) != set(first_watch or ())),None)
    target_after = meeting(branch, second_watch)
    return compare_outcome(first,target_before,target_after,other_losses,different_watch)


def compare_outcome(first,target_before,target_after,other_losses,different_watch):
    if "missing" in (target_before,target_after):
        outcome = "missing target watch"
    elif target_before == "refused":
        outcome = "target already refused"
    else:
        outcome = "target restored" if target_after == "offered" else "target lost"
    return {"outcome":outcome, "first_watch":first, "target_before":target_before, "target_after":target_after,
            "source_old_losses":other_losses, "different_watch":different_watch}


def census(tape, states, source, target, first_watch, second_watch,words):
    initial = tape[source-1]["pair"]
    protected = {n for row in tape[source-1:target] for n in row["pair"]}
    protected.update(first_watch or ())
    protected.update(second_watch)
    equiv = defaultdict(list)
    part = home(states[source-1],initial[0])
    for pair in combinations(sorted(part.names),2):
        if set(pair) == set(initial) or meeting(states[source-1],pair) != "offered":
            continue
        key = tuple(sorted((law.origin(n), n if n in protected else 0) for n in pair))
        equiv[key].append(pair)
    results, representatives = Counter(), {}
    for group in equiv.values():
        pair = group[0]
        result = alternate(tape,states,source,target,pair,first_watch,second_watch,words=words)
        label = result["outcome"]
        if label in {"target restored","target lost"}:
            label += " with first watch " + str(result["first_watch"])
            label += " after alternate source loss" if result["source_old_losses"] else " after alternate source lossless"
        results[label] += len(group)
        representatives.setdefault(label,{"pair":pair, **result})
    return {"source":source,"target":target,"tested_pairs":sum(results.values()),"equivalence_classes":len(equiv),
            "counts":dict(results),"representatives":representatives}


class WordReplay:
    def __init__(self,tape,states,openings):
        sys.path.insert(0, str(RESEARCH / "FRESH-RETURNS-20261215-001" / "replay"))
        from fresh import Diagram, Row, SEED, factor, literal_play, names_mask, reverse_payment
        self.d,self.row,self.literal,self.mask,self.reverse = Diagram(),Row,literal_play,names_mask,reverse_payment
        self.tape,self.states = tape,states
        self.fallbacks = 0
        self.actual = [(self.d.primitive(SEED),frozenset(SEED))]
        by_rank = {o["rank"]:o for o in openings}
        for step in tape:
            last = self.actual[-1]
            after = self.apply(last,step)
            self.actual.append(after)
            if step["rank"] in by_rank:
                o = by_rank[step["rank"]]
                assert (self.status(last,o["watch"]),self.status(after,o["watch"])) == ("offered","refused")
                factor(self.d,after,o["d"],{2,4})

    def status(self,state,pair):
        if not set(pair) <= state[1]:
            return "missing"
        return "offered" if self.d.meet(state[0],pair) else "refused"

    def apply(self,state, step, pair=None):
        paying = step["pair"] if pair is None else pair
        row = self.row(*paying,step["issue"],self.mask(step["issue"]))
        result = self.literal(self.d,*state,(row,))
        if pair is not None:
            self.reverse(self.d,state,result,row)
        return result

    def compare(self,source,target,pair,first_watch,target_watch,find_loss=False,initial_loss_state=None):
        state = self.actual[source-1]
        first,other_losses,different_watch,target_before = None,None,None,None
        for step in self.tape[source-1:target]:
            rank = step["rank"]
            paying = pair if rank == source else step["pair"]
            permission = self.status(state,paying)
            if permission != "offered":
                return {"outcome":f"{permission} payment","stopped_at":rank,"first_watch":first}
            if rank == target:
                target_before = self.status(state,target_watch)
            state = self.apply(state,step,pair if rank == source else None)
            if rank == source:
                if initial_loss_state is None:
                    n = self.tape[source-1]["pair"][0]
                    source_part = home(self.states[source-1],n)
                    others = sorted(set(source_part.names).difference(pair))
                    lost_pairs = [p for p in combinations(others,2) if self.status(state,p) == "refused"]
                    other_losses = len(lost_pairs)
                    if find_loss:
                        different_watch = next((p for p in lost_pairs if self.status(self.actual[source],p) == "offered"
                                                and set(p) != set(first_watch or ())),None)
                else:
                    other_losses,different_watch = initial_loss_state
                if first_watch is not None:
                    first = self.status(state,first_watch)
        return compare_outcome(first,target_before,self.status(state,target_watch),other_losses,different_watch)


PANELS = {
    "pilot": {"rounds":2},
    "untouched_watch": {"rounds":2,"burn_watch":False},
    "ordinary": {"rounds":3},
    "delayed": {"rounds":3,"delayed":True},
    "late_spending": {"rounds":3,"delayed":True,"exhaust_t":"late"},
    "early_spending": {"rounds":3,"delayed":True,"exhaust_t":"early"},
    "shortened": {"rounds":3,"delayed":True,"shortened":1},
    "shortened_early": {"rounds":3,"delayed":True,"shortened":1,"exhaust_t":"early"},
    "shortened_repeat": {"rounds":3,"delayed":True,"shortened":3},
    "shortened_repeat_early": {"rounds":3,"delayed":True,"shortened":3,"exhaust_t":"early"},
}


def run(panel):
    tape, openings = design(**PANELS[panel])
    states = actual_replay(tape)
    words = WordReplay(tape,states,openings)
    named, alternatives, surveys, prices = [], {}, [], []

    def name(label,first,second,pair,first_watch=True,source_rank=None,find_loss=False):
        source = first["rank"] if source_rank is None else source_rank
        start_watch = first["watch"] if first_watch else None
        target_watch = second["watch"]
        result = alternate(tape,states,source,second["rank"],pair,start_watch,target_watch,find_loss,words)
        named.append((label,source,second["rank"],pair,start_watch,target_watch,find_loss,result))
        alternatives[label] = {"source":source,"target":second["rank"],"pair":pair,**result}

    def survey(first,second,first_watch=True,source_rank=None):
        source = first["rank"] if source_rank is None else source_rank
        start_watch = first["watch"] if first_watch else None
        result = census(tape,states,source,second["rank"],start_watch,second["watch"],words)
        surveys.append(result)
        return result

    for i,(first,second) in enumerate(zip(openings,openings[1:])):
        source,target = first["rank"],second["rank"]
        assert meeting(states[source-1],first["watch"]) == "offered"
        assert meeting(states[source],first["watch"]) == "refused"
        name(f"opening_double_{i}",first,second,first["rival"])
        result = survey(first,second)
        for label,rival in result["representatives"].items():
            if label.startswith("target restored with first watch offered"):
                name(f"strong_{i}_{label.rsplit(' ',1)[-1]}",first,second,rival["pair"],find_loss=True)
            if label.startswith("target lost with first watch refused"):
                name(f"both_lost_{i}_{label.rsplit(' ',1)[-1]}",first,second,rival["pair"],find_loss=True)
        family = family_window(tape,states,source,target)
        after_source = tape[source:target]
        issue = set(first["w"])
        spent = [(row["rank"],tuple(sorted(issue.intersection(row["pair"])))) for row in after_source if issue.intersection(row["pair"])]
        assert {n for _,ns in spent for n in ns} == issue and len(spent)==3
        prices.append({"source":source,"target":target,"family":family,"retirement":spent,
                       "named_next_global_payments":prod(row["price"] for row in after_source),
                       "named_family_payments":prod(row[3] for row in family)})

    first,second = openings[:2]
    changed_d = first["t"][2],first["t"][5]
    name("third_outer_double_through_second",first,second,changed_d,False,9)
    if PANELS[panel].get("exhaust_t") == "early":
        survey(first,second,False,9)
    if PANELS[panel].get("shortened"):
        for i,(here,next_opening) in enumerate(zip(openings,openings[1:])):
            if here["short_j"] is not None:
                for j,other in enumerate((here["a"][2],here["short_j"][2],here["c"][0])):
                    name(f"shortened_rival_{i}_{j}",here,next_opening,(here["b"][0],other),find_loss=True)
    if len(openings)>2:
        third = openings[2]
        name("first_opening_through_third",first,third,first["rival"])
        survey(first,third)
        if panel in {"delayed","shortened_repeat_early"}:
            seed_loss = {"watch":(7,13)}
            assert meeting(states[4],seed_loss["watch"]) == "offered"
            assert meeting(states[5],seed_loss["watch"]) == "refused"
            survey(seed_loss,third,source_rank=5)
        name("third_outer_double_through_third",first,third,changed_d,False,9)
        if PANELS[panel].get("exhaust_t") == "late":
            survey(first,third,False,9)
    checked = {}
    for label,source,target,pair,fw,tw,find_loss,expected in named:
        outcome = words.compare(source,target,pair,fw,tw,find_loss)
        assert expected == outcome,(label,expected,outcome)
        checked[label] = expected["outcome"]
    return {"panel":panel,"tape":tape,"openings":openings,"comparisons":surveys,"prices":prices,
            "named_alternatives":alternatives,"word_check":checked,
            "bdd_fallbacks":words.fallbacks,"global_tape_price":prod(row["price"] for row in tape)}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--panel", choices=PANELS, action="append", required=True)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    results = []
    for panel in args.panel:
        result = run(panel)
        results.append(result)
        print(panel, "losses", [(r["rank"],r["old_losses"]) for r in result["tape"] if r["old_losses"]],flush=True)
        for row in result["comparisons"]:
            print(row["source"],row["target"],row["tested_pairs"],row["counts"],flush=True)
        print("named:",result["word_check"],flush=True)
    if args.output:
        args.output.write_text(json.dumps(results,default=str,indent=2)+"\n")


if __name__ == "__main__":
    main()
