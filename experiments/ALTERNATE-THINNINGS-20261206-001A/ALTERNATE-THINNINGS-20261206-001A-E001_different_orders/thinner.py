"""Remove one physically retained knot at a time under the native two gates."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from random import Random
from time import perf_counter
import json
import sys

from pysat.solvers import Cadical195, Glucose3

from frames import ROOT, compact, digest, prior_frame, require


PUBLISHED = ROOT/'research'/'GROWN-LOWER-SUPPLY-20261206-001'/'referee'
sys.path.insert(0,str(PUBLISHED))
try:
    import growth as published
finally:
    sys.path.remove(str(PUBLISHED))


@dataclass(frozen=True)
class Removal:
    pass_number: int
    order_position: int
    physical_position: int
    restored_equal_zero_hex: str


class Gate:
    def __init__(self, raw, upper):
        self.raw=raw
        self.upper=upper
        self.activity_offset=109
        self.thin_offset=81
        self.binding=Cadical195()
        self.stage=Glucose3()
        for j in range(27):
            for a,b in combinations(range(3*j+1,3*j+4),2):
                self.binding.add_clause([-82-j,-a,-b])
        for i,row in enumerate(raw,1):
            for polarity in (-1,1):
                clause=[polarity*(n+1) for n in row]
                self.binding.add_clause([-self.activity_offset-i]+clause)
                self.stage.add_clause([-self.thin_offset-i]+clause)
        self.zeros=tuple(tuple(-n-1 for n in row) for row in raw)
        require(published.faithful(raw) and self.bound(tuple(range(1,len(raw)+1))),
                'The physical start must initially be faithful and bind the preceding layer')

    def __enter__(self):
        return self

    def __exit__(self,*_):
        self.binding.delete()
        self.stage.delete()

    def bound(self,active):
        on=[self.activity_offset+i for i in active]
        return all(not self.binding.solve(assumptions=on+[82+n for n in knot]) for knot in self.upper)

    def full_gate(self,stage):
        return published.faithful(tuple(self.raw[i-1] for i in stage))

    def removed_word(self, active, absent):
        if not self.stage.solve(assumptions=[self.thin_offset+i for i in active]+list(self.zeros[absent-1])):
            return None
        result=sum(1<<(s-1) for s in self.stage.get_model() if 0<s<=81)
        require(all(not (result>>n)&1 for n in self.raw[absent-1]) and all(
            len({(result>>n)&1 for n in self.raw[i-1]})==2 for i in active),
            'The literal zero-word witness does not obey the retained physical stage')
        return hex(result)


def thinning(gate,rng,protected=(),*,on_removal=None):
    alive=tuple(range(1,len(gate.raw)+1))
    protected=frozenset(protected)
    permanently_kept=set()
    passes=[]
    accepted=[]
    begin=perf_counter()
    for pass_number in range(1,len(alive)+2):
        outside=[i for i in alive if i not in protected]
        last=[i for i in alive if i in protected]
        rng.shuffle(outside)
        if protected:
            rng.shuffle(last)
        order=outside+last
        require(len(order)==len(alive) and set(order)==set(alive),'A pass omitted or repeated a retained row')
        counts=Counter()
        accepted_before=len(accepted)
        for step,position in enumerate(order,1):
            if position in permanently_kept:
                counts['known_binding_refusal']+=1
                continue
            revised=tuple(i for i in alive if i!=position)
            if not gate.bound(revised):
                permanently_kept.add(position)
                counts['new_binding_refusal']+=1
                continue
            witness=gate.removed_word(revised,position)
            if witness is None:
                counts['newly_unwritten_equal_word_refused']+=1
                continue
            alive=revised
            counts['removed']+=1
            record=Removal(pass_number,step,position,witness)
            accepted.append(record)
            if on_removal and on_removal(alive,record):
                passes.append({'pass':pass_number,'ordered_physical_rows':order,'rows_reached':step,'counts':dict(counts)})
                return alive,tuple(accepted),tuple(passes),'observer_stop',perf_counter()-begin
        passes.append({'pass':pass_number,'ordered_physical_rows':order,'rows_reached':len(order),'counts':dict(counts)})
        if accepted_before==len(accepted):
            require(gate.full_gate(alive) and gate.bound(alive),'Endpoint failed an independent whole-stage gate or bound')
            return alive,tuple(accepted),tuple(passes),'single_deletion_fixed_point',perf_counter()-begin
    raise AssertionError('A native deletion schedule did not terminate')


def input_upper(frame):
    upper=tuple(published.base_input())
    require(digest(upper)==frame.archive_source['coarse_sha256'],'Wrong earlier bound layer')
    return upper


def historical_calibration(frame, upper):
    class CapturingRandom(Random):
        first_state=None
        permutations=[]

        def shuffle(self, seq):
            if self.first_state is None:
                self.first_state=self.getstate()
                CapturingRandom.first_state=self.first_state
            super().shuffle(seq)
            CapturingRandom.permutations.append(tuple(seq))

    previous=published.Random
    published.Random=CapturingRandom
    try:
        start=perf_counter()
        units=published.ordered_units(upper)
        pools=published.candidates(upper,units)
        seed=8199010456300486550
        raw, _, _, _, old=published.generate(upper,units,pools,seed,None)
        archival=perf_counter()-start
    finally:
        published.Random=previous
    require(tuple(raw)==frame.raw and tuple(old)==frame.thinned,'Historical grow/thin replay differs from the issued history')
    rng=Random()
    rng.setstate(CapturingRandom.first_state)
    with Gate(frame.raw,upper) as gate:
        ids, removals, passes, outcome, alternative=thinning(gate,rng)
    require(tuple(frame.raw[i-1] for i in ids)==frame.thinned and ids==frame.thinned_index_to_raw_position,
            'The incremental deletion rule changes the published endpoint')
    require(tuple(tuple(frame.raw[i-1] for i in p['ordered_physical_rows']) for p in passes)==tuple(CapturingRandom.permutations),
            'The calibration incorrectly altered a historical pass order')
    return {'full_archived_growth_plus_thinning_seconds':archival,'archived_native_thinning_seconds_new_gate':alternative,
            'initial_raw_rows':len(raw),'observed_legal_removals':len(removals),'passes':len(passes),
            'endpoint_rows':len(ids),'endpoint_physical_sha256':digest(frame.thinned),'terminal':outcome,
            'raw_sha256':frame.raw_hash,'fresh_thinning_orders':0}


if __name__=='__main__':
    frame=prior_frame()
    print(json.dumps(historical_calibration(frame,input_upper(frame)),indent=2))
