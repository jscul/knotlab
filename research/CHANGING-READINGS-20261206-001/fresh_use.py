"""One exact fresh introduction followed by one use on a two-part reading."""
from collections import Counter
import gzip,json
from itertools import combinations
from pathlib import Path
from time import perf_counter

from immediate_use import ROOT,EPIC,clauses,cut_check,knot_test,scan,word_set,native_gate
from readings import held_pairs
from pysat.solvers import Glucose4

def main():
    began=perf_counter();s=next((ROOT/'artifacts'/(EPIC+'K')).glob('*/reading.json.gz'));source=json.loads(gzip.decompress(s.read_bytes()))['first']
    base=tuple(map(tuple,source['base']));events=source['events'];stage=base+tuple(tuple(r['knot']) for r in events)
    axes=tuple(source['read']['axes']);missing=source['read']['signed_lost_words'];new=1+max(map(max,stage))
    previous={'source':stage[:-1],**{f'lower_{i}':stage[:i]+stage[i+1:] for i in source['read']['selected_lower_indices']}}
    stat=Counter();cases=[]
    for p in sorted(held_pairs(stage)):
        prep=tuple(sorted((*p,new)));pre=stage+(prep,);stat['first_payers']+=1
        if not native_gate(pre)['passes']:continue
        stat['accepted_physical_introductions']+=1
        menu=scan(pre,axes,[new])
        for law in combinations(range(new+1),3):
            if new not in law or law in pre:continue
            stat['available_paid_old_spellings_using_new_name']+=sum(pair in menu['held'] for pair in combinations(law,2))
        for close,changes in menu['options'].items():
            gate=None
            for panel,lost in changes.items():
                before=menu['before'][panel]; after=before^lost
                if not knot_test(after):continue
                stat['proper_changed_tables']+=1
                if gate is None:gate=native_gate(pre+(close,))['passes']
                if not gate:continue
                stat['physically_legal_changed_tables']+=1
                target=menu['watch'][panel];words=word_set(lost)
                rep={k:cut_check(ss+(prep,),close,target,words,axes,missing) for k,ss in previous.items()}
                if not all(set(r['restored'])==set(words) and not r['with_source_reimposed'] for r in rep.values()):continue
                stat['all_three_exclusive_returns']+=1
                leg=[]
                for cp in combinations(close,2):
                    if cp not in menu['held']:continue
                    record={}
                    for k,ss in previous.items():
                        a=ss+(prep,)
                        record[k]=p in held_pairs(ss) and cp in held_pairs(a) and native_gate(a)['passes'] and native_gate(a+(close,))['passes']
                    leg.append(dict(paying=cp,actual_cuts=record))
                cases.append(dict(preparation=prep,pair=p,closing=close,axes=target,pre=word_set(before),post=word_set(after),lost=words,cuts=rep,spelling_tests=leg))
    out=dict(counts=stat,source=axes,original_missing=missing,potential=cases,seconds=perf_counter()-began)
    (ROOT/'research'/EPIC/'fresh_use.json').write_text(json.dumps(out,indent=2)+'\n')
    print(stat,len(cases))
if __name__=='__main__':main()
