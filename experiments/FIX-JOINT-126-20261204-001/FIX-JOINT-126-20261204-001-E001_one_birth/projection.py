"""Independently enumerate the full original inputs and holder signs around one selected knot."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Cadical195, Glucose3, Glucose4, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "projection"
OLD = "RELEASE-SHARED-27-20261204-001"
PAST = ROOT / "artifacts" / OLD / (OLD + "-E001_endpoint_and_continuation")
HISTORY = PAST / "stream/followup.json"
LEDGER = PAST / "inputs/words.json.gz"
CONTEXT = PAST / "inputs/summary.json"
HISTORY_SHA = "c3974655971c44566ab55394618161085b3f9a139b54730f3783c621421ec2e8"
LEDGER_SHA = "104afd8f821a2d6c3e8190ebfcf5d1d74f99fa67e9bdd7014749ecb1862ddec9"
CONTEXT_SHA = "2f4f7127ba5787d726eaa20099e15f3a426804a7e6ec326c654d33da73fa5cd4"
STAGE_SHA = "d4356e9409e88c12bb70ce94c61e456b7ea6304a77e21f2b237be1a845200b95"
HOLDER = 126
ORIGINALS = tuple(range(27))
LOW = (1<<27)-1
TARGETS = (0x000affd, 0x7ff5002)
LABELS = ("absent","only_0","only_1","both")


def sha(raw):
    return sha256(raw).hexdigest()


def encode(value):
    return json.dumps(value,separators=(",",":"),ensure_ascii=True).encode("ascii")


def get(path, expected):
    raw = path.read_bytes()
    assert sha(raw) == expected
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def sources():
    h=get(HISTORY,HISTORY_SHA)
    original=get(LEDGER,LEDGER_SHA)
    context=get(CONTEXT,CONTEXT_SHA)
    stage=tuple(map(tuple,h["base"]+h["births"]))
    assert len(h["births"])==h["terminal_birth"]==1476 and h["holder"]==HOLDER
    assert len(stage)==1508 and max(map(max,stage))==576 and sha(encode(stage))==STAGE_SHA
    assert max(max(t) for t in h["base"])==26 and context["ledger"]["stages"][-1]==1476
    cohort={r[0]:r[3][-1][0] for r in original}
    joint=tuple(r[0] for r in original if r[3][-1][:2] == [3,False])
    assert len(cohort)==826 and joint==TARGETS and TARGETS[0]^TARGETS[1]==LOW
    return stage,cohort


def clause_rows(stage):
    clauses=[]
    for t in stage:
        p=[v+1 for v in t]
        clauses.extend((p,[-x for x in p]))
    return clauses


def input_pins(word):
    return [i+1 if (word>>i)&1 else -i-1 for i in ORIGINALS]


def satisfies(state, stage):
    return all(((state>>a)^(state>>b) | (state>>a)^(state>>c))&1 for a,b,c in stage)


def block_projection(stage):
    """Enumerate all projected pairs without giving the solver the list of cohort identities."""
    out={}
    with Glucose3(bootstrap_with=clause_rows(stage)) as sat:
        while sat.solve():
            positive=set(sat.get_model())
            word=sum(1<<v for v in ORIGINALS if v+1 in positive)
            bit=int(HOLDER+1 in positive)
            m=out.get(word,0)
            assert not m & (1<<bit)
            out[word] = m | (1<<bit)
            pins=input_pins(word)+[HOLDER+1 if bit else -HOLDER-1]
            sat.add_clause([-v for v in pins])
    return out


def pinned_projection(stage,words):
    """Independent 27-input plus sign queries, including unreachable inputs."""
    out={}
    with Cadical195(bootstrap_with=clause_rows(stage)) as sat:
        for word in sorted(words):
            pins=input_pins(word)
            out[word]=sum(1<<bit for bit in (0,1)
                          if sat.solve(assumptions=pins+[HOLDER+1 if bit else -HOLDER-1]))
    return out


def projection(stage,cohort):
    direct=pinned_projection(stage,cohort)
    exact=block_projection(stage)
    assert {w:m for w,m in direct.items() if m}==exact
    for w,m in direct.items():
        assert direct[LOW^w]==((m&1)<<1 | (m&2)>>1)
    return direct


def global_reading(stage):
    """One twin formula with shared originals and fixed opposite holder values."""
    n=max(map(max,stage))+1
    def right(v): return v+1 if v<27 else n+v-27+1
    cnf=clause_rows(stage)
    for k in stage:
        p=[right(v) for v in k]
        cnf.extend((p,[-v for v in p]))
    cnf.extend(([-HOLDER-1],[right(HOLDER)]))
    with Glucose4(bootstrap_with=cnf,with_proof=True) as sat:
        if sat.solve():
            m=set(sat.get_model())
            a=sum(1<<v for v in range(n) if v+1 in m)
            b=sum(1<<v for v in range(n) if right(v) in m)
            assert (a^b)&LOW==0 and not (a>>HOLDER)&1 and (b>>HOLDER)&1
            assert satisfies(a,stage) and satisfies(b,stage)
            return {"globally_determined":False,"opposing_states_hex":[hex(a),hex(b)],"common_original_hex":hex(a&LOW)}
        proof=sat.get_proof()
    if "0" not in proof:
        proof.append("0")
    with Minisat22(bootstrap_with=cnf) as verify:
        for line in proof:
            if line.startswith("d "):
                continue
            clause=list(map(int,line.split()))
            assert clause.pop()==0 and not verify.propagate(assumptions=[-lit for lit in clause])[0]
            verify.add_clause(clause)
    return {"globally_determined":True,"opposition_cnf_sha256":sha(encode(cnf)),"checked_drup":proof}


def distribution(masks):
    nr=Counter(masks.values())
    return {**{label:nr[i] for i,label in enumerate(LABELS)},"feasible":len(masks)-nr[0],
            "original_and_holder_combinations":nr[1]+nr[2]+2*nr[3]}


def describe(before,after):
    matrix=[[0]*4 for _ in range(4)]
    for w,a in before.items():
        b=after[w]
        assert b & ~a == 0
        matrix[a][b]+=1
    return {"mask_values":LABELS,"pre_by_post_counts":matrix,"before":distribution(before),"after":distribution(after),
            "whole_feasible_inputs_disappeared":sum(matrix[a][0] for a in (1,2,3)),
            "formerly_ambiguous_resolved_on_surviving_input":matrix[3][1]+matrix[3][2],
            "formerly_ambiguous_lost_entirely":matrix[3][0],"formerly_ambiguous_still_both":matrix[3][3],
            "formerly_unique_inputs_lost":matrix[1][0]+matrix[2][0],
            "formerly_unique_retained":matrix[1][1]+matrix[2][2]}


def offer_validity(stage,offer):
    n=max(map(max,stage))+1
    if len(offer)!=3 or offer!=tuple(sorted(set(offer))) or offer in stage or min(offer)<0 or max(offer)>n:
        raise ValueError("The selected offer is not a distinct, unwritten triple on old names or the next fresh name")
    held={p for t in stage for p in combinations(t,2)}
    sponsors=sorted(set(combinations(offer,2)) & held)
    if not sponsors:
        raise ValueError("The selected triple has no held sponsoring pair")
    return sponsors


def unrestricted_ports(stage,offer):
    words=[]
    with Minisat22(bootstrap_with=clause_rows(stage)) as sat:
        for bits in product((0,1),repeat=3):
            pins=[name+1 if bit else -name-1 for name,bit in zip(offer,bits,strict=True)]
            if sat.solve(assumptions=pins):
                words.append("".join(map(str,bits)))
    return words


def target_reachability(rows):
    result=[]
    for w,before,after in rows:
        if w in TARGETS:
            result.append({"original_word":w,"original_hex":f"0x{w:07x}","before":LABELS[before],"after":LABELS[after],
                           "retained":bool(after),"resolved":before==3 and after in (1,2)})
    return result


def baseline():
    stage,stored=sources()
    before=projection(stage,stored)
    assert before==stored
    return stage,before


def write_new(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        assert path.read_bytes()==raw, f"Existing {path.name} differs"
    else:
        with path.open("xb") as handle:
            handle.write(raw)


def produce(offer,selection_path):
    import projection_ports
    stage,before=baseline()
    sponsors=offer_validity(stage,offer)
    post=stage+(offer,)
    after=projection(post,before)
    vals=[[w,before[w],after[w]] for w in sorted(before)]
    rows=OUT/"word_masks.json.gz"
    raw=encode(vals)+b"\n"
    selection_note=None
    if selection_path:
        p=Path(selection_path).resolve()
        selection_note={"path":str(p.relative_to(ROOT)),"sha256":sha(p.read_bytes())}
    target_ports=projection_ports.analyze(stage,offer,TARGETS,holder=HOLDER)
    assert [int(r["original_input_hex"],16) for r in target_ports]==list(TARGETS)
    for r,w in zip(target_ports,TARGETS,strict=True):
        assert sum(1<<s for s in r["pre_holder_signs"])==before[w]
        assert sum(1<<s for s in r["post_holder_signs"])==after[w]
    unrestricted_before=unrestricted_ports(stage,offer)
    unrestricted_after=unrestricted_ports(post,offer)
    assert len(unrestricted_before)==8 and unrestricted_after==[w for w in unrestricted_before if w not in ("000","111")]
    report={"status":"Fixed-case census on one chosen counterfactual","source_history":str(HISTORY.relative_to(ROOT)),
            "source_history_sha256":HISTORY_SHA,"source_original_ledger_sha256":LEDGER_SHA,
            "frozen_contract_sha256":sha((HERE/"contract.json").read_bytes()),
            "pre_stage_sha256":STAGE_SHA,"post_stage_sha256":sha(encode(post)),"selection_receipt":selection_note,
            "offer":offer,"sponsoring_held_pairs":sponsors,"holder":HOLDER,
            "pre_knots":len(stage),"post_knots":len(post),"pre_names":1+max(map(max,stage)),"post_names":1+max(map(max,post)),
            "cohort_definition":"All 826 original input identities feasible at birth 275. Independently blocking the original 27 names and the holder in the raw stage enumerated all reachable pairs without the 826 as input.",
            "census":describe(before,after),"target_outcomes":target_reachability(vals),"target_conditional_ports":target_ports,
            "unconditional_offered_knot_words":{"before":unrestricted_before,"after":unrestricted_after},
            "global_twin_before":global_reading(stage),"global_twin_after":global_reading(post),
            "word_masks_file":rows.name,"word_masks_sha256_uncompressed":sha(raw),
            "word_mask_columns":["27-bit original input with name 0 least significant","pre sign mask","post sign mask"],
            "producer_sha256":sha(Path(__file__).read_bytes()),"target_producer_sha256":sha(Path(projection_ports.__file__).read_bytes())}
    assert report["global_twin_before"]["globally_determined"]==(3 not in before.values())
    assert report["global_twin_after"]["globally_determined"]==(3 not in after.values())
    if not report["global_twin_after"]["globally_determined"]:
        assert after[int(report["global_twin_after"]["common_original_hex"],16)]==3
    write_new(rows,gzip.compress(raw,mtime=0))
    write_new(OUT/"summary.json",(json.dumps(report,indent=2)+"\n").encode())
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("baseline","selected","verify"))
    parser.add_argument("--offer",type=int,nargs=3)
    parser.add_argument("--selection",type=Path)
    args=parser.parse_args()
    timer=perf_counter()
    if args.mode=="baseline":
        _,before=baseline()
        print(json.dumps({"baseline":distribution(before),"seconds":round(perf_counter()-timer,3)}))
    else:
        if args.mode=="verify":
            cached=json.loads((OUT/"summary.json").read_bytes())
            context=cached["selection_receipt"]
            args.offer=cached["offer"]
            args.selection=ROOT/context["path"] if context else None
        elif args.offer is None:
            parser.error("selected requires the actual communicated witness triple")
        report=produce(tuple(args.offer),args.selection)
        print(json.dumps({"census":report["census"],"target_outcomes":report["target_outcomes"],
                          "globally_determined":report["global_twin_after"]["globally_determined"],
                          "seconds":round(perf_counter()-timer,3)}))
