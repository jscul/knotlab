"""Independent whole-roster donor maps, last-row chronology count, and equal-size receiver control."""
from collections import Counter, defaultdict, deque
from functools import cache
from itertools import combinations, permutations
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
sys.path.insert(0,str(RESEARCH/'READ-PAIRS-20261206-001A'))
import histories
sys.path.insert(0,str(RESEARCH/'GROWN-ORDER-20261206-001B'))
import record

SEED = ('ABC',)
COREROWS = ('ABC','ACD','BCE')
REFERENCE = list(histories.trajectory(12))


@cache
def index(rows):
    owners = defaultdict(set)
    counts = Counter()
    for t in rows:
        counts.update(t)
        for p in combinations(t,2):
            owners[frozenset(p)].add(t)
    return owners, counts


@cache
def maps_and_offers(target):
    src = tuple(tuple(t) for t in target)
    reference = REFERENCE[len(target)-1]
    sidx,sdegree = index(src)
    ridx,rdegree = index(reference.rows)
    if sorted(sdegree.values()) != sorted(rdegree.values()):
        return 0, ()
    domain=set(src)
    captured=set()
    total=0
    for row in reference.rows:
        for f in permutations(row):
            image=dict(zip('ABC',f))
            if any(sdegree[v] != rdegree[w] for v,w in image.items()):
                continue
            inverse={w:v for v,w in image.items()}
            reached={tuple('ABC')}
            queue=[tuple('ABC')]
            legal=True
            for a in queue:
                b=tuple(sorted(image[v] for v in a))
                for pair in combinations(a,2):
                    other=sidx[frozenset(pair)]-{a}
                    eqpair=frozenset(image[v] for v in pair)
                    eqother=ridx[eqpair]-{b}
                    if len(other) != len(eqother):
                        legal=False
                        break
                    if not other:
                        continue
                    t,=other; q,=eqother
                    v,=set(t)-set(pair); w,=set(q)-eqpair
                    if (v in image and image[v]!=w) or (w in inverse and inverse[w]!=v):
                        legal=False
                        break
                    image[v]=w; inverse[w]=v
                    if t not in reached:
                        queue.append(t); reached.add(t)
                if not legal: break
            if not legal or reached!=domain or len(image)!=len(sdegree):
                continue
            assert {tuple(sorted(image[v] for v in t)) for t in src} == set(reference.rows)
            total+=1
            for payer,third,_,_ in reference.offers:
                p=''.join(sorted(inverse[w] for w in payer))
                z='+' if third==histories.FRESH else inverse[third]
                captured.add((p,z))
    return total,tuple(sorted(captured))


def diameter(rows):
    graph=defaultdict(set)
    for t in rows:
        for a,b in combinations(t,2):
            graph[a].add(b);graph[b].add(a)
    eccentricities=[]
    for root in graph:
        depth={root:0};q=deque([root])
        while q:
            u=q.popleft()
            for v in graph[u]-depth.keys():
                depth[v]=depth[u]+1;q.append(v)
        assert len(depth)==len(graph)
        eccentricities.append(max(depth.values()))
    return max(eccentricities)


@cache
def reverse_count(target):
    # Any paid path mapped onto these physical names adds only members of the fixed final target.
    if target==SEED:
        return {'':(1,())}
    found={}
    if not maps_and_offers(target)[0]:
        return found
    for t in target:
        if t=='ABC': continue
        predecessor=tuple(row for row in target if row!=t)
        n=set(''.join(predecessor))
        fresh=set(t)-n
        if len(fresh)>1: continue
        source=reverse_count(predecessor)
        if not source: continue
        for p,z in maps_and_offers(predecessor)[1]:
            if not set(p)<set(t): continue
            v,=set(t)-set(p)
            if (('+' if v in fresh else v)!=z or
                (v=='D' and fresh and p!='AC') or (v=='E' and fresh and p!='BC')):
                continue
            for initial,(count,trace) in source.items():
                first = initial or (t if t in ('ACD','BCE') else '')
                old,path=found.get(first,(0,(*trace,p+'>'+t)))
                found[first]=(old+count,path)
    return found


