"""Replay the registered forks and look for a checked reunion or permanent defect."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
import gzip
import json
from pathlib import Path
from resource import getrusage,RUSAGE_SELF
from time import perf_counter,process_time

from grow import FRESH, ROOT, SEED, Instrument, Roster, Offer, archived_data, archived_rosters, digest, identity_map, read, row_hash


FORKS = {'five_names':(3,((1,4),(0,3))), 'rectangle_264':(264,((110,155),(154,155)))}


@dataclass(frozen=True,slots=True)
class Node:
    rows: tuple
    predecessor: object = None
    offer: Offer | None = None

    def add(self,offer):
        return Node(tuple(sorted((*self.rows,offer.knot))),self,offer)

    def actions(self):
        node = self
        steps = []
        while node.predecessor is not None:
            steps.append(node.offer)
            node = node.predecessor
        return list(reversed(steps))


def raw_offer(o):
    return {'payer':o.payer,'third':o.third,'written_knot':o.knot,'active_view_source':o.source}


def compact_gate(b):
    answer = b.whole_gate()
    del answer['three_colour_names']
    return answer


def replay(rows,player,steps):
    audit = []
    for o in steps:
        board = Roster(rows)
        offers,status,_ = player.menu(board)
        assert o in offers
        rows = board.child(o.knot)
        audit.append(raw_offer(o) | {'accepted_actions_before':len(offers),'payer_menu_counts':dict(status),
                                     'branch_roster_sha256':row_hash(rows),'whole_gate':compact_gate(Roster(rows))})
    return rows,audit


def exact_terminal(status):
    return not status['legal'] and not status['unseen_in_available_positives']


class Reference:
    def __init__(self,max_age):
        self.stages = {stage['written']:(stage,rows) for stage,rows in archived_rosters(max_age)}
        self._keys = {}

    def entry(self,stage,common,method):
        cache_key = stage,common,method
        if cache_key not in self._keys:
            _,rows = self.stages[stage]
            board = Roster(rows)
            self._keys[cache_key] = rows,state_key(board,common,method)
        return self._keys[cache_key]


def state_key(board,common,method):
    return board.anchored(common) if method=='identity_on_common' else board.unrooted()


def get_join(node,match,common,method):
    first,kmap = state_key(Roster(node.rows),common,method)
    second,lmap = state_key(Roster(match),common,method)
    assert first==second
    correspondence = identity_map(node.rows,match,kmap,lmap)
    fixed = [v for v in range(common) if correspondence[v]==v]
    if method=='identity_on_common':
        assert len(fixed)==common
    return {'written':len(node.rows),'mode':method,'exact_key_hex':first.hex(),'map_to_other_roster':correspondence,
            'common_names_fixed':fixed,'actual_path':[raw_offer(o) for o in node.actions()],
            'left_rows_sha256':row_hash(node.rows),'target_rows_sha256':row_hash(match)}


def tail(node,join,ref,player,length):
    left = node.rows
    reverse = {v:k for k,v in join['map_to_other_roster'].items()}
    stage_id = len(left)
    retained = []
    first_substage = stage_id
    while stage_id<first_substage+length and stage_id in ref.stages:
        stage,expected = ref.stages[stage_id]
        step = stage['next_reference_write']
        if step is None:
            break
        assert {tuple(sorted(reverse[v] for v in t)) for t in expected}==set(left)
        payer,written,_,_ = step
        third, = set(written)-set(payer)
        p = tuple(sorted(reverse[v] for v in payer))
        board = Roster(left)
        z = reverse.get(third,FRESH)
        o, = [candidate for candidate in player.menu(board)[0] if (candidate.payer,candidate.third)==(p,z)]
        if z==FRESH:
            assert third==len(reverse)
            reverse[third] = board.n
        assert o.knot==tuple(sorted(reverse[v] for v in written))
        left = board.child(o.knot)
        retained.append(raw_offer(o) | {'reference_before':stage_id,'whole_gate':compact_gate(Roster(left))})
        stage_id+=1
    assert retained or length==0
    return {'checked_alive':bool(retained),'initial_written':first_substage,'last_written':stage_id,'checked_reference_tail':retained,
            'fairness':'Every physical payer used by either menu ceases to be available when its second reference knot is eventually written.'}


def neighbourhood(common,player,initial):
    board = Roster(common)
    gate = compact_gate(board)
    assert not gate['development_collisions']
    offers,status,report = player.menu(board,details=True)
    chosen = []
    for p in initial:
        o, = [candidate for candidate in offers if candidate.payer==p]
        assert o.third==FRESH
        chosen.append(Node(common).add(o))
    return board,chosen,{'source_gate':gate,'source_enabled_actions':list(map(raw_offer,offers)),
                         'menu_counts':dict(status),'source_menu_by_payer':report}


def comparisons(stage,children,smallest,located,ref,common):
    for i,nodes in enumerate(children):
        for method in ('unrooted','identity_on_common'):
            label = (f'child_{i}',method)
            if label in smallest:
                continue
            target, (key,_) = ref.entry(stage,common,method)
            for node in nodes:
                expected,_ = state_key(Roster(node.rows),common,method)
                if expected==key:
                    smallest[label] = get_join(node,target,common,method)
                    located[label] = node
                    break
    for method in ('unrooted','identity_on_common'):
        label = ('cross_children',method)
        if label in smallest:
            continue
        if max(len(x) for x in children)==0:
            break
        ahead = {}
        for node in children[0]:
            key,_ = state_key(Roster(node.rows),common,method)
            ahead.setdefault(key,node)
        for node in children[1]:
            key,_=state_key(Roster(node.rows),common,method)
            previous = ahead.get(key)
            if previous is not None:
                report = get_join(previous,node.rows,common,method)
                report['other_actual_path'] = [raw_offer(o) for o in node.actions()]
                if method=='identity_on_common':
                    assert all(report['map_to_other_roster'][v]==v for v in range(common))
                smallest[label] = report
                located[label] = previous,node
                break


def width_layer(nodes,player,common,layer_cap):
    next_ = {}
    counts = Counter()
    first_collision = None
    first_exact_terminal = None
    truncated = False
    for node in nodes:
        board = Roster(node.rows)
        offers,status,_ = player.menu(board)
        counts.update(status)
        counts['expanded_parents'] += 1
        if not offers:
            tag = 'exact_terminal' if exact_terminal(status) else 'empty_available_menu'
            counts[tag] += 1
            if tag=='exact_terminal' and first_exact_terminal is None:
                first_exact_terminal = node
        for o in offers:
            child = node.add(o)
            after = Roster(child.rows)
            key,_ = after.anchored(common)
            if key in next_:
                counts['duplicate_children'] += 1
                continue
            if len(next_)>=layer_cap:
                truncated = True
                break
            gate = compact_gate(after)
            if gate['development_collisions']:
                counts['permanent_development_collisions'] += 1
                if first_collision is None:
                    first_collision = child
                continue
            next_[key] = child
        if truncated:
            break
    return list(next_.values()),counts,truncated,first_collision,first_exact_terminal


def common_write(left,right,mapping,player):
    left_board,right_board = Roster(left),Roster(right)
    left_offers,left_counts,_ = player.menu(left_board)
    right_offers,right_counts,_ = player.menu(right_board)
    transported = {(o.payer,o.third):o for o in right_offers}
    for original in left_offers:
        from_left = tuple(sorted(mapping[v] for v in original.payer))
        third = FRESH if original.third==FRESH else mapping[original.third]
        other = transported.get((from_left,third))
        if other is None:
            continue
        new_left,new_right = left_board.child(original.knot),right_board.child(other.knot)
        extended = mapping|({left_board.n:right_board.n} if third==FRESH else {})
        assert {tuple(sorted(extended[v] for v in t)) for t in new_left}==set(new_right)
        return {'left':raw_offer(original),'right':raw_offer(other), 'next_join_map':extended,
                'left_gate':compact_gate(Roster(new_left)),'right_gate':compact_gate(Roster(new_right))}
    return {'no_common_available_write':True,'left_menu':left_counts,'right_menu':right_counts}


def breadth(original,children,ref,player,depth,cap,tail_length):
    common = Roster(original).n
    children = [[x] for x in children]
    joins,loc,collisions,exact_ends,progress = {},{},{},{},[]
    cut_first = None
    for read in range(depth+1):
        stage = len(original)+1+read
        comparisons(stage,children,joins,loc,ref,common)
        row = {'written':stage,'classes':list(map(len,children)), 'complete_so_far':cut_first is None}
        progress.append(row)
        print('breadth',stage,row['classes'],'joins',list(joins),flush=True)
        if all((lane,'identity_on_common') in joins for lane in ('child_0','child_1','cross_children')):
            reason = 'both_reference_paths_and_anchored_cross_join'
            break
        if read==depth or not any(children):
            reason = 'breadth_cap' if read==depth else 'no_more_known_noncollision_states'
            break
        after = []
        row['expansions'] = []
        for i,nodes in enumerate(children):
            next_nodes,counts,cut,collision,exact_end = width_layer(nodes,player,common,cap)
            row['expansions'].append({'counts':counts,'truncated':cut})
            if cut and cut_first is None:
                cut_first = stage+1
            if collision is not None:
                if i not in collisions:
                    collisions[i] = collision
                    print('permanent_collision',stage+1,'child',i,collision.offer.knot,flush=True)
            if exact_end is not None:
                exact_ends.setdefault(i,exact_end)
            after.append(next_nodes)
        children = after
    for label,read in joins.items():
        nodes = loc[label]
        read['all_earlier_selected_layers_complete'] = cut_first is None or cut_first > read['written']
        if label[0]=='cross_children':
            one,two = nodes
            for name,n in (('left_replay',one),('right_replay',two)):
                final,checked = replay(original,player,n.actions())
                assert final == n.rows
                read[name] = checked
            read['further_paid_write'] = common_write(one.rows,two.rows,read['map_to_other_roster'],player)
            continue
        last,checks = replay(original,player,nodes.actions())
        assert last==nodes.rows
        read['literal_replay'] = checks
        read['reference_tail'] = tail(nodes,read,ref,player,tail_length)
    prune = {str(i):check_prefix(original,node,player) for i,node in collisions.items()}
    terminals = {str(i):check_prefix(original,node,player) for i,node in exact_ends.items()}
    return {'layers':progress,'stop':reason,'first_partial_layer':cut_first,
            'joins':{f'{a}/{b}':value for (a,b),value in joins.items()},
            'first_collision_from_each_child':prune,'actual_all_depth_terminals':terminals,
            'search_authority':'absence is within the available positives, never an all-depth negative'}


def check_prefix(original,node,player):
    final,replayed = replay(original,player,node.actions())
    assert final==node.rows
    b = Roster(final)
    gate=compact_gate(b)
    _,point=b.develop()
    _,status,details=player.menu(b,details=True)
    return {'written':len(final),'whole_gate':gate,'development_positions':point,'history':replayed,
            'last_menu_counts':dict(status),'last_menu':details,'last_roster_sha256':row_hash(final)}


def oldest(original,initial,player,window):
    preferred = {}
    node = initial
    history = []
    stop = 'oldest_prefix_cap'
    for _ in range(window+1):
        stage = Roster(node.rows)
        gates = compact_gate(stage)
        if gates['development_collisions']:
            stop = 'permanent_development_collision'
            break
        options,counts,_ = player.menu(stage)
        if not options:
            stop = 'all_depth_terminal' if exact_terminal(counts) else 'only_available_menu_empty'
            break
        if len(history)==window:
            break
        preferred = {(o.payer,o.third):preferred.get((o.payer,o.third),stage.m) for o in options}
        chosen = min(options,key=lambda o:(preferred[o.payer,o.third],o.payer,o.third))
        history.append({'continuously_enabled_since_written_count':preferred[chosen.payer,chosen.third], 'available_actions':len(options),
                        'actual_birth':raw_offer(chosen),'parent_counts':counts})
        node = node.add(chosen)
    return {'stop':stop,'visit_order':history,**check_prefix(original,node,player)}


def source_replay(ref,player,age):
    audit = []
    for j in range(1,age):
        stage,rows = ref.stages[j]
        payer,knot,phase,label = stage['next_reference_write']
        board = Roster(rows)
        all_offers, counts, _ = player.menu(board)
        chosen, = [o for o in all_offers if o.payer==tuple(payer) and o.knot==tuple(knot)]
        assert board.child(chosen.knot)==ref.stages[j+1][1]
        audit.append(raw_offer(chosen) | {'reference_phase':phase,'reference_fresh_label':label,
                                        'before_roster_sha256':row_hash(rows),'before_enabled':len(all_offers),
                                        'before_menu_counts':dict(counts),'after_gate':compact_gate(Roster(board.child(chosen.knot)))})
    return audit


def run_case(case,ref,player,depth,cap,window,tail_length):
    source_age,fork_payers = FORKS[case]
    stage,common = ref.stages[source_age]
    board,children,receipt = neighbourhood(common,player,fork_payers)
    receipt['children'] = []
    for child in children:
        after = Roster(child.rows)
        receipt['children'].append(raw_offer(child.offer) | {'whole_gate':compact_gate(after),
            'roster_sha256':row_hash(child.rows),'unrooted_key_hex':after.unrooted()[0].hex(),
            'identity_key_hex':after.anchored(board.n)[0].hex()})
    ans = breadth(common,children,ref,player,depth,cap,tail_length)
    resolved = ans['stop']=='both_reference_paths_and_anchored_cross_join' or bool(ans['actual_all_depth_terminals'])
    fair = [] if resolved else [oldest(common,x,player,window) for x in children]
    return {'case':case,'common_written':source_age,'common_names':board.n,'common_rows':common,
            'common_roster_sha256':row_hash(common),'source_phase':stage['labelled_offers'],
            'fork':receipt,'paired_same_age_search':ans,'oldest_schedules':fair}


def main():
    arg = ArgumentParser(description=__doc__)
    arg.add_argument('--depth',type=int,required=True)
    arg.add_argument('--layer-cap',type=int,required=True)
    arg.add_argument('--oldest-window',type=int,required=True)
    arg.add_argument('--tail',type=int,default=8)
    arg.add_argument('--extra',action='append',type=Path,default=[])
    arg.add_argument('--out',type=Path,required=True)
    args = arg.parse_args()
    assert 0<=args.depth and 0<=args.oldest_window and args.layer_cap>=1
    assert not args.out.exists()
    started,cpu = perf_counter(),process_time()
    player=Instrument.archive(args.extra)
    bound = max(i for i,_ in FORKS.values())+1+args.depth+args.tail
    ref = Reference(bound)
    arms = [run_case(name,ref,player,args.depth,args.layer_cap,args.oldest_window,args.tail) for name in FORKS]
    control=source_replay(ref,player,max(i for i,_ in FORKS.values()))
    initial = compact_gate(Roster((SEED,)))
    old=ROOT/'research/READ-PAIRS-20261206-001'
    art = {'depth':args.depth,'unique_child_cap_per_layer':args.layer_cap,'oldest_schedules_extra_knots':args.oldest_window,
           'tail_replay_length':args.tail,'positive_exact_views':len(player.positive),'proven_negative_exact_views':len(player.excluded),
           'complete_active_language':player.complete_language,
           'inputs':player.bindings | {'archived_five_name_orders_sha256':digest(old/'reverse_births.json'),
                                     'archived_264_reading_sha256':digest(old/'reach/result.json')},
           'source_control_seed':initial,'source_history_through_264':control,'four_children':arms,
           'timing':{'wall_seconds':perf_counter()-started,'cpu_seconds':process_time()-cpu,'max_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}}
    with args.out.open('wb') as raw:
        with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as zip_:
            zip_.write((json.dumps(art,separators=(',',':'))+'\n').encode('ascii'))
    print(args.out,digest(args.out),art['timing'])


if __name__=='__main__':
    main()
