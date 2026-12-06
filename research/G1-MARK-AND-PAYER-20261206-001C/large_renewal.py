"""Test the late order mark with the existing unlabelled law on actual physical names."""
from collections import Counter, defaultdict
from functools import cached_property, lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter
import argparse
import gzip
import json
import sys

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'GROWN-ORDER-20261206-001C'
sys.path.insert(0,str(OLD))
import large_clock as clock

N=156
TARGETS=((110,155),(154,155))
ARCHIVE=OLD/'large_strips.json.gz'
ROW_BUDGET=4096
TOTAL_BUDGET=30000


def tri(q):
    return tuple(sorted(q))


class Frame:
    def __init__(self, rows):
        self.rows=rows

    @cached_property
    def board(self):
        return clock.grow.Roster(self.rows)

    @cached_property
    def menu(self):
        return clock.read(self.rows)[0]

    @cached_property
    def anchor(self):
        return self.board.anchored(N)

    @cached_property
    def positions(self):
        return self.board.develop()[1]

    @cached_property
    def inverse(self):
        by=defaultdict(list)
        for v,p in self.positions.items():
            by[p].append(v)
        return by

    @cached_property
    def drawing(self):
        return frozenset(tri(self.positions[v] for v in r) for r in self.rows)

    def apply(self,a):
        assert a in self.menu
        return frame(self.board.child(a.knot()))

    def picture(self,a):
        p,q=a.pair
        x,y=self.positions[p],self.positions[q]
        if a.fresh:
            owner,=self.board.owners[a.pair]
            old,=set(self.rows[owner])-set(a.pair)
            o=self.positions[old]
            z=(x[0]+y[0]-o[0],x[1]+y[1]-o[1])
        else:
            z=self.positions[a.z]
        return tri((x,y)), z, a.fresh

    def matching(self,row):
        return [a for a in self.menu if tri((*self.picture(a)[0],self.picture(a)[1]))==row]

    def named_status(self,site):
        # A chart is permitted in this external comparison only when every relevant name is unique.
        vals=[self.inverse.get(p,()) for p in site]
        if any(len(v)!=1 for v in vals):
            return {'held':0 if any(not v for v in vals) else 'ambiguous_development','legal':False}
        pair=tri(v[0] for v in vals)
        held=len(self.board.owners.get(pair,()))
        offered=[a for a in self.menu if a.pair==pair]
        item={'pair':pair,'held':held,'legal':bool(offered), 'action':offered[0].compact() if offered else None}
        if held==1:
            key=clock.local_key(self.board,pair)
            digest=sha256(key).hexdigest()
            assert SIGHT.setdefault(digest,key)==key
            item['view_sha256']=digest
        return item

    def brief(self):
        return {'stage':len(self.rows),'names':self.board.n,'full_menu':[a.compact() for a in self.menu],
                'original_holders':[len(self.board.owners.get(p,())) for p in TARGETS],
                'anchored_key_sha256':sha256(self.anchor[0]).hexdigest()}


@lru_cache(maxsize=512)
def frame(rows):
    return Frame(rows)


SIGHT={}


def equals(a,b):
    if a.anchor[0] != b.anchor[0]:
        return None
    ma,mb=a.anchor[1],b.anchor[1]
    back={v:k for k,v in mb.items()}
    image={u:back[v] for u,v in ma.items()}
    assert all(image[u]==u for u in range(N))
    assert {tri(image[v] for v in row) for row in a.rows}==set(b.rows)
    def transported(op):
        return tri(image[v] for v in op.pair), 'fresh' if op.fresh else image[op.z],op.donor
    def actual(op):
        return op.pair, 'fresh' if op.fresh else op.z,op.donor
    assert set(map(transported,a.menu))==set(map(actual,b.menu))
    return list(image[i] for i in range(N,a.board.n))


