"""Read only the two closed alternatives and prove their common mixed-word obstruction."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import gzip
from itertools import combinations, product
import json
from pathlib import Path
from subprocess import check_output

from pysat.solvers import Minisat22

import access

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
SAMPLE = '47e9b9bc00743268ea4eabe4e521611ef6acf05d'
SCORE = '2c22ba9733989e67a9dcc9f9e28c8c138f71a558'
CASES = ((6, 112, 63, 19), (7, 104, 60, 26))


def archived(revision, path):
    raw = check_output(['git', 'show', f'{revision}:{path.as_posix()}'], cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def witnesses(a, stage, axes):
    words = {}
    with Minisat22(bootstrap_with=a.cnf(stage)) as solver:
        for bits in map(''.join, product('01', repeat=len(axes))):
            state = a.state(solver, a.pins(axes, bits), stage)
            if state is not None:
                assert a.word(state, axes) == bits
                words[bits] = hex(state)
    return words


def blocker_pairs(stage):
    thirds = defaultdict(dict)
    for idx, knot in enumerate(stage):
        for left, right in combinations(knot, 2):
            other = next(name for name in knot if name not in (left, right))
            thirds[left, right][other] = idx
    blocked = defaultdict(list)
    for donor, outside in thirds.items():
        for x, z in combinations(sorted(outside), 2):
            blocked[x, z].append({'common_pair': donor,
                                  'stage_indices': [outside[x], outside[z]],
                                  'two_written_laws': [stage[outside[x]], stage[outside[z]]]})
    return blocked


def missing_core(a, stage, core, axes, word):
    assert all(knot in stage for knot in core) and axes not in stage
    punctures = []
    for skipped in range(len(core) + 1):
        laws = tuple(k for i, k in enumerate(core) if i != skipped)
        with Minisat22(bootstrap_with=a.cnf(laws)) as board:
            s = a.state(board, a.pins(axes, word), laws)
        if skipped == len(core):
            assert s is None
        else:
            assert s is not None and not a.valid(s, (core[skipped],))
            punctures.append({'drop': core[skipped], 'state_hex': hex(s)})
    return {'laws': core, 'mixed_word': word, 'opposite': a.complement(word),
            'states_restoring_word_if_one_of_the_three_is_removed_from_this_core': punctures}


def input_summary(a, stage, units):
    data = a.projected(stage, units)
    if not data:
        return {'originals': 0}
    u = min(data)
    return {'originals': len(data), 'smallest_example': {'original': hex(u), 'state': hex(data[u])}}


def holder_entry(a, worlds, data, case, paid, scored):
    group, age, h, r = case
    mark = 99
    suffix = tuple(map(tuple, data['births'][:age - mark - 1]))
    actual = data['accepted_events'][age - mark - 1]
    before = worlds['intact'] + suffix
    proposal = (3, 4, h)
    future = before + (proposal,)
    observed = before + (tuple(actual['knot']),)
    assert actual['absolute_birth'] == age and actual['knot'] != list(proposal)
    assert a.digest(observed) == actual['stage_sha256']
    obligation = paid['arms']['physical']['gate']
    assert not paid['physical'] and paid['payer'] == [4,h] and not paid['recorded_matching_raw_draws']
    assert a.digest(future) == obligation['ordered_stage_sha256'] and a.digest(before) == paid['before_stage_sha256']
    assert scored['primary'] and scored['strongest'] and all(scored['checks'].values())

    intro_knot = tuple(sorted((4, r, h)))
    intro, = [mark + i for i,k in enumerate(suffix, 1) if h in k]
    assert suffix[intro-mark-1] == intro_knot
    assert all(h not in law for law in worlds['intact'])
    gate_checks = []
    axes = (12, 23, h)
    reasons = [(axes, '001', ((3,12,23),(4,12,23),proposal))]
    if r == 26:
        reasons.append(((4,14,h),'010',((3,14,26),intro_knot,proposal)))
    for names, missing, cause in reasons:
        pre, post, real = [witnesses(a, stage, names) for stage in (before, future, observed)]
        assert len(pre) == len(real) == 8 and set(pre) - set(post) >= {missing, a.complement(missing)}
        gate_checks.append({'coordinates': names,'pre': pre,'after_unoffered': post,'after_actual': real,
                            'inclusion_minimal_sufficient_core': missing_core(a, future, cause, names, missing)})
    assert any(list(r['coordinates']) == obligation['missing_triple'] and r['inclusion_minimal_sufficient_core']['mixed_word'] == obligation['missing_word'] for r in gate_checks)

    # A bypass here has the old 65 source S still allowed, with 3 different
    # from 4. Prospective h=0 gives the positive-G candidate word 1011.
    chrono = []
    prior_u = None
    for n in range(mark, age):
        roster = worlds['omit_65'] + suffix[:n-mark]
        counts = {}
        for sign in '01':
            other = a.complement(sign)
            pins = a.pins(access.KEEP + (4,3), sign*3 + other + sign)
            us = a.projected(roster, pins)
            split = [input_summary(a, roster, pins + a.pins((r,), v)) for v in '01']
            by_holder = [input_summary(a, roster, pins + a.pins((h,), v)) for v in '01'] if n>=intro else None
            counts[sign] = {'originals': len(us), 'r_0_1': split, 'h_0_1': by_holder}
            if sign == '1':
                current_u = set(us)
                assert prior_u is None or current_u <= prior_u
                prior_u = current_u
            else:
                opposite_u = {u ^ ((1<<27)-1) for u in us}
        assert current_u == opposite_u
        assert counts['0']['originals'] == counts['1']['originals']
        assert [v['originals'] for v in counts['1']['r_0_1']] == [v['originals'] for v in reversed(counts['0']['r_0_1'])]
        if n >= intro:
            assert [v['originals'] for v in counts['1']['h_0_1']] == [0,counts['1']['originals']]
            assert [v['originals'] for v in counts['0']['h_0_1']] == [counts['0']['originals'],0]
        chrono.append({'through_birth': n, 'last_knot': suffix[n-mark-1] if n>mark else before[len(worlds['intact'])-1],
                       'by_equal_G_value': counts})
    # Literal target projection is separately recomputed; no drawn/passed guard is assumed here.
    axes = (46,h,44,58)
    pre, post = witnesses(a,before,axes), witnesses(a,future,axes)
    assert len(pre)==16 and set(pre)-set(post)==set(scored['words'])=={'0100','1011'}
    signs = {}
    for w in scored['words']:
        units = a.pins(axes,w)
        support = a.projected(before,units)
        mate = w[0] + a.complement(w[1]) + w[2:]
        siblings = a.projected(future,a.pins(axes,mate))
        assert support.keys() <= siblings.keys() and len(support) == scored['signed'][w]['sibling_originals']
        u = min(support)
        signs[w] = {'supporting_originals':len(support),'all_have_intact_opposite_holder':True,
                    'one_shared_original':hex(u),'before':hex(support[u]),'after_opposite':hex(siblings[u])}
    return {'stream':group,'candidate_birth':age,'candidate':proposal,'recorded_payer':paid['payer'],
            'actually_submitted_as_listed':False,'observed':{'law':actual['knot'],'payer':actual['held_pair']},
            'pre_stage_sha256':a.digest(before),'candidate_stage_sha256':a.digest(future),
            'only_prior_holder_incidence':{'birth':intro,'law':intro_knot},'saved_gate_rejection':obligation,
            'gate_cells':gate_checks,'literal_signed_core_ledger':scored['checks'],
            'target':axes,'signed_siblings':signs,'omit65_old_source_bypass':chrono}


def exhaustive_fresh_lemma():
    # All 1,024 simple five-name rosters. Truth-table masks provide an independent check.
    width = 5
    triples = list(combinations(range(width+1),3))
    old = tuple(k for k in triples if width not in k)
    all_bits = (1 << (1 << (width+1))) - 1
    cells = {k: [0]*8 for k in triples}
    for u in range(1 << (width+1)):
        for k in triples:
            value = sum((u >> x & 1) << i for i,x in enumerate(k))
            cells[k][value] |= 1 << u
    masks = {k:all_bits ^ (p[0] | p[7]) for k,p in cells.items()}
    def honest(states, tests, written):
        return all(bool(states & group) == (i not in (0,7) or k not in written)
                   for k in tests for i,group in enumerate(cells[k]))
    valid = blocked_count = total = 0
    for ix in range(1 << len(old)):
        written = {k for i,k in enumerate(old) if ix >> i & 1}
        pre = all_bits
        for k in written:
            pre &= masks[k]
        if not honest(pre, old, written):
            continue
        valid += 1
        banned = blocker_pairs(sorted(written))
        for x,z in combinations(range(width),2):
            new = (x,z,width)
            permits = honest(pre & masks[new], triples, written | {new})
            assert permits == ((x,z) not in banned)
            total += 1
            blocked_count += not permits
    return {'all_5_name_rosters':1<<len(old),'faithful':valid,'fresh_last_law_checks':total,
            'rejected_by_common_pair_and_by_full_table':blocked_count}


def run():
    a, worlds = access.fixed()
    base = worlds['intact']
    raw = Path('research')/TICKET
    paid = archived(SCORE,raw/'one_birth_payment/receipts.json.gz')
    literal = archived(SCORE,raw/'one_birth/literal.json')
    passing = {(x['stream'],x['birth'],tuple(x['knot'])):x for x in literal['cases'] if x['primary']}
    assert set(passing) == {(g,b,(3,4,h)) for g,b,h,_ in CASES}
    cases = []
    for c in CASES:
        group, age, h, _ = c
        target = (group,age,(3,4,h))
        row, = [x for x in paid if (x['stream'],x['birth'],tuple(x['knot']))==target]
        tape = archived(SAMPLE,Path('artifacts')/TICKET/(TICKET+'-E001_free')/'streams'/f'stream-{group}'/'physical.json')
        cases.append(holder_entry(a,worlds,tape,c,row,passing[target]))
    blockers = blocker_pairs(base)
    inherited = []
    for p,expected in (((3,4),(12,23)),((4,25),(13,29))):
        reason, = blockers[p]
        assert reason['common_pair'] == expected
        freq = [x for x in paid if set(p) <= set(x['knot'])]
        assert not any(x['physical'] for x in freq)
        inherited.append({'pair':p, **reason, 'stage_indexing':'zero-based complete original-plus-growth roster',
                          'stages': ['starting index '+str(idx) if idx<34 else 'birth '+str(idx-33) for idx in reason['stage_indices']],
                          'listed_payer_spellings':len(freq),'listed_payer_spellings_passing_physical':0})
    return {'scope':'closed A391 sample, two literal positives and preexisting source laws; zero new proposals',
            'sealed_source':access.SEAL,'source_sha256':a.digest(base),'sample_seal':SAMPLE,'scored_seal':SCORE,
            'structural_options_seal':literal['options_seal'],'sample_payers':len(paid),'sample_literal_counts':literal['counts'],
            'all_seventeen_paid_payers':sum(x['all_seventeen'] for x in paid),'absolute_source_blockers':inherited,
            'current_source_all_old_pairs_with_common_thirds':len(blockers),
            'fresh_holder_gate_lemma_control':exhaustive_fresh_lemma(),'two_literal_positives':cases}


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    payload=(json.dumps(run(),sort_keys=True,separators=(',',':'))+'\n').encode()
    out=HERE/'refusals.json'
    if out.exists():
        assert out.read_bytes()==payload
    elif args.write:
        with out.open('xb') as f:f.write(payload)
    print(sha256(payload).hexdigest())
