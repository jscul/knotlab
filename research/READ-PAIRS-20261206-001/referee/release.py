"""Control-price audit of all paid/source rows, released class counts, pointed targets and equality witnesses."""

from collections import Counter, defaultdict
from functools import lru_cache
from gzip import open as gzopen
from hashlib import sha256
from itertools import permutations
import json

from conditional import local_suggestion
from dictionary import SOURCE, decoded, signatures
from history import readings, tape
from small import ball, canonical


def load(name):
    with gzopen(SOURCE/name,'rt') as stream:
        return json.load(stream)


def main():
    classes = load('classes.json.gz')
    keys, images = classes['keys_hex'], classes['action_image_sets']
    dimensions = [(int(k[:4],16),(len(k)//4-1)//3) for k in keys]
    sources, witnesses = load('sources.json.gz'),load('witnesses.json.gz')
    summary = json.loads((SOURCE/'summary.json').read_text())
    spellings = tuple(permutations(range(3)))
    frames, missing = {}, {}
    for cohort, roles_list in (('uniform',spellings),('distinct',spellings[:1])):
        for t, roles in enumerate(roles_list):
            positions = {}
            all_rows, launches = tape(roles,578,positions)
            for rows, candidates, wanted, ns in readings(roles,578,distinct=cohort=='distinct'):
                i=len(rows); spec=cohort,i,t
                frames[spec] = all_rows,candidates,wanted,len(ns)
                missing[spec] = set(candidates)
                if t:
                    continue
                ref = sources['frames'][cohort][i-1]
                assert (ref['written'],ref['names'],ref['singly_held'])==(i,len(ns),len(candidates))
                phase = ('bootstrap_d' if i==1 else 'bootstrap_f') if cohort=='uniform' and i<=2 else ('finish' if i%2 else 'launch')
                next_p, next_z = launches[i]
                offered = sorted([[list(p),-1 if z is None else z,phase,
                                  [q%3 for q in positions[len(ns)]] if z is None else None] for p,z in wanted.items()])
                assert offered==ref['labelled_offers']
                if i<578:
                    assert [list(next_p),list(all_rows[i]),phase, [q%3 for q in positions[len(ns)]] if next_z is None else None] == ref['next_reference_write']
                else:
                    assert ref['next_reference_write'] is None

    @lru_cache(maxsize=None)
    def rooted_geometry(vid):
        n,ts = decoded(keys[vid]); return signatures(ts,(0,1),n)[0]

    @lru_cache(maxsize=None)
    def root_old(vid):
        _,ts=decoded(keys[vid]); by={v:[t for t in ts if v in t] for v in (0,1)}
        z,=local_suggestion((0,1),by); return z

    counters = {c:[defaultdict(Counter) for _ in range(10)] for c in ('uniform','distinct')}
    small_keys, small_rev = {}, {}
    exact_samples=old_ids=old_cells=0
    with gzopen(SOURCE/'pairs.jsonl.gz','rt') as f:
        for line in f:
            c,i,t,a,b,actual,cells = json.loads(line)
            spec=c,i,t; rows,candidates,wanted,n = frames[spec]; p=(a,b)
            missing[spec].remove(p)
            assert actual == ([] if p not in wanted else [-1 if wanted[p] is None else wanted[p]])
            assert len(cells)==10
            for r,(vid,mid,nv,nt) in enumerate(cells,1):
                assert (nv,nt)==dimensions[vid]
                if not actual:
                    assert images[mid]==[[]]
                elif actual==[-1]:
                    assert images[mid]==[[-1]]
                else:
                    assert images[mid]==[[root_old(vid)]]; old_cells+=1
                counters[c][r-1][vid][mid]+=1
                if i<=8:
                    names,ts=ball(rows[:i],p,r)
                    raw, _=canonical(names,ts,p,False)
                    assert small_keys.setdefault(raw,vid)==vid and small_rev.setdefault(vid,raw)==raw
                elif ((c,t)==('uniform',0) and (i in (18,32,98,242,578) or i%29==0)
                      and (a,b) in {candidates[0],candidates[len(candidates)//2],candidates[-1],*wanted}):
                    names,ts=ball(rows[:i],p,r)
                    assert (len(names),len(ts))==(nv,nt)
                    assert signatures(ts,p,n)[0] == rooted_geometry(vid)
                    exact_samples+=1
    assert all(not todo for todo in missing.values())
    for c in counters:
        for r,groups in enumerate(counters[c],1):
            written = dict(classes['scope_radius_class_variant_counts'][c+'_all'][str(r)])
            assert groups == {k:Counter(dict(freq)) for k,freq in written.items()}
            sums=summary['by_scope'][c+'_all'][str(r)]
            idle_id=images.index([[]]); fresh_id=images.index([[-1]])
            idle=sum(g[idle_id] for g in groups.values()); fresh=sum(g[fresh_id] for g in groups.values())
            mixed = [g for g in groups.values() if idle_id in g and len(g)>1]
            total=sum(g.total() for g in groups.values())
            assert (len(groups),total,idle,fresh,total-idle-fresh,len(mixed),sum(g.total() for g in mixed)) == tuple(sums[k] for k in ('classes','rows','idle','fresh','old','classes_act_idle_conflict','rows_in_act_idle_conflict_classes'))
            assert sums['best_invariant_exact_matches']==sum(max(g.values()) for g in groups.values())
            assert sums['invariant_exactly_decided_rows']==sum(g.total() for g in groups.values() if len(g)==1)

    for wi in witnesses:
        choices=[]; visible=[]
        for arm in ('left','right'):
            v=wi[arm]; p=tuple(v['payer']); i=v['written']
            rows,_,wanted,n=frames[v['cohort'],i,v['spelling']]
            ns,ts=ball(rows[:i],p,v['radius'])
            assert list(map(list,ts))==v['visible_roster'] and (len(ns),len(ts),n)==(v['visible_names'],v['visible_knots'],v['source_names'])
            assert v['physical_actions']==([] if p not in wanted else [-1 if wanted[p] is None else wanted[p]])
            assert signatures(ts,p,n)[0]==rooted_geometry(wi['view_id'])
            choices.append(v['physical_actions']); visible.append((set(ns),set(ts),set(p)))
        perm={int(v):w for v,w in wi['exact_left_to_right_name_map'].items()}
        l,lt,lp=visible[0]; h,ht,hp=visible[1]
        assert set(perm)==l and set(perm.values())==h and len(perm)==len(h)
        assert {tuple(sorted(perm[x] for x in row)) for row in lt}==ht and {perm[x] for x in lp}==hp
        assert [-1 if x==-1 else perm[x] for x in choices[0]]==wi['left_actions_after_map']!=choices[1]

    largest={c:summary['by_scope'][c+'_all']['10'] for c in counters}
    outputs={n:sha256((SOURCE/n).read_bytes()).hexdigest() for n in ('pairs.jsonl.gz','classes.json.gz','sources.json.gz','summary.json','witnesses.json.gz')}
    print(json.dumps({'source_sha256':outputs,'physical_rows_confirmed':sum(summary['physical_payer_rows'].values()),
                      'radius_cells_confirmed':sum(summary['radius_cells'].values()),'early_brute_distinct_keys':len(small_keys),
                      'additional_pointed_physical_view_checks':exact_samples,'all_supplied_bijections':len(witnesses),
                      'canonical_old_cells_checked':old_cells,'different_activated_old_view_ids':root_old.cache_info().currsize,
                      'largest_radius':largest},indent=2))


if __name__=='__main__':
    main()
