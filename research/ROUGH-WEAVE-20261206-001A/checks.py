"""Exact finite census, independent signed-word checks and replay of the archived physical writes."""

import argparse
from collections import Counter, defaultdict, deque
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import perf_counter

from accretion import Growth, audit, pair

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


@cache
def canon(ordered_rows):
    """Least flag encoding. The shared-pair walk fixes all labels once its starting triple is ordered."""
    hold = defaultdict(list)
    for t in ordered_rows:
        for p in combinations(t,2):
            hold[p].append(t)
    candidates = []
    for first in ordered_rows:
        for flag in permutations(first):
            labels = dict(zip(flag,range(3)))
            work = deque([first])
            seen = {first}
            while work:
                t = work.popleft()
                by_label = sorted(combinations(t,2),key=lambda p:pair(*(labels[x] for x in p)))
                for p in by_label:
                    for other in hold[p]:
                        if other in seen:
                            continue
                        unseen = set(other)-set(p)
                        z, = unseen
                        if z not in labels:
                            labels[z] = len(labels)
                        seen.add(other)
                        work.append(other)
            assert len(seen)==len(ordered_rows)
            candidates.append(tuple(sorted(tuple(sorted(labels[v] for v in t)) for t in ordered_rows)))
    return min(candidates)


@cache
def masks_for_names(n):
    """Bit i represents the whole binary word i; construct the masks without using the knots."""
    words=1 << n
    all_words=(1 << words)-1
    columns=[]
    for i in range(n):
        part=1 << i
        step=2*part
        on=((1 << part)-1) << part
        while step < words:
            on |= on << step
            step *= 2
        columns.append((all_words ^ on,on))
    masks={}
    for t in combinations(range(n),3):
        a,b,c=(columns[v] for v in t)
        masks[t]=tuple(a[z&1] & b[(z>>1)&1] & c[(z>>2)&1] for z in range(8))
    return all_words,masks


def signed_projections(rows):
    """Compute every signed triple projection directly on all binary words."""
    n = 1 + max(max(t) for t in rows)
    all_words,masks=masks_for_names(n)
    allowed=all_words
    for t in rows:
        eight=masks[t]
        allowed &= all_words ^ (eight[0]|eight[7])
    written=set(rows)
    defects=[]
    for t,eight in masks.items():
        observed=sum(1<<z for z,extended in enumerate(eight) if extended & allowed)
        if t in written:
            assert observed==126
        elif observed!=255:
            defects.append((t,observed))
    return allowed.bit_count(),defects


def full_words(rows):
    n=1+max(max(t) for t in rows)
    return [''.join(str((w>>v)&1) for v in range(n)) for w in range(1<<n)
            if all(len({(w>>v)&1 for v in t})==2 for t in rows)]


def literal_menu(rows,protected):
    """Try every possible triple on the present distinctions, without needing a patch or a selvage."""
    incidence=Counter(v for t in rows for v in t)
    olds=sorted(incidence)
    next_name=olds[-1]+1
    members=set(rows)
    mult=Counter(p for t in rows for p in combinations(t,2))
    singleton_counts=Counter(v for p,n in mult.items() if n==1 for v in p)
    offered={(*p,next_name) for p,n in mult.items() if n==1}
    for t in combinations(olds,3):
        if t in members:
            continue
        pairs=list(combinations(t,2))
        numbers=sorted(mult[p] for p in pairs)
        if numbers==[1,1,1]:
            if all(singleton_counts[v]==2 and incidence[v]>=3 and incidence[v]%2 for v in t):
                offered.add(t)
        elif numbers==[0,1,1]:
            (a,b),= [p for p in pairs if mult[p]==0]
            x,=set(t)-{a,b}
            if singleton_counts[x]!=2 or incidence[x]<3 or incidence[x]%2==0:
                continue
            if protected and any(w not in t and mult[pair(a,w)] and mult[pair(b,w)] for w in olds):
                continue
            offered.add(t)
    return offered


def eight_knot_probability(witness):
    """Every closed eight-knot roster is the unique four-regular simple graph on six names."""
    @cache
    def paid(rows,target):
        if rows==target:
            return Fraction(1)
        menu=literal_menu(rows,False)
        available=menu&(set(target)-set(rows))
        return sum((paid(tuple(sorted((*rows,t))),target) for t in available),Fraction(0))/len(menu) if menu else Fraction(0)
    targets=set()
    for extras in permutations((3,4,5)):
        z=(0,1,2,*extras)
        targets.add(tuple(sorted(tuple(sorted(z[v] for v in t)) for t in witness)))
    probabilities=[paid(((0,1,2),),target) for target in sorted(targets)]
    return {'final_rosters_numbering_fresh_names_on_first_use':len(targets),
            'separate_probability_per_final_roster':list(map(str,probabilities)),
            'sum_over_final_rosters':str(sum(probabilities,Fraction(0)))}


