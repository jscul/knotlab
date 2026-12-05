"""Project an explicitly issued fixed endpoint. These functions never generate an offer."""
from itertools import combinations, product
import json
import os
from pathlib import Path
import subprocess
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
J = (5,27,30)
L = (0,10,30)
HIDDEN = (27,30)


def bitword(state, names):
    return "".join(str((state >> v) & 1) for v in names)


def project(laws, names):
    cnf = [[sign*(v+1) for v in law] for law in laws for sign in (1,-1)]
    result = {}
    with Glucose4(bootstrap_with=cnf) as solver:
        for values in product((0,1), repeat=len(names)):
            pins = [(v+1)*(1 if bit else -1) for v,bit in zip(names, values, strict=True)]
            if not solver.solve(assumptions=pins):
                continue
            state = sum(1 << (lit-1) for lit in solver.get_model() if lit > 0)
            w = "".join(map(str,values))
            assert bitword(state,names) == w
            assert all(len(set(bitword(state,law))) == 2 for law in laws)
            result[w] = hex(state)
    return result


def restrict(word, names, subset):
    return "".join(word[names.index(v)] for v in subset)


def complement(word):
    return "".join("1" if b == "0" else "0" for b in word)


def project_table(rows, names, subset):
    return {restrict(w, names, subset) for w in rows}


def canonical(names, allowed):
    words = {"".join(w) for w in product("01", repeat=len(names))}
    excluded = sorted(words - set(allowed))
    labels = [f"x{i}" for i in names]
    cnf = "; ".join(" ".join(("" if b=="0" else "-")+v for v,b in zip(labels,w,strict=True))
                    for w in excluded) or (labels[0]+" -"+labels[0])
    cmd = [sys.executable,"-B","-m","knotlab","check","--cnf",cnf,
           "--loops",*labels[:-1],"--contact",labels[-1],"--erasure","forgetting","--json"]
    proc = subprocess.run(cmd,cwd=ROOT,env={**os.environ,"PYTHONPATH":str(ROOT/"tools")},
                          check=True,capture_output=True,text=True)
    report = json.loads(proc.stdout)
    assert set(report["allowed"]) == set(allowed)
    return {"whole_stage_projected_cnf":cnf,"canonical":report}


def minimal_readings(names, visible_by_world, issued_signed_word):
    """List every smaller reading for the nominated earlier and lower omission, including other signed words."""
    found = {}
    for n in range(1,len(names)+1):
        for subset in combinations(names,n):
            domains = {k:project_table(rows,names,subset) for k,rows in visible_by_world.items()}
            good = domains["before_M"] & domains["omit_credited_earlier"] & domains["omit_credited_lower"]
            good -= domains["with_all"]
            assert good == {complement(w) for w in good}
            if good:
                found[subset] = (good, domains)
    by_inclusion = []
    by_word = []
    for subset,(good,domains) in found.items():
        smaller = [(s,ws) for s,(ws,ds) in found.items() if set(s) < set(subset)]
        if not smaller:
            by_inclusion.append(list(subset))
        min_words = [w for w in sorted(good) if w <= complement(w)
                     and not any(restrict(w,subset,s) in ws for s,ws in smaller)]
        if not min_words:
            continue
        assert len(subset) >= 4
        initial = domains["before_M"]
        final = domains["with_all"]
        row = {"names":subset,"inclusion_minimal_as_a_reading":not smaller,
               "minimal_newly_lost_complement_pairs":[[w,complement(w)] for w in min_words],
               "contains_projection_of_issued_word":restrict(issued_signed_word,names,subset) in good,
               "exact_tables":{k:sorted(v) for k,v in domains.items()},
               "before":canonical(subset, initial),"after":canonical(subset, final)}
        by_word.append(row)
    return {"all_inclusion_minimal_name_sets":by_inclusion,"all_word_specific_minima":by_word}
