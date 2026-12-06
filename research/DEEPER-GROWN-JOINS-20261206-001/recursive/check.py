"""A fixed depth-three construction on two separately supplied copies of the J lower."""
from argparse import ArgumentParser
from itertools import combinations
import gzip
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
PRIOR = "COMPOSE-GROWN-JOINS-20261206-001"
sys.path.insert(0,str(ROOT/"research"/PRIOR/"referee"))
from replay import base_input, fixed, held, laws, missing, replay, signed_models
from paid_checks import matched_old
from verify_donor import gate

CASE = ROOT/"artifacts/DEEPER-GROWN-JOINS-20261206-001C/DEEPER-GROWN-JOINS-20261206-001C-E001_grown_before_close/source.json.gz"
OUT = Path(__file__).resolve().parent
S = 11


def fixture():
    donor = json.loads(gzip.decompress(CASE.read_bytes()))["cases"][0]
    base = base_input()
    private = [v for v in range(27) if v != S]
    map_left = {i:i for i in range(27)}
    map_right = dict(zip(private, range(27, 53),strict=True)) | {S:S}
    two = tuple(sorted(map_right[v] for v in law) for law in base)
    original = base + tuple(tuple(law) for law in two)
    maps = [map_left | {v: v+26 for v in range(27,34)}, map_right | {v:v+33 for v in range(27,34)}]
    tape = []
    for name_map in maps:
        for pair, z, fresh in donor["steps"]:
            tape.append((tuple(sorted(name_map[v] for v in pair)), name_map[z], fresh))
    p, x, y, new = maps[0][29], maps[0][33], maps[1][33], 67
    tape.extend([(tuple(sorted((p,x))),new,True),(tuple(sorted((x,new))),y,False)])
    measured = donor["axes"][:-1]
    orig_axes = [maps[0][v] for v in measured]+[maps[1][v] for v in measured if v!=S]
    original_pattern=donor["relation"]["lost"][0][:-1]
    context=original_pattern+''.join(bit for v,bit in zip(measured,original_pattern) if v!=S)
    # g at the parent is zero on the positive original context, hence the new h loses zero.
    sign=context+"0"
    cuts = tuple(donor["lower_cuts"])+tuple(i+len(base) for i in donor["lower_cuts"])
    return original, tuple(tape), tuple(orig_axes+[new]), (sign,sign.translate(str.maketrans("01","10"))), cuts, (x,y), maps


def native_relation(allowed,axes,strict_cli):
    names = [f"v{v}" for v in axes]
    zeros = sorted(set(format(i,f"0{len(axes)}b") for i in range(1<<len(axes)))-set(allowed))
    if not strict_cli:
        # Two optional diagnostics in the canonical report admit short proofs when all proper projections are full.
        # The K1–K3 tests themselves still run on the entire table in check_knot.
        sys.path.insert(0,str(ROOT/'tools'))
        from knotlab.knots import check_knot
        from knotlab.relations import Relation
        class FullProper(Relation):
            def minimum_width(self):
                assert all(self.project([x for x in self.variables if x!=v]).is_full() for v in self.variables)
                assert bool(zeros)
                return len(self.variables)
            def is_majority_closed(self):
                absent=tuple(c=='1' for c in zeros[0])
                neighbors=[absent[:i]+(not absent[i],)+absent[i+1:] for i in range(3)]
                assert all(w in self.rows for w in neighbors) and absent not in self.rows
                return False
        rel=FullProper(tuple(names),frozenset(tuple(c=='1' for c in w) for w in allowed))
        return check_knot(rel,names[:-1],names[-1]).as_dict() | {"allowed_count":len(allowed)}
    clauses = [' '.join(('-' if s=='1' else '')+v for v,s in zip(names,word)) for word in zeros]
    out=subprocess.check_output([sys.executable,'-B','-m','knotlab','check','--cnf',';'.join(clauses),'--loops',*names[:-1],'--contact',names[-1],'--json'],cwd=ROOT,env=dict(os.environ,PYTHONPATH=str(ROOT/'tools')))
    data=json.loads(out);return {k:v for k,v in data.items() if k!='allowed'} | {"allowed_count":len(data["allowed"])}


def measure(full,strict_cli):
    start=time.monotonic()
    base,tape,axes,signs,cuts,xy,maps=fixture()
    prior=base+laws(tape[:-1]);stage=base+laws(tape)
    out={"kind":"conditional_on_explicit_two_copy_original_supply","actual_original_names":53,"actual_original_knots":len(base),"tape":tape,"axes":axes,"expected_signed_holes":signs,"cuts":cuts,"outputs":xy,
         "prefixes":replay(base,tape) if full else [gate(prior),gate(stage)]}
    tab=missing(prior,stage,axes)
    assert len(tab["before"])==1<<len(axes) and set(tab["lost"])==set(signs) and tab["full_proper_projections"]
    out["canonical"]=native_relation(tab["after"],axes,strict_cli);out["projection_counts"]=tab["one_name_forgotten_counts"]
    assert out["canonical"]["is_knot"]
    out["signed"]=[]
    for word in signs:
        t=int(word[-1]);pins=fixed(axes,word)
        orig_model=int(signed_models(prior,(),pins)[""],16)
        original=tuple((v,orig_model>>v&1) for v in range(53))
        before=signed_models(prior,(axes[-1],),original)
        after=signed_models(stage,(axes[-1],),original)
        assert set(before)=={"0","1"} and set(after)=={str(1-t)}
        repairs={}
        for side,i in enumerate((9,19)):
            seq=tape[:i]+tape[i+1:];cut_stage=base+laws(seq)
            ret=signed_models(cut_stage,xy,pins+original)
            expected=(str(1-t)+str(t),str(t)+str(1-t))[side]
            assert set(ret)=={expected},(word,side,ret)
            repairs["parent_"+str(side)]=ret
            if full and word==signs[0]: replay(base,seq)
        for role,i in enumerate(cuts):
            origin=base[:i]+base[i+1:];cut_stage=origin+laws(tape)
            ret=signed_models(cut_stage,xy,pins)
            expected=(str(1-t)+str(t),str(t)+str(1-t))[role//4]
            assert set(ret)=={expected},(word,role,ret)
            val=int(ret[expected],16)
            assert len({val>>v&1 for v in base[i]})==1
            repairs["lower_"+str(i)]=ret
            if full and word==signs[0]: replay(origin,tape)
        out["signed"].append({"word":word,"fixed_original":hex(orig_model&((1<<53)-1)),"before":before,"after":after,"repairs":repairs})
    out["wall_seconds"]=round(time.monotonic()-start,3)
    return out


if __name__=="__main__":
    p=ArgumentParser();p.add_argument("--output",type=Path,required=True);p.add_argument("--full",action="store_true");p.add_argument("--standard-cli",action="store_true");args=p.parse_args()
    record=measure(args.full,args.standard_cli);args.output.write_text(json.dumps(record,indent=2)+'\n')
    print(record["wall_seconds"],record["canonical"]["allowed_count"],len(record["cuts"]))