def load_routes():
    store=clock.grow.read(ARCHIVE)
    initial=frame(tuple(sorted(clock.tape((0,1,2),264)[0][:264])))
    out={}
    for name, prior in store['paid_cases'].items():
        f=initial; actions=[]; stages=[f]; geom=[]
        for historic in prior['stages']:
            assert f.brief()['full_menu']==historic['legal']
            a,=[a for a in f.menu if a.compact()==historic['paid']]
            actions.append(a); geom.append(tri((*f.picture(a)[0],f.picture(a)[1])))
            f=f.apply(a);stages.append(f)
        out[name]={'stages':stages,'paid':actions,'rows_added':geom}
    return out


def strength(path):
    def events_to_chains(events):
        chains=clock.linked_chains(path,events)
        return [[i,j, len(c)] for (i,j),c in zip(events,chains) if j==len(path)-1]
    return {'immediate_ending':events_to_chains(clock.pulses(path)),
            'delayed_or_immediate_ending':events_to_chains(clock.pulses(path,adjacent=False)),
            'immediate_chain_depth':len(clock.chain(path,clock.pulses(path))),
            'strict_handoff_depth':len(clock.chain(path,clock.pulses(path),'payer'))}


def opposite_excluded(f,side):
    other=TARGETS[1 if side=='top' else 0]
    owners=f.board.owners.get(other,())
    if len(owners)==1:
        return 'opposite_first_payer_still_singly_held'
    assert len(owners)==2
    new=set(f.rows[owners[0]]).symmetric_difference(f.rows[owners[1]])
    if all(v<N for v in new):
        return 'opposite_first_fresh_write_unavailable_on_origins'
    return None


def compare_paths(routes):
    out=[]
    for a,b in combinations(routes,2):
        if a.split('_')[0]==b.split('_')[0]:
            continue
        matches=[]
        for i in range(1,50):
            f=routes[a]['stages'][i];g=routes[b]['stages'][i]
            bij=equals(f,g)
            if bij is not None:
                matches.append({'written':264+i,'extra_name_image':bij})
        out.append({'left':a,'right':b,'matches':matches})
    return out


def picture_sites(f,actions):
    return [f.picture(a)[0] for a in actions]


def in_visibility(f,site,actions):
    r=f.named_status(site)
    if r['held']!=1:
        return []
    local=set(f.board.local(r['pair']))
    return [a.knot() in local for a in actions]


def paired_roles(left,right):
    # All pairs physically singly held in both states on this fixed-name, injective development.
    assert all(len(v)==1 for f in (left,right) for v in f.inverse.values())
    live={tri(left.positions[v] for v in p) for p in left.board.boundary}
    live.intersection_update(tri(right.positions[v] for v in p) for p in right.board.boundary)
    l={left.picture(a)[0] for a in left.menu};r={right.picture(a)[0] for a in right.menu}
    return {'both_held':len(live),'only_here_offers':sorted((l-r)&live),'only_other_offers':sorted((r-l)&live),
            'both_offer':sorted((l&r)&live)}


def named_late_sites(routes):
    right=routes['right_second_reverse'];b=right['stages'][46];paid=right['paid'][46]
    twins=[o for o in b.menu if o.donor==paid.donor and o!=paid]
    assert len(twins)==1 and set((paid.pair,twins[0].pair))=={(155,156),(155,180)}
    return [b.picture(o)[0] for o in (paid,twins[0])]


