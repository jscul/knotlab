"""Reconstruct the 47-original local source, every retained comparison, and both literal seam tests."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import sys

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'research/ROUGH-JOINS-AND-CLOSINGS-20261206-001/referee'))
import native_paid
from proof_paid_stages import Audit

X = 4
PORTS = (33, 45)
N = 47


def pin(name, value):
    return (name+1)*(2*int(value)-1)


def clauses(rows):
    return [tuple(sign*(v+1) for v in row) for row in rows for sign in (-1,1)]


def bit(state, v):
    return (state >> v) & 1


def test_state(state, rows):
    return all(len({bit(state,v) for v in t}) == 2 for t in rows)


def outside(stage, i, j):
    return sorted(tuple(v for v in t if v!=i) for t in stage if i in t and j not in t)


def shared_outside(stage, i, j):
    return sorted(set(outside(stage,i,j)) & set(outside(stage,j,i)))


class BoundaryAudit(Audit):
    def __init__(self, full_native):
        super().__init__()
        self.groups = Counter()
        self.keys = defaultdict(set)
        self.stages = set()
        self.full_native = full_native

    def boundary(self, stage, label):
        key = tuple(sorted(stage))
        self.groups[label] += 1
        self.keys[label].add(key)
        if key not in self.stages:
            for e in PORTS:
                conflicts = shared_outside(stage,X,e)
                assert not conflicts,(label,e,conflicts)
            self.stages.add(key)

    def confirmed(self, stage, focus, section):
        self.boundary(stage,section)
        if self.full_native:
            super().confirmed(stage,focus,section)

    def literal(self, paid, base, tape, group):
        sections = super().literal(paid,base,tape,group)
        for key,by_age in sections.items():
            for stage in by_age.values():
                self.boundary(stage, 'local_literal_'+key)
        return sections


def local_freedom(stage, out, companion):
    """One original in four honest copies proves all four states at that identical original."""
    grown = max(v for tri in stage for v in tri)-N+1
    specs = list(product((0,1),repeat=2))
    with Cadical195() as solver:
        for i,(a,b) in enumerate(specs):
            def addr(v): return v if v<N else v+i*grown
            renamed = [tuple(addr(v) for v in r) for r in stage]
            solver.append_formula(clauses(renamed))
            solver.add_clause([pin(addr(out),a)])
            solver.add_clause([pin(addr(companion),b)])
        assert solver.solve(assumptions=[pin(X,0)])
        model = set(solver.get_model())
    states = []
    for i,signs in enumerate(specs):
        state = sum(1<<v for v in range(N+grown) if 1+(v if v<N else v+i*grown) in model)
        assert (bit(state,out),bit(state,companion))==signs and test_state(state,stage)
        states.append(state)
    original = states[0]%2**N
    assert all(st%2**N==original for st in states)
    return {'order':[out,companion], 'original':hex(original),'states':[hex(v) for v in states], 'complement_input':hex(original^((1<<N)-1))}


def signed_cut_reimposition(base, tape, axes, paid, signed, leaves):
    leaf_axes = [entry[2] for entry in leaves]
    outputs = [a[-1] for a in leaf_axes]
    ret = []
    for row in signed['signs']:
        w = row['word']; pins = [pin(v,c) for v,c in zip(axes,w,strict=True)]
        s = int(w[-1]); real_original = int(row['original'],16)
        input_pins = [pin(v,bit(real_original,v)) for v in range(N)]
        pre = paid['literal']['intact']['stage'][:-1]; end = paid['literal']['intact']['stage']
        for stage,accepts in ((pre,True),(end,False)):
            with Cadical195(bootstrap_with=clauses(stage)) as solver:
                assert solver.solve(assumptions=input_pins+pins)==accepts
                assert solver.solve(assumptions=input_pins+pins[:-1]+[-pins[-1]])
        for label,(lo,up) in signed['interventions'].items():
            affected = next(i for i,leaf in enumerate(leaves) if (lo in leaf[4] if lo is not None else up==leaf[1]))
            unchanged = 1-affected
            stage=paid['literal'][label]['stage']; state=int(row['cuts'][label]['crossed'],16)
            assert test_state(state,stage)
            omitted=base[lo] if lo is not None else native_paid.signed.laws(tape[up-1:up])[0]
            assert not test_state(state,[omitted])
            if up is not None:assert state%2**N==real_original
            relation=[]
            for leaf in leaves:
                relation.append([[-pin(v,c) for v,c in zip(leaf[2],forbidden,strict=True)] for forbidden in leaf[3]])
            for i in range(2):
                with Cadical195(bootstrap_with=clauses(stage)+relation[i]) as solver:
                    assert solver.solve(assumptions=pins)==(i==unchanged)
            with Cadical195(bootstrap_with=clauses(stage)) as solver:
                patterns = [list(p) for p in product((0,1),repeat=2) if solver.solve(assumptions=pins+[pin(v,c) for v,c in zip(outputs,p)])]
            assert len(patterns)==1 and patterns[0][affected]==1-s and patterns[0][unchanged]==s
            ret.append({'signed_word':w, 'omission':label,'unchanged_output':outputs[unchanged], 'only_compatible_output_pair':patterns[0]})
    return ret


def main():
    data, base, jobs = native_paid.bind(native_paid.DEFAULT)
    sha=sha256(native_paid.DEFAULT.read_bytes()).hexdigest()
    assert sha=='a4230ae747650631ce64f4b485a81fd0b0356be1d8beb788f5b518933df5eff4'
    group,tape,axes,signed,paid,parents,leaves = jobs[0]
    assert group=='parent_0' and len(base)==54 and len(tape)==10 and axes==(3,4,7,13,19,21,53)
    literal = native_paid.signed.control(N,base,tape,axes,signed,paid,parents)
    stages=BoundaryAudit(True)
    with redirect_stdout(sys.stderr):
        stages.paid(paid,base,tape,'local')
    stable=tuple(map(tuple,paid['literal']['intact']['stage']))
    assert all(49 in row for row in stable if 53 in row)
    c0, c1 = PORTS
    # Report a common private original anchor for further true/neutral joins, allowing
    # every earlier omission and matched leaf arm. Exclude all local role originals.
    banned = set(axes)|set(PORTS)|{v for pair,third,_ in tape for v in (*pair,third) if v<N}
    banned.update(v for i in (5,2,15,14) for v in base[i])
    pools=sorted({p for t in base for p in combinations(t,2) if set(p).isdisjoint(banned)})
    anchors=[p for p in pools if all(any(set(p)<=set(t) for t in s) and not shared_outside(s,*p) for s in stages.stages)]
    summary = {'archive':str(native_paid.DEFAULT.relative_to(ROOT)),'archive_sha256':sha, 'lower_sha256':data['base_sha256'], 'lower_names':N,'lower_knots':len(base),
               'physical_boundary_steps':{'x':X,'entry':c0,'exit':c1},'actual_ten':tape,'axes':axes,'companion':49,
               'signed_and_fresh':literal, 'crossed_source_relations':signed_cut_reimposition(base,tape,axes,paid,signed,leaves),
               'common_complete_original_port_freedom':local_freedom(stable,53,49),
               'number_of_distinct_stages':len(stages.stages),'prefix_visits':dict(sorted(stages.groups.items())),
               'distinct_stages_by_class':{k:len(s) for k,s in sorted(stages.keys.items())},
               'shared_outside_pairs':{str((X,e)):[] for e in PORTS},
               'possible_outside_anchors_across_every_local_arm':anchors,
               'literal_physical_replay':stages.counts,
               'boundary_thirds_at_intact_lower':{str(e):outside(base,e,X) for e in PORTS},'x_pairs_other_than_both_ports_at_intact_lower':[r for r in outside(base,X,-1) if not set(r)&set(PORTS)]}
    return summary

if __name__=='__main__':
    print(json.dumps(main(),indent=2))
