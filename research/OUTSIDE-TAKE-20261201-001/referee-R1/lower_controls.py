"""Recount lower triples on the two built upper controls without backtracking over their groupings."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from first_layer import roster_candidates, make_checks
from upper_controls import laws_for_control

HERE=Path(__file__).resolve().parent


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    result={}
    for kind in ('six','four'):
        stage=laws_for_control(kind)
        names=sorted(set().union(*(set(k) for k in stage)))
        _,candidates,_,_=roster_candidates(stage,names)
        chosen=candidates[:100] if a.pilot else candidates
        hits,bad,removed,six_words=make_checks(stage,names,chosen)
        result[kind]={'exclude the equal words':len(candidates),'examined':len(chosen),'six words':six_words,
                      'strict bound triples':len(hits),'insufficient needed sets by triple':
                      dict(Counter(len(h['needed']) for h in hits if not h['alone'])),
                      'needed laws failing local projection':bad,'rejections':removed}
    print({k:(v['examined'],v['strict bound triples']) for k,v in result.items()})
    if not a.pilot:
        (HERE/'lower_control_counts.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
