"""Recover all physical ranks from archived inputs and grade the last 652 on complete original states."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PRIOR=ROOT/'research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001/referee'
sys.path.insert(0,str(PRIOR))
from higher import exact_geometry
from matched import Routes, physical, side
from saved_fifths import D, digest, read


def obj(value):
    return sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()


class WholeOriginal:
    def __init__(self, rows, n):
        self.rows=rows;self.n=n
        self.guards=list(range(1+n,1+n+len(rows)))
        self.laws=tuple(sum(1<<v for v in t) for t in rows)
        self.holds=defaultdict(list)
        self.sat=Cadical195()
        for i,t in enumerate(rows):
            for pair in combinations(t,2):self.holds[pair].append(i)
            for s in (-1,1):self.sat.add_clause([-self.guards[i],*(s*(v+1) for v in t)])

    @lru_cache(None)
    def faults(self, code):
        return tuple(i for i,k in enumerate(self.laws) if code&k in (0,k))

    @lru_cache(None)
    def model(self, settings, omitted=None):
        if len(dict(settings))!=len(settings):return None
        fixed=[(v+1)*(2*b-1) for v,b in settings]
        active=self.guards.copy()
        forced=[()]
        if omitted is not None:
            active[omitted]*=-1
            forced=[tuple(k*(v+1) for v in self.rows[omitted]) for k in (-1,1)]
        for ex in forced:
            if not self.sat.solve(assumptions=(*fixed,*active,*ex)):continue
            code=sum(1<<(v-1)for v in self.sat.get_model() if 0<v<=self.n)
            assert self.faults(code)==(() if omitted is None else (omitted,))
            assert all((code>>v)&1==b for v,b in settings)
            return code
        return None

    def pin(self,*pieces):
        return tuple(sorted(set().union(*(set(t) for t in pieces))))


def shift(pins,flip):
    return tuple((v,b^flip) for v,b in pins)


def pairs_missing(board,payers,cuts):
    assert all(board.holds[q] for q in payers)
    return tuple((p,board.holds[p][0])for p in sorted(payers) if len(board.holds[p])==1 and board.holds[p][0] in cuts)


class Signed:
    def __init__(self,bank,geometric):
        self.b=WholeOriginal(tuple(map(tuple,bank['base'])),bank['n'])
        self.sides=[side(q['proof'])for q in bank['roles']]
        self.supply=geometric['fourth_role_spellings']
        self.rows=geometric

    @lru_cache(None)
    def parent(self,index):
        one=self.supply[index];a,b=map(self.sides.__getitem__,one['role_ids']);x=one['shared']
        assert set(a[0])&set(b[0])=={x} and not set(a[1])&set(b[1])
        flip=a[0][x]^b[0][x];board=self.b
        settings=board.pin(a[0].items(),shift(b[0].items(),flip))
        extra=board.pin(settings,a[2],shift(b[2],flip))
        cutset=set(a[1])|set(b[1]);assert sorted(cutset)==one['actual_cut_indices'] and len(cutset)==16
        assert sorted(dict(settings))==one['axes']
        failed=[]
        if flip:failed.append('part_outputs_aligned')
        if board.model(settings) is None:failed.append('signed_original_intact')
        if board.model(extra) is None:failed.append('earlier_A_intact_context')
        cut_failure=[]
        for branch,f in ((a,0),(b,flip)):
            for i,hidden in branch[1].items():
                pins=board.pin(settings,shift(hidden,f))
                if board.model(pins,i) is None:cut_failure.append(i)
        if cut_failure:failed.append('own_sixteen_signed_returns')
        payers=a[3]|b[3]
        if pairs_missing(board,payers,cutset):failed.append('own_retained_original_payers')
        return settings,extra,sorted(cutset),payers,failed

    def joint(self,i,j,x):
        a,more_a,ca,pa,fa=self.parent(i); b,more_b,cb,pb,fb=self.parent(j);w=self.b
        one,two=dict(a),dict(b)
        assert one.keys()&two.keys()=={x} and not set(ca)&set(cb)
        flip=one[x]^two[x]; settings=w.pin(a,shift(b,flip));all_ca=sorted(ca+cb)
        assert len(all_ca)==32
        failures=[]
        if fa or fb:failures.append('one_proposed_fourth_fails_its_own_signed_or_funding_test')
        if flip:failures.append('nominated_fourth_outputs_opposite')
        missing=pairs_missing(w,pa|pb,set(all_ca))
        if missing:failures.append('real_original_payer_lost_in_crossed_cut')
        unambiguous=all(len(dict(v))==len(v) for v in (more_a,more_b))
        extra=w.pin(settings,more_a,shift(more_b,flip)) if unambiguous else ()
        old=w.model(extra) if unambiguous else None
        if not unambiguous:failures.append('earlier_A_context_inconsistent')
        intact=w.model(settings)
        if intact is None:failures.append('nominated_signed_original_absent')
        if old is None and unambiguous:failures.append('combined_earlier_A_context_absent')
        states=[w.model(settings,k) for k in all_ca]
        bad=[k for k,s in zip(all_ca,states,strict=True) if s is None]
        if bad:failures.append('lower_omission_lacks_same_measured_word_violating_only_this_knot')
        out={'fourth_indices':[i,j],'underlying_eight_ids':[self.supply[k]['role_ids'] for k in (i,j)],
             'shared':[x,one[x]],'relative_parent_complement':flip,'original_pins':settings,
             'literal_cuts':all_ca,'failed':failures,'failed_cuts':bad,'retained_payers_missing':missing}
        if not failures:
            assert old is not None and intact is not None
            out['verified_intact_and_A_states']=[hex(intact),hex(old)]
            out['verified_cut_states']=[hex(s) for s in states]
            # Complements reverse every physical signed test and retain exactly the same omitted law.
            for s,c in zip([intact,old,*states],[None,None,*all_ca],strict=True):
                assert w.faults(((1<<w.n)-1)^s)==(() if c is None else (c,))
        return out


def main():
    raw=D/'sources/w100-s00-n640-C-topology.json.gz';top=read(raw)
    src=ROOT/top['original_bank']['file'];assert digest(src)=='99fea1afef03149c5c605eb7335ba119e2b1ab6093f9105e06b756b8ef0226de'
    assert digest(raw)=='7246198002b85d62a73184c4b9918832ace7c38f06d70b45a585e2d8e9f796ff' and digest(src)==top['original_bank']['sha256']
    bank=read(src);base=tuple(map(tuple,bank['base']));color,_=physical(base);geo=Routes(base,color)
    assert obj(base)==bank['base_sha256']==top['base_sha256']
    audit=Signed(bank,top);ax=[set(s[0])for s in audit.sides];cu=[set(s[1])for s in audit.sides]
    counts,fs=exact_geometry(ax,cu,geo,30000)
    assert counts==Counter(top['fourth_geometry']) and len(fs)==22876
    fs.sort(key=lambda x:(x[2],x[3]))
    scopes=[];cuts=[]
    for (group,x,a,b),bound in zip(fs,top['fourth_role_spellings'],strict=True):
        assert (group,x,[a,b])==(bound['route_priority'],bound['shared'],bound['role_ids'])
        s=ax[a]|ax[b];k=cu[a]|cu[b]
        assert sorted(s)==bound['axes'] and sorted(k)==bound['actual_cut_indices']
        scopes.append(s);cuts.append(k)
    tf,full=exact_geometry(scopes,cuts,geo,4748)
    assert tf==Counter(top['fifth_geometry']) and not top['known_fourth_role_ids']
    assert len(full)==len(set(full))==4748
    prefix=top['fifth_signed']
    assert len(prefix)==4096
    assert full[:4096]==[(p['pairing_order_group'],p['shared'][0],*p['fourth_indices']) for p in prefix]
    lo=full[4096:];assert len(lo)==652
    rows=[];statistics=Counter()
    for pos,(kind,x,i,j) in enumerate(lo,4097):
        row=audit.joint(i,j,x);row.update(position=pos,pairing_order_group=kind);rows.append(row)
        statistics.update(row['failed'] if row['failed'] else ['admitted'])
    summary={'old_640_role_bank_sha256':digest(src),'old_4096_topology_sha256':digest(raw),
             'distinct_old_eight_roles':len(ax),'distinct_prospective_fourth_roles':len(fs),
             'all_ordered_physical_pairs':len(full),'physical_prefix_sha256':obj(full[:4096]),'physical_tail_sha256':obj(lo),
             'first_and_last_prefix':[full[0],full[4095]], 'first_and_last_tail':[lo[0],lo[-1]],
             'overlap_of_two_physical_pair_ranges':len(set(full[:4096])&set(lo)),
             'distinct_parents_in_tail':audit.parent.cache_info().currsize,'fresh_original_feasibility_checks':audit.b.model.cache_info().currsize,
             'signed_original_grades_including_overlapping_refusals':dict(statistics),
             'all_admitted_chronological_ranks':[r['position']for r in rows if not r['failed']],
             'distinct_qualified_eight_roles':sorted({a for r in rows if not r['failed'] for e in r['underlying_eight_ids'] for a in e})}
    audit.b.sat.delete()
    return summary,rows

if __name__=='__main__':
    result,rows=main()
    (HERE/'signed.json.gz').write_bytes(gzip.compress((json.dumps(rows,separators=(',',':'))+'\n').encode(),mtime=0))
    print(json.dumps(result,indent=2))
