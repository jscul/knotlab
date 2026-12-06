"""Price and replay maximal original (3,3) matchings in the four actual native rosters."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
import argparse
import gzip
import json
import math
import sys

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parents[1]
PREV=RESEARCH/'G1-MARK-AND-PAYER-20261206-001A'
sys.path.insert(0,str(PREV))
import exception as rules
import grow

SOURCE=PREV/'controls.json.gz'


def sources():
    data=rules.read(SOURCE)
    for case in data['old_endpoints']:
        base=tuple(sorted([*(tuple(t) for t in case['common_knots']),*(tuple(m['written_knot']) for m in case['history'])]))
        assert rules.row_hash(base)==case['rows_sha256']
        yield case,base


def components(edges):
    graph=defaultdict(set)
    for a,b in edges:
        graph[a].add(b);graph[b].add(a)
    assert all(len(nb)<=2 for nb in graph.values())
    seen=set(); ordered=[]
    for seed in sorted(graph):
        if seed in seen:
            continue
        group=[seed];seen.add(seed)
        for v in group:
            for w in graph[v]-seen:
                group.append(w);seen.add(w)
        ends=[v for v in group if len(graph[v])==1]
        cycle=not ends;root=min(ends or group);path=[root]
        previous=None;now=root
        while True:
            next_vertices=sorted(graph[now]-{previous})
            if not next_vertices:
                break
            other=next_vertices[0];path.append(other)
            if other==root:
                break
            previous,now=now,other
        assert len(set(path))==len(group)
        ordered.append((cycle,tuple(tuple(sorted(q)) for q in zip(path,path[1:]))))
    return ordered


def component_matchings(cycle,edges):
    m=len(edges)
    def tails(indices):
        gap=m+indices[0]-indices[-1]
        if (cycle and gap in (2,3)) or (not cycle and indices[-1]>=m-2):
            yield tuple(edges[i] for i in indices)
        for i in (indices[-1]+2,indices[-1]+3):
            if i<m:
                yield from tails((*indices,i))
    for i in range(min(m,3 if cycle else 2)):
        yield from tails((i,))


def matching_family(B,D):
    chunks=components(D)
    local=[list(component_matchings(cycle,edges)) for cycle,edges in chunks]
    tuples=[tuple(sorted(p for selected in cross for p in selected)) for cross in product(*local)]
    tuples.sort(key=lambda a:(len(a),a))
    assert len(set(tuples))==len(tuples)
    return chunks,tuples


def receipt(a):
    return (a.payer,a.third,a.knot)


def read_menu(board,law):
    offers,counts,_=law.menu(board)
    # The gate is independent of matching, the archive, and an address drawing.
    if grow.canonicalize.cache_info().currsize>9000:
        grow.canonicalize.cache_clear()
    return offers,counts


def replay_word(base,word,law):
    rows=base;states=[];early=None
    for i,p in enumerate(word):
        board=rules.Roster(rows);opts,counts=read_menu(board,law)
        if early is None and any(a.source!=rules.EXCEPTION for a in opts):
            a=next(a for a in opts if a.source!=rules.EXCEPTION)
            nxt=rules.Roster(board.child(a.knot));early={'after_exception_payments':i,'prefix':word[:i],
                'donor_payment':receipt(a),'donor_source':a.source,'full_menu_before':[(x.payer,x.third) for x in opts],
                'new_gate':rules.gate(nxt),'new_rows_sha256':rules.row_hash(nxt.rows)}
        a,=[a for a in opts if a.payer==p]
        assert a.source==rules.EXCEPTION and a.third==rules.FRESH and board.legality(p,a.knot) is None
        rows=board.child(a.knot);gate=rules.gate(rules.Roster(rows));assert gate['whole_gate_passes']
        states.append({'before':board.m,'payer':p,'third':a.third,'write':a.knot,'full_menu_count':len(opts),
            'exception_count':counts['added_three_three'],'row_sha256':rules.row_hash(rows),'whole_gate':gate})
    return rows,states,early


def first_probes():
    law=rules.Law()
    for case,base in sources():
        b=rules.Roster(base);D=tuple(sorted(p for p in b.boundary if rules.is_exception(b,p)))
        chunks,family=matching_family(b,D);m=len(family[0]);depth=0
        for matching in family:
            rows,ev,donor=replay_word(base,matching,law);last=rules.Roster(rows);opts,counts=read_menu(last,law);depth+=1
            if not opts:
                print('START',len(base),rules.row_hash(base)[:8], 'after',len(matching),'writes',len(rows),'names',last.n,'tested',depth,
                      'word',matching,'final_sha256',rules.row_hash(rows),'counts',counts,flush=True);break
            if depth>=4:print('first four retained donors',len(base),len(matching),flush=True);break


def ratio(n):
    return [str(n.numerator),str(n.denominator)]


def slot_counts(board,law):
    options,summary=read_menu(board,law)
    return options,summary,len({x.knot for x in options})


def prefix_path(common_record,branch,law):
    from fractions import Fraction
    rows=(rules.SEED,);records=[]
    paid_mass=Fraction(1);native_rows=Fraction(1);uniform_rows=Fraction(1)
    for archived in [*common_record,*branch]:
        b=rules.Roster(rows);actions,counts,nrows=slot_counts(b,law)
        chosen,=[a for a in actions if a.payer==tuple(archived['payer']) and a.knot==tuple(archived['written_knot'])]
        assert chosen.source!=rules.EXCEPTION
        multiplicity=sum(a.knot==chosen.knot for a in actions)
        rows=b.child(chosen.knot);g=rules.gate(rules.Roster(rows));assert g['whole_gate_passes']
        assert rules.row_hash(rows)==archived['sha256']
        counts_before=(len(actions),nrows,multiplicity)
        paid_mass/=len(actions);native_rows*=Fraction(multiplicity,len(actions));uniform_rows/=nrows
        records.append({'before':b.m,'payer':chosen.payer,'third':chosen.third,'write':chosen.knot,
            'menu_size':len(actions),'distinct_writes':nrows,'paying_sites_for_this_write':multiplicity,
            'next_sha256':archived['sha256']})
    return rows,records,[paid_mass,native_rows,uniform_rows]


class Prefixes:
    def __init__(self,base,law):
        self.base=base;self.law=law;self.n=rules.Roster(base).n;self.values={};self.earliest=None

    def rows(self,ms):
        return tuple(sorted((*self.base,*( (*p,self.n+i) for i,p in enumerate(ms)))))

    def view(self,ms):
        if ms in self.values:return self.values[ms]
        rows=self.rows(ms);b=rules.Roster(rows);g=rules.gate(b)
        assert g['whole_gate_passes']
        opts,summary,kcount=slot_counts(b,self.law)
        ex=frozenset(o.payer for o in opts if o.source==rules.EXCEPTION)
        donors=[o for o in opts if o.source!=rules.EXCEPTION]
        state={'slots':len(opts),'distinct_writes':kcount,'D':ex,'donors':[(a.payer,a.third) for a in donors],
               'boundary':len(b.boundary),'overlaps':len(g['development_collisions'])}
        self.values[ms]=state
        if donors and (self.earliest is None or len(ms)<len(self.earliest['exception_word'])):
            candidate=donors[0];child=rules.Roster(b.child(candidate.knot));gate=rules.gate(child)
            self.earliest={'exception_word':ms,'donor_payment':receipt(candidate),'donor_source':candidate.source,
                'full_before':[(o.payer,o.third) for o in opts],'child_sha256':rules.row_hash(child.rows),'child_gate':gate}
        return state

    def audit_word(self,word):
        from fractions import Fraction
        base=self.base;masses=[Fraction(1),Fraction(1),Fraction(1)];history=[]
        for i,p in enumerate(word):
            prefix=word[:i];v=self.view(prefix)
            assert p in v['D']
            rows=self.rows(prefix);b=rules.Roster(rows);act=rules.new_offer(b,p)
            assert act.source==rules.EXCEPTION and b.child(act.knot)==self.rows(word[:i+1]);assert act.third==rules.FRESH
            # This fresh name occurs at exactly this pair's row, even if other old-third rows elsewhere have two payers.
            masses[0]/=v['slots'];masses[1]/=v['slots'];masses[2]/=v['distinct_writes']
            history.append({'before':b.m,'payer':p,'third':rules.FRESH,'write':act.knot,'menu_size':v['slots'],
                'distinct_writes':v['distinct_writes'],'paying_sites_for_this_write':1,
                'next_sha256':rules.row_hash(b.child(act.knot))})
        final=self.view(word)
        return masses,history,final


def pure_exact_small(words,prefix,terminal):
    from fractions import Fraction
    allsets={()}
    for m in words:
        for j in range(1,len(m)+1):
            allsets.update(combinations(m,j))
    dp={(): (Fraction(1),Fraction(1))}
    for ms in sorted(allsets,key=lambda x:(len(x),x)):
        if not ms:continue
        total=Fraction(0);sens=Fraction(0)
        for i,p in enumerate(ms):
            parent=ms[:i]+ms[i+1:];info=prefix.view(parent)
            assert p in info['D']
            a,b=dp[parent];total+=a/info['slots'];sens+=b/info['distinct_writes']
        dp[ms]=(total,sens)
    result={}
    for size in sorted({len(m) for m in words}):
        sums=[Fraction(0),Fraction(0)]
        count=0
        for m in words:
            if len(m)==size and terminal[m]:
                count+=math.factorial(size)
                for i in range(2):sums[i]+=dp[m][i]
        result[size]={'paid_orders_count':count,'actual_paid_action_mass':ratio(sums[0]),'distinct_written_knot_mass':ratio(sums[1])}
    return len(allsets),result


def report(source_name,case,base,common_arch,law):
    from fractions import Fraction
    arrived,trace,masses=prefix_path(common_arch,case['history'],law)
    assert arrived==base and rules.row_hash(arrived)==case['rows_sha256']
    b=rules.Roster(base);D=tuple(sorted(p for p in b.boundary if rules.is_exception(b,p)))
    assert D==tuple(sorted(tuple(k['payer']) for k in case['exception_children']))
    components,family=matching_family(b,D);m=len(family[0]);suites=family if len(base)==78 else [w for w in family if len(w)==m]
    prefix=Prefixes(base,law);signatures=[];terminal={};observations=Counter();first=None
    subgroup=defaultdict(lambda:[Fraction(0),Fraction(0)])
    for w in suites:
        assert len({v for p in w for v in p})==2*len(w)
        cover=set(v for p in w for v in p)
        assert all(cover.intersection(p) for p in D)
        ms,steps,state=prefix.audit_word(w)
        assert not state['D']
        terminal[w]=state['slots']==0
        observations[len(w),state['slots'],state['overlaps']]+=1
        signatures.append({'native_pairs':w,'donor_slots':state['donors'],'terminal':terminal[w],
                          'sha256':rules.row_hash(prefix.rows(w)),'paid_lex_path_probability':ratio(ms[0]),
                          'written_lex_path_probability':ratio(ms[2])})
        if terminal[w]:
            subgroup[len(w)][0]+=ms[0];subgroup[len(w)][1]+=ms[2]
            if first is None:
                full=prefix.rows(w);fb=rules.Roster(full);available,sc,reads=law.menu(fb,details=True)
                assert not available and len(reads)==len(fb.boundary)
                first={'chronological_from_ABC':[ *trace,*steps],'matching':w,'terminal_full_roster':full,
                    'full_terminal_gate':rules.gate(fb),'every_terminal_payer':reads,
                    'full_terminal_menu_counts':sc,'whole_roster_sha256':rules.row_hash(full),
                    'conditional_path_paid':ratio(ms[0]),'unconditional_path_paid':ratio(ms[0]*masses[0]),
                    'conditional_path_uniform_writes':ratio(ms[2]),'unconditional_path_uniform_writes':ratio(ms[2]*masses[2]),
                    'unconditional_same_roster_path_under_paid_weighting':ratio(ms[1]*masses[1])}
    assert first is not None and len(first['matching'])==m
    all_small=(None,None) if len(base)>78 else pure_exact_small(suites,prefix,terminal)
    return {'source':source_name,'archived_rows_sha256':rules.row_hash(base),'archived_knots':len(base),'archived_names':b.n,
        'D':D,'connected_components':components,'maximal_sets_by_size':dict(sorted(Counter(map(len,family)).items())),
        'min_matching_size':m,'maximal_sets_tested':len(suites),'numbers_by_size_donor_actions_development_collisions':[[*k,count] for k,count in sorted(observations.items())],
        'native_lex_word_mass_lower_bound_by_size':{size:list(map(ratio,v)) for size,v in sorted(subgroup.items())},
        'literal_minimum_witness':first,'all_tested_sets':signatures,'ordered_prefix_states_checked':len(prefix.values),
        'earliest_inherited_offer_on_any_tested_prefix':prefix.earliest,
        'small_all_ordered_subset_states':all_small[0],'small_exact_all_exception_only_terminal_mass_by_size':all_small[1]}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--first',action='store_true');parser.add_argument('--source',choices=['BE78','AD78','top280','right284','all'],default='all');args=parser.parse_args()
    if args.first:return first_probes()
    start=perf_counter();law=rules.Law();prior=rules.read(SOURCE)['source_control'];reports=[]
    for label,(case,base) in zip(('BE78','AD78','top280','right284'),sources(),strict=True):
        if args.source not in (label,'all'):continue
        result=report(label,case,base,prior[:len(case['common_knots'])-1],law); reports.append(result)
        print(label,'tests',result['maximal_sets_tested'],'terminal',sum(v['terminal'] for v in result['all_tested_sets']),
              'sizes',result['numbers_by_size_donor_actions_development_collisions'],'earliest status',None if result['earliest_inherited_offer_on_any_tested_prefix'] is None else len(result['earliest_inherited_offer_on_any_tested_prefix']['exception_word']),flush=True)
    if args.source=='all':
        data={'full_language_sha256':rules.digest(rules.LANGUAGE),'archived_input_sha256':rules.digest(SOURCE),'cases':reports}
        content=(json.dumps(data,separators=(',',':'))+'\n').encode();(HERE/'results.json.gz').write_bytes(gzip.compress(content,mtime=0))
    print('seconds',round(perf_counter()-start,3),flush=True)


if __name__=='__main__':
    main()
