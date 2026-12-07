"""Collect registered comparisons, preserving equal weights over tapes."""
from collections import Counter
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import median

from balls import distances, DOUBLINGS
from measure import SIZES, HERE


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def enrolled(tapes,size):
    return [t['sizes'][str(size)] for t in tapes if str(size) in t['sizes']]


def summarize_roots(rows,group):
    panels = [row['steps'] for row in rows if 'steps' in row]
    roots = [[p['roots'][str(v)] for v in p['root_ids'][group]] for p in panels]
    def middle(key):
        return median(median(key(v) for v in tape) for tape in roots if tape)
    def range_(key):
        values = [median(key(v) for v in tape) for tape in roots if tape]
        return [min(values), max(values)]
    result = {'tapes':len(panels), 'roots':sum(map(len,roots)),
              'median_tape_population':median(p['populations'][group] for p in panels),
              'median_tape_root_med_depth':middle(lambda v:v['boundary_steps']),
              'med_tape_eccentricity':middle(lambda v:v['eccentricity']),
              'med_tape_eccentricity_range':range_(lambda v:v['eccentricity']),
              'med_tape_B':{r:middle(lambda v:v['balls'][r]) for r in (1,2,3,4,8,16,32,64)},
              'med_tape_B_ranges':{r:range_(lambda v:v['balls'][r]) for r in (4,8,16)},
              'fits':{}, 'doubling':{}}
    for mode in ('mass','inside'):
        fit_counts=Counter()
        for tape in roots:
            for r in tape:
                fit=r['fits'][mode]
                fit_counts['no_window' if fit is None else fit['read']]+=1
        result['fits'][mode]=dict(sorted(fit_counts.items()))
        for ri in DOUBLINGS:
            tape_alphas = [[r['doublings'][str(ri)]['alpha'] for r in tape if r['doublings'][str(ri)][mode]] for tape in roots]
            eligible = [median(vals) for vals in tape_alphas if vals]
            stats = {'eligible_tapes':len(eligible), 'eligible_roots':sum(map(len,tape_alphas)),
                     'median_tape_median':median(eligible) if eligible else None,
                     'range_tape_medians':[min(eligible),max(eligible)] if eligible else None}
            result['doubling'].setdefault(ri,{})[mode]=stats
    return result


def small_summary(tapes):
    results = {}
    for n in (8,10,12):
        rows = [r for t in tapes if (r:=t['small_complete_rosters'].get(str(n))) and 'allowed' in r]
        bonds=Counter(); pairs=Counter(); metric=Counter()
        for r in rows:
            bonds.update({int(k):v for k,v in r['minimal_support_sizes'].items()})
            graph=[set() for _ in range(n)]
            for t in r['minimal_supports']:
                if len(t)==3:
                    for i,j in combinations(t,2):
                        graph[i].add(j); graph[j].add(i)
            for i in range(n):
                steps=distances(graph,[i])
                for j,b in enumerate(r['bond_distance'][i]):
                    if j<=i:continue
                    pairs['unbonded' if b is None else str(b)]+=1
                    k= 'unbonded' if b is None else ('smaller' if b<steps[j]+1 else 'larger' if b>steps[j]+1 else 'equal')
                    metric[k]+=1
        results[n]={'rosters':len(rows),'observed_knot_counts':[r['knots'] for r in rows],
                    'allowed_words_by_roster':[r['allowed'] for r in rows],
                    'written_six':sum(r['ternary_word_masks'].count(126) for r in rows),
                    'unwritten_eight':sum(r['ternary_word_masks'].count(255) for r in rows),
                    'support_counts_by_size':dict(sorted(bonds.items())),
                    'unordered_pairs_by_bond_distance':dict(sorted(pairs.items())),
                    'bond_vs_steps_plus_one_unordered_pairs':dict(sorted(metric.items())),
                    'median_tape_median_bond_balls':{r:median(median(root['bond_balls'][r] for root in row['balls_by_root']) for row in rows) for r in range(n)},
                    'median_tape_median_step_balls':{r:median(median(root['step_balls'][r] for root in row['balls_by_root']) for row in rows) for r in range(n)}}
    return results


