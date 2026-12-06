"""Score recorded parent pairs on fixed original incidence components."""

from collections import Counter, defaultdict
from gzip import compress
from hashlib import sha256
import json
from pathlib import Path
import resource
import sys
from time import perf_counter
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = 'ALTERNATE-THINNINGS-20261206-001B'
PRIOR_DIR = ROOT/'experiments'/PRIOR/(PRIOR+'-E001_collision_prediction')
PRIOR_ART = Path('artifacts')/PRIOR/PRIOR_DIR.name
TICKET = 'LAST-TWENTY-TWO-20261206-001B'
OUT = ROOT/'artifacts'/TICKET/HERE.name
DESIGN = 'bc47567754b30aae093cb3f97422c6d3c2bd061e'
SOURCE = 'debb3048e0285c6b01958c8695505a0191c65991'
sys.path[:0] = [str(HERE),str(PRIOR_DIR)]

import archive as prior
from collision import require
from incidence import COVERAGE, FLAGS, Lower, Part, compare, coverage, names


CELL_ORDER = ('d4-0-51','d3-1-34','d4-2-thinned','d4-0-thinned','d4-2-thinned-additions',
              'd3-2-39','d3-0-39','d3-2-51','d3-0-51','d3-2-thinned','d3-0-thinned')
D4_ELIGIBLE = {'d4-0-51':17,'d4-2-thinned':7059,'d4-0-thinned':491,'d4-2-thinned-additions':53529}


def study_inputs():
    design = prior.Archive(ROOT,DESIGN)
    contract = design.read((HERE/'contract.json').relative_to(ROOT))
    require(contract['input_revision']==SOURCE, 'wrong archive revision for the frozen separation study')
    archive = prior.Archive(ROOT,SOURCE)
    for path,expected in contract['input_sha256'].items():
        authority = design if path.startswith('research/LAST-TWENTY-TWO-20261206-001') else archive
        authority.blob(path)
        require(authority.reads[path]==expected, ('frozen separation input changed',path))
    archive.verify_local_legacy(tuple((PRIOR_DIR/name).relative_to(ROOT) for name in ('archive.py','collision.py','occupancy.py')))
    return design,archive


