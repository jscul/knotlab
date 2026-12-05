"""Replay the donor-only selection before opening any free-growth evidence."""

import argparse
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

import networkx as nx
import numpy as np
from pysat.solvers import Glucose4

from starting_layer import (HERE, ORIGINALS, ORIGINAL_MASK, P6, ROOT, admitted, check_irreducible_start, clauses, exact,
                            git_bytes, names, pins, require, repeated_majority, whole_gate)


FAMILY=ROOT/"artifacts/REPEAT-FREE-USE-20261204-001/REPEAT-FREE-USE-20261204-001-E001_independent_history"
PAIR_GROW=ROOT/"research/PAIR-GROW-20261203-001"
SETTINGS=["2","P6","0","pair","s","k0","20"]
OLD_ARCHIVES=[(1,0),(11,0),(11,1)]
SOURCE_SEEDS=tuple(range(202612041000000,202612041000008))


def regenerate(module,seed):
    """Use the sealed historical generator without calling its output-writing CLI."""
    layers=module.load_layers(2,"P6",0)
    upper=layers[1]
    require(exact.raw_knots(upper)==P6,"Historical donor generator now loads a different layer above")
    groups=module.components(upper)
    pools=[module.unit_pool(group,2,"pair") for group in groups]
    engine=module.Layer(2,upper,groups,pools,"k0",module.A.nae_states(9,upper))
    rng=Random(seed)
    with redirect_stdout(StringIO()):
        grown,units,finished,_=module.grow_layer(engine,rng,np.random.default_rng(seed),"s",20)
        thinned=module.thin(engine,grown,rng,upper) if finished else None
    return exact.raw_knots(grown),units,finished,exact.raw_knots(thinned) if thinned is not None else None


def graph_description(knots):
    out=nx.Graph()
    out.add_nodes_from(ORIGINALS)
    for i,k in enumerate(knots,len(ORIGINALS)):
        out.add_edges_from((i,x) for x in k)
    return out


def isomorphic(a,b):
    ga,gb=(graph_description(k) for k in (a,b))
    if sorted(dict(ga.degree()).values())!=sorted(dict(gb.degree()).values()):
        return False,"unequal_untyped_degree_multisets"
    label_a=nx.weisfeiler_lehman_graph_hash(ga,iterations=4)
    label_b=nx.weisfeiler_lehman_graph_hash(gb,iterations=4)
    if label_a!=label_b:
        return False,"unequal_untyped_neighborhood_refinement"
    return nx.is_isomorphic(ga,gb),"exact_untyped_incidence_isomorphism"


def verify_donor_prefixes(roster,records):
    """Only donor semantics apply here, with the registered 126 constant lifts."""
    require(whole_gate(roster)["passes"],"The regenerated prethin donor terminal gate fails")
    known=set()
    earlier=[]
    checks=0
    with Glucose4() as solver:
        for i,(law,row) in enumerate(zip(roster,records,strict=True)):
            introduced=sorted(set(law)-known)
            require(row["index"]==i and row["fresh"]==introduced,"A donor growth-step certificate has a different chronological identity")
            if not introduced:
                precursor=int(row["before_equal_zero"],16)
                require(precursor>=0 and precursor.bit_length()<=len(ORIGINALS)
                        and all(admitted(precursor,k) for k in earlier) and exact.as_word(precursor,law)=="000"
                        and solver.solve(assumptions=pins(law,"000")),"A retained donor prefix implicitly writes a future knot or breaks a source state")
                checks+=1
            else:
                require(row["before_equal_zero"] is None,"A donor knot with a new distinction is spuriously given an already-held check")
            for c in clauses((law,)):
                solver.add_clause(c)
            known.update(law)
            earlier.append(law)
    lifted=[]
    for bits in product((0,1),repeat=9):
        if not all(len({bits[x] for x in k})==2 for k in P6):
            continue
        state=sum((7*value)<<(3*i) for i,value in enumerate(bits))
        require(all(admitted(state,k) for k in roster),"One prescribed P6 state lacks its constant realization in the donor")
        lifted.append(state)
    return {"growth_roster_prefixes_certified":len(roster),"all_held_predecessor_checks":checks,"all_k0_constant_lifts":len(lifted)}


