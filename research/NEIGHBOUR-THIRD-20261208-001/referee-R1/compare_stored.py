"""Compare the regenerated uniform tapes (tapes/uniform_bare_s*.json) with the stored tapes they claim to reproduce,
and the neighbour tapes' census inputs with the tapes. Data only, own code.
"""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
out = {}
for s in (1, 2, 3, 4):
    reg = json.load(open(f'{ROOT}/research/NEIGHBOUR-THIRD-20261208-001/tapes/uniform_bare_s{s}.json'))
    old = json.load(open(f'{ROOT}/research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/run_47_s{s}_b3000.json'))
    same_acc = reg['accepted'] == old['accepted']
    keys = [k for k in old['result'] if k != 'seconds' and k in reg['result']]
    diff = {k: (old['result'][k], reg['result'][k]) for k in keys if old['result'][k] != reg['result'][k]}
    out[f'uniform_bare_s{s}'] = {'accepted_identical': same_acc, 'len': (len(reg['accepted']), len(old['accepted'])),
                                'result_fields_differing': diff, 'base_same_as_census_lower': reg['base'] == old.get('base', reg['base'])}
# census 'tape' pointers for the uniform census, and whether those tapes are the stored ones
for p in sorted(os.listdir(f'{ROOT}/research/RUNNING-CLOSINGS-20261207-001/census')):
    if p.endswith('.json') and p != 'summary.json':
        d = json.load(open(f'{ROOT}/research/RUNNING-CLOSINGS-20261207-001/census/{p}'))
        out['census_uniform_' + p] = {'tape': d['tape'], 'births': d['births']}
for p in sorted(os.listdir(f'{ROOT}/research/NEIGHBOUR-THIRD-20261208-001/census')):
    if p.endswith('.json'):
        d = json.load(open(f'{ROOT}/research/NEIGHBOUR-THIRD-20261208-001/census/{p}'))
        t = json.load(open(f"{ROOT}/{d['tape']}"))
        out['census_neighbour_' + p] = {'tape': d['tape'], 'births': d['births'], 'tape_births': t['births'], 'tape_third': t['third'], 'tape_seed': t['seed'], 'tape_start': t['start']}
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'compare_stored.json'), 'w'), indent=1)
for k, v in out.items():
    print(k, v)