def unrelated_start():
    # These two knots meet in one name; its link is two disjoint pairs.
    g=Growth()
    g.write((0,3,4))
    start=list(g.knots)
    menu=sorted(g.offered_knots())
    assert len(menu)==6 and all(t[-1]==5 for t in menu)
    assert set(menu)==literal_menu(start,True)
    g.write((0,1,5))
    pairs_at_zero=[t[1:] for t in g.knots if t[0]==0]
    assert set(pairs_at_zero)=={(1,2),(3,4),(1,5)}
    assert g.offered_knots()==literal_menu(g.knots,True)
    return {'two_supplied_knots':start,'all_legal_writes':menu,
            'example_genuine_fresh_write':g.knots[-1],
            'disconnected_link_at_shared_name_afterwards':pairs_at_zero,
            'exact_interpretation':'Local births can operate on this non-patch. One selvage uses the one-knot starting condition.'}


def malformed_final(terminal):
    ordinary=Growth.replay(terminal[:-1],False)
    final=terminal[-1]
    assert final in ordinary.offered_knots() and final in literal_menu(ordinary.knots,False)
    a=final[0]
    n=len(ordinary.incident)
    extensions=[(a,n,n+1),(a,n+2,n+3)]
    for t in extensions:
        ordinary.write(t)
    proposed=ordinary.offered_knots()
    assert proposed==literal_menu(ordinary.knots,False)
    assert all(ordinary.eligible_count(v) for v in final)
    assert all(ordinary.holders[p]==1 for p in combinations(final,2))
    assert final not in proposed
    return {'ordinary_final':final,'extra_supplied_knots':extensions,
            'single_partners_at_each_final_name':{v:sorted(ordinary.singly[v]) for v in final},
            'incident_knots_at_each_final_name':{v:ordinary.incident[v] for v in final},
            'all_three_pairs_singly_held':True,'all_three_incident_counts_eligible':True,
            'candidate_refused_by_both_complete_menus':True}


def verify_sample_snapshots():
    sealed=json.loads((HERE/'run.json').read_text())
    checked=0
    for case in sealed['panel']:
        file=HERE/'samples'/case['file']
        contents=file.read_bytes()
        assert sha256(contents).hexdigest()==case['compressed_sha256']
        rows=[tuple(t) for t in json.loads(gzip.decompress(contents))['knots']]
        for snap in case['checks']:
            current=audit(rows[:snap['knots']])
            current.pop('offered_knots')
            assert all(snap[k]==v for k,v in current.items() if k!='closed_degrees')
            assert {int(k):v for k,v in snap['closed_degrees'].items()}==current['closed_degrees']
            assert current['final_offers']==0
            checked+=1
    return {'verified_compressed_sha256':len(sealed['panel']),
            'structural_and_menu_snapshots_recomputed':checked,'explicit_three_partner_checks_changed_counts':False}


def renamed_menu(rows, kind, expected):
    n = 1+max(max(t) for t in rows)
    # Reversal can move the three seed names; fresh name n has a single anonymous role.
    rename = lambda t: tuple(sorted(n-1-v if v<n else n for v in t))
    back = audit([rename(t) for t in rows],kind)['offered_knots']
    assert {rename(t) for t in expected} == back


