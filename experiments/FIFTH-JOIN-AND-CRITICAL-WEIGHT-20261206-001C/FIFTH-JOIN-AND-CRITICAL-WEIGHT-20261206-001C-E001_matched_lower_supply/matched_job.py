"""Ordered, matched source and payment jobs for each archived physical lower."""
import os
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'

from collections import Counter
from itertools import combinations
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.sparse.csgraph import dijkstra
from pysat.solvers import Minisat22

from physical import (DirectedCosts, OUT, ROOT, TICKET, file_sha, four_parents, lower,
                      names, object_sha, read, save, source_rows, structural_bank)
from earlier import prepare
from original_projection import clauses, gray_word_queries
from pair_bank import STRATA, score_pairs
from paid_search import attempt


phase = 'source'
WEIGHTS = (100,374,800)
SIZES = (160,320,640)
TAPES = (0,1)
SOURCE_QUOTA = 262144
OUTER_QUOTA = 192
PAID_PER_STRATUM = 1


def setup(params):
    global phase
    phase = params['phase']
    assert phase in ('source','paid')


def cases():
    # All three weights interleave before the next size. Order is a docket,
    # not an early stop across distinct strata or source histories.
    for s in TAPES:
        for n in SIZES:
            for w in WEIGHTS:
                tag = f'w{w:03d}-s{s:02d}-n{n}'
                if phase == 'source':
                    yield tag, {'weight':w,'tape':s,'size':n}
                else:
                    path = OUT/'sources'/(tag+'-pairs.json.gz')
                    if not path.exists():
                        yield tag+'-source-incomplete', {'cell':tag,'grade':'source_incomplete'}
                        continue
                    record = read(path)
                    picks = record['fixed_upper_search_positions']
                    if not picks:
                        yield tag+'-no-nominee', {'cell':tag,'grade':'no_nominee_in_docket'}
                    for pos in picks:
                        yield tag+f'-{pos:04d}', {'cell':tag,'position':pos,'grade':'nominated'}


def step_observations(board, geometry):
    steps = dijkstra(geometry.graph, directed=False, unweighted=True).astype(np.int32)
    incidence = Counter(v for row in board.rows for v in row)
    pairs = Counter(pair for row in board.rows for pair in combinations(row,2))
    selvage = {v for p,n in pairs.items() if n==1 for v in p}
    closed = Counter(incidence[v] for v in range(board.n) if v not in selvage)
    return steps, {'ordinary_seed_0_eccentricity':int(steps[0].max()),'ordinary_diameter':int(steps.max()),
        'mean_whole_roster_eccentricity':float(steps.max(axis=1).mean()),
        'ordinary_seed_ball_sizes':{r:int(np.count_nonzero(steps[0]<=r)) for r in (1,2,4,8)},
        'ordinary_mean_ball_sizes':{r:float((steps<=r).sum(axis=1).mean()) for r in (1,2,4,8)},
        'closed_names':sum(closed.values()), 'closed_knot_count_histogram':closed, 'selvage_names':len(selvage)}


def checked_nominees(board, geometry, steps, roles, pairs):
    memo = {}
    for position in pairs['fixed_upper_search_positions']:
        row = pairs['docket'][position-1]
        assert not row['failed_pre_top_criteria']
        a,b = (prepare(roles[i]) for i in row['ordered_role_ids'])
        supports = []
        for side in (a,b):
            axes = tuple(names(side.observed))
            if axes not in memo:
                with Minisat22(bootstrap_with=clauses(board.rows)) as solver:
                    target = 1 << (len(axes)-1)
                    examined, missing, _ = gray_word_queries(solver,axes,target)
                    assert examined == target and not missing
                    memo[axes] = target
            supports.append({'axes':axes,'signed_half_words_checked_by_independent_sat':memo[axes]})
        x = row['shared']
        signed = row['signed']
        assert signed['signed_lower_returns']==16 and len(set(a.cuts+b.cuts))==16
        participating = tuple(sorted({v for k in a.cuts+b.cuts for v in board.rows[k]}))
        measured = tuple(names(a.observed|b.observed))
        row['matched_support_distances'] = {
            'original_count':len(measured),'distinct_names_in_sixteen_written_causes':len(participating),
            'ordinary_radius_from_shared_over_originals':int(steps[x,list(measured)].max()),
            'ordinary_radius_from_shared_over_causes':int(steps[x,list(participating)].max()),
            'ordinary_diameter_of_measured_names':int(steps[np.ix_(measured,measured)].max()),
            'ordinary_diameter_of_sixteen_cause_names':int(steps[np.ix_(participating,participating)].max())}
        row['independent_parent_originals']=supports
        if row['stratum'] in STRATA[:2]:
            exact = geometry.score(x,tuple(names(a.observed)),tuple(names(b.observed)),literal=True)
            assert exact == row['originals']['route_checks']


