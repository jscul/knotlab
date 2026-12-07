"""Price the archived real 47-name positive before opening either new upper."""
from resource import RUSAGE_SELF,getrusage
from time import perf_counter
from verify_upper import *
from physical import dump

def run():
    base,w=original();n=47;obs=EarlierWords();times=[];t=perf_counter();sides=[];marks=[]
    with exact_only(obs),declared_anchors(((35,44),(36,37))):
        branch=mapped_source(base,w['both_paid_parents'][0]['physical_parent'],range(n),base,n)
        side,local=paid_base(n,base,branch)
        assert side and local['paid']['decoded_comparisons']==50
        fixed_time=perf_counter()-t
    obs=EarlierWords()
    with exact_only(obs) as gate:
        for p in w['both_paid_parents']:
            now=perf_counter()
            branch=mapped_source(base,p['physical_parent'],range(n),base,n)
            side,local=paid_base(n,base,branch);assert side is not None
            sides.append(side);times.append(perf_counter()-now);marks.append(local['paid']['decoded_comparisons'])
        now=perf_counter();joined,result=paid_join(n,base,sides,4);times.append(perf_counter()-now)
        assert joined
        current=result['winner'];marks.append(current['paid']['decoded_comparisons'])
        assert tuple(marks)==(50,50,82)
        assert current['proposal']['tape']==frozen(w['proposal']['tape'])
        assert current['proposal']['axes']==tuple(w['proposal']['axes']) and set(current['raw']['table']['after_missing'])==set(w['proposal']['losses'])
    receipt={'source_roster_sha256':file_sha(OLD_SCREEN),'source_paid_sha256':file_sha(OLD_PAID),'matched_arms':marks,
             'same_original_22_writes_and_signed_words':True,'seconds_child0_child1_top':times,'distinct_observed_old_prebirths':len(obs.rows),
             'full_ternary_fallbacks':len(gate.TRACE),'original_single_template_on_two_chosen_anchors_seconds':fixed_time,
             'seconds_total':perf_counter()-t,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}
    dump(ROOT/'research/FIFTH-JOIN-TAIL-20261206-001D/calibration.json',receipt)
    print(receipt)

if __name__=='__main__':run()