def all_stages(routes):
    output={}
    named=['top_second_reverse','right_second_reverse']
    late_sites=named_late_sites(routes)
    for name,other in [named,named[::-1]]:
        route=routes[name];opp=routes[other];side=name.split('_')[0]
        cases=[]
        for n in range(306,313):
            i=n-264;f=route['stages'][i];g=opp['stages'][i]
            last=route['paid'][i-1]; chosen=route['paid'][i]
            actual_site=f.picture(chosen)[0]
            before=route['stages'][i-1]
            counter=paired_roles(f,g)
            common={'status':f.brief(),'other_status':g.brief(),'opposite_excluded':opposite_excluded(f,side),
                    'anchored_matches_opposite':equals(f,g),'actual_paid':chosen.compact(),
                    'prefix_pulses':strength(route['paid'][:i]),'receivers':[
                        {'site':s,'this':f.named_status(s),'other':g.named_status(s),'previous_here':before.named_status(s)}
                        for s in late_sites], 'all_shared_physical_opportunities':counter,
                    'this_next':{'site':actual_site,'previous_here':before.named_status(actual_site),
                                 'other':g.named_status(actual_site),'after_signal':f.named_status(actual_site),
                                 'sending_rows_in_local':in_visibility(f,actual_site,route['paid'][i-2:i])}}
            # Test every paid sibling at the state just before a return, keeping its existing receiver names fixed.
            siblings=[]
            if common['prefix_pulses']['immediate_ending']:
                bg=route['stages'][i-1]; rolling=route['paid'][:i-1]
                for alt in bg.menu:
                    if alt==last:
                        continue
                    quiet=bg.apply(alt)
                    # Same predecessor fixes every name it already contains.
                    sites={actual_site,*late_sites,*map(tuple,counter['only_here_offers']),*map(tuple,counter['only_other_offers'])}
                    siblings.append({'write':alt.compact(),'result':quiet.brief(),
                              'completes_an_immediate_pulse':bool(strength([*rolling,alt])['immediate_ending']),
                              'selections':[[s,quiet.named_status(s)] for s in sorted(sites)]})
            common['equal_size_siblings']=siblings
            exercised=[]
            if n<=310:
                for a in f.menu:
                    site=f.picture(a)[0]; result=f.apply(a)
                    quiet_checks=[]
                    if common['prefix_pulses']['immediate_ending']:
                        for alt in before.menu:
                            if alt==last:
                                continue
                            quiet=before.apply(alt)
                            if not strength([*route['paid'][:i-1],alt])['immediate_ending']:
                                quiet_checks.append([alt.compact(),quiet.named_status(site)])
                    protected=opposite_excluded(result,side)
                    entry={'payer':a.compact(),'site':site,'before_signal':before.named_status(site),'on_opposite_branch':g.named_status(site),
                           'sending_rows_in_view':in_visibility(f,site,route['paid'][i-2:i]),
                           'quiet_siblings_after_signal':quiet_checks,'result':result.brief(),
                           'retains_order_by_other_singly_held':protected,
                           'fresh_or_old_after_latest_return':strength([*route['paid'][:i],a])}
                    if not protected and (paired:=equals(f,g)) is not None:
                        map0={u:u for u in range(N)}|dict(enumerate(paired,N))
                        pp=tri(map0[v] for v in a.pair)
                        counterpart,=[o for o in g.menu if o.pair==pp and o.fresh==a.fresh and (a.fresh or map0[a.z]==o.z)]
                        image=equals(result,g.apply(counterpart));assert image is not None
                        entry['opposite_result_fresh_map']=image
                    exercised.append(entry)
            common['each_offer_exercised']=exercised;cases.append(common)
        output[name]=cases
    return output


def shifted_extra(target, opposite, side):
    """Interleave exactly one extra write into every possible gap of the opposite 46-write row word."""
    desired=opposite['rows_added'][:46]
    root=opposite['stages'][0]
    common=opposite['stages'][46]
    if not common.drawing<=target.drawing or len(target.drawing-common.drawing)!=1:
        return None
    if any(len(ids)!=1 for ids in target.inverse.values()):
        return None
    extra,=target.drawing-common.drawing
    nodes={(0,False):(root,set(),())};attempts=0
    for size in range(48):
        for i,used in list(nodes):
            if i+int(used)!=size:
                continue
            f,slots,script=nodes[i,used]
            aims=[]
            if i<46:
                aims.append((desired[i],i+1,used,False))
            if i>0 and not used:
                aims.append((extra,i,True,True))
            for row,ii,has,adding in aims:
                attempts+=1
                accepted=f.matching(row)
                if i==0:
                    accepted=[a for a in accepted if a.pair==TARGETS[0 if side=='right' else 1]]
                for a in accepted:
                    child=f.apply(a)
                    if any(len(ids)!=1 for ids in child.inverse.values()):
                        continue
                    nk=(ii,has); ability={i} if adding else slots
                    if nk not in nodes:
                        nodes[nk]=(child,set(ability),(*script,a.compact()))
                    else:
                        representative,old_allowed,_=nodes[nk]
                        assert equals(representative,child) is not None
                        old_allowed.update(ability)
    match=nodes.get((46,True))
    if not match:
        return {'eligible_gaps':[],'target_row_requests':attempts}
    f,slots,script=match
    image=equals(f,target)
    assert image is not None
    return {'eligible_gaps':sorted(slots),'first_selected_paid_path':script,
            'fresh_image_onto_target':image,'target_row_requests':attempts}


