"""Independently replay signed raw states and both child-specific returns on each saved parent."""

from collections import Counter
from functools import lru_cache
from unittest.mock import patch

from pysat.solvers import Minisat22
import donors as d
import records as archive
from other_part import stricter


def check_raw(n,base,tape,axes,raw):
    before=base+d.laws(tape[:-1]);after=base+d.laws(tape)
    original_mask=(1<<n)-1
    def valid(roster,word,model):
        state=int(model,16)
        assert d.prior.faithful.realizes(roster,state) and d.menus.signed_word(state,axes)==word
        return state
    with Minisat22(bootstrap_with=d.reads.cnf(after)) as solver:
        for row in raw['signs']:
            w=row['word']
            s=valid(before,w,row['before'])
            assert not solver.solve(assumptions=d.reads.units(axes,w))
            alt=valid(after,row['sibling_word'],row['after_sibling'])
            assert (s & original_mask)==(alt & original_mask)==int(row['original'],16)
            for label,(lower,birth) in raw['interventions'].items():
                gone=base[lower] if lower is not None else d.menus.law(tape[birth-1])
                roster=tuple(r for r in after if r!=gone)
                c=row['cuts'][label];state=valid(roster,w,c['crossed'])
                assert not d.prior.faithful.realizes((gone,),state)
                if birth is not None:
                    assert (state & original_mask)==int(c['same_original'],16)
                    with Minisat22(bootstrap_with=d.reads.cnf(before)) as old:
                        assert old.solve(assumptions=d.reads.units(axes,w)+d.reads.fixed_original(n,state&original_mask))


def main():
    sources,allcases=d.manifest()
    rows=[]
    @lru_cache(None)
    def two(n,br):
        raw=stricter(sources[n].base,n,br)
        if raw:check_raw(n,sources[n].base,br.moves,br.axes,raw)
        return bool(raw)
    for group in ('cases','alternate','transported'):
        tallies=Counter()
        for path in archive.paths(group):
            x=archive.read(path);c=x['case'];source=sources[c['n']];n=c['n']
            phase=x.get('highest_fully_paid_depth',x.get('paid_depth',0))
            raw2=None;raw3=None
            if group=='cases':
                if phase>=1:
                    b=x['best']['1']['actual']; child=d.prior.branch(b['role'])
                    check_raw(n,source.base,child.moves,child.axes,b['raw'])
                if phase>=2:raw2=x['best']['2']; keys=('isolated','actual')
                if phase>=3:raw3=x['best']['3']
            elif group=='alternate' and x['status']=='alternate_paid_depth_two':
                phase=2;raw2={'actual':x['paid_top']};keys=('actual',)
            elif group=='transported':
                if phase>=2:raw2=x['parents'];keys=('alone','actual')
                if phase>=3:raw3=x['top']
            if raw2 is not None:
                for key in keys:
                    current=raw2[key];br=d.prior.branch(current['role'])
                    check_raw(n,source.base,br.moves,br.axes,current['raw'])
                strict=all(two(n,d.prior.branch(raw2[k]['role'])) for k in keys)
            else:strict=None
            if raw3 is not None:
                p=raw3['proposal'];tape=d.prior.moves(p['tape'])
                check_raw(n,source.base,tape,p['axes'],raw3['raw'])
                assert len(set(raw3['raw']['interventions']))==11
                assert raw3['paid']['comparisons']==90
                cut=raw3['raw']['interventions'][f"birth_{c['age']}"]
                assert cut==[None,c['age']]
                rootlower=[a for a,_ in raw3['raw']['interventions'].values() if a is not None]
                assert len(rootlower)==len(set(rootlower))==8
                shared=sorted(set(p['parents'][0]['axes'][:-1])&set(p['parents'][1]['axes'][:-1]))
            else:shared=None
            rows.append({'n':n,'age':c['age'],'third':c['third'],'route':group,'depth':phase,
                         'strict_own_parent_and_unaffected_sibling_at_two':strict,'shared_139_top_inputs':shared})
            tallies[phase,strict]+=1
        print(group,dict(tallies),flush=True)
    d.dump(d.HERE/'checks.json.gz',rows)


if __name__=='__main__':
    with patch.object(d.reads,'exact_table',d.prior.wide_reading.exact_table):main()
