"""Read only the prescribed grown-start archive and independently check all its lower knots."""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys

from pysat.solvers import Glucose4


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PREVIOUS=ROOT/"research/FRESH-SPONSOR-446-20261204-001/independent"
sys.path.insert(0,str(PREVIOUS))
from gate_replay import admitted, clauses, exact, git_bytes, names, pins, require, satisfying_state, whole_gate
sys.path.pop(0)


ORIGINALS=tuple(range(27))
ORIGINAL_MASK=(1<<len(ORIGINALS))-1
P6=((0,3,6),(1,4,7),(2,5,8),(0,3,7),(1,4,8),(2,5,6))
BLOCKS=tuple(range(27,36))
TOP=tuple(range(36,39))


def majority(inputs,out):
    for a,b in combinations(inputs,2):
        yield (-a-1,-b-1,out+1)
        yield (a+1,b+1,-out-1)


def repeated_majority(state):
    block=[int(sum((state>>x)&1 for x in ORIGINALS[3*i:3*i+3])>=2) for i in range(9)]
    group=[int(sum(block[3*i:3*i+3])>=2) for i in range(3)]
    return "".join(map(str,block)),"".join(map(str,group))


def check_irreducible_start(base,require_strict=True):
    """Independent 9/3-place majority semantics and one literal state per lower omission."""
    require(names(base)==ORIGINALS,"The archived start does not hold all 27 prescribed originals")
    majority_laws=[]
    for i,out in enumerate(BLOCKS):
        majority_laws.extend(majority(ORIGINALS[3*i:3*i+3],out))
    for i,out in enumerate(TOP):
        majority_laws.extend(majority(BLOCKS[3*i:3*i+3],out))
    guards=tuple(range(40,40+len(base)))
    switched=[(-g,*c) for g,k in zip(guards,base,strict=True) for c in clauses((k,))]
    all_blocks=tuple("".join(w) for w in product("01",repeat=len(BLOCKS)))
    expected=tuple(w for w in all_blocks if all(len({w[x] for x in k})==2 for k in P6))
    released=[]
    with Glucose4(bootstrap_with=majority_laws+switched) as solver:
        projected=tuple(w for w in all_blocks if solver.solve(assumptions=guards+pins(BLOCKS,w)))
        coarse=tuple("".join(w) for w in product("01",repeat=3) if solver.solve(assumptions=guards+pins(TOP,"".join(w))))
        if "000" not in coarse and "111" not in coarse:
            for i,law in enumerate(base):
                then=guards[:i]+(-guards[i],)+guards[i+1:]
                if not solver.solve(assumptions=then+pins(TOP,"000")):
                    continue
                raw=satisfying_state(solver)&ORIGINAL_MASK
                child,parent=repeated_majority(raw)
                require(parent=="000" and [j for j,k in enumerate(base) if not admitted(raw,k)]==[i],
                        "A lower-necessity certificate does not lift to the top or changes a retained starting law")
                released.append({"zero_based_index":i,"removed_knot":law,"full_original_hex":hex(raw),"nine_block_words":child,
                                 "released_top_word":parent})
    faithful=whole_gate(base)
    qualified=(faithful["passes"] and len(released)==len(base) and projected==expected
               and coarse==("001","010","011","100","101","110"))
    require(qualified or not require_strict,"The source fails the exact original top, P6, lower-necessity or initial gate")
    return {"block_words":len(projected),"sorted_block_words_sha256":exact.stamp(projected),"top_words":coarse,
            "starting_knots_necessary_for_the_archived_top":len(released),"all_single_top_omission_witnesses":released,"initial_gate":faithful,
            "passes_frozen_origin_conditions":qualified}


def layer_from_archive(path,revision,digest,run_index,iso_path,iso_digest,comparison_labels):
    raw=git_bytes(path,revision,digest)
    layer=json.loads(raw)
    catalog_bytes=git_bytes(iso_path,revision,iso_digest)
    catalogue=json.loads(catalog_bytes)["classes"]
    matched=[row for row in layer["rows"] if row["run"]==run_index]
    row,=matched
    base=exact.raw_knots(row["thinned list"])
    label=f"out/{path.name}#{run_index}"
    frozen=[label,*comparison_labels]
    ids={name:[i for i,group in enumerate(catalogue) if name in group] for name in frozen}
    runs=[ids[name][0] for name in frozen if len(ids[name])==1]
    require(len(runs)==len(frozen) and runs[0] not in runs[1:] and len(row["thinned list"])==len(base)==row["thinned"]["knots needed at the top"]
            and row["finished"] and row["thinned"]["strict"] and row["thinned"]["gate"] and row["thinned"]["top bound"]
            and exact.raw_knots(layer["layers"]["1"])==P6 and layer["argv"][:2]==["2","P6"],
            "The ordered archived grown start is not all-needed, strict, or distinct from the frozen prior comparison classes")
    return base,{"archive_file":str(path.relative_to(ROOT)),"archive_revision":revision,"archive_sha256":sha256(raw).hexdigest(),
                 "catalogue_sha256":sha256(catalog_bytes).hexdigest(),"archive_run":run_index,"archived_generator_argv":layer["argv"],
                 "archived_rng_seed":int(layer["argv"][-1]),"isomorphism_class_by_label":dict(zip(frozen,runs,strict=True)),
                 "ordered_knots_sha256":exact.stamp(base),"semantics":check_irreducible_start(base)}
