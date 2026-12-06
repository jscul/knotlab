"""Join the independent fixed-roster certificates by the original enrollment rank."""
import gzip
import json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
HOME=HERE.parent
def read(p):
    with gzip.open(p,'rt') as f:
        return json.load(f)
def leaves(tree):
    if 'stop' in tree:
        yield tree['stop']
    for sub in tree.get('branches',()):
        yield from leaves(sub)
def main():
    full=read(HERE/'all.json.gz')['rows']
    independent=read(HOME.parent/(HOME.name+'P')/'referee'/'systems.json.gz')
    two=read(HERE/'two_knots.json.gz')
    folds={r['eligible_rank']:r for r in two['rows']}
    raw_open=[];paid_open=[]
    reasons=Counter()
    for a,b in zip(full,independent,strict=True):
        i=a['eligible_rank']
        assert i==b['eligible_rank1']
        original=(a['coarse'] is not None or b['coarse_missing_word'] is not None
                  or not b['coarse_and_sixteen_allow_earlier_full'])
        paid=original or bool(a['source_force'] or a['donor'] or b['actual_sources_with_all_antecedents_and_h_visible'])
        assert (i in folds) == (not original)
        if i in folds:
            t=folds[i]
            assert paid==t['already_excluded_with_its_sources']
            original=t['original']['proved']
            paid=original or paid or t['same_sources']['proved']
            if not paid:
                for reason in set(leaves(t['same_sources']['tree'])):
                    reasons[reason]+=1
        if not original:
            raw_open.append(i)
        if not paid:
            paid_open.append(i)
    assert len(set(paid_open)-set(raw_open))==0
    report=dict(enrolled_residuals=len(full),previous_required_short_proofs=48586,
                residuals_excluded_from_original_fullness=len(full)-len(raw_open),
                residuals_excluded_with_same_source_roles=len(full)-len(paid_open),
                first_50000_excluded_from_target_original_fullness=50000-len(raw_open),
                first_50000_excluded_with_same_source_roles=50000-len(paid_open),
                unresolved_original_fullness_ranks=raw_open,unresolved_fixed_source_ranks=paid_open,
                incomplete_fixed_source_branches_by_stop=dict(reasons))
    (HERE/'coverage.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v for k,v in report.items() if 'ranks' not in k})
if __name__=='__main__':
    main()