def publish(path, data):
    blob = compress((json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode(),mtime=0)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:
        stream.write(blob)
    return {'path':str(path.relative_to(ROOT)),'sha256':sha256(blob).hexdigest()}


def sample_positions(eligible, limit=256):
    count = min(eligible,limit)
    return tuple((2*j+1)*eligible//(2*count) for j in range(count))


class Grades:
    def __init__(self):
        self.classes = Counter()


class Census:
    """Consumer of the preceding sealed archive replay, before any model fit."""

    def __init__(self, source, cell):
        self.cell = cell
        self.source = source
        self.lower = Lower(source.base,source.n)
        self.parts = {}
        self.statistics = defaultdict(Grades)
        self.groups = Counter()
        self.covered = defaultdict(Counter)
        self.examples = {}
        self.records = []
        self.position = 0
        self.sample = set(sample_positions(D4_ELIGIBLE[cell])) if cell in D4_ELIGIBLE else None

    def part(self, raw):
        if raw.identity not in self.parts:
            self.parts[raw.identity] = Part.archived(raw)
        return self.parts[raw.identity]

    def compare(self, first, second, full, *, scopes=('all',), ref=None):
        grade,_ = self.source.classify(first.retained|second.retained,full)
        require(grade!='unknown','an archived projection lacks an exact grade')
        for scope in scopes:
            self.statistics[scope].classes[grade] += 1
        position = self.position
        self.position += 1
        if self.sample is not None and position not in self.sample:
            return grade
        left,right = self.part(first),self.part(second)
        fixed,values,a,b = compare(self.lower,left,right)
        self.groups[fixed,grade,values] += 1
        counts = (coverage(left,a,b,fixed),coverage(right,b,a,fixed))
        for side,side_counts in enumerate(counts):
            accumulator = self.covered[side,grade]
            for label,integers in side_counts.items():
                for tag,amount in zip(COVERAGE,integers,strict=True):
                    accumulator[label,tag] += amount
        key = grade,values
        if self.cell!='d3-2-39' or key not in self.examples:
            detail = {'eligible_index0':position,'archive_ref':ref,'identity':[left.identity,right.identity],
                      'shared_original_index':fixed,'grade':grade,'scopes':scopes,'flags':values,
                      'retained_indices':[tuple(names(p.retained)) for p in (left,right)],
                      'required_knot_indices':[tuple(names(p.cuts)) for p in (left,right)],
                      'required_components':[a.causes,b.causes],'measured_components':[a.measured,b.measured],
                      'coverage':counts}
            if self.cell!='d3-2-39':
                self.records.append(detail)
            self.examples.setdefault(key,detail)
        return grade

    def report(self):
        considered = sum(self.groups.values())
        require(considered==(self.position if self.sample is None else len(self.sample)), 'separation sample was incomplete')
        return {'population_grade_counts':dict(self.statistics['all'].classes),'population_roles':self.position,
                'compared_roles':considered,'sample_rule':'midpoint eligible ranks, zero-based' if self.sample is not None else None,
                'flag_order':FLAGS,'coverage_class_order':COVERAGE,
                'groups_by_shared_original_grade_flags':[[r,g,data,count] for (r,g,data),count in sorted(self.groups.items())],
                'name_coverage_totals_by_side_and_grade':[[side,grade,[[name,c,n] for (name,c),n in sorted(v.items())]]
                                                         for (side,grade),v in sorted(self.covered.items())],
                'component_original_indices_by_fixed_index':{r:[tuple(names(m)) for m in self.lower.fix(r).component_variables]
                                                              for r in sorted({r for r,_,_ in self.groups})},
                'records':self.records if self.cell!='d3-2-39' else None,'examples':list(self.examples.values())}


def compare_archive(cell, archive):
    with patch.object(prior,'Comparison',lambda source:Census(source,cell)):
        if cell=='d3-1-34':
            return prior.first_34(archive)
        if cell=='d3-2-39':
            return prior.exact_39(archive,lambda _:None)
        if cell=='d4-2-thinned-additions':
            return prior.d4_new(archive)
        depth,history,target = cell.split('-')
        read = prior.eighth_sample if depth=='d3' else prior.d4_old
        return read(archive,int(history),target)


def verify_previous(cell, report, archive):
    old = archive.read(PRIOR_ART/f'{cell}.json.gz')['results']['statistics']['all']
    require(report['population_grade_counts']==old['blocker_classes'], ('closed original-word grade changed',cell))
    groups = report['groups_by_shared_original_grade_flags']
    if cell.startswith('d3'):
        for metric in ('hidden_measured_by_other','hidden_measured_by_other_exclusive'):
            actual = sum(count for _,_,flags,count in groups if flags[FLAGS.index(metric)])
            field = 'any_hidden_to_other' if metric=='hidden_measured_by_other' else 'some_exclusive_hidden_to_other'
            require(actual==old['counts'][field], ('closed hidden-name overlap changed',cell,metric))
    else:
        require(report['population_roles']==D4_ELIGIBLE[cell], ('depth-four eligible archive was not exhausted',cell))


def cases():
    for cell in CELL_ORDER:
        yield cell,{}


def run(case_id, payload):
    started = perf_counter()
    design,archive = study_inputs()
    path = OUT/f'{case_id}.json.gz'
    if path.exists():
        require(case_id in CELL_ORDER, 'unregistered data preexist the requested cell')
        return {'path':str(path.relative_to(ROOT)),'sha256':sha256(path.read_bytes()).hexdigest(),'reused_existing':True}
    source,check,frame = compare_archive(case_id,archive)
    report = check.report()
    verify_previous(case_id,report,archive)
    payload = {'cell':case_id,'frame':frame,'depth':int(case_id[1]),'names':source.n,'knots':source.knots,
               'physical_names':source.physical,'results':report,'elapsed_s':perf_counter()-started,
               'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'new_physical_proposals':0,
               'design_seal':design.seal,'design_sha256':design.reads,'archive_seal':archive.seal,'archive_sha256':archive.reads,
               'code_sha256':{name:sha256((HERE/name).read_bytes()).hexdigest() for name in ('job.py','incidence.py')}}
    return publish(path,payload)|{'elapsed_s':payload['elapsed_s'],'peak_rss_kib':payload['peak_rss_kib'],
                                  'compared':report['compared_roles'],'eligible':report['population_roles']}
