"""Exact original-input census for the documented direct-overlap nine-write case."""
from collections import Counter
from hashlib import sha256
from importlib.util import spec_from_file_location, module_from_spec
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PREV="CHANGING-READINGS-20261206-001K"
OLD="GROWN-RECURSION-20261205-001J"
source = ROOT / "artifacts" / OLD / (OLD+"-E001_unselected") / "donors/group-0.json"
raw = source.read_bytes()
assert sha256(raw).hexdigest() == "95fa2e4840e10afc76158d7cd9f88467a3fe30242bfdb20663b45adb3fa0193b"
roster = tuple(map(tuple,json.loads(raw)["base"]))
spec=spec_from_file_location("cohorts",ROOT/"research"/PREV/"independent/cohorts.py")
cohorts=module_from_spec(spec);spec.loader.exec_module(cohorts)
feeds=((3,21,7,19),(5,22,8,18))
axes=(0,2,11,3,5,7,8)
omissions=(None,(0,11,21),(0,11,19),(2,11,22),(2,11,18))


def bits(x,names):
    return tuple(x>>i & 1 for i in names)


def as_word(x):
    return ''.join(map(str,x))


def outputs(values):
    return (values[0],) if len(set(values))==1 else (0,1)


def measure(remove):
    inputs=cohorts.enumerate_lower([row for row in roster if row!=remove])
    transitions=Counter(); residuals=Counter(); examples={}; before=Counter(); after=Counter()
    for inp in inputs:
        word=as_word(bits(inp,axes))
        left,right=(outputs(bits(inp,names)) for names in feeds)
        c=inp>>3 & 1
        pairs=[(a,b) for a in left for b in right]
        remain=[p for p in pairs if p!=(c,c)]
        name=f"{len(pairs)} to {len(remain)}"
        transitions[name]+=1;before[word]+=1
        if remain:
            after[word]+=1
        if name not in examples or inp<examples[name]:
            examples[name]=inp
        if word in ('0001111','1110000'):
            key=word+' '+','.join(as_word(v) for v in remain)
            residuals[key]+=1
    return dict(lower_cut=remove,originals=len(inputs),pair_counts=dict(transitions),examples=examples,
                before_word_count=len(before),after_word_count=len(after),
                excluded=sorted(before.keys()-after.keys()),before_by_signed_word={w:before[w] for w in ('0001111','1110000')},
                after_by_signed_word={w:after[w] for w in ('0001111','1110000')},post_pairs_per_lost_sign=dict(residuals))


if __name__=="__main__":
    rows=[measure(cut) for cut in omissions]
    assert rows[0]['excluded']==['0001111','1110000'] and all(not row['excluded'] for row in rows[1:])
    (HERE/'census.json').write_text(json.dumps(dict(source_sha256=sha256(raw).hexdigest(),axes=axes,feeder_pairs=feeds,
                      third=3,rows=rows),indent=2)+'\n')
