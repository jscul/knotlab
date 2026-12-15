"""Check simultaneous payment of the restored surviving meetings."""

from argparse import ArgumentParser
from collections import Counter
from importlib import import_module
from itertools import combinations
from pathlib import Path
import json

study = import_module("return")
from endpoints import actual, word_pay, word_permission
from restart import home, law, meeting, pay


def run(all_changes):
    tape, roles, targets = study.paired_setup("QD")
    diagram, words, states = actual(tape)
    g = roles["g"]
    rows = tape.rows
    current = rows[g-1]["pair"]
    names = sorted(home(states[g-1], current[0]).names)
    pairs = combinations(names,2) if all_changes else (roles["g_rival"],)
    marks = tuple(targets[k][2] for k in "QD")
    counts = Counter()
    panel = {}
    for rival in pairs:
        if set(rival) == set(current):
            continue
        physical = states[g-1]
        truth = None
        for row in rows[g-1:]:
            rank = row["rank"]
            pair = rival if rank == g else row["pair"]
            if truth is None:
                status = meeting(physical,pair)
            else:
                status = word_permission(diagram,truth,pair)
            if status != "offered":
                counts[status] += 1
                break
            if truth is None:
                try:
                    physical = pay(physical,pair,rank)
                except law.TooBig:
                    truth = words[g-1]
                    for prior in rows[g-1:rank-1]:
                        earlier = rival if prior["rank"] == g else prior["pair"]
                        truth = word_pay(diagram,truth,prior,earlier)
            if truth is not None:
                truth = word_pay(diagram,truth,row,pair)
        else:
            # This extra named observation uses a literal replay independent of the
            # part update. Its immediate pair choices include both closing orders.
            reference = set(rival) == set(roles["g_rival"])
            if truth is None and reference:
                truth = words[g-1]
                for row in rows[g-1:]:
                    truth = word_pay(diagram,truth,row,rival if row["rank"] == g else row["pair"])
            def permission(w):
                if truth is None:
                    return meeting(physical,w)
                return word_permission(diagram,truth,w)
            indiv = tuple(permission(w) == "offered" for w in marks)
            if not all(indiv):
                counts[str(indiv)] += 1
                continue
            order = Counter()
            for i in (0,1):
                first = study.all_j_watches({"J_groups": targets["QD"[i]][1]}) if reference else (marks[i],)
                second = study.all_j_watches({"J_groups": targets["DQ"[i]][1]}) if reference else (marks[1-i],)
                for w in first:
                    assert permission(w) == "offered"
                    rank = len(rows)+1
                    if truth is None:
                        try:
                            after = pay(physical,w,rank)
                            n = sum(meeting(after,v) == "offered" for v in second)
                        except law.TooBig:
                            truth = words[g-1]
                            for row in rows[g-1:]:
                                pair = rival if row["rank"] == g else row["pair"]
                                truth = word_pay(diagram,truth,row,pair)
                    if truth is not None:
                        after = word_pay(diagram,truth,{"pair":w,"issue":law.six(rank)})
                        n = sum(word_permission(diagram,after,v) == "offered" for v in second)
                    order["QD"[i]] += n
            counts[f"both separately; payable together {tuple(order[k] > 0 for k in 'QD')}"] += 1
            if reference:
                panel = {"rival":rival,"marks":marks,"singly_offered_per_target":20,
                         "tried_each_order":400,"jointly_offered":dict(order)}
    return {"number_of_changes":sum(counts.values()),"outcomes":counts,"fixed_panel":panel}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--all",action="store_true")
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    law.LIMIT = 15
    result = run(args.all)
    print(result)
    if args.output:
        args.output.write_text(json.dumps(result,indent=2)+"\n")
