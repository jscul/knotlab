"""Find the fewest measured values that already preclude each signed return."""
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
import json
import subprocess
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
TICKET = HERE.parent.name
ROOT = HERE.parents[2]
FAMILY = Path(TICKET) / (TICKET + '-E001_free')
ART = Path('artifacts') / FAMILY
EXP = Path('experiments') / FAMILY
R = (3, 4, 44, 25)
Q = (3, 4, 18, 25)
SIGNS = ('0110', '1001')


def bits(axes, word):
    return tuple(v + 1 if char == '1' else -v - 1 for v, char in zip(axes, word, strict=True))


def cnf(stage):
    for law in stage:
        yield [v + 1 for v in law]
        yield [-v - 1 for v in law]


def pin_conflicts(solver, fixed, target):
    """Return the inclusion-minimal target pin sets inconsistent with the source sign."""
    excluded = []
    for width in range(len(target) + 1):
        for selection in combinations(range(len(target)), width):
            if any(set(prior) <= set(selection) for prior in excluded):
                continue
            if not solver.solve(assumptions=[*fixed, *(target[i] for i in selection)]):
                excluded.append(selection)
    return [[target[i] for i in ids] for ids in excluded]


def sides(stage, base, target, lost):
    native = {'omit_58': (R, len(base) + 58 - 1),
              'omit_D': (Q, base.index((4, 13, 21))),
              'omit_J': (Q, len(base) + 20 - 1)}
    result = {}
    for label, (source, index) in native.items():
        clauses = list(cnf(stage[:index] + stage[index+1:]))
        signs = {}
        with Glucose4(bootstrap_with=clauses) as solver:
            for word in lost:
                target_pins = bits(target, word)
                signed = {}
                for sign in SIGNS:
                    conflicts = pin_conflicts(solver, bits(source, sign), target_pins)
                    signed[sign] = {'has_return': not conflicts, 'smallest_inconsistent_pin_sets': conflicts}
                # Reimposing the source projection forbids precisely its two lost words.
                with Glucose4(bootstrap_with=clauses) as restored:
                    for sign in SIGNS:
                        restored.add_clause([-v for v in bits(source,sign)])
                    bypass = restored.solve(assumptions=target_pins)
                    model = restored.get_model() if bypass else None
                signs[word] = {'literal_target': solver.solve(assumptions=target_pins),'through':signed,
                               'target_with_source_reimposed':bypass,
                               'bypass_source_word': ''.join('1' if v+1 in model else '0' for v in source) if model else None}
        result[label] = signs
    return result


if __name__ == '__main__':
    revision = sys.argv[1]
    load_sealed = lambda path: subprocess.check_output(['git','show',f'{revision}:{path}'],cwd=ROOT)
    physical_file = ROOT / EXP / 'physical.py'
    assert physical_file.read_bytes() == load_sealed(EXP/'physical.py')
    spec = spec_from_file_location('verified_birth58_physical',physical_file)
    physical = module_from_spec(spec)
    spec.loader.exec_module(physical)
    fixed = physical.fixed()
    summary=json.loads(load_sealed(ART/'summary.json'))
    rows=[]
    for candidate in summary['candidates']:
        i = candidate['stream']
        laws = json.loads(load_sealed(ART/'streams'/f'stream-{i}'/'physical.json'))['births']
        age = candidate['birth']
        stage = fixed['stage'] + tuple(map(tuple,laws[:age-58]))
        snapshots = {}
        for name,roster in [('before',stage[:-1]),('after',stage)]:
            snapshots[name]=sides(roster,fixed['base'],tuple(candidate['axes']),candidate['words'])
        timeline = []
        prior = None
        for birth in range(candidate['holder_birth'], age + 1):
            prefix = fixed['stage'] + tuple(map(tuple,laws[:birth-58]))
            modes = sides(prefix, fixed['base'],tuple(candidate['axes']),candidate['words'])
            flags = {name: {word: [sign for sign,details in x['through'].items() if details['has_return']]
                            for word,x in values.items()} for name,values in modes.items()}
            if flags != prior:
                timeline.append({'birth':birth,'knot':prefix[-1],'possible_source_signs_on_each_target':flags})
            prior = flags
        rows.append({k:candidate[k] for k in ('stream','birth','axes','words','slot','holder','holder_birth','knot','payer')}
                    | snapshots | {'signed_target_changes_since_holder_birth':timeline})
    print(json.dumps({'evidence':'Signed literal deletion comparisons on already recorded events. Private and payment checks are in the prospective receipt.',
                      'pin_encoding':'signed one-based literals; an empty obstruction list means the full word occurs, a list containing an empty pin set means that the source sign was already impossible.',
                      'tape_seal':revision,'fresh_draws':0,'cases':rows},indent=2))
