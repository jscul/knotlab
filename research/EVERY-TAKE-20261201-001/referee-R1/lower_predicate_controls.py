"""Make each post-exclusion gate fail on an explicit, off-panel stage."""
from collections import Counter
import json
from pathlib import Path
from lower import named
HERE=Path(__file__).resolve().parent
BLOCKS=[(0,1,2),(3,4,5),(6,7,8)]
MASKS=tuple(sum(1<<v for v in b) for b in BLOCKS)
PAIRS=[(v,9+j) for j,b in enumerate(BLOCKS) for v in b]


def main():
    outputs=[]
    # Each of the three readings is opposite to its group's selected auxiliary.
    for title,ties in [('missing four unequal words',[(9,10),(10,11)]),
                       ('six words but a single law determines the readings',[(9,10,11)])]:
        stage=PAIRS+ties
        laws=[sum(1<<v for v in k) for k in stage]
        witnesses=Counter()
        for state in range(1<<12):
            if not all(state&k not in (0,k) for k in laws):continue
            witnesses[''.join(str(int((state&b).bit_count()>=2)) for b in MASKS)]+=1
        strict,_,_,detail=named(12,stage,[(*MASKS,0)],True,True)
        assert not strict and '000' not in witnesses and '111' not in witnesses
        assert (detail['six_words'],detail['local_rejections'])==((0,0) if len(ties)==2 else (1,1))
        outputs.append(dict(control=title,laws=stage,blocks=BLOCKS,word_counts=witnesses,reader=detail))
    (HERE/'lower_predicate_controls.json').write_text(json.dumps(outputs,indent=1)+'\n')
    print([r['reader'] for r in outputs])

if __name__=='__main__': main()