def supplemental(rows):
    panels=[r for r in rows if 'bond3_by_root' in r]
    result={}
    for group in ('seed','grown'):
        sizes=[]; extra=[]; steps2=[]; steps3=[]; within2=zero3=roots_count=0; distinct_supports=number_walks=0
        true_outside=missed_steptwo=0
        total_outside=total_missed=0
        for p in panels:
            rs=p['steps']['root_ids'][group][:(3 if group=='seed' else 4)]
            lengths=[];delta=[]; near2=[];near3=[]
            for root in rs:
                record=p['bond3_by_root'][str(root)]; physical=p['steps']['roots'][str(root)]
                assert len(record['radius2'])==physical['balls'][1]
                b3=len(record['radius3'])
                lengths.append(b3);delta.append(b3-len(record['radius2']))
                # Compare cardinalities only. No containment follows from cardinalities.
                near2.append(physical['balls'][2]);near3.append(physical['balls'][3]);roots_count+=1
                within2 += b3 <= physical['balls'][2]
                zero3 += b3 == len(record['radius2'])
                distinct_supports+=len(record['four_supports']);number_walks+=record['directed_closed_walks6']
                true_outside += bool(record['bond3_outside_step2']); missed_steptwo += bool(record['step2_outside_bond3'])
                total_outside += len(record['bond3_outside_step2']); total_missed += len(record['step2_outside_bond3'])
            sizes.append(median(lengths));extra.append(median(delta));steps2.append(median(near2));steps3.append(median(near3))
        result[group]={'roots':roots_count,'median_tape_median_bond_B3':median(sizes),
                       'median_tape_median_B3_minus_B2':median(extra),'median_tape_median_step_B2':median(steps2),
                       'median_tape_median_step_B3':median(steps3),'roots_bond_B3_size_at_most_step_B2_size':within2,
                       'roots_B3_eq_B2':zero3,'sum_four_supports_over_roots':distinct_supports,
                       'roots_bond3_reaches_beyond_step2':true_outside,'roots_bond3_misses_inside_step2':missed_steptwo,
                       'pair_occurrences_bond3_beyond_step2':total_outside,'pair_occurrences_step2_outside_bond3':total_missed,
                       'sum_directed_six_walks_over_roots':number_walks}
    return result


def main():
    folder=HERE/'receipts'
    index=json.loads((folder/'index.json').read_text())
    for row in index['receipts']:
        data=(folder/row['file']).read_bytes()
        assert sha256(data).hexdigest()==row['compressed_sha256']
        assert sha256(gzip.decompress(data)).hexdigest()==row['json_sha256']
    tapes=[read(folder/f'tape_{i:02d}.json.gz') for i in range(16)]
    result={'small_logical':small_summary(tapes), 'sizes':{}, 'sat_all':{}}
    sats=Counter()
    for size in SIZES:
        rows=enrolled(tapes,size)
        panels=[r['steps'] for r in rows if 'steps' in r]
        structs=[r['structural'] for r in rows]
        local=Counter()
        for r in rows:
            if 'independent_sat' in r:local.update(r['independent_sat']['counts'])
        sats.update(local)
        fields={g:summarize_roots(rows,g) for g in ('seed','grown','interior','boundary')}
        fields['seed_union']={'tapes':len(panels),'median_tape_B':{r:median(p['seed_union']['balls'][r] for p in panels) for r in (0,2,4,8,16,32,64)},
                              'median_depth':median(p['seed_union']['boundary_steps'] for p in panels),
                              'max_depth_any_root_each_tape':[max(map(int,p['depth_to_selvage_hist'])) for p in panels]}
        result['sizes'][size]={'tapes':len(rows),'step_tapes':len(panels),'names_range':[min(s['names'] for s in structs),max(s['names'] for s in structs)],
                              'total_names':sum(s['names'] for s in structs),'written_six':sum(s['written_six'] for s in structs),
                              'unwritten_eight':sum(s['unwritten_eight'] for s in structs),'steps':fields,
                              'sat':dict(sorted(local.items())),'logical_radius3':supplemental(rows)}
    result['sat_all']=dict(sorted(sats.items()))
    (HERE/'summary.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
