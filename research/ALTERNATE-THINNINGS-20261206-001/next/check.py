"""Necessary tests across all removal orders, with literal two-sign certificates."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import sys
import time

from pysat.solvers import Glucose4

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SCOPE=HERE.parent.name
FAMILY=next((ROOT/'experiments'/(SCOPE+'A')).glob('*-E001_*'))
sys.path.insert(0,str(FAMILY))
from frames import prior_frame
from thinner import input_upper


class Oracle:
    """Each omitted raw knot is disabled, with all other raw knots retained."""
    def __init__(self, raw):
        self.raw=raw
        self.board=Glucose4()
        for idx,row in enumerate(raw,1):
            for sign in (-1,1):
                self.board.add_clause([-(110+idx),*(sign*(x+1) for x in row)])
        for i in range(27):
            for a,b in combinations([3*i+1,3*i+2,3*i+3],2):
                self.board.add_clause([-a,-b,82+i])
                self.board.add_clause([a,b,-82-i])
        self.selectors={}

    def assumptions(self, omitted):
        if omitted not in self.selectors:
            self.selectors[omitted]=[(110+j)*(-1 if j in omitted else 1)
                                     for j in range(1,len(self.raw)+1)]
        return self.selectors[omitted]

    def model(self, omitted, pins=(), coarse=()):
        fixed=[(x+1)*(1 if b else -1) for x,b in pins]
        fixed.extend((82+x)*(1 if b else -1) for x,b in coarse)
        if not self.board.solve(assumptions=self.assumptions(omitted)+fixed):
            return None
        state=sum(1<<(x-1) for x in self.board.get_model() if 0<x<=81)
        for flip in (0,1):
            signed=state^(((1<<81)-1) if flip else 0)
            bit=lambda n:(signed>>n)&1
            assert all(idx in omitted or len({bit(x) for x in row})==2
                       for idx,row in enumerate(self.raw,1))
            assert all(bit(x)==b^flip for x,b in pins)
            assert all((sum(bit(x) for x in range(3*n,3*n+3))>=2)==(b^flip)
                       for n,b in coarse)
        return hex(state)

    def first_released(self, omitted, upper):
        for i, row in enumerate(upper):
            word=self.model(omitted,coarse=[(x,0) for x in row])
            if word is not None:
                return dict(previous_knot_index=i,coarse_names=row,physical_state_hex=word)
        return None


def written_inside(raw, measured):
    return frozenset(i for i,row in enumerate(raw,1) if measured.issuperset(row))


def run(count):
    frame=prior_frame()
    raw,upper=frame.raw,input_upper(frame)
    board=Oracle(raw)
    raw_block={k for k in range(1,len(raw)+1)}
    all_drop=frozenset(raw_block)
    control_lost=board.first_released(all_drop,upper)
    assert control_lost and board.first_released(frozenset(),upper) is None
    control_axes=frame.residual[0].left.measured
    control_omit=written_inside(raw, control_axes)
    # Every witnessed individual eight-cause projection was full on this actual legal subset.
    assert not (set(frame.thinned_index_to_raw_position) & control_omit)
    assert board.first_released(control_omit,upper) is None
    data=[];counts=Counter()
    start=time.monotonic()
    for c in frame.residual[:count]:
        measured=frozenset(c.physical_axes)
        omitted=written_inside(raw,measured)
        keep=raw_block-omitted
        cuts=frozenset(c.required_raw_positions)
        assert cuts<=keep
        coarse=board.first_released(omitted,upper)
        first_force=first_donor=None
        for side,role in enumerate((c.left,c.right)):
            for parent in role.past_parents:
                for leaf in parent.leaves:
                    for f in leaf.feeds:
                        wrong=tuple(leaf.signed_public)+((f.measured,1),(f.hidden,0))
                        if first_force is None:
                            state=board.model(omitted,pins=wrong)
                            if state is not None:
                                first_force=dict(side=side,pins=wrong,physical_state_hex=state)
                        if first_donor is None:
                            donors=[i for i,row in enumerate(raw,1) if set(f.payer)<=set(row) and i in keep]
                            if not donors or (len(donors)==1 and donors[0] in cuts):
                                first_donor=dict(side=side,held_pair=f.payer,
                                                 after_deleting=donors[0] if donors else None)
        mask=(coarse is not None,first_force is not None,first_donor is not None)
        counts['physical_pairs']+=1
        for i,k in enumerate(('coarse_binding_released','required_premise_force_released','source_payer_disappeared')):
            counts[k]+=mask[i]
        counts['at_least_one']+=any(mask)
        data.append(dict(eligible_rank=c.structural_rank,removed_direct_rows=sorted(omitted),
                         coarse=coarse,source_force=first_force,donor=first_donor))
    duration=time.monotonic()-start
    board.board.delete()
    return dict(scope=SCOPE,history_sha256=frame.raw_hash,raw_count=len(raw),upper_count=len(upper),
                elapsed_seconds=duration,rows=data,counts=dict(counts),controls=dict(
                    all_rows_bind=True,empty_releases=control_lost,individual_actual_open_axes=sorted(control_axes),
                    removed_for_individual=sorted(control_omit),individual_largest_still_binds=True))


if __name__=='__main__':
    p=ArgumentParser();p.add_argument('--count',required=True,type=int);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();assert 0<args.count<=1414
    result=run(args.count)
    b=json.dumps(result,separators=(',',':')).encode()+b'\n'
    args.output.write_bytes(gzip.compress(b,mtime=0))
    print(result['counts'],round(result['elapsed_seconds'],3),sha256(b).hexdigest())
