"""Check which existing distinctions can supply the opposite value at the licensed 99."""
from contextlib import ExitStack
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ROOT = RESEARCH.parents[1]
sys.path.insert(0,str(RESEARCH / "one_birth"))
from options import archive, model, physical, pins
from replay import originals

SCIENCE = "87dabfb2345147d5e59880035831f36cfa614038"
THREE = (46,44,58)
DROPPED = 4
TARGET = (46,4,44,58)
ALTERNATIVE = (25,46,58)


def witness(board, assumptions):
    if not board.solve(assumptions=assumptions):
        return None
    state = sum(1 << (lit-1) for lit in board.get_model() if lit > 0)
    return hex(state)


def main():
    start = physical.fixed()
    tape = archive(SCIENCE,7,"physical.json")
    earlier = tape["accepted_events"][:33]
    actual = tape["accepted_events"][33]
    base_n = len(start["base"])
    before = start["stage"]+tuple(tuple(e["knot"]) for e in earlier)
    assert earlier[-1]["birth"]==98 and actual["birth"]==99 and actual["held_pair"]==[25,58] and actual["third"]==34
    tip = before + (ALTERNATIVE,)
    payload = gzip.decompress((RESEARCH/"one_birth/witnesses.json.gz").read_bytes())
    witnessed, = json.loads(payload)
    assert witnessed["alternative"]["stage_sha256"] == physical.registered().digest(tip)
    assert witnessed["case"]["gates"]["stronger_primary"]
    omitted = {"intact":None,"omit_99":base_n+98,"omit_65":base_n+64,"omit_58":base_n+57,"D":13,"J":base_n+19}
    expected = {"omit_99":ALTERNATIVE,"omit_65":(3,44,46),"omit_58":(6,15,44),"D":(4,13,21),"J":(14,23,28)}
    assert all(tip[omitted[k]]==v for k,v in expected.items())
    width=max(max(k) for k in tip)+1
    rows = []
    counts = {}
    rosters = {k:tuple(law for i,law in enumerate(tip) if i!=cut) for k,cut in omitted.items()}
    with ExitStack() as stack:
        boards = {k:stack.enter_context(model(roster)) for k,roster in rosters.items()}
        for bit in "01":
            other = str(1-int(bit))
            reduced = pins(THREE,bit*3)
            intact=boards["intact"]
            assert witness(intact,reduced+pins((DROPPED,),other)) is not None
            assert witness(intact,reduced+pins((DROPPED,),bit)) is None
            bad = {role:witness(board,reduced+pins((DROPPED,),bit)) for role,board in boards.items()}
            assert all((state is None)==(role=="intact") for role,state in bad.items())
            refs=[]
            for x in sorted(set(range(width))-set(TARGET)):
                opposite=witness(intact,reduced+pins((x,),other))
                if opposite is None or witness(intact,reduced+pins((x,),bit)) is not None:
                    continue
                branches={}
                for role,board in boards.items():
                    bypass_units=reduced+pins((DROPPED,x),other+bit)
                    bypass=witness(board,bypass_units)
                    n_bypass=len(originals(rosters[role],bypass_units)[0]) if bypass is not None else 0
                    # For the future value h=other, a state survives NAE(4,x,h)
                    # either with 4=bit (the old missing word) or through this bypass.
                    branches[role]={"old_missing_word_example":bad[role],"bypass_with_4_opposite_and_x_at_retained_value":bypass,
                                    "bypass_distinct_originals":n_bypass,
                                    "4_and_x_already_held":any({DROPPED,x}<set(law) for law in rosters[role])}
                row={"retained_value":bit,"outside":x,"intact_example":opposite,"branches":branches,
                     "no_present_bypass_in_any_omission":all(data["bypass_with_4_opposite_and_x_at_retained_value"] is None for data in branches.values())}
                refs.append(row)
            rows+=refs
            outside=[row["outside"] for row in refs]
            both_bypass={name:witness(board,reduced+pins((DROPPED,),other)+pins(outside,bit*len(outside)))
                         for name,board in boards.items()}
            counts[bit]={"outside_forced_opposite":len(refs),"all_current_omissions_exclusive":sum(x["no_present_bypass_in_any_omission"] for x in refs),
                         "simultaneous_bypass_for_all_outside_names":both_bypass}
    assert [x["outside"] for x in rows if x["retained_value"]=="0"]==[x["outside"] for x in rows if x["retained_value"]=="1"]
    summary={"source":"Unobserved legal choice at 99 at the eighth saved prefix. No later birth or holder is generated.",
             "scope":"Drop the last original 4 and retain grown 46,44,58. Scan every existing distinction outside the four for a value opposite the three grown values throughout the intact sector. Each witnessed bypass is an admissible source state; a future holder could still distinguish it.",
             "roster_sha256":physical.registered().digest(tip),"signed_witness_payload_sha256":sha256(payload).hexdigest(),
             "width":width,"outside_names_tested":width-len(TARGET),"counts":counts,"candidates":rows,"new_offers":0}
    (HERE/"result.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(counts)
    for row in rows:
        if row["retained_value"]=="1":
            print(row["outside"], [k for k,b in row["branches"].items() if b["bypass_with_4_opposite_and_x_at_retained_value"] is not None])


if __name__=="__main__":
    main()
