"""Small fixed physical and abstract tests of the proposed implications."""

from itertools import product
from pathlib import Path
import json

from semantics import faithful, project, table, witness


def main():
    a,c,x,d,b,z=range(6)
    raw=[(a,c,x),(a,d,x),(b,c,x),(b,c,z),(b,d,z)]
    rows=tuple(tuple(sorted(k)) for k in raw)
    payments=[((a,x),d,True),((c,x),b,True),((b,c),z,True),((b,z),d,False)]
    stages=[]
    for age in range(1,len(rows)+1):
        current=rows[:age]
        if age>1:
            payer,third,fresh=payments[age-2]; prior=rows[:age-1]
            assert any(set(payer)<=set(r) for r in prior)
            assert (third not in set(v for r in prior for v in r))==fresh
            assert set(current[-1])==set((*payer,third))
        legal,why=faithful(current)
        stages.append({"age":age,"faithful":legal,"discrepancy":why})
    q=(a,b,c,d); old = set(product((0,1),repeat=4))-set(table(rows,q))
    assert sorted("".join(map(str,w)) for w in old)==["0110","1001"]
    originals=((b,1),(d,0),(c,1))
    assert witness(rows,(*originals,(a,1))) is not None
    assert witness(rows,(*originals,(a,0))) is None
    cut=rows[2]; keep=rows[:2]+rows[3:]
    assert witness(keep,(*originals,(a,0))) is not None and any({a,c}<=set(k) for k in keep)
    layouts={}
    for label,left,right in (("cross_without_visible_row",(b,c,d),(b,a)),
                             ("visible_cause_without_cross",(b,c,d),(b,x)),
                             ("cross_but_measured_m_dropped",(b,d),(b,a))):
        observed=set(left)|set(right); projected=tuple(sorted(observed))
        layouts[label]={"left":left,"right":right,"h_in_right":a in right,"held_pair_visible":{c,a}<=observed,
                        "designated_cause_fully_measured":set(cut)<=observed,
                        "fully_measured_rows":[k for k in rows if set(k)<=observed],
                        "total_words":2**len(projected),"allowed_words":len(table(rows,projected))}
    assert layouts["cross_without_visible_row"]["allowed_words"]==14
    assert layouts["visible_cause_without_cross"]["allowed_words"]<16
    assert layouts["cross_but_measured_m_dropped"]["allowed_words"]==8
    # Three lower knots give an obstruction although each knot has a hidden name
    # and no two one-hidden knots share their missing name.
    first=((0,1,5),(2,3,6),(4,5,6)); seen=tuple(range(5))
    expected=list(table(first,seen)); outcome,clause,steps=project(first,seen)
    assert outcome=="missing" and len(expected)==30
    assert all(len(table(first[:i]+first[i+1:],seen))==32 for i in range(3))
    return {"physical_names":{"a":a,"b":b,"c":c,"d":d,"x":x,"z":z},"starting_rows":rows,"payment_sequence":payments,
            "prefixes":stages,"released_row":cut,"public_and_measured_pins":originals,"hidden":a,
            "local_measurement_comparisons":layouts,
            "longer_obstruction_example":{"knots":first,"known":seen,"full_measurement_missing":clause,
                     "missing_words":["".join(map(str,w)) for w in product((0,1),repeat=5) if w not in expected],
                     "any_single_removal_restores_all_32":True,"quantified_steps":steps}}


if __name__=="__main__":
    result=main()
    (Path(__file__).parent/"local_cases.json").write_text(json.dumps(result,indent=2)+"\n")
    print([(r["age"],r["faithful"]) for r in result["prefixes"]])
