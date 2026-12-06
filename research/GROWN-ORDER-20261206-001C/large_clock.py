"""Replay real paid histories at the 264-knot fork; original names occur only in scoring."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter
import gzip
import json
import sys

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
sys.path.insert(0, str(RESEARCH / 'GROWN-ORDER-20261206-001A'))
import grow
sys.path.insert(0, str(RESEARCH / 'READ-PAIRS-20261206-001/referee'))
from history import tape

ORIGINAL = 156
P = ((110, 155), (154, 155))
LIMIT = 6
CAP = 512
SOURCE = RESEARCH / 'GROWN-ORDER-20261206-001/language/active_language.json.gz'
STRIPS = RESEARCH / 'GROWN-ORDER-20261206-001/referee/strips_complete.json'


@dataclass(frozen=True, slots=True)
class Act:
    pair: tuple
    z: int
    fresh: bool
    donor: int

    def knot(self):
        return tuple(sorted((*self.pair, self.z)))

    def mapped(self, image):
        return Act(tuple(sorted(image[x] for x in self.pair)), image[self.z], self.fresh, self.donor)

    def compact(self):
        return [*self.pair, self.z, int(self.fresh), self.donor]


def make_law():
    data = grow.read(SOURCE)
    law = grow.Instrument()
    law.complete_language = True
    for i, (code, (third,)) in enumerate(sorted(data['allowed_third_images'].items())):
        law.add(bytes.fromhex(code), third, (i,))
    assert len(law.positive) == 461
    return law


LAW = make_law()
ROOT_KEY_BY_DIGEST = {}


@lru_cache(maxsize=256)
def read(rows):
    board = grow.Roster(rows)
    assert board.whole_gate()['whole_gate_passes']
    offers, counts, _ = LAW.menu(board)
    legal = tuple(Act(o.payer, board.n if o.third == grow.FRESH else o.third, o.third == grow.FRESH,
                      o.source[0]) for o in offers)
    assert sum(counts.values()) == len(board.boundary)
    if grow.canonicalize.cache_info().currsize > 8000:
        grow.canonicalize.cache_clear()
    return legal, tuple(sorted(counts.items()))


def local_key(board, payer):
    view = board.local(payer)
    return grow.canonicalize(view, payer).key


def status(board, legal):
    pay = {a.pair for a in legal}
    held = tuple(len(board.owners.get(p, ())) for p in P)
    return held, sum((1 << i) for i, p in enumerate(P) if p in pay)


def brief(board, legal):
    held, mask = status(board, legal)
    keys = [local_key(board, p) if h == 1 else None for p, h in zip(P, held)]
    codes=[]
    for key in keys:
        sig=sha256(key).hexdigest() if key else None
        if key:
            assert ROOT_KEY_BY_DIGEST.setdefault(sig,key)==key
        codes.append(sig)
    return {'held': held, 'offered_mask': mask,
            'same_target_view': bool(all(k is not None for k in keys) and keys[0] == keys[1]),
            'target_view_sha256': codes,
            'all_offers': [a.compact() for a in legal]}


def pulses(path, *, adjacent=True, strict=False):
    matches = []
    for j, b in enumerate(path):
        if b.fresh:
            continue
        for i in range(max(0, j - 1) if adjacent else 0, j):
            a = path[i]
            if a.fresh and a.z in b.knot() and len(set(a.knot()) & set(b.knot())) == 2:
                if not strict or a.z == b.z:
                    matches.append((i, j))
    return matches


def linked_chains(path, events, mode='support'):
    def joined(left, right):
        a,b = left
        i,j = right
        if b >= i:
            return False
        if mode == 'payer':
            return bool(set(path[b].knot()).intersection(path[i].pair))
        carried=set(path[a].knot()) | set(path[b].knot())
        if mode == 'transmission':
            for write in path[b+1:i]:
                if carried.intersection(write.knot()):
                    carried.update(write.knot())
        return bool(carried.intersection(path[i].knot()) or carried.intersection(path[j].knot()))
    best = []
    for i, j in events:
        possible = [prev for prev in best if joined(prev[-1], (i,j))]
        best.append([*max(possible, key=len, default=[]), (i, j)])
    return best


def chain(path, events, mode='support'):
    return max(linked_chains(path, events, mode), key=len, default=[])


def named_approach():
    actual, later = tape((0, 1, 2), 264)
    keys = tuple(actual[256:264]); initial = tuple(actual[:256]); full = (1 << len(keys)) - 1
    states, levels = {0: ((), [])}, [[0]]
    traces = {0: [()]}
    for k in range(9):
        following = set()
        for mask in levels[k]:
            rows = sorted((*initial, *(t for i, t in enumerate(keys) if mask & 1 << i)))
            used = sorted({v for row in rows for v in row}); dense = {v:i for i,v in enumerate(used)}
            mapped = tuple(sorted(tuple(dense[v] for v in t) for t in rows))
            legal, _ = read(mapped)
            original_pairs = [tuple(dense[v] for v in p) if all(v in dense for v in p) else None for p in P]
            board = grow.Roster(mapped)
            held = [len(board.owners.get(p, ())) if p is not None else 0 for p in original_pairs]
            statuses = [bool(p is not None and any(a.pair == p for a in legal)) for p in original_pairs]
            states[mask] = {'held':held, 'offered':statuses, 'paid_steps':[], 'menu_dense': [a.compact() for a in legal],
                            'names_in_dense_order':used}
            for i, target in enumerate(keys):
                if mask & 1 << i:
                    continue
                absent = set(target) - set(used)
                if len(absent) > 1:
                    continue
                image = dict(enumerate(used))
                if absent:
                    image[len(used)] = next(iter(absent))
                for a in legal:
                    if a.fresh != bool(absent):
                        continue
                    named = a.mapped(image)
                    if named.knot() != target:
                        continue
                    child = mask | 1 << i
                    following.add(child)
                    states[mask]['paid_steps'].append([child, named.compact()])
                    traces.setdefault(child, []).extend(t + (named,) for t in traces[mask])
        if k < 8:
            levels.append(sorted(following))
    assert full in traces
    true_trace = []
    for n in range(256,264):
        payer, old = later[n]
        z, = set(actual[n]) - set(payer)
        entry = states[(1 << (n-256))-1]
        step, = (act for child, act in entry['paid_steps'] if child == (1 << (n-255))-1 and tuple(act[:2]) == payer)
        assert step[2] == z and bool(step[3]) == (old is None)
        true_trace.append(Act(tuple(step[:2]), z, bool(step[3]), step[4]))
    return {
        'subsets_per_depth':[len(s) for s in levels], 'histories_ending_at_exact_264':len(traces[full]),
        'complete_histories_linked_pulse_counts':dict(Counter(len(chain(t, pulses(t))) for t in traces[full])),
        'before_264_subsets_with_both_singly_held':[mask for mask, s in states.items() if mask < full and s['held'] == [1,1]],
        'actual_last_eight':[s.compact() for s in true_trace], 'at_264':states[full],
        'actual_linked_immediate_pulses':chain(true_trace, pulses(true_trace)), 'states':states,
    }


def anchored_child(board, action):
    child = grow.Roster(board.child(action.knot()))
    key, rename = child.anchored(ORIGINAL)
    rows = tuple(sorted(tuple(sorted(rename[v] for v in t)) for t in child.rows))
    return key, rows, rename


def preserving_search(origin):
    start = grow.Roster(origin)
    rootkey, rootmap = start.anchored(ORIGINAL)
    assert all(a == b for a,b in rootmap.items())
    layers = [[(rootkey, origin)]]
    nodes, cuts, edges, old_row_counts = {}, [], {}, Counter()
    for depth in range(LIMIT + 1):
        pending, arcs = {}, []
        for index,(key,rows) in enumerate(layers[depth]):
            board = grow.Roster(rows)
            legal, counts = read(rows)
            state = brief(board, legal)
            assert state['held'] == (1,1)
            enclosed = {t for t in board.rows if max(t)<ORIGINAL}
            assert set(origin) <= enclosed
            old_row_counts[len(enclosed) - len(origin)] += 1
            state['status_counts'] = counts
            nodes[depth, index] = state
            if depth == LIMIT:
                continue
            for a in legal:
                if any(set(p).issubset(a.knot()) for p in P):
                    continue
                ck, cr, ren = anchored_child(board,a)
                if ck in pending:
                    assert cr == pending[ck]
                pending[ck] = cr
                arcs.append((index, a, ck, tuple(ren[v] for v in range(ORIGINAL,len(ren)))))
        if depth < LIMIT:
            ordered = sorted(pending)
            cuts.append(max(0,len(ordered)-CAP))
            selected = ordered[:CAP]
            indices = {k:i for i,k in enumerate(selected)}
            for i,a,k,mapping in arcs:
                if k in indices:
                    edges.setdefault((depth,i),[]).append((a,indices[k],mapping))
            layers.append([(k,pending[k]) for k in selected])
    samples, mixed, selective = {}, {}, {}
    two_pulse_singletons, differing_routes, first_by_result = [], {}, {}
    course_counts, by_depth, alternative_counts, link_strengths = Counter(), Counter(), Counter(), Counter()
    state_counts = defaultdict(Counter)
    delayed_counts = defaultdict(set)
    local_counts = defaultdict(dict)
    rootlocals = {}

    def map_path(path, mapping):
        rel = {v:v for v in range(ORIGINAL)}
        rel.update(dict(enumerate(mapping,ORIGINAL)))
        return tuple(a.mapped(rel) for a in path)

    def walk(depth,index,path,route):
        state = nodes[depth,index]
        mask, total = state['offered_mask'], len(path)
        hits = pulses(path)
        linked = len(chain(path,hits))
        strict = len(chain(path,pulses(path,strict=True)))
        all_linked = len(chain(path,pulses(path,adjacent=False)))
        link_strengths[len(chain(path,hits,'payer')),linked,len(chain(path,hits,'transmission'))] += 1
        state_counts[depth,index][linked] += 1
        delayed_counts[depth,index].add(all_linked)
        sight = depth,tuple(state['target_view_sha256'])
        for mode,level in [('consecutive',linked),('allow_intervening',all_linked)]:
            local_counts[sight,mode].setdefault(level,[index, [a.compact() for a in path]])
        old_path=first_by_result.setdefault((depth,index),{})
        if len(old_path)<3 and linked not in old_path:
            old_path[linked]=[a.compact() for a in path]
        if linked>=2 and mask in (1,2):
            two_pulse_singletons.append({'route':route,'path_in_final_spelling':[a.compact() for a in path],
                                         'masks_before_and_after':[nodes[n,i]['offered_mask'] for n,i in enumerate(route)],
                                         'events_in_one_longest_chain':chain(path,hits)})
        course_counts[depth,mask,linked,strict,all_linked] += 1
        if (depth,mask,linked) not in samples:
            samples[depth,mask,linked] = [a.compact() for a in path]
        if hits and hits[-1][1] == total-1:
            by_depth[depth, mask, min(linked,2)] += 1
        if depth >= LIMIT:
            return
        nexts = []
        for action, child, mapping in edges.get((depth,index),()):
            t = map_path((*path,action),mapping)
            post = nodes[depth+1,child]
            newest = pulses(t)
            tick_now = bool(newest and newest[-1][1] == depth)
            nexts.append((action,child,t,post['offered_mask'],tick_now,len(chain(t,newest))))
        for a,j,t,post,has_tick,nlink in nexts:
            if not has_tick or post not in (1,2):
                continue
            for b,j2,t2,post2,other_tick,_ in nexts:
                if other_tick or post == post2:
                    continue
                # The sending writes and alternatives are both physical. Check location in current receiver.
                rb = grow.Roster(layers[depth+1][j][1]); rp=P[0 if post==1 else 1]
                if (depth+1,j,rp) not in rootlocals:
                    rootlocals[depth+1,j,rp] = set(rb.local(rp))
                local = rootlocals[depth+1,j,rp]
                contained = [act.knot() in local for act in t[-2:]]
                key2 = (min(nlink,2),mask,post,post2,all(contained))
                alternative_counts[key2] += 1
                if key2 not in selective:
                    details=[]
                    for target in P:
                        # Keys are invariant under the canonical renaming of the fresh names.
                        slot=P.index(target); previous=state['target_view_sha256'][slot]
                        active=nodes[depth+1,j]['target_view_sha256'][slot]
                        quiet=nodes[depth+1,j2]['target_view_sha256'][slot]
                        local_at_target=set(rb.local(target))
                        details.append({'payer':target,'view_changes_on_pulse':previous!=active,'view_changes_on_quiet':previous!=quiet,
                                        'sender_knots_in_this_view':[v.knot() in local_at_target for v in t[-2:]],
                                        'view_same_on_both':active==quiet})
                    selective[key2] = {'pulse_path':[v.compact() for v in t], 'quiet_path':[v.compact() for v in t2],
                                      'from_node':[depth,index], 'pulse_node':[depth+1,j], 'quiet_node':[depth+1,j2],
                                      'receiver_pair':rp,'sender_actions_inside_receiver_view':contained,'both_target_views':details}
        for _,j,t,_,_,_ in nexts:
            walk(depth+1,j,t,[*route,j])

    walk(0,0,(),[0])
    for (d,i), variants in state_counts.items():
        if len(variants)>1:
            mixed[d,i] = sorted(variants)
            signature=tuple(sorted(variants))
            if signature not in differing_routes:
                differing_routes[signature]={'node':[d,i],'paths_in_same_anchored_spelling':first_by_result[d,i]}
    def fmt(m):
        return [[*k,v] for k,v in sorted(m.items())]
    counts_per_level=[len(c) for c in layers]
    serial = {f'{d}:{i}':s for (d,i),s in nodes.items()}
    receipts = {f'{d}:{i}':[[a.compact(),j,m] for a,j,m in arcs] for (d,i),arcs in edges.items()}
    all_three = {mode:[] for mode in ('consecutive','allow_intervening')}
    for ((d,sight),mode), examples in local_counts.items():
        if set(examples) == {0,1,2}:
            all_three[mode].append({'extra_writes':d,'two_receiver_view_sha256':sight,'examples':examples})
    summary = {'distinct_anchored_states_per_level':counts_per_level,'truncated_states_per_level':cuts,
               'candidate_masks_in_all_states':[dict(Counter(nodes[d,i]['offered_mask'] for i in range(n))) for d,n in enumerate(counts_per_level)],
               'physical_paths_per_level':[sum(freq for (n,*_),freq in course_counts.items() if n==d) for d in range(len(layers))],
               'by_depth_mask_linked_strict_delayed_paths':fmt(course_counts),
               'ending_in_pulse_depth_mask_linked_paths':fmt(by_depth),
               'same_fully_anchored_state_multiple_pulse_counts':len(mixed),
               'same_both_target_views_at_equal_size_with_0_1_and_2_linked_pulses':all_three,
               'strict_handoff_shared_support_or_transmitted_link_depth_over_all_histories':fmt(link_strengths),
               'same_fully_anchored_state_multiple_pulse_counts_allowing_interveners':sum(len(s)>1 for s in delayed_counts.values()),
               'distinct_mixed_count_sets_allowing_interveners':[[list(a),c] for a,c in Counter(tuple(sorted(s)) for s in delayed_counts.values() if len(s)>1).items()],
               'root_156_induced_extra_old_only_knots_frequency':old_row_counts,
               'pulse_counterexample_on_identical_physical_roster':list(differing_routes.values()),
               'mixed_count_sets':[[list(a),c] for a,c in Counter(tuple(g) for g in mixed.values()).items()],
               'all_two_pulse_histories_with_one_original_offered':two_pulse_singletons,
               'sibling_pulse_differs_with_single_target_nlink_premask_postmask_quietmask_contained_paths':fmt(alternative_counts),
               'samples':[[*k,v] for k,v in sorted(samples.items())], 'sibling_examples':list(selective.values()),
               'anchored_mixed_examples':[[d,i,v] for (d,i),v in list(mixed.items())[:10]]}
    return summary, {'nodes':serial,'edges':receipts}


def action_in_history(raw, board, loc, legal):
    pair = tuple(sorted(loc[tuple(p)] for p in raw['payer']))
    zp = tuple(raw['third_position'])
    is_fresh = raw['kind'] == 'fresh'
    z = board.n if is_fresh else loc[zp]
    actual, = [a for a in legal if a.pair == pair and a.z == z and a.fresh == is_fresh]
    assert not raw['collision'] and (zp not in loc) == is_fresh
    assert set(map(tuple,raw['row'])) == set(map(tuple,raw['payer'])) | {zp}
    return actual, zp


def sibling_controls(rows, paid, stages):
    results = []
    history = tuple(paid)
    immediate = pulses(history)
    for i, j in immediate:
        if j + 1 >= len(history):
            continue
        tick, next_paid = history[j], history[j+1]
        bg = grow.Roster(rows[j]); after = grow.Roster(rows[j+1]); q = next_paid.pair
        full, _ = read(after.rows)
        assert next_paid in full
        forms = {o.pair for o in full}
        source = {history[i].knot(), tick.knot()}
        local = set(after.local(q))
        chain_here, = [c for c in linked_chains(history[:j+1],pulses(history[:j+1])) if c[-1]==(i,j)]
        # The post-pulse reader must be a physical payer that existed in both alternatives.
        candidates = []
        for rival in stages[j]['legal']:
            rival = Act(tuple(rival[:2]), rival[2], bool(rival[3]), rival[4])
            if rival == tick:
                continue
            alt_history = (*history[:j],rival)
            other_pulses = pulses(alt_history)
            quiet = (i,j) not in other_pulses
            alternative = grow.Roster(bg.child(rival.knot()))
            other_menu, _ = read(alternative.rows)
            other_pairs = {o.pair for o in other_menu}
            q_holders = len(alternative.owners.get(q,()))
            if not set(q) <= set(range(bg.n)):
                continue
            flips = sorted(p for p in other_pairs - forms if max(p)<bg.n and len(after.owners.get(p,()))==1)
            candidates.append({'same_predecessor_alternative':rival.compact(),'quiet_for_consecutive_motif':quiet,
                'next_receiver_held':q_holders,'next_receiver_offered':q in other_pairs,'alternate_only_still_singly_held_competitors':flips,
                'alternate_full_menu':[o.compact() for o in other_menu]})
        active_touch_new = [o.pair for o in full if history[i].z in o.pair]
        expected_id = next_paid.donor
        old = stages[j]['legal']
        old_key = local_key(bg,q) if len(bg.owners.get(q,()))==1 else None
        new_key = local_key(after,q)
        results.append({'fresh_step':i,'old_step':j,'strict_old_third':tick.z==history[i].z,
                        'max_linked_through_this_step':len(chain_here),
                        'chain_ending_with_this_pulse':chain_here,'next_receiving_pair_held_before_signal':len(bg.owners.get(q,())),
                        'next_receiving_pair_offered_before_signal':any(tuple(t[:2])==q for t in old),
                        'next_receiving_pair_view_changed_on_signal':old_key!=new_key,
                        'equivalent_legal_payers_for_same_action_after_signal':[o.pair for o in full if o.donor==expected_id],
                        'receiver_next_actual':q,'post_writes_visible_at_receiver':[x in local for x in [history[i].knot(),tick.knot()]],
                        'post_legal_payers_using_fresh_name':active_touch_new,
                        'unique_by_touching_this_name':active_touch_new==[q],
                        'global_menu_size':len(full),'only_new_write_at_decision':tick.knot(),
                        'alternatives':candidates})
    return results


def strips(origin, positions):
    data = grow.read(STRIPS)
    original_pos = {p:v for v,p in positions.items() if v<ORIGINAL}
    plans, summaries, ends = {}, {}, {}
    for trial in data['trials']:
        name = f"{trial['fork']}_second_{'reverse' if trial['reverse_second'] else 'forward'}"
        loc = dict(original_pos); board = grow.Roster(origin)
        stages, paid, states = [], [], []
        log = [*trial['transcript'], data['meeting']['same_extra_reference_write']]
        for raw in log:
            legal, tallies = read(board.rows)
            actual, zp = action_in_history(raw, board, loc, legal)
            states.append(board.rows)
            current = {'written':board.m,'legal':[a.compact() for a in legal], 'all_query_counts':tallies,
                       'paid':actual.compact(),'held_original_targets':status(board,legal)[0],
                       'mask_original_targets':status(board,legal)[1]}
            if board.m in (264,265,312):
                current['target_details'] = brief(board,legal)
            stages.append(current); paid.append(actual)
            if actual.fresh:
                loc[zp] = actual.z
            board = grow.Roster(board.child(actual.knot()))
        states.append(board.rows)
        assert board.m == 313 and board.whole_gate()['whole_gate_passes']
        # Same physical point can be used to compare the fully named paths after checking it implements a true isomorphism.
        ends[name] = ({v:p for p,v in loc.items()},states[-2],states[-1],stages[-1]['legal'])
        checks = sibling_controls(states,paid,stages)
        signal = Counter()
        eligible = Counter()
        witness = []
        for event in checks:
            depth = min(2,event['max_linked_through_this_step'])
            for other in event['alternatives']:
                if not other['quiet_for_consecutive_motif'] or other['next_receiver_held']!=1:
                    continue
                got = (depth,other['next_receiver_offered'], bool(other['alternate_only_still_singly_held_competitors']),
                       all(event['post_writes_visible_at_receiver']),event['unique_by_touching_this_name'])
                signal[got] += 1
                if not other['next_receiver_offered']:
                    eligible[depth] += 1
                    if not witness:
                        witness.append([event['fresh_step'],event['old_step'],event['receiver_next_actual'],other])
        seq = tuple(paid[:48])
        summaries[name] = {'steps_to_common':48,'extra_common_paid':True,'primary_immediate':len(pulses(seq)),
            'strict_immediate':len(pulses(seq,strict=True)),'max_linked_immediate':len(chain(seq,pulses(seq))),
            'max_ending_row_to_next_payer_linked_immediate':len(chain(seq,pulses(seq),'payer')),
            'max_linked_immediate_allowing_transmission':len(chain(seq,pulses(seq),'transmission')),
            'max_linked_strict_immediate':len(chain(seq,pulses(seq,strict=True))),
            'delayed_and_immediate':len(pulses(seq,adjacent=False)),
            'delayed_only':sum(j>i+1 for i,j in pulses(seq,adjacent=False)),
            'max_linked_delayed_and_immediate':len(chain(seq,pulses(seq,adjacent=False))),
            'max_consecutive_event_chain':chain(seq,pulses(seq)),
            'same_size_quiet_siblings_depth_retain_next_offer_has_reverse_competitor_visible_uniquely_touches':[[*k,v] for k,v in sorted(signal.items())],
            'quiet_siblings_disable_next_still_held_receiver_by_depth':dict(eligible),
            'first_quiet_sibling_disabling_next_held_receiver':witness}
        plans[name] = {'stages':stages,'pulse_sibling_controls':checks,'terminal_position_names':sorted([*p,v] for p,v in loc.items())}
    base_name = next(iter(ends)); base_by_name,base_rows,base_next,base_offers=ends[base_name]
    for other,(by_name,rows,next_rows,menu) in ends.items():
        loc = {p:v for v,p in by_name.items()}
        image = {u:loc[p] for u,p in base_by_name.items()}
        assert all(image[i]==i for i in range(ORIGINAL))
        assert {tuple(sorted(image[v] for v in t)) for t in base_rows}==set(rows)
        assert {tuple(sorted(image[v] for v in t)) for t in base_next}==set(next_rows)
        def represented(action):
            return tuple(sorted(action[:2])), None if action[3] else action[2], action[4]
        def transported(action):
            return tuple(sorted(image[v] for v in action[:2])), None if action[3] else image[action[2]], action[4]
        assert {transported(a) for a in base_offers} == {represented(a) for a in menu}
    return summaries, plans


def save(path, obj):
    content = (json.dumps(obj,separators=(',',':'))+'\n').encode()
    path.write_bytes(gzip.compress(content,mtime=0))


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('component',choices=['delays','strips','all']); args = p.parse_args()
    positions = {}; rows, _ = tape((0,1,2),264,positions)
    origin = tuple(sorted(rows[:264])); out = {'language_sha256':grow.digest(SOURCE),'strips_sha256':grow.digest(STRIPS)}
    if args.component in ('all','delays'):
        approach=named_approach(); delays, graph=preserving_search(origin)
        prior={v for a in approach['actual_last_eight'] for v in a[:3]}
        later={v for arcs in graph['edges'].values() for a,_,_ in arcs for v in a[:3] if v<ORIGINAL}
        delays['any_of_last_eight_names_in_permitted_delay_writes']=sorted(prior & later)
        save(HERE/'large_delays.json.gz',{'approach':approach,'delays':delays,'retained_graph':graph})
        print('delay layers',delays['distinct_anchored_states_per_level'],'omitted',delays['truncated_states_per_level'])
    if args.component in ('all','strips'):
        summary, checks = strips(origin,positions)
        save(HERE/'large_strips.json.gz',{'sources':out,'summary':summary,'paid_cases':checks})
        print('strips',[(k,v['primary_immediate'],v['max_linked_immediate']) for k,v in summary.items()])
    print('elapsed seconds',round(perf_counter()-started,3))


if __name__ == '__main__':
    started = perf_counter()
    main()