class Provenance:
    def __init__(self,routes):
        self.routes=routes
        self.memo={};self.used=0

    def target_search(self,f,side):
        # Each name in a putative isomorphism can be pulled back onto the literal target name.
        # A path may only add its target's own rows, from the common original state. All three payers remain possible.
        root=next(iter(self.routes.values()))['stages'][0]
        original=set(root.rows); deltas=tuple(sorted(set(f.rows)-original)); full=(1<<len(deltas))-1
        owned=defaultdict(list)
        for i,row in enumerate(deltas):
            for p in combinations(row,2):
                owned[p].append((i,row))
        other=TARGETS[0 if side=='right' else 1]
        remaining=min(ROW_BUDGET,TOTAL_BUDGET-self.used)
        complete=set(); visit=0; timed=False
        def dfs(mask, path):
            nonlocal visit,timed
            if mask==full:
                return path
            if mask in complete or timed:
                return None
            if visit>=remaining:
                timed=True;return None
            visit+=1
            rows=tuple(sorted((*original,*(t for i,t in enumerate(deltas) if mask&1<<i))))
            ids=sorted(set(v for t in rows for v in t)); names={v:i for i,v in enumerate(ids)}
            b=frame(tuple(sorted(tri(names[v] for v in t) for t in rows)))
            for a in b.menu:
                p=tri(ids[v] for v in a.pair)
                if not mask and p!=other:
                    continue
                for i,t in owned[p]:
                    if mask&1<<i:
                        continue
                    z,=set(t)-set(p)
                    if (a.fresh and z in names) or (not a.fresh and ids[a.z]!=z):
                        continue
                    hit=dfs(mask|1<<i,[*path,[*p,z,int(a.fresh),a.donor]])
                    if hit is not None:
                        return hit
            complete.add(mask)
            return None
        witness=dfs(0,[]);self.used+=visit
        return {'classification':'opposite_paid_witness' if witness else 'unclassified_subset_cap' if timed else 'opposite_target_subsets_exhausted',
                'visited_target_subsets':visit,'paid_witness_in_target_spelling':witness}

    def test(self,f,side):
        key=(f.rows,side)
        if key in self.memo:
            return self.memo[key]
        opposite=self.routes[('top' if side=='right' else 'right')+'_second_reverse']
        rejected=opposite_excluded(f,side)
        if rejected:
            result={'classification':rejected}
        elif 264<=len(f.rows)<=313 and (image:=equals(opposite['stages'][len(f.rows)-264],f)) is not None:
            result={'classification':'identical_to_opposite_registered_path','extra_names_from_opposite':image}
        else:
            inserted=shifted_extra(f,opposite,side)
            if inserted and inserted['eligible_gaps']:
                result={'classification':'opposite_paid_extra_interleaving','insertion':inserted}
            else:
                result=self.target_search(f,side)
                if inserted is not None:
                    result['tested_opposite_insertions']=inserted
        self.memo[key]=result
        return result


