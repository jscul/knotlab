"""Count the complete original inputs in the two verified secondary top words."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from replay import base_input


ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"research/CHANGING-READINGS-20261206-001K/independent"))
from cohorts import enumerate_lower


def word(state,names):
    return "".join(str((state>>name)&1) for name in names)


def digest(states):
    return sha256(b"".join(v.to_bytes(4,"little") for v in sorted(states))).hexdigest()


def read(states,right_last,cut):
    axes=(0,2,11)+tuple(sorted({3,5,7,right_last}))
    left=(3,21,7,19)
    other=(5,22,right_last,18)
    count=Counter()
    before={"0"*3+"1"*(len(axes)-3):set(),"1"*3+"0"*(len(axes)-3):set()}
    after={s:set() for s in before}
    for state in states:
        # For a fixed four-write source the output can take exactly whichever
        # bits occur among its four original roots.
        a,b=({(state>>v)&1 for v in side} for side in (left,other))
        top_third=(state>>3)&1
        initial=set(product(a,b))
        final=initial-{(top_third,top_third)}
        count[f"{len(initial)}_to_{len(final)}"]+=1
        sign=word(state,axes)
        if sign in before:
            before[sign].add(state)
            if final:
                after[sign].add(state)
    for sign in before:
        complements={v^((1<<27)-1) for v in before[sign]}
        assert complements==before["".join(str(1-int(x)) for x in sign)]
        if cut is None:
            assert not after[sign]
        else:
            assert all(len(set(word(v,cut)))==1 for v in after[sign])
    return {"axes":axes,"before_top_total_complete_originals":len(states),"complete_original_output_pair_counts":dict(count),
            "word_originals":{s:{"before":len(before[s]),"after":len(after[s]),"after_originals_sha256":digest(after[s]),
                                  "before_originals_sha256":digest(before[s]),"different_measured_word_on_same_original":0} for s in before}}


def run():
    base=base_input()
    rows=[]
    for index in (None,5,10,3,9):
        lower=base if index is None else base[:index]+base[index+1:]
        states=enumerate_lower(lower)
        cut=None if index is None else base[index]
        rows.append({"lower_index":index,"lower_knot":cut,"width_seven":read(states,8,cut),"width_six":read(states,7,cut)})
    return rows


if __name__=="__main__":
    print(json.dumps(run(),separators=(",",":")))