def receipt(revision,freeze):
    path=FAMILY/"growth/origin.json"
    payload=git_bytes(path,revision)
    info=json.loads(payload)
    require(info["settings"]==SETTINGS and info["seed_order"]==list(SOURCE_SEEDS) and info["one_run_per_seed"] is True,
            "The donor rank is not confined to one initialization per frozen seed")
    for filename,digest in info["source_digests"].items():
        git_bytes(ROOT/filename,freeze,digest)
    references=[]
    for reference,expected in zip(info["reference_archives"],OLD_ARCHIVES,strict=True):
        descriptor=(reference["seed"],reference["row"])
        require(descriptor==expected,"The archived comparison set for donor independence has changed")
        past=json.loads(git_bytes(ROOT/reference["path"],freeze,reference["sha256"]))["rows"][reference["row"]]
        references.append((descriptor,exact.raw_knots(past["thinned list"])))
    sys.path.insert(0,str(PAIR_GROW))
    try:
        import pairgrow
    finally:
        sys.path.pop(0)
    require(Path(pairgrow.__file__).resolve()==PAIR_GROW/"pairgrow.py","The donor generator import does not resolve to the fixed file")
    checked=[]
    selected=None
    for i,attempt in enumerate(info["attempts"]):
        seed=SOURCE_SEEDS[i]
        archive=attempt["record"]
        require(attempt["index"]==i and archive["seed"]==seed and archive["run"]==0,"The source skips an earlier independent seed or uses a shared initialization")
        full,log,finished,thinned=regenerate(pairgrow,seed)
        require(finished==archive["finished"] and exact.raw_knots(archive["knots list"])==full and log==archive["units"],
                "The regenerated donor disagrees in the exact prethin chronology or draw receipt")
        qualifies=False
        details={"index":i,"donor_seed":seed,"finished":finished}
        if finished:
            require(thinned==exact.raw_knots(archive["thinned list"]) and tuple(k for k in full if k in set(thinned))==thinned,
                    "The regenerated thinned donor changes the scientific identity or existing order")
            observed=[]
            for old,current in zip(references,attempt["isomorphism"],strict=True):
                (source_seed,old_row),old_layer=old
                equivalent,why=isomorphic(thinned,old_layer)
                require((current["seed"],current["row"])==(source_seed,old_row) and current["isomorphic"]==equivalent
                        and current["base_sha256"]==exact.stamp(old_layer),"An older start is incorrectly treated as structurally independent")
                observed.append({"archive_seed":source_seed,"archive_row":old_row,"isomorphic":equivalent,"method":why})
            details["isomorphism_checks"]=observed
            if names(thinned)==ORIGINALS and not any(k["isomorphic"] for k in observed):
                verified=check_irreducible_start(thinned,require_strict=False)
                details["thinned_start_semantics"]=verified
                qualifies=verified["passes_frozen_origin_conditions"]
            if qualifies:
                earlier={row["index"]:row for row in attempt["thinned_reading"]["single_lower_removals"]}
                for index,law in enumerate(thinned):
                    row=earlier[index]
                    require(row["knot"]==list(law) and len(row["top_equal_states"])==2,"One new donor starting knot lacks its issued top-opening certificate")
                    for t,encoded in enumerate(row["top_equal_states"]):
                        raw=int(encoded,16)
                        require(0<=raw<=ORIGINAL_MASK and repeated_majority(raw)[1]==str(t)*3
                                and [j for j,k in enumerate(thinned) if not admitted(raw,k)]==[index],"A supplied original-knot omission witness breaks another lower law")
                details["full_donor_qualifying_prefixes"]=verify_donor_prefixes(full,attempt["retained_prefix_check"])
        require(qualifies==attempt["qualified"],"The independent experiment selects a different donor rank")
        details["qualified"]=qualifies
        checked.append(details)
        if qualifies:
            selected=(i,seed,thinned)
            break
    require(len(checked)==len(info["attempts"])==info["seeds_examined"],"The donor selection opened additional seeds after its first success")
    if selected is None:
        require(len(checked)==len(SOURCE_SEEDS) and not info["passed"] and info["base"] is None,"Donor exhaustion was declared without the full frozen seed menu")
    else:
        i,seed,base=selected
        require(info["passed"] and info["selected_index"]==i and info["selected_seed"]==seed and exact.raw_knots(info["base"])==base
                and info["base_sha256"]==exact.stamp(base),"The candidate free growth is supplied a different donor layer")
    return (None if selected is None else selected[2]),{"origin_science_seal":revision,"donor_input_sha256":sha256(payload).hexdigest(),
                    "frozen_design":freeze,"shortlist_examined":checked,"selected_seed":None if selected is None else selected[1],
                    "selected_ordered_start_sha256":info["base_sha256"]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",required=True)
    parser.add_argument("--seal",required=True)
    args=parser.parse_args()
    _,data=receipt(args.seal,args.freeze)
    (HERE/"origin_replay.json").write_text(json.dumps(data,indent=2)+"\n")
    print(data["selected_seed"],data["selected_ordered_start_sha256"])