def census(limit, strict):
    seed = ((0,1,2),)
    current = {canon(seed):(seed,Fraction(1))}
    levels=[]
    first_terminal=None
    for m in range(1,limit+1):
        layer_start=perf_counter()
        next_level = {}
        terminal=0
        mass = Fraction(0)
        live_mass = Fraction(0)
        all_actions=0
        nonfaithful=0
        for checked, (rows,weight) in enumerate(current.values()):
            if checked and perf_counter()-layer_start>=180:
                return {'law':'protected' if strict else 'parity_only','levels':levels,'first_terminal':first_terminal,
                        'partial_layer':{'knots':m,'states_processed':checked,'total_physical_classes':len(current)}}
            g=Growth.replay(rows,strict)
            check=audit(rows,strict)
            offered=check.pop('offered_knots')
            assert g.offered_knots() == offered == literal_menu(rows,strict)
            renamed_menu(rows,strict,offered)
            _, defects=signed_projections(rows)
            if defects:
                nonfaithful+=1
                assert not strict
            all_actions+=len(offered)
            if not offered:
                terminal+=1
                mass+=weight
                if first_terminal is None:
                    first_terminal={'knots':rows,'first_terminal_knots':m,'receipt':receipt(rows,strict),
                                    'last_state':check,'missing_projections_in_penultimate':
                                    signed_projections(rows[:-1])[1],
                                    'allowed_full_binary_words_by_name_in_numeric_order':{
                                        'before_final':full_words(rows[:-1]),'after_final':full_words(rows)}}
                continue
            live_mass+=weight
            if m==limit:
                continue
            for t in sorted(offered):
                appended=(*rows,t)
                key=canon(tuple(sorted(appended)))
                prior,previous=next_level.get(key,(appended,Fraction(0)))
                next_level[key]=prior,previous+weight/len(offered)
        levels.append({'knots':m,'physical_classes':len(current),'distinct_paid_choices_summed_over_classes':all_actions,
                       'first_terminal_classes':terminal,'first_terminal_probability':str(mass),
                       'surviving_probability':str(live_mass),'classes_with_a_constrained_unwritten_triple':nonfaithful})
        current=next_level
    return {'law':'protected' if strict else 'parity_only','levels':levels,'first_terminal':first_terminal}


def receipt(rows,strict):
    growth=Growth(strict)
    steps=[]
    for t in rows[1:]:
        assert t in growth.offered_knots()
        steps.append({'added':t,'fresh_offers':len(growth.fresh),'old_offers':len(growth.close),
                      'witness_centers':growth.old_witnesses[t]})
        growth.write(t)
    return steps


def regular_traces():
    path=next((ROOT/'proofs'/'GROW-COIN-20261107-001A').glob('*P001*'))
    sys.path.insert(0,str(path))
    import growth_lib as old
    results=[]
    for m in (1,2,3):
        order,_=old.ring_order(m)
        _,log=old.greedy_grow(order)
        names={v:i for i,v in enumerate(order[0])}
        rows=[(0,1,2)]
        for kind,_,_,_,t in log:
            fresh=[v for v in t if v not in names]
            assert len(fresh) == (kind=='ADD')
            for v in fresh:
                names[v]=len(names)
            rows.append(tuple(sorted(names[v] for v in t)))
        release=Growth(False)
        protected=Growth(True)
        written=Counter()
        first_cut=None
        for i,(t,action) in enumerate(zip(rows[1:],log),2):
            kind=action[0]
            written[kind]+=1
            assert t in release.offered_knots()
            release.write(t)
            if first_cut is None:
                if t not in protected.offered_knots():
                    first_cut={'birth_number':i,'archived_kind':kind,'proposed':t,'prior_physical_knots':i-1}
                else:
                    protected.write(t)
        assert not release.offered_knots()
        results.append({'archived_regular_size':m,'knots':len(rows),'move_counts':dict(written),
                        'parity_only_admitted_every_write':True,'protected_first_excluded_write':first_cut})
    return results


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--limit',type=int,default=8)
    parser.add_argument('--release-limit',type=int,default=8)
    parser.add_argument('--verify-samples',action='store_true')
    parser.add_argument('--timing',action='store_true')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    start=perf_counter()
    studies=[census(args.limit,True)]
    if args.timing:
        print('unscored timing in seconds',round(perf_counter()-start,4))
        return
    studies.append(census(args.release_limit,False))
    data={'census':studies,'archived_regular_growths':regular_traces(),'non_patch_input':unrelated_start(),
          'seconds':round(perf_counter()-start,4)}
    released=studies[1]
    if released['first_terminal'] and released['first_terminal']['first_terminal_knots']==8:
        mass=eight_knot_probability(released['first_terminal']['knots'])
        assert mass['sum_over_final_rosters']==released['levels'][7]['first_terminal_probability']
        data['direct_eight_knot_probability']=mass
        data['malformed_final']=malformed_final(released['first_terminal']['knots'])
    if args.verify_samples:
        data['sealed_sample_crosscheck']=verify_sample_snapshots()
    data['seconds']=round(perf_counter()-start,4)
    if args.output:
        args.output.write_text(json.dumps(data,indent=1)+'\n')
    print([(c['law'],c['levels'][-1]) for c in studies])
    print('seconds',data['seconds'])


if __name__=='__main__':
    main()