def remedies(routes,scanner):
    results={}
    for side in ('top','right'):
        name=side+'_second_reverse';r=routes[name]
        other=routes[('right' if side=='top' else 'top')+'_second_reverse']
        late=named_late_sites(routes)
        out=[]
        for stage in (308,309):
            i=stage-264;before=r['stages'][i]; ref=r['paid'][i]
            for a in before.menu:
                if a==ref:
                    continue
                initial=before.apply(a)
                starts=[('replacement',list(range(stage+1,310))),('one_extra_then_intended',list(range(stage,310)))]
                for kind,steps in starts:
                    pending=[(initial,[a])];dead=[]
                    for rank in steps:
                        new=[];count=0
                        for f,path in pending:
                            intended=r['rows_added'][rank-264]
                            follow=f.matching(intended)
                            if not follow:
                                dead.append((f,path,rank))
                            for physical in follow:
                                new.append((f.apply(physical),[*path,physical]))
                        pending=new
                    finals=[*dead,*[(f,paid,None) for f,paid in pending]]
                    for final,paid,missing in finals:
                        rec={'start':stage,'mode':kind,'first_write':a.compact(),'paid_suffix':[o.compact() for o in paid],
                             'missing_intended_write_at_old_stage':missing,'state':final.brief(),
                             'source_repeat':strength(r['paid'][:i]),'result_repeat':strength([*r['paid'][:i],*paid]),
                             'origin_order':scanner.test(final,side),'late_receivers':[final.named_status(s) for s in late]}
                        for st,q in zip(rec['late_receivers'],late):
                            st['new_paid_rows_in_local']=in_visibility(final,q,paid)
                            # A paid use is actually tested; all further continuations couple on an anchored common state.
                            if st['legal']:
                                hit,=[o for o in final.menu if o.pair==st['pair']]
                                ff=final.apply(hit)
                                st['continued_read']={'write':hit.compact(),'result_menu':[o.compact() for o in ff.menu],
                                                       'second_original_holders':ff.brief()['original_holders']}
                        out.append(rec)
        results[name]=out
    return results


def post_match(routes):
    a,b=(routes[k+'_second_reverse'] for k in ('top','right'))
    results=[]
    for n in (310,311):
        i=n-264
        # At 311 these two selected spellings need not be identical. For each, transport the very same paid 310 step across the earlier whole-state isomorphism.
        for this,other in ((a,b),(b,a)):
            start=this['stages'][46];target=other['stages'][46];image=equals(start,target)
            assert image is not None
            if n==311:
                first=this['paid'][46];fullmap={i:i for i in range(N)}|dict(enumerate(image,N));p=tri(fullmap[x] for x in first.pair)
                match,=[o for o in target.menu if o.pair==p and o.fresh==first.fresh and (o.fresh or o.z==fullmap[first.z])]
                start=start.apply(first);target=target.apply(match)
            image=equals(start,target);assert image is not None
            fullmap={i:i for i in range(N)}|dict(enumerate(image,N));born=[]
            for act in start.menu:
                p=tri(fullmap[x] for x in act.pair)
                same,=[o for o in target.menu if o.pair==p and o.fresh==act.fresh and (o.fresh or o.z==fullmap[act.z])]
                one=start.apply(act);two=target.apply(same)
                mapping=equals(one,two);assert mapping is not None
                born.append({'paid':act.compact(),'other_paid':same.compact(),'new_extra_map':mapping})
            results.append({'stage':n,'start':start.brief(),'all_next_births_matched':born})
    return results


def save(obj):
    content=(json.dumps(obj,separators=(',',':'))+'\n').encode()
    (HERE/'large_renewal.json.gz').write_bytes(gzip.compress(content,mtime=0))


def main():
    t=perf_counter(); routes=load_routes(); comp=compare_paths(routes)
    print('cross-order pairs with equal anchored stages',[(x['left'],x['right'],[m['written'] for m in x['matches']]) for x in comp],flush=True)
    clocked=all_stages(routes);scanner=Provenance(routes);alternates=remedies(routes,scanner)
    post=post_match(routes)
    first={k:{'initial':r['paid'][0].compact(),'all_paid_through_313':[a.compact() for a in r['paid']]} for k,r in routes.items()}
    save({'physical_anchor_count':N,'prior_trace_sha256':clock.grow.digest(ARCHIVE),'routes':first,'cross_order':comp,
          'paid_stages':clocked,'interventions':alternates,'after_anchor':post,'opposite_target_subsets_used':scanner.used})
    for k,x in alternates.items(): print(k,Counter(r['origin_order']['classification'] for r in x),flush=True)
    print('additional subset states',scanner.used,'elapsed seconds',round(perf_counter()-t,3),flush=True)


if __name__=='__main__':
    main()
