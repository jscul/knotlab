"""Recover the same enrolled physical ranks on the published 1,280-name lower."""

from contextlib import ExitStack
from functools import lru_cache
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from time import perf_counter
from unittest.mock import patch
import os
import sys

os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
FAMILY=Path(__file__).resolve().parent
ROOT=FAMILY.parents[2]
TICKET=FAMILY.parent.name
OUT=ROOT/'artifacts'/TICKET/FAMILY.name
PRIOR='FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001'
D=ROOT/'experiments'/(PRIOR+'D')/(PRIOR+'D-E001_fifth_level')
C=ROOT/'experiments'/(PRIOR+'C')/(PRIOR+'C-E001_matched_lower_supply')
sys.path[:0]=[str(D),str(C)]

import fifth_large_bank as old
import panel_cycles
import screen_catalogue
from fifth_large_sources import GROWTH, PLAN
from fourth_archive import DirectedCosts, RESULTS, Section, file_sha, object_sha, read, save
from lower_frames import Lower


TARGET='w100-s00-n1280-via0037'
CALIBRATION='w100-s00-n1280-via0123'
KNOWN_BASE='daef9bc7b18a6bc66549ef6fcd1f377c4b20ed146ec1409dc1795f0a61f9ffd4'
KNOWN_GROWTH='84e82d91720bc117781e16496aa7c74775e4074bb703142d9fc758988a90df3f'


def bound_layer(name):
    plan=read(PLAN)
    assert plan['same_native_growth_sha256']==file_sha(GROWTH)==KNOWN_GROWTH
    raw=read(GROWTH)['checkpoints']['1280']
    base=tuple(map(tuple,raw['base']))
    assert len(base)==1665 and plan['base_sha256']==object_sha(base)==raw['base_sha256']==KNOWN_BASE
    frame,=tuple(f for f in plan['opened_frames'] if f['frame']==name)
    receipt={'native_growth':str(GROWTH.relative_to(ROOT)),'native_growth_sha256':KNOWN_GROWTH,'fixed_payers':frame['payers'],
             'plan_sha256':file_sha(PLAN),'frame':frame,'actual_lower_knot_count':len(base)}
    return Lower(name,raw['names'],base,tuple(range(raw['names'])),receipt),tuple(map(tuple,frame['payers']))


class SingleOmissions:
    """An UNSAT core proves which single-row deletions can possibly restore a fixed word."""

    def __init__(self, board):
        self.board=board
        self.plain=old.PlainCohorts(board)
        self.intact=lru_cache(maxsize=65536)(self._intact)
        self.core=lru_cache(maxsize=65536)(self._core)
        self.deleted=lru_cache(maxsize=65536)(self._deleted)

    @staticmethod
    def literals(pins):
        return tuple(v+1 if bit else -v-1 for v,bit in pins)

    def _intact(self, pins):
        return self.plain.solver.solve(assumptions=self.literals(pins))

    def _core(self, pins):
        board=self.board
        assert not board.board.solve(assumptions=[*board.guards,*self.literals(pins)])
        return frozenset(v-board.width-1 for v in board.board.get_core() if v>board.width)

    def _deleted(self,pins,cut):
        return self.plain.for_cut(cut).solve(assumptions=self.literals(pins))

    def for_reference(self, board):
        assert board is self.board
        @lru_cache(maxsize=32768)
        def permits(pins,omitted=None):
            if pins is None:
                return False
            if self.intact(pins):
                return True
            if omitted is None or omitted not in self.core(pins):
                return False
            return self.deleted(pins,omitted)
        return permits

    def close(self):
        self.plain.close()
        for cached in (self.intact,self.core,self.deleted):
            cached.cache_clear()


def make_sources(layer,payers):
    with Section(layer.rows) as board, ExitStack() as stack:
        checks=SingleOmissions(board)
        stack.callback(checks.close)
        with patch.object(screen_catalogue,'presence',checks.for_reference):
            sources,first=old.first_joins(board,payers)
        parents,second=old.older_parents(board,sources)
    return sources,parents,(first,second)


def read_ranks(layer,parents,nominal=250000,per_bin=256):
    geometry=DirectedCosts(layer.rows)
    with patch.object(panel_cycles,'OUT',OUT):
        reading=panel_cycles.CyclicReading(geometry.distances)
    class ExactScreen:
        def __init__(self,rows,limits):
            assert rows==layer.rows and limits.exact_words>=2**12
        def __enter__(self):
            return reading
        def __exit__(self,*exc):
            pass
    with patch.object(old,'OriginalScreen',ExactScreen):
        return old.read_structural_bank(layer,parents,nominal_limit=nominal,bin_limit=per_bin)


def source_document(layer,payers):
    then=perf_counter()
    sources,parents,counts=make_sources(layer,payers)
    split=perf_counter()
    source_index={id(row):i for i,row in enumerate(sources)}
    first_ids=[(s.public,s.signs,s.feeds,s.cuts) for s in sources]
    parent_ids=[(tuple(source_index[id(s)] for s in p.leaves),p.pins,sorted(p.public),p.cuts,sorted(p.footprint)) for p in parents]
    save(OUT/'earlier_stage.json',{'frame':layer.name,'held_public_pairs':payers,'base_sha256':KNOWN_BASE,
        'sources':len(sources),'four_cause_parents':len(parents),'ordered_sources_sha256':object_sha(first_ids),
        'ordered_parents_sha256':object_sha(parent_ids),'first_counts':counts[0],'parent_counts':counts[1],
        'elapsed_seconds':split-then})
    del first_ids,parent_ids
    bank,roles=read_ranks(layer,parents)
    return layer.document()|{'bounds':{'earlier':counts[0],'older':counts[1]},'bank':bank,'roles':roles,
         'phase_seconds':{'sources_and_parent_build':split-then,'eight_cause_bank':perf_counter()-split},
         'peak_kib':getrusage(RUSAGE_SELF).ru_maxrss}
