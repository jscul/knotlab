"""Full original-input and old-state obligations, before any V continuation."""
from contextlib import ExitStack
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import sys


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
U=ROOT/"research/GROWN-RECURSION-20261205-001U/independent"
sys.path.insert(0,str(U))
from verify import OLDER, actual, allows, complement, digest, full, originals, pairs, pins, replay, require, sealed_input, solver, u_pins, word

RETAINED=(28,32,35)
CURRENT=RETAINED+(44,)
A=36
YS=(40,42)


def run():
    base,events=sealed_input();writes,h=actual(base,events,(55,57))
    require(h==44,"The contracted starting history has changed")
    real,_,_,arms=replay(base,writes,h)
    roles={"without58":CURRENT,"without54":OLDER,"lower":OLDER,"introduced":OLDER}
    proof={"physical_sha256":digest(real),"axes":CURRENT,"retained":RETAINED,"A":A,"Y":YS,
           "possible_even_partner":RETAINED,"source_state_counting":"one literal completion per complete original",
           "cut_indices_provenance":{k:sha256((U/k).read_bytes()).hexdigest() for k in ("verify.py","receipt.json.gz")},
           "common_source_donors":{},"signs":{}}
    for role,(raw,paid,private,back) in arms.items():
        mp={real_id:paid_id for paid_id,real_id in back.items()}
        payer=tuple(sorted((mp[A],mp[h])))
        donors=[(i,k) for i,k in enumerate(paid) if set(payer)<=set(k)]
        require(donors,"Ordinary first introduction lacks its held pair")
        proof["common_source_donors"][role]={"mapped_pair":payer,"donors":donors}
    with ExitStack() as stack:
        intact=stack.enter_context(solver(real))
        cuts={r:stack.enter_context(solver(arms[r][0])) for r in roles}
        allwords=[f"{i:04b}" for i in range(16) if intact.solve(assumptions=pins(CURRENT,f"{i:04b}"))]
        require(len(allwords)==14 and "0000" not in allwords and "1111" not in allwords,"Source table changed")
        proof["full_source_table"]=allwords
        for t in "01":
            d=complement(t)
            source=t*4; allowed=t*3+d; old="0100" if t=="0" else "1011"
            originals_by_A={a:originals(real,CURRENT+(A,),allowed+a) for a in "01"}
            repeated=set(originals_by_A["0"])&set(originals_by_A["1"])
            row={"intact_originals_by_A":{a:{hex(u):hex(v) for u,v in vals.items()} for a,vals in originals_by_A.items()},
                 "same_original_with_both_A_values":sorted(map(hex,repeated)),"cuts":{}}
            require(len(originals_by_A[t])==611 and len(originals_by_A[d])==len(repeated)==609,
                    "Old grown sponsor differs on the marked original cohorts")
            for y in YS:
                require(not intact.solve(assumptions=pins(CURRENT,allowed)+pins((A,y),t+t)),"Intact odd guard fails")
            for role,axes in roles.items():
                sector=source if role=="without58" else old
                cut=cuts[role]
                restored=originals(arms[role][0],CURRENT,source)
                require(restored and all(not cut.solve(assumptions=pins(CURRENT,source)+(-lit,)) for lit in pins(axes,sector)),
                        "Original return is absent or bypasses the aligned word")
                for y in YS:
                    forbidden=pins(CURRENT,allowed)+pins((A,y),t+t)
                    require(not any(cut.solve(assumptions=forbidden+(-lit,)) for lit in pins(axes,sector)),
                            "A normal old holder can depart on an unlicensed earlier state")
                mates={}
                if role in ("without58","without54"):
                    move=h if role=="without58" else 28
                    target="".join(complement(char) if v==move else char for v,char in zip(CURRENT,source))
                    for u,state in restored.items():
                        require(intact.solve(assumptions=u_pins(u)+pins(CURRENT,target)),"Old counterpart changed its original")
                        mate=full(intact)
                        require(allows(real,mate) and mate&((1<<27)-1)==u,"Invalid complete counterpart")
                        if role=="without58":
                            require(allows(real,state^(1<<h)),"The immediate latest holder could not flip alone")
                        mates[hex(u)]=hex(mate)
                row["cuts"][role]={"licensed":sector,"guaranteed_count":len(restored),"restored":{hex(u):hex(v) for u,v in restored.items()},
                                   "intact_mates":mates,"guards_verified_for_Y":YS}
            proof["signs"][t]=row
    return proof


if __name__=="__main__":
    result=run()
    destination=HERE/"source.json.gz"
    destination.write_bytes(gzip.compress(json.dumps(result,sort_keys=True,separators=(",",":")).encode()+b"\n",mtime=0))
    print(sha256(destination.read_bytes()).hexdigest(),destination.stat().st_size)
