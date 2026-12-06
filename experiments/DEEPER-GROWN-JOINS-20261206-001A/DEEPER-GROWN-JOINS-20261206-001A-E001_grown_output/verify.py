"""Independently check the selected append-only endpoint and its exact relation."""

import gzip
from hashlib import sha256
from itertools import combinations, product
import json
import os
from subprocess import check_output
import sys
from time import perf_counter

from pysat.solvers import Glucose4

from search import verify_design, write_result
from sources import ARTIFACTS, ROOT, held, load_parents, require


def word(state, axes):
    return ''.join(str(state >> n & 1) for n in axes)


def has_all_laws(code, rows):
    return all(word(code, row) not in ('000', '111') for row in rows)


def independent_read(roster, axes):
    constraints = [list(clause) for row in roster for clause in (tuple(n+1 for n in row), tuple(-n-1 for n in row))]
    with Glucose4(bootstrap_with=constraints) as solve:
        return tuple(''.join(bit) for bit in product('01', repeat=len(axes))
                     if solve.solve(assumptions=[n+1 if b == '1' else -n-1 for b, n in zip(bit, axes, strict=True)]))


def verify_endpoint(parent, verified):
    signature = verified['portable']
    recorded = verified['semantics']
    before_count = len(parent.events)
    history = signature['chronological_offers']
    suffix = history[before_count:]
    require(tuple(tuple(e['held_pair']) for e in history[:before_count]) == tuple(e['held_pair'] for e in parent.events), 'The parent payer tape changed')
    require(tuple(e['third'] for e in history[:before_count]) == tuple(e['third'] for e in parent.events), 'The parent third-name tape changed')
    axes = tuple(signature['axes'])
    new, = set(axes)-set(parent.axes)
    old_name, = set(parent.axes)-set(axes)
    trials = []
    endpoints = {}
    for cut in (None, *parent.cuts):
        role = 'intact' if cut is None else cut.name
        stage = parent.starting_stage(cut)
        gates = []
        for event in suffix:
            payer, third = tuple(event['held_pair']), event['third']
            require(payer in held(stage) and third == new, 'A named suffix offer cannot be paid on a literal trajectory')
            prior_names = {v for law in stage for v in law}
            require((third not in prior_names) == event['fresh'], 'A suffix offer has the wrong fresh/old type')
            require(tuple(sorted((*payer, old_name))) in stage, 'The copied row is absent from an earlier literal arm')
            law = tuple(sorted((*payer, third)))
            require(law not in stage and tuple(event['knot']) == law, 'The candidate is repeated or the recorded spelling changed')
            stage += (law,)
            # All earlier-name projections persist by setting the new name to
            # the copied old value, including on each physical deletion arm.
            with Glucose4(bootstrap_with=[[sign*(v+1) for v in k] for k in stage for sign in (1, -1)]) as solve:
                for pair in combinations(sorted(prior_names-{new}), 2):
                    projection = tuple(sorted((*pair, new)))
                    realized = sum(solve.solve(assumptions=[sign*(v+1) for sign, v in zip(setting, projection, strict=True)])
                                   for setting in product((-1, 1), repeat=3))
                    require(realized == (6 if projection in stage else 8), 'A copied-name ternary projection failed')
            gates.append({'global_birth': event['birth'], 'held_pair': payer, 'third': third, 'real_name_projection_lift': (new, old_name),
                          'triples_with_new_name_tested': len(tuple(combinations(prior_names-{new}, 2)))})
        endpoints[role] = stage
        trials.append({'role': role, 'checks': gates})

    preclose, end = endpoints['intact'][:-1], endpoints['intact']
    canonical = independent_read(end, axes)
    require(canonical == tuple(recorded['table']['after']) and independent_read(preclose, axes) == tuple(recorded['table']['before']), 'Exact projected word tables disagree')
    for lost, mate, model_pair in zip((recorded['word'], recorded['complement']),
                                     (recorded['intact_same_original_words'][1], ''.join('1' if b == '0' else '0' for b in recorded['intact_same_original_words'][1])),
                                     recorded['intact_same_original_states'], strict=True):
        before, after = (int(s, 16) for s in model_pair['states'])
        require(before ^ after == 1 << new, 'The paired sibling changes another name')
        require(has_all_laws(before, preclose) and has_all_laws(after, end) and word(before, axes) == lost and word(after, axes) == mate,
                'A paired complete-state witness is invalid')
    for cut in parent.cuts:
        for sign, point in enumerate(recorded['literal_sign_returns'][cut.name]['return']):
            code, target = int(point, 16), (recorded['word'], recorded['complement'])[sign]
            require(has_all_laws(code, endpoints[cut.name]) and not has_all_laws(code, (cut.knot,)) and word(code, axes) == target,
                    'A signed causal-return state misses an actual retained row')

    names = tuple(chr(ord('a')+i) for i in range(len(axes)))
    cnf = '; '.join(' '.join(name if bit == '0' else '-'+name for name, bit in zip(names, missing, strict=True))
                    for missing in words_complement(canonical, len(axes)))
    kn = check_output([sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', cnf, '--loops', *names[:-1], '--contact', names[-1], '--json'],
                      cwd=ROOT, env=os.environ | {'PYTHONPATH': str(ROOT / 'tools')})
    verdict = json.loads(kn)
    require(verdict['is_knot'] and verdict['minimum_width'] == len(axes) and tuple(verdict['allowed']) == canonical, 'Canonical reading check disagrees')
    proper = [{'omitted': axes[j], 'allowed': tuple(sorted({w[:j]+w[j+1:] for w in canonical}))} for j in range(len(axes))]
    return {'parent': parent.label, 'axes': axes, 'fresh_copied_original': old_name, 'ternary_suffixes': trials,
            'canonical_K1_to_K3': verdict, 'maximal_projections': proper, 'full_signed_state_check': True}


def words_complement(reading, width):
    allowed = set(reading)
    return tuple(word for letters in product('01', repeat=width) if (word := ''.join(letters)) not in allowed)


def main():
    start = perf_counter()
    source = ARTIFACTS / 'copy-reference.json.gz'
    raw = source.read_bytes()
    result, = json.loads(gzip.decompress(raw))['evidence']['rows']
    parent, = (p for p in load_parents() if p.label == result['parent'])
    evidence = {'design': verify_design(), 'verified_winner_sha256': sha256(raw).hexdigest(), 'new_draws': 0}
    evidence.update(verify_endpoint(parent, result['winner']))
    path = ARTIFACTS / 'verification.json.gz'
    duration = perf_counter()-start
    digest = write_result(path, evidence, duration)
    print(json.dumps({'output': str(path), 'sha256': digest, 'paid_arms': len(evidence['ternary_suffixes']),
                      'minimum_width': evidence['canonical_K1_to_K3']['minimum_width'], 'seconds': duration}, separators=(',', ':')))


if __name__ == '__main__':
    main()
