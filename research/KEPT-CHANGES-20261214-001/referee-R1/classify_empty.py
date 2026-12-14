"""Retain the label on a replay-live name when a withheld descendant spends it."""
from collections import Counter
from itertools import islice
import json
from pathlib import Path
import sys
from replay import Tape
from law import State

HERE=Path(__file__).resolve().parent


def augmented(state, masks):
    pairs = 0
    for p in state.parts:
        total = 0
        for mask in masks:
            n = (mask & p.name_mask).bit_count()
            pairs += total * n
            total += n
    return pairs


def study(seed,limit=None):
    raw=json.loads((HERE.parent/f"results/tapes/tape_name_{seed}.json").read_text())
    saved=json.loads((HERE/f"replay_name_{seed}.json").read_text())
    tape=Tape(raw["rows"])
    result=[]
    for r in saved["results"]["loss"][:limit]:
        if not r["emptied_birth"]:
            continue
        h=tape.events[r["k"]-1]
        alt=State.from_parts((h.move.old,))
        masks=[p.name_mask & ~h.fresh_mask for p in h.move.parts]
        withheld=h.fresh_mask
        for label,g in islice(tape.family(h),240):
            inputs=(1<<g.x)|(1<<g.y)
            if withheld & inputs:
                withheld |= g.fresh_mask
            else:
                assert masks[label] & inputs == inputs
                masks[label]=(masks[label] ^ inputs) | g.fresh_mask
                alt.step(g.x,g.y,g.fresh)
            if g.number==r["emptied_birth"]:
                at_empty=augmented(alt,masks)
        result.append([r["k"],r["emptied_birth"],at_empty,augmented(alt,masks)])
    return result


if __name__=="__main__":
    if sys.argv[1:]:
        print(study(103,8))
    else:
        out={seed:study(seed) for seed in range(101,111)}
        (HERE/"classify_empty.json").write_text(json.dumps(out,indent=2)+"\n")
        rows=[v for group in out.values() for v in group]
        print("emptyings, positive with historical labels at emptying and at 240",
              len(rows),sum(v[2]>0 for v in rows),sum(v[3]>0 for v in rows))
