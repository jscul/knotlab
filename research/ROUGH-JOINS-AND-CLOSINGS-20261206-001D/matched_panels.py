"""Same original names on different complete lowers, with literal cause identities checked separately."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from gzip import compress, decompress
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
A = 'SIXTEEN-CAUSES-20261206-001A'
FAMILY = A+'-E001_sixteen_roles'
ARCHIVE = ROOT/'artifacts'/A/FAMILY
SOURCE_CODE = ROOT/'experiments'/A/FAMILY
TAPES = HERE.parent/'ROUGH-WEAVE-20261206-001A'/'samples'
sys.path.insert(0,str(SOURCE_CODE))
from original_projection import OriginalScreen, Limits, mask, names, literal
import audit_scan
sys.path.insert(0,str(HERE.parent/'ROUGH-WEAVE-20261206-001M'))
from balls import Roster
from logical import clipped_bonds


def read(path):
    raw=path.read_bytes()
    return json.loads(decompress(raw) if path.suffix=='.gz' else raw)


def digest(data):
    return sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest()


def save(path,data):
    raw=json.dumps(data,separators=(',',':'),allow_nan=False).encode()+b'\n'
    path.parent.mkdir(exist_ok=True,parents=True)
    payload=compress(raw,compresslevel=6,mtime=0) if path.suffix=='.gz' else raw
    tmp=path.with_name(path.name+'.partial');tmp.write_bytes(payload);tmp.replace(path)
    return sha256(payload).hexdigest()


def enrolled():
    manifest=read(ARCHIVE/'audit.json')
    for key in ('scan','enrollment'):
        assert sha256((ARCHIVE/(key+'.json.gz')).read_bytes()).hexdigest()==manifest[key+'_sha256']
    enroll=read(ARCHIVE/'enrollment.json.gz');scan=read(ARCHIVE/'scan.json.gz')
    assert scan['counts']['sixteen_distinct_and_one_measured_shared']==53529
    assert len(scan['original_projections'])==52095
    assert enroll['source']['physical_name_for_original_index']==[v for v in range(81) if v!=18]
    return enroll,scan


def first_eighty(name):
    raw=(TAPES/f'seed_{name:02d}.json.gz').read_bytes()
    binding=read(TAPES/'index.json')[name]
    assert sha256(raw).hexdigest()==binding['compressed_sha256']
    data=json.loads(decompress(raw));assert digest(data['knots'])==binding['knots_sha256']
    n=set()
    for number,t in enumerate(data['knots'],1):
        n.update(t)
        if len(n)==80:
            assert n==set(range(80));base=tuple(map(tuple,data['knots'][:number]))
            return base,{'seed':name,'row_prefix_length':number,'prefix_sha256':digest(base),'tape_sha256':binding['knots_sha256']}
    raise AssertionError('80-name prefix is missing')


def index_masks(axes):
    N=len(axes);buffers=[bytearray((N+7)//8) for _ in range(80)]
    for i,group in enumerate(axes):
        byte,sub=divmod(i,8)
        for v in group:buffers[v][byte] |= 1 << sub
    return tuple(int.from_bytes(by,'little') for by in buffers)


def small_bits(integer):
    # Converting dense integers to bytes avoids quadratic iteration by bit length.
    for off,byte in enumerate(integer.to_bytes((integer.bit_length()+7)//8,'little')):
        while byte:
            bit=byte & -byte
            yield 8*off+bit.bit_length()-1
            byte-=bit


class Grading:
    def __init__(self,base,axes,index,*,large_limits=False):
        self.base=base;self.axes=axes;self.index=index
        self.remaining=(1<<len(axes))-1
        self.bank=[];self.status=[-1]*len(axes)
        self.oracle=OriginalScreen(base,Limits(exact_words=1<<24 if large_limits else 4096))

    def containing(self,vs):
        found=self.remaining
        for v in vs:found &= self.index[v]
        return found

    def register(self,entry,found):
        assert found and found & ~self.remaining==0
        idx=len(self.bank);self.bank.append(entry)
        self.remaining ^= found
        for j in small_bits(found):self.status[j]=idx

    def missing(self,kind,pins,details,found):
        for polarity in (0,1):
            assert not self.oracle.referee.solve(assumptions=[literal(v,b^polarity) for v,b in pins])
        self.register({'status':'missing','cause':kind,'pins':pins,**details},found)

    def grade(self,rough=True):
        byname=defaultdict(list)
        for i,t in enumerate(self.base):
            for h in t:byname[h].append((i,tuple(k for k in t if k!=h)))
            included=self.containing(t)
            if included:self.missing('contained_original_knot',[(v,0) for v in t],{'lower_indices':[i]},included)
        for h,laws in sorted(byname.items()):
            for (i,a),(j,b) in combinations(laws,2):
                if set(a)&set(b):continue
                included=self.containing((*a,*b))&~self.index[h]
                if included:
                    self.missing('opposite_demands_on_hidden_original',[(v,0) for v in a]+[(v,1) for v in b],
                                 {'lower_indices':[i,j],'hidden':h},included)
        if rough:
            roster=Roster(self.base)
            supports=set()
            for v in range(len(roster.graph)):
                supports.update(clipped_bonds(roster,v)['four_supports'])
            for four in sorted(supports):
                included=self.containing(four)
                if not included:continue
                for rest in product((0,1),repeat=3):
                    pins=list(zip(four,(0,*rest)))
                    if not self.oracle.finder.solve(assumptions=[literal(v,b) for v,b in pins]):break
                else:raise AssertionError('Unverified four-name bond')
                self.missing('other_implied_original_loss',pins,{'method':'six-step four-name bond'},included)
        while self.remaining:
            i=(self.remaining & -self.remaining).bit_length()-1
            axes=self.axes[i];r=self.oracle.check(mask(axes))
            if r['status']=='missing':
                pins=r['forbidden_pins'];vertices=[v for v,_ in pins]
                self.missing(r['cause'],pins,{'method':r.get('method','other')},self.containing(vertices))
            else:
                assert r['status'] in ('full','unresolved')
                self.register({k:v for k,v in r.items() if k!='axes'},1<<i)
        assert min(self.status)>=0
        self.oracle.finder.delete();self.oracle.referee.delete()
        return {'certificate_for_each_distinct_archive_panel':self.status,'certificate_bank':self.bank}


@dataclass(frozen=True)
class Side:
    key:tuple
    obs:int
    ones:int
    causes:tuple
    publics:tuple
    payers:tuple
    a_pins:tuple


def side(row,base):
    proof=row['proof'];pins=proof['signed_original_pins'];old=[];payer=[];public=[];ap=[]
    for part in proof['parents']:
        if part['family']=='A':
            v=part['replaced_original'];ap.append((v,1-dict(part['old_original_pins'])[v]))
        for leaf in part['first_joins']:
            public.append(tuple(leaf['public']))
            for feed in leaf['feeds']:
                old.append(tuple(base[feed['lower_index']]))
                payer.append(tuple(sorted((feed['measured'],feed['hidden']))))
    assert len(set(old))==8
    return Side(tuple(proof['physical_variant_indices']),mask(v for v,_ in pins),mask(v for v,b in pins if b),
                tuple(old),tuple(public),tuple(payer),tuple(ap))


def count_roles(base,sides):
    present=set(base);held=set(p for t in base for p in combinations(t,2))
    return {k:(sum(t in present for t in v.causes),sum(t in held for t in v.publics),sum(t in held for t in v.payers)) for k,v in sides.items()}


def transported(base,scan,sides,markers,graded):
    from pysat.solvers import Minisat22
    ps=graded['certificate_for_each_distinct_archive_panel'];db=graded['certificate_bank']
    hist=Counter();pubhist=Counter();payhist=Counter();eligible=Counter();root=Counter();byblock=defaultdict(Counter)
    states=[];masks={}
    def allowed(solver,one,zero):
        if one&zero:return False
        k=(one,zero)
        if k not in masks:masks[k]=solver.solve(assumptions=[*[v+1 for v in names(one)],*[-v-1 for v in names(zero)]])
        return masks[k]
    with Minisat22(bootstrap_with=[[sign*(n+1) for n in t] for t in base for sign in (1,-1)]) as solver:
        for row in scan['eligible_pairs']:
            rank,block,a,b,shared,index=row[:6];a=sides[tuple(a)];b=sides[tuple(b)]
            ma,mb=markers[a.key],markers[b.key]
            c,p,q=(x+y for x,y in zip(ma,mb));hist[c]+=1;pubhist[p]+=1;payhist[q]+=1
            cls=db[ps[index]];label=cls.get('cause',cls['status']);root[label]+=1;byblock[block][label]+=1
            if c==16 and p==8 and q==16:eligible[label]+=1
            overlap=a.obs & b.obs;assert overlap==1<<shared
            flipped=bool((a.ones^b.ones)&overlap);ones=a.ones | (b.ones ^ (b.obs if flipped else 0));zero=(a.obs|b.obs)^ones
            nom=allowed(solver, ones, zero)
            olda=False
            if nom:
                new_one,new_zero=ones,zero
                for signed_pins,rev in ((a.a_pins,False),(b.a_pins,flipped)):
                    for x,y in signed_pins:
                        if y^rev:new_one |= 1<<x
                        else:new_zero |= 1<<x
                olda=allowed(solver,new_one,new_zero)
            states.append(int(nom)+2*int(olda))
    assert len(states)==sum(hist.values())==sum(root.values())==53529
    return {'literal_source_cut_count_histogram':dict(sorted(hist.items())), 'public_occurrences_held_of_eight':dict(sorted(pubhist.items())),
            'feeder_pair_occurrences_held_of_sixteen':dict(sorted(payhist.items())),
            'physical_cut_and_pair_present_counts':dict(eligible), 'fixed_label_counts':dict(root),
            'fixed_label_counts_by_block':{b:dict(v) for b,v in byblock.items()},
            'nominated_condition_bits_in_archived_eligible_order':states,
            'nominated_bare_lower_available':sum(v&1 for v in states),'with_earlier_A_pins_available':sum(bool(v&2) for v in states),
            'role_eight_cuts_all_present':sum(c==8 for c,_,_ in markers.values()),'native_gate_input_if_any':[
                [list(k),list(v)] for k,v in markers.items() if v==(8,4,8)]}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--seed',type=int,action='append');args=parser.parse_args()
    enroll,scan=enrolled();base=enroll['base'];axes=tuple(tuple(x['axes']) for x in scan['original_projections']);index=index_masks(axes)
    sides={s.key:s for r in (*enroll['old_roles'],*enroll['new_roles']) if (s:=side(r,base))}
    assert len(sides)==2401
    for tid in (args.seed or range(16)):
        start=perf_counter();patch,binding=first_eighty(tid);markers=count_roles(patch,sides)
        result=Grading(patch,axes,index).grade();result.update(transported(patch,scan,sides,markers,result));result.update(binding)
        result['physical_eligible_fraction_definition']='requires actual causes, payers and independently rebuilt signed ancestry; an empty domain has undefined fraction'
        result['seconds']=round(perf_counter()-start,5)
        path=HERE/'literal'/f'tape_{tid:02d}.json.gz';save(path,result)
        print(tid, result['seconds'],result['fixed_label_counts'],result['role_eight_cuts_all_present'],flush=True)


if __name__=='__main__':main()
