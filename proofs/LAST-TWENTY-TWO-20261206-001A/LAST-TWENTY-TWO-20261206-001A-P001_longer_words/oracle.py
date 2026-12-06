"""Literal maximum-roster and projected-word certificates for finite omission proofs."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

from pysat.solvers import Cadical195, Glucose4, Minisat22


VERIFY_ROOT = Path('/home/jscul/p-vs-np-contact-first')
ROOT = next((p for p in Path(__file__).resolve().parents if (p/'research').is_dir() and (p/'proofs').is_dir()),VERIFY_ROOT)
ARCH = ROOT/'research'/'ALTERNATE-THINNINGS-20261206-001'/'next'
OLD_TICKET = 'ALTERNATE-THINNINGS-20261206-001A'
OLD_CODE = ROOT/'experiments'/OLD_TICKET/(OLD_TICKET+'-E001_different_orders')
COVERAGE = 'ebe4cdc87ce2b22736522701ff98aab11ac82cd9eb74c5132d80a6ae983a0761'
FOUR_CONTROL = 'e331a6f635506c05ed52cfc5bd731dbb45779639c925bf8781019a463d9803ba'
SEL = 108
COARSE = 81
ALL_BITS = (1<<81)-1

sys.path.insert(0,str(OLD_CODE))
try:
    from frames import prior_frame, require
    from project import Limits, eliminate, independent_full
    from thinner import input_upper
finally:
    sys.path.remove(str(OLD_CODE))


def archive(name, expected):
    data=(ARCH/name).read_bytes()
    require(sha256(data).hexdigest()==expected,'The old case bank or control has changed bytes')
    return json.loads(data)


def raw_clauses(raw):
    return [tuple(p*(v+1) for v in row) for row in raw for p in (1,-1)]


def majority_clauses():
    formula=[]
    for group in range(27):
        bit=COARSE+group+1
        for a,b in combinations(range(3*group+1,3*group+4),2):
            formula.extend(((bit,-a,-b),(-bit,a,b)))
    return formula


def coarse_laws(upper):
    return [tuple(p*(COARSE+v+1) for v in row) for row in upper for p in (1,-1)]


def mask(indices):
    return sum(1<<(n-1) for n in set(indices))


def ids(mask_):
    while mask_:
        b=mask_&-mask_
        mask_^=b
        yield b.bit_length()


def pins(values):
    return tuple(v+1 if b else -v-1 for v,b in values)


def polarity(literals):
    return tuple(sorted((abs(p)-1,int(p>0)) for p in literals))


def paired(value):
    return (hex(value),hex(value^ALL_BITS))


@dataclass(frozen=True)
class Need:
    root_pair: tuple
    requested_opposite: tuple
    donor_positions: tuple
    donor_mask: int


@dataclass(frozen=True)
class Job:
    rank: int
    pair_rank: int
    physical_spelling: tuple
    axes: tuple
    measure_mask: int
    protected: tuple
    protected_mask: int
    root_omissions: tuple
    conditions: tuple
    conflicts: tuple
    source: object


def build_jobs(frame, ranks):
    raw=frame.raw
    donors=defaultdict(list)
    for i,row in enumerate(raw,1):
        for paid in combinations(row,2):
            donors[paid].append(i)
    by_rank={c.structural_rank:c for c in frame.residual}
    for rank in ranks:
        c=by_rank[rank]
        axes=frozenset(c.physical_axes)
        needed=[]
        for role in (c.left,c.right):
            for part in role.past_parents:
                for leaf in part.leaves:
                    for f in leaf.feeds:
                        wrong=tuple(sorted((*leaf.signed_public,(f.measured,1),(f.hidden,0))))
                        supply=tuple(donors[f.payer])
                        needed.append(Need(f.payer,wrong,supply,mask(supply)))
        protected=tuple(sorted(c.required_raw_positions))
        names=defaultdict(list)
        for i,row in enumerate(raw,1):
            hidden=set(row)-axes
            if len(hidden)==1:
                h,=hidden
                names[h].append((i,frozenset(row)-hidden))
        short=tuple((i,j,h,l,r) for h,group in sorted(names.items()) for (i,l),(j,r) in combinations(group,2) if l.isdisjoint(r))
        yield Job(rank,c.pair_rank,c.identity,c.physical_axes,mask(v+1 for v in axes),protected,mask(protected),
                  tuple(i for i,row in enumerate(raw,1) if axes.issuperset(row)),
                  tuple(sorted(set(needed),key=lambda f:(f.root_pair,f.requested_opposite))),short,c)


def model_value(sat):
    return sum(1<<(literal-1) for literal in sat.get_model() if 0<literal<=81)


def state_satisfies(raw,active,value):
    return all(((value>>a)^(value>>b))&1 or ((value>>a)^(value>>c))&1 for a,b,c in (raw[i-1] for i in ids(active)))


def independent_word(raw,support,word):
    with Cadical195(bootstrap_with=raw_clauses(raw[i-1] for i in support)) as alternate:
        require(word and support and not alternate.solve(assumptions=word)
                and not alternate.solve(assumptions=[-p for p in word]),'The fresh signed solver reopens a certified word')


def support_word(raw,support,word,reason):
    support=tuple(sorted(support))
    word=tuple(sorted(word,key=abs))
    if word[0]>0:
        word=tuple(-p for p in word)
    independent_word(raw,support,word)
    return {'support_positions':support,'signed_pins':polarity(word),'kind':reason,'independent_referee':'Cadical195 both signs'}


class Oracle:
    def __init__(self,raw,upper):
        self.raw=raw
        self.upper=upper
        self.full=(1<<len(raw))-1
        self.row_names=tuple(mask(n+1 for n in row) for row in raw)
        active=[(-SEL-i,*c) for i,row in enumerate(raw,1) for c in raw_clauses((row,))]
        self.fine=Glucose4(bootstrap_with=active)
        self.binding=Glucose4(bootstrap_with=active+majority_clauses())
        self.stats=Counter()
        self.initial_word_bank=defaultdict(list)
        self.cache_closed_coarse={}
        self.local_necessary_cache={}

    def __enter__(self):
        return self

    def __exit__(self,*_):
        self.fine.delete()
        self.binding.delete()

    def selectors(self,active):
        return [SEL+i for i in ids(active)]

    def necessary(self,job,active):
        missing=job.protected_mask & ~active
        if missing:
            return {'terminal':'required_physical_row_omitted','row':next(ids(missing))}
        present=0
        for i in ids(active):
            present|=self.row_names[i-1]
        absent=job.measure_mask & ~present
        if absent:
            return {'terminal':'original_measurement_no_longer_appears','name':next(ids(absent))-1}
        on=self.selectors(active)
        for condition in job.conditions:
            usable=condition.donor_mask & active
            if not usable or (usable.bit_count()==1 and usable&job.protected_mask):
                return {'terminal':'actual_original_payer_disappears_in_literal_control','payer':condition.root_pair,
                        'surviving_donor_positions':tuple(ids(usable)),'right_after_cut':next(ids(usable),None)}
        if active not in self.cache_closed_coarse:
            bad=None
            for index,row in enumerate(self.upper):
                self.stats['coarse_queries']+=1
                if self.binding.solve(assumptions=on+[-COARSE-n-1 for n in row]):
                    v=model_value(self.binding)
                    require(state_satisfies(self.raw,active,v) and all(sum(v>>p&1 for p in range(3*n,3*n+3))<=1 for n in row),
                            'The decoded coarse witness is not literal')
                    bad={'terminal':'inherited_coarse_binding_released','coarse_row_zero_based':index,'coarse_names':row,'signed_states_hex':paired(v)}
                    break
            self.cache_closed_coarse[active]=bad
        if self.cache_closed_coarse[active] is not None:
            return self.cache_closed_coarse[active]
        for force in job.conditions:
            self.stats['source_queries']+=1
            if self.fine.solve(assumptions=on+list(pins(force.requested_opposite))):
                value=model_value(self.fine)
                require(state_satisfies(self.raw,active,value) and all(value>>n&1==b for n,b in force.requested_opposite),
                        'The decoded wrong-source witness is not literal')
                return {'terminal':'released_frozen_feeder_implication','payer':force.root_pair,
                        'signed_opposite_feeder_pins':force.requested_opposite,'signed_states_hex':paired(value)}
        return None

    def simpler(self,job,active):
        visible=next((i for i in ids(active) if self.row_names[i-1]&job.measure_mask==self.row_names[i-1]),None)
        if visible is not None:
            return support_word(self.raw,(visible,),[-n-1 for n in self.raw[visible-1]],'contained_written_original')
        pairs=[(i,j,h,l,r) for i,j,h,l,r in job.conflicts if active&mask((i,j))==mask((i,j))]
        if not pairs:
            return None
        degree=Counter(i for x in pairs for i in x[:2])
        i,j,h,l,r=min(pairs,key=lambda arc:(-sum(n in job.protected for n in arc[:2]),
                                                   -sum(degree[n] for n in arc[:2]),arc[:2]))
        return support_word(self.raw,(i,j),[-n-1 for n in sorted(l)]+[n+1 for n in sorted(r)],'opposite_demands_on_hidden_original') | {'hidden_physical':h}

    def core(self,selectors,core_pins):
        support=list(selectors)
        measured=list(core_pins)
        for row in tuple(support):
            trial=[x for x in support if x!=row]
            if not self.fine.solve(assumptions=trial+measured):
                support=trial
        for p in tuple(measured):
            trial=[x for x in measured if x!=p]
            if not self.fine.solve(assumptions=support+trial):
                measured=trial
        return support_word(self.raw,(p-SEL for p in support),measured,'longer_signed_original_word')

    def quick_words(self,active,axes,limit,*,start=0):
        on=self.selectors(active)
        base=[-n-1 for n in reversed(axes)]
        buf=base.copy()
        if start:
            g=start^(start>>1)
            for i in range(len(buf)):
                if g&(1<<i):
                    buf[i]*=-1
        for i in range(start,limit):
            if i>start:
                buf[(i&-i).bit_length()-1]*=-1
            self.stats['original_word_queries']+=1
            if not self.fine.solve(assumptions=on+buf):
                core=self.fine.get_core()
                return self.core([x for x in core if x>SEL],[x for x in core if abs(x)<=81])
        return None

    def original(self,job,active):
        first=self.simpler(job,active)
        if first:
            return first
        for keep,proof in self.initial_word_bank[job.rank]:
            if active&keep==keep:
                return proof
        maximum=1<<(len(job.axes)-1)
        probe=min(maximum,1024)
        first=self.quick_words(active,job.axes,probe)
        if first:
            self.initial_word_bank[job.rank].append((mask(first['support_positions']),first))
            return first
        rows=tuple((i,self.raw[i-1]) for i in ids(active))
        exact=eliminate(rows,frozenset(job.axes),Limits())
        if exact['status']=='missing_original_word':
            first=self.core([SEL+i for i in exact['support_positions']],pins(exact['forbidden_original_pins']))
            self.initial_word_bank[job.rank].append((mask(first['support_positions']),first))
            return first
        if exact['status']=='full_original_projection' and independent_full(rows,exact):
            return {'kind':'full_original_projection','complete_projection_proof':exact}
        # For a wide, genuinely open panel, native clauses avoid 292 selectors per exact word.
        plain=raw_clauses(self.raw[i-1] for i in ids(active))
        with Minisat22(bootstrap_with=plain) as literal:
            word=[-x-1 for x in reversed(job.axes)]
            for i in range(maximum):
                if i:
                    word[(i&-i).bit_length()-1]*=-1
                self.stats['literal_fullcheck_queries']+=1
                if not literal.solve(assumptions=word):
                    require(not self.fine.solve(assumptions=self.selectors(active)+word),'Literal solvers disagree on measured word')
                    core=self.fine.get_core()
                    first=self.core([x for x in core if x>SEL],[x for x in core if abs(x)<=81])
                    self.initial_word_bank[job.rank].append((mask(first['support_positions']),first))
                    return first
        return {'kind':'full_original_projection','complete_projection_proof':{'literal_half_words_checked':maximum,'plus_global_complement':True}}

    def relaxed_impossibility(self,job,word):
        signature=(job.rank,tuple(word))
        if signature in self.local_necessary_cache:
            return self.local_necessary_cache[signature]
        prior=majority_clauses()+coarse_laws(self.upper)+raw_clauses(self.raw[i-1] for i in job.protected)
        source=[tuple(-v for v in pins(f.requested_opposite)) for f in job.conditions]
        source += [tuple(-v for v in c) for c in source]
        result=None
        for tag,form in [('protected_fine_rows_and_mandatory_coarse_laws',prior),
                         ('protected_fine_rows_coarse_and_frozen_feeder_implications',prior+source)]:
            with Cadical195(bootstrap_with=form) as solver:
                self.stats['weaker_roster_word_queries']+=1
                if not solver.solve(assumptions=word):
                    require(not solver.solve(assumptions=[-p for p in word]),'Asymmetry in required-law certificate')
                    result={'terminal':tag,'signed_pins':polarity(word),'solver':'Cadical195 both signs'}
                    break
        self.local_necessary_cache[signature]=result
        return result


def fixture():
    return archive('first_longer.json',FOUR_CONTROL)['found']


def inputs():
    frame=prior_frame()
    ordered=archive('coverage.json',COVERAGE)['unresolved_fixed_source_ranks']
    require(len(ordered)==22 and sorted(set(ordered))==ordered,'The old first-50,000 cohort has changed')
    return frame,input_upper(frame),tuple(build_jobs(frame,ordered))
