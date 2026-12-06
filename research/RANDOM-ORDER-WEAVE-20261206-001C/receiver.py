"""Test receiver opportunities and their historical provenance under two separately specified laws."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parent
sys.path.insert(0,str(RESEARCH/'G1-MARK-AND-PAYER-20261206-001B'))
import reuse
sys.path.insert(0,str(RESEARCH/'G1-MARK-AND-PAYER-20261206-001A'))
import exception

SEED=('ABC',)
BASE=reuse.BASE
FORWARD=reuse.FORWARD
CORE=frozenset('ABCDE')
SEED_NAMES=frozenset('ABC')
OLD=frozenset('ABCDEFGHIJ')


@cache
def engine():
    return exception.Law()


@cache
def menu(rows,kind):
    names,board=reuse.board(rows)
    law=engine().base if kind=='original' else engine()
    offers,_,_=law.menu(board)
    return tuple(sorted((''.join(names[v] for v in o.payer), '+' if o.third==-1 else names[o.third],
                         'three_three' if o.source==exception.EXCEPTION else '461') for o in offers))


def spent_pair_table(rows):
    counter=Counter(''.join(pair) for t in rows for pair in combinations(t,2))
    return counter


def status(rows,payer,kind):
    for p,z,why in menu(rows,kind):
        if p==payer:
            return ('fresh' if z=='+' else 'old_'+z),why
    multiplicity=spent_pair_table(rows)[payer]
    return ('absent','singly_held_idle','already_spent')[multiplicity],None


def trail_card(trail):
    return [p+'>'+t for p,t in trail]


def true_name_birth(p,z,t,names):
    v, = set(t)-set(p)
    if v in 'DE' and v not in names:
        return z=='+' and p=={'D':'AC','E':'BC'}[v]
    return True


@cache
def histories(target,kind,require_fresh_core=True):
    """Exact paid order counts with fixed core sources; names outside the core are free to be renamed."""
    states={(SEED,''):(1,())}
    for _ in range(1,len(target)):
        next_states={}
        for (rows,earlier),(amount,path) in states.items():
            names=set(''.join(rows))
            for p,z,_ in menu(rows,kind):
                for t in target:
                    if t in rows or not set(p)<set(t): continue
                    v,=set(t)-set(p)
                    if not (v==z or (z=='+' and v not in names)) or (require_fresh_core and not true_name_birth(p,z,t,names)):
                        continue
                    first=earlier or (t if t in ('ACD','BCE') else '')
                    nxt=(reuse.child(rows,t),first)
                    n,example=next_states.get(nxt,(0,(*path,(p,t))))
                    next_states[nxt]=n+amount,example
        states=next_states
    return {s:(n,path) for (r,s),(n,path) in states.items() if r==target}


def history_card(target,kind):
    return {s:{'histories':n,'paid_example':trail_card(ex)} for s,(n,ex) in histories(target,kind).items()}


def all_start_histories(target,kind):
    out=[]
    def step(rows,path):
        if rows==target:
            out.append(path)
            return
        names=set(''.join(rows))
        for p,z,_ in menu(rows,kind):
            for t in target:
                if t in rows or not set(p)<set(t): continue
                v,=set(t)-set(p)
                if (v==z or (z=='+' and v not in names)) and true_name_birth(p,z,t,names):
                    step(reuse.child(rows,t),(*path,(p,t)))
    step(SEED,())
    return out


@cache
def binary_words(rows,names):
    physical,board=reuse.board(rows)
    masks=[sum(1<<v for v in t) for t in board.rows]
    chosen=tuple(physical.index(v) for v in names)
    answers=set()
    for x in range(1<<len(physical)):
        if all(0 < (x & m) < m for m in masks):
            answers.add(sum(((x>>v)&1)<<i for i,v in enumerate(chosen)))
    return frozenset(answers)


def auxiliary_signature(rows):
    present=set(''.join(rows))
    names=''.join(sorted(present-CORE))
    chosen=set(names)
    internal=tuple(t for t in rows if set(t)<=chosen)
    inherited=tuple(sorted(p for p,n in spent_pair_table(rows).items() if set(p)<=chosen))
    words=binary_words(rows,names)
    return names,internal,inherited,words


def summary_sig(rows,opposite):
    a=auxiliary_signature(rows);b=auxiliary_signature(opposite)
    assert a==b
    names,internal,inherited,words=a
    return {'included_names':names,'complete_knots':internal,'inherited_co_knotted_pairs':inherited,
            'fully_projected_allowed_binary_words':len(words),'literal_wordset_equal_to_mirror':True,
            'core_wordsets_equal':binary_words(rows,'ABCDE')==binary_words(opposite,'ABCDE')}


def interest(rows,kind):
    counts=spent_pair_table(rows)
    candidates=[p for p,n in counts.items() if n==1]
    offerings=menu(rows,kind)
    recent=set(''.join(rows))-OLD
    def inventory(allowed):
        return {'singly_held':sorted(p for p in candidates if set(p)<=allowed),
                'paid':[(p,z) for p,z,_ in offerings if set(p)<=allowed]}
    named={v:{'written_knots_containing_the_name':[t for t in rows if v in t],
              'paid_at_a_pair_containing_the_name':[(p,z) for p,z,_ in offerings if v in p],
              'selected_as_an_old_third':[(p,z) for p,z,_ in offerings if v==z]}
           for v in sorted(recent)}
    return {'source_pair_multiplicities':{p:counts[p] for p in ('AC','BC')},
            'first_read_pair_multiplicities':{p:counts[p] for p in ('AD','BE')},
            'all_singly_held':sorted(candidates),
            'no_seed_endpoint':inventory(set(''.join(rows))-SEED_NAMES),
            'outside_five':inventory(set(''.join(rows))-CORE),
            'post_nine_only':inventory(recent),'post_nine_name_roles':named}


def coupled_appends(initial_counts,trace):
    return {order:trail_card((*example,*trace)) for order,(_,example) in initial_counts.items()}


def score(law,limit):
    starts=histories(FORWARD,law)
    peers=histories(reuse.REVERSE,law)
    assert len(starts)>0 and {reuse.mirror(o):n for o,(n,_) in starts.items()}=={o:n for o,(n,_) in peers.items()}
    early=all_start_histories(FORWARD,law)
    assert len(early)==sum(n for n,_ in starts.values())
    old_paid=Counter(tuple(p+'>'+t for p,t in tape if not(set(p)&CORE)) for tape in early)
    inherited={'forward':history_card(FORWARD,law),'reverse':history_card(reuse.REVERSE,law),
               'grown_only_payments_in_every_pre_nine_approach':[[p,n] for p,n in sorted(old_paid.items())]}

    layer=[(FORWARD,(),None)]
    levels=[]
    sample={}
    for depth in range(limit+1):
        following=[]
        cases=[]
        stats=Counter()
        anchored=set()
        anchored_core=set()
        anchored_opposite=set()
        for rows,trace,already_overlap in layer:
            peer=reuse.mirror_rows(rows)
            assert reuse.board(rows)[1].whole_gate()['whole_gate_passes']
            assert reuse.board(peer)[1].whole_gate()['whole_gate_passes']
            anchored.add(reuse.state_key(rows))
            anchored_core.add(reuse.board(rows)[1].anchored(5)[0])
            anchored_opposite.add(reuse.board(peer)[1].anchored(5)[0])
            # A single reverse receipt at an ancestor proves both orders possible on every identical suffix.
            if already_overlap is None:
                source=histories(rows,law)
                other=histories(peer,law)
                assert {reuse.mirror(s):n for s,(n,_) in source.items()}=={s:n for s,(n,_) in other.items()}
                assert 'ACD' in source
                owners={s:n for s,(n,_) in source.items()}
                crossover=None if len(source)==1 else (rows,trace)
            else:
                owners={'ACD':'reachable','BCE':'reachable'}
                crossover=already_overlap
            if crossover:
                start_rows, start_trace=crossover
                rev=histories(start_rows,law)
                assert len(rev)==2
                coup=coupled_appends(rev,trace[len(start_trace):])
                if 'first_overlap' not in sample:
                    sample['first_overlap']={'rows':rows,'earliest_shared_ancestor':start_rows,'histories':coup}
            protected=len(owners)==1
            broad=histories(rows,law,False)
            broad_mirror=histories(peer,law,False)
            assert {reuse.mirror(s):n for s,(n,_) in broad.items()}=={s:n for s,(n,_) in broad_mirror.items()}
            assert set(owners)<=set(broad)
            if len(broad)==1: stats['written_order_alone_protected']+=1
            stats['protected' if protected else 'ambiguous']+=1
            ads=interest(rows,law)
            counts=spent_pair_table(rows)
            spent_core=all(counts[p]==2 for p in ('AC','BC'))
            spent_receiver=all(counts[p]==2 for p in ('AD','BE'))
            assert spent_core
            if spent_receiver: stats['both_first_read_payers_spent']+=1
            names=set(''.join(rows))
            written_before12=[]
            for i,(p,t) in enumerate(trace):
                if 10+i>=12: break
                # Conditional mark on a physical carrier, even if a source-blind projection later forgets it.
                written_before12.append((p,t,t!=reuse.mirror(t),set(t)-CORE))
            prev_carriers={v for p,t,diff,carriers in written_before12 if diff for v in carriers}
            all_carriers={v for p,t,diff,carriers in written_before12 for v in carriers}
            old_carriers=set('FGHIJ')
            offers=menu(rows,law)
            peer_offers=menu(peer,law)
            assert {(reuse.mirror(p),reuse.mirror(z),why) for p,z,why in offers}==set(peer_offers)
            observations=[]
            for p,z,why in offers:
                t=reuse.action_row(rows,p,z)
                assert set(p)<=names
                consumed=set(p) | ({z} if z!='+' else set())
                ctl,ctl_reason=status(peer,p,law)
                same=(p,z,why) in peer_offers
                live_other=spent_pair_table(peer)[p]==1
                carries=sorted(prev_carriers & consumed)
                nonconditional=sorted(all_carriers & consumed)
                earlier=sorted(old_carriers & consumed)
                # Names can be shared with the payer; a later paid old third is enrolled as well.
                candidates=[(wp,wt) for wp,wt,diff,vs in written_before12
                            if diff and wp!=p and vs&consumed]
                has_unordered_difference=not same
                flags={'genuinely_separate_common_live': protected and spent_receiver and live_other and bool(candidates) and has_unordered_difference,
                       'separate_if_difference_in_physical_availability_counts': protected and spent_receiver and bool(candidates) and has_unordered_difference,
                       'order_sensitive_payment_after_source_AC_BC_spent':protected and spent_core and has_unordered_difference,
                       'order_sensitive_payment_after_receiver_BE_AD_spent':protected and spent_receiver and has_unordered_difference,
                       'old_auxiliary_carries_differential_offer':protected and spent_receiver and bool(earlier) and has_unordered_difference,
                       'separate_receiver_candidate_without_order_exclusion':bool(candidates) and spent_receiver and has_unordered_difference}
                for category,passed in flags.items():
                    if passed: stats[category]+=1
                item={'payer':p,'third':z,'write':t,'permission':why,'opposite_payer':reuse.mirror(p),
                      'matched_opposite_third':reuse.mirror(z),'same_physical_payer_in_mirror':ctl,
                      'same_paid_action_in_mirror':same,'used_noncore_carriers_from_different_pre12_writes':carries,
                      'used_any_noncore_carrier_from_pre12_writes':nonconditional,'used_auxiliaries_present_at_nine':earlier,
                      'registered_comparisons':flags}
                observations.append(item)
                if depth<limit:
                    following.append((reuse.child(rows,t),(*trace,(p,t)),crossover))
            self_sig=summary_sig(rows,peer)
            cases.append({'path':trail_card(trace),'current_rows':rows,'core_orders':owners,'protected':protected,
                          'only_knot_order_scored':{s:n for s,(n,_) in broad.items()},
                          'earliest_overlapping_knots':len(crossover[0]) if crossover else None,
                          'source_and_receiver_inventories':ads,'auxiliary_observation':self_sig,'current_menu':observations})
            if not offers: stats['no_offer']+=1
        levels.append({'added':depth,'paid_histories_per_spelling':len(layer),'classes_fixing_nine_start_names':len(anchored),
                       'classes_fixing_only_core_five':len(anchored_core),
                       'shared_five_anchored_classes_between_supplied_nine_starts':len(anchored_core&anchored_opposite),
                       'summary':dict(sorted(stats.items())),'cases':cases})
        layer=following
        if not layer: break
    return {'law':law,'pre_nine_histories':inherited,'examples':sample,'levels':levels}


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--depth',type=int,default=6)
    ap.add_argument('--law',choices=['both','original','changed'],default='both')
    ap.add_argument('--output',type=Path)
    opts=ap.parse_args()
    assert 0<=opts.depth<=6
    now=perf_counter()
    selected=('original','changed') if opts.law=='both' else (opts.law,)
    data={'starting_roster':FORWARD, 'core_names':'ABCDE','mirror_permutation':'(A B)(D E); all other names fixed',
          'cap_additional_writes':opts.depth,'laws':[score(law,opts.depth) for law in selected],
          'complete_original_dictionary_sha256':sha256(reuse.BANK.read_bytes()).hexdigest(),
          'seconds':round(perf_counter()-now,5)}
    if opts.output:
        opts.output.write_text(json.dumps(data,separators=(',',':'))+'\n')
    for r in data['laws']:
        print(r['law'],r['pre_nine_histories']['forward'])
        print([(l['added'],l['paid_histories_per_spelling'],l['summary']) for l in r['levels']])
    print('seconds',data['seconds'])


if __name__=='__main__':
    main()