def matched_source_control():
    # Re-enrol the old nine-knot panel before considering its next actual birth.
    law=record.small_full_law(9); menu=record.source_menu(law)
    base=(record.ABC,)
    layer=[record.advance(record.Trace(base,'',None,None,None,()),o) for o in menu(base)]
    for _ in range(2,9):
        layer=[record.advance(w,o) for w in layer for o in menu(w.rows)]
    groups=defaultdict(list)
    for w in layer:
        if record.complete(w):
            groups[record.anchored(w.rows,w.d,w.e)].append(w)
    stats=Counter()
    originals=Counter()
    equiv=None
    for states in groups.values():
        names=tuple(record.trace_card(states[0])['roster'])
        orders=sorted({s.first for s in states})
        (p,z),=maps_and_offers(names)[1]
        owners, degree=index(names)
        assert z=='+' and sorted(degree[v] for v in p)==[1,2]
        u,=(v for v in p if degree[v]==1)
        paying_row,=owners[frozenset(p)];w,=set(paying_row)-set(p)
        new=tuple(sorted((*names,''.join(sorted(p+'K')))))
        (q,zz),=maps_and_offers(new)[1]
        prescribed=''.join(sorted(u+w))
        assert q==prescribed and zz=='+' and 'K' not in q
        stats['rosters']+=1
        stats['next_payer_identified_from_first_payer_and_its_old_knot']+=1
        if len(orders)==2:
            stats['no_protected_core_order']+=1
            if equiv is None:
                equiv={'nine_knots':names,'both_source_orders':orders,'first_payer':p,
                       'its_old_knot':paying_row,'second_payer':q,'second_payer_uses_initial_fresh_name':False}
        if p in ('AD','BE'):
            originals[p]+=1
            assert len(orders)==1
    return {'checks':stats,'nine_knot_sources_offering_target_payers':originals,'equal_size_unprotected_example':equiv}


def main():
    primary=json.loads((HERE/'result.json').read_text())
    checked=[]
    for level in primary['levels']:
        for state in level['states']:
            for back in (False,True):
                rows=tuple(state['roster'])
                if back:
                    rows=tuple(sorted(''.join(sorted(t.translate(str.maketrans('ABDE','BAED')))) for t in rows))
                m,offers=maps_and_offers(rows)
                assert m>0 and diameter(rows)<10
                counts=reverse_count(rows)
                wanted=state['opposite_counts_from_ABC'] if back else state['counts_from_ABC']
                assert {k:v[0] for k,v in counts.items()}==wanted
                paid=[(a['opposite_mark_payer'],a['opposite_mark_third']) if back else (a['payer'],a['third'])
                      for a in state['positive_menu_compared_to_mirror']]
                assert set(paid)==set(offers)
                checked.append({'written':len(rows),'mirror':back,'diameter':diameter(rows),'reference_isomorphisms':m,
                                'donor_positive_offers':offers,'reverse_deletion_count':{k:v[0] for k,v in counts.items()}})
    neutral={}
    for p,q in [('BE','CE'),('AD','CD')]:
        row=''.join(sorted(p+'K'))
        after=tuple(sorted((*COREROWS,row)))
        actual=maps_and_offers(after)[1]
        assert (q,'+') in actual and ('AB','+') in actual
        neutral[p]={'rows':after,'menu':actual,'CE_CD_both_singly_held':all(len(index(after)[0][frozenset(t)])==1 for t in ('CE','CD'))}
    earlier=tuple(sorted(('ABC','ACD','ABF','BFG','BCE')))
    first=tuple(sorted((*earlier,'BEH')))
    five_control={'five_source_menu':maps_and_offers(earlier)[1],
                  'five_counts':{k:v[0] for k,v in reverse_count(earlier).items()},
                  'six_after_read_counts':{k:v[0] for k,v in reverse_count(first).items()}}
    assert five_control['five_counts']=={'ACD':3} and five_control['six_after_read_counts']=={'ACD':4,'BCE':2}
    result={'independent_reached_mirror_states':checked, 'mark_erased_first_read_only':neutral,
            'previous_five_knot_first_read_erasure':five_control,
            'previous_nine_class_control':matched_source_control(),'archive_check':'full donor role-preserving row maps with physical menus',
            'subset_states_examined_by_last_row_recursion':reverse_count.cache_info().currsize}
    (HERE/'checks.json').write_text(json.dumps(result,indent=1)+'\n')
    print(checked)
    print(result['previous_nine_class_control'])


if __name__=='__main__':
    t=perf_counter();main();print('seconds',round(perf_counter()-t,4))
