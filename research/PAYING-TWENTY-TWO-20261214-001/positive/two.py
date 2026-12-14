"""Two unused direct copies of marked type 141 with a matched order control."""

import argparse
from fractions import Fraction as F
import json
from math import comb, prod

from returns import C, RAW, Tape, advance, mark, triple


def run(pair_first,across):
    tape=Tape()
    arms=triple(tape,tape.entrance,"root")
    advance(tape,arms,"old","root")
    spec=(0,0,2,1)
    b,_,_=mark(tape,arms,"old",spec,"source")
    r,t,u=arms[2].groups()
    a=arms[0].six
    split=tape.pay("split",(r[0],a[1] if across else t[1]))
    checkpoints={"split":(u[1],a[2])}
    copies={}
    for label,names in ((("B",b.six),("U",u)) if pair_first else (("U",u),("B",b.six))):
        branches=triple(tape,names,label)
        advance(tape,branches,"old",label)
        _,check,issued=mark(tape,branches,"old",spec,label)
        checkpoints[label]=check
        copies[label]=set(issued)|set().union(*(set(group) for arm in branches for group in arm.groups()))
        copies[label]-=set(tape.rows[-1].pair)
    assert len(copies["B"])==len(copies["U"])==30 and copies["B"].isdisjoint(copies["U"])
    assert all(copy.isdisjoint(row.pair) for label,copy in copies.items() for row in tape.rows[tape.slot(label):])
    _,book=C.seed()
    parts=book.entries[0].children
    source=None
    for row in tape.rows[35:]:
        before=next(p for p in parts if set(row.pair)<=p.names)
        after=C.split(before.advance(row))
        parts=tuple(p for p in parts if p is not before)+after
        if row.role=="source":
            source=(before,row.pair)
        if row.role in copies:
            assert C.matching(before,row.pair,*source) is not None
        if row.role=="split":
            assert sorted(len(p.names) for p in after)==[6,22]
    controls=[]
    for omit in ((),("source",),("split",)):
        readings=RAW.raw_tape(tape.rows,omit)
        assert readings[1] is None
        for role,pair in checkpoints.items():
            if role in omit:
                continue
            verdict=RAW.raw_comparison(readings,tape.slot(role),pair)["watch_before_after"]
            if omit:
                restored=(role=="U" if omit==("split",) else not across or role!="B")
                if restored:
                    assert verdict==["written","written"],(across,role,pair,verdict)
                else:
                    assert verdict!=["written","written"]
            else:
                assert verdict==["written","refused"],(across,role,pair,verdict)
            controls.append([role,tape.slot(role),omit,pair,verdict])
    return {"source":tape.slot("source"),"split":split,"paid_path":[row.pair for row in tape.rows[42:]],"controls":controls}


def bill():
    def rise(m,n):
        return prod(m+4*i for i in range(n))
    beta=prod(F(c,comb(6+4*i,2)) for i,c in enumerate((15,6,1,45,6,144)))
    orders=comb(12,6)*F(rise(6,6)**2,rise(34,12))
    chance=F(2,69)*orders*beta**2
    secondary=F(1,683684468341875)*F(rise(30,13),rise(46,13))*chance
    return {"one_six":beta,"joint_allocation":orders,"two_at_13":chance,"two_at_original_20_named_entrance":secondary}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--pilot",action="store_true")
    opts=parser.parse_args()
    result={"rates":bill(),"B_first":run(True,False)}
    if not opts.pilot:
        result.update(U_first=run(False,False),wrong_cross=run(False,True))
    print(json.dumps(result,indent=2,default=str))


if __name__=="__main__":
    main()