def run_source(case, payload):
    started = perf_counter()
    board = lower(payload['weight'],payload['tape'],payload['size'])
    assert board.name == case
    geometry = DirectedCosts(board.rows)
    steps, observations = step_observations(board,geometry)
    sources = OUT/'sources'
    bank_path = sources/(case+'-bank.json.gz')
    pair_path = sources/(case+'-pairs.json.gz')
    if bank_path.exists():
        bank = read(bank_path)
        assert bank['base_sha256']==board.source['base_sha256']
        roles = bank['roles']
    else:
        leaf, stage1 = source_rows(board.rows,geometry)
        t1=perf_counter()
        parents,variants,stage2 = four_parents(board.rows,leaf)
        t2=perf_counter()
        counts,roles,frame_seconds = structural_bank(board,parents,variants,geometry,quota=SOURCE_QUOTA,
                                                     identity=f's{payload["tape"]:02d}-n{board.n}')
        bank=board.document() | {'inventory':{'first':stage1,'four':stage2,'distinct_four_role_variants':len(variants)},
              'bank':{'counters':dict(counts)},'roles':roles,'ordinary_steps':observations,
              'seconds':{'first':t1-started,'four':t2-t1,'inner_with_physical_certificates':perf_counter()-t2,
                         'inner_structural_index':frame_seconds}}
        del parents,variants,leaf
        save(bank_path,bank)
    bank_sum=file_sha(bank_path)
    if pair_path.exists():
        pairs=read(pair_path)
        assert pairs['bank_artifact_sha256']==bank_sum
    else:
        pairs=score_pairs(geometry,board,roles,structural_limit=OUTER_QUOTA,paid_limit=PAID_PER_STRATUM)
        checked_nominees(board,geometry,steps,roles,pairs)
        pairs=board.document() | {'bank_artifact_sha256':bank_sum,**pairs}
        save(pair_path,pairs)
    return {'cell':case,'source_sha256':bank_sum,'pair_sha256':file_sha(pair_path),'n_older_knots':len(board.rows),
            'inner':bank['bank']['counters'],'outer':pairs['exact_within_bank_structural_count'],
            'scored':pairs['fixed_reached_by_stratum'],'signed_outcomes':pairs['outcomes'],
            'paid_nominations':pairs['fixed_upper_search_positions'],'seconds':perf_counter()-started,
            'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}


def run_paid(case,payload):
    if payload['grade'] != 'nominated':
        return {'status':payload['grade'],'cell':payload['cell'],'paid_attempts':0}
    tag,pos=payload['cell'],payload['position']
    src=OUT/'sources'/(tag+'-bank.json.gz')
    pairs=OUT/'sources'/(tag+'-pairs.json.gz')
    target=OUT/'paid'/tag/f'{pos:04d}.json.gz'
    bindings={'bank_sha256':file_sha(src),'docket_sha256':file_sha(pairs)}
    if target.exists():
        result=read(target)
        assert result['bindings']==bindings
    else:
        source,d = read(src),read(pairs)
        assert pos in d['fixed_upper_search_positions'] and d['bank_artifact_sha256']==bindings['bank_sha256']
        offer=d['docket'][pos-1]
        left,right=(source['roles'][i] for i in offer['ordered_role_ids'])
        result=attempt(source,offer,left,right,bindings)
        save(target,result)
    return {'cell':tag,'position':pos,'stratum':result['conditional_route_row']['stratum'],
            'status':result['status'],'paid_attempts':1,'receipt_sha256':file_sha(target),
            'parent_outcomes':[r['results'][0]['outcome'] for r in result['parent_checks']],
            'seconds':result['elapsed_seconds'],'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss}


def run(case,payload):
    return run_source(case,payload) if phase=='source' else run_paid(case,payload)
