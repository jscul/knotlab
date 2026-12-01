"""Small sign-positive and rejection controls with literal state counts for named rosters."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter

from first_layer import read_stage
from first_layer_audit import overlap_counts


HERE = Path(__file__).resolve().parent
FIVE = ((1,4,7), (2,5,8), (0,4,8), (0,5,7), (0,3,6))
READ = ((0,1,2), (3,4,5), (6,7,8))


def packed(group):
    return sum(1 << x for x in group)


def word_counts(stage, blocks):
    """Compute words, local ambiguities and single deletions on raw assignments."""
    laws = [packed(k) for k in stage]
    specs = [packed(b) for b in blocks]
    assert packed(set.union(*(set(b) for b in blocks))).bit_count()==9
    assert all((k & b).bit_count()<=1 for k in laws for b in specs)
    projected = [[defaultdict(set) for _ in stage] for _ in blocks]
    words = Counter()
    deletion_zeros = Counter()
    for state in range(1 << max(laws).bit_length()):
        failed = [j for j,k in enumerate(laws) if state & k in (k,0)]
        if len(failed)>1: continue
        w = tuple(int((state & b).bit_count()>=2) for b in specs)
        if failed:
            if w==(0,0,0):
                deletion_zeros[failed[0]]+=1
            continue
        words[''.join(map(str,w))]+=1
        for i,reading in enumerate(w):
            for law,table in zip(laws,projected[i]):
                table[state&law].add(reading)
    local = [[i,j] for i,row in enumerate(projected) for j,table in enumerate(row)
             if not any(len(readings)==2 for readings in table.values())]
    return dict(blocks=blocks,words=dict(sorted(words.items())),allowed_states=sum(words.values()),
                all_single_knot_comparisons=len(blocks)*len(laws),local_readings=local,
                zero_counts_on_deleting_one_law=[deletion_zeros[j] for j in range(len(laws))])


def equal_three(terminals):
    # The three pairings of four auxiliaries furnish the earlier referee's control.
    pairings = (((9,10),(11,12)), ((9,11),(10,12)), ((9,12),(10,11)))
    return tuple((x,*pair) for x,pairs in zip(terminals,pairings) for pair in pairs)


def summary(stage):
    r=read_stage(stage,0)
    profile,signs=overlap_counts(r['hits'])
    assert sorted(map(tuple, signs))==r['sign_blocks'] and profile[0]==r['sign_pairs']
    return {'laws':stage,'strict triples':len(r['hits']),'rosters excluding 000':r['zero_excluded'],
            'rejections':r['rejection'],'sign blocks':r['sign_blocks'],'sign pairs':r['sign_pairs'],
            'one-block pairs by extra shared distinctions':dict(profile)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    args=p.parse_args()
    t=perf_counter()
    if args.pilot:
        print(summary(FIVE),word_counts(FIVE,READ),round(perf_counter()-t,5))
        return
    rename=lambda x: x if x<3 else x+6
    other=tuple(tuple(rename(x) for x in k) for k in FIVE)
    joint=FIVE+other
    sign=summary(joint)
    sign['named rosters']= [word_counts(joint,READ),
                            word_counts(joint,tuple(tuple(rename(x) for x in b) for b in READ))]
    assert sign['sign blocks']==[(0,1,2)] and sign['sign pairs']==8
    for i,reading in enumerate(sign['named rosters']):
        assert len(reading['words'])==6 and '000' not in reading['words'] and not reading['local_readings']
        assert [j for j,c in enumerate(reading['zero_counts_on_deleting_one_law']) if c]==list(range(5*i,5*i+5))
    controls={'two copies of the five-law carrier sharing one block':sign}
    for label,stage,reason in [
            ('six words with a locally determined majority',FIVE+equal_three((0,1,2)),'locally_determined'),
            ('two words',FIVE+equal_three((0,1,2))+equal_three((3,4,5)),'missing_unequal_word')]:
        r=summary(stage)
        r['named roster']=word_counts(stage,READ)
        assert r['strict triples']==0 and r['rejections'][reason]==r['rosters excluding 000']>0
        controls[label]=r
    controls['seconds']=round(perf_counter()-t,5)
    (HERE/'first_layer_control_counts.json').write_text(json.dumps(controls,indent=2)+'\n')
    print({k:v['strict triples'] for k,v in controls.items() if isinstance(v,dict)}, controls['seconds'])


if __name__=='__main__':
    main()
