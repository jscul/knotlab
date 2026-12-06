"""Apply the exact split count to a frozen cell of original parent pairs."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from gzip import compress
from hashlib import sha256
import json
from pathlib import Path
import resource
import sys
from time import perf_counter
from unittest.mock import patch

from splitting import Lower, bits, mask


HERE = Path(__file__).resolve().parent
ROOT = Path.cwd() if HERE.name=='splitting-counts-b' else HERE.parents[2]
TICKET = 'SPLITTING-COUNTS-20261206-001B'
FAMILY = TICKET+'-E001_hidden_splits'
OUT = ROOT/'artifacts'/TICKET/FAMILY
PRIOR = 'ALTERNATE-THINNINGS-20261206-001B'
PRIOR_DIR = Path('experiments')/PRIOR/(PRIOR+'-E001_collision_prediction')
LAST = 'LAST-TWENTY-TWO-20261206-001B'
LAST_OUT = Path('artifacts')/LAST/(LAST+'-E001_separation')
SOURCE_SEAL = '5db4faddcb6f47169559b2d206edd5dcbd39cd07'
sys.path.insert(0,str(ROOT/PRIOR_DIR))
import archive as prior
from collision import Source,require


FRAMES = ('d3-1-34','d3-2-39','d3-0-39','d3-0-51','d3-2-51','d3-2-thinned','d3-0-thinned',
          'd4-0-51','d4-2-thinned','d4-0-thinned','d4-2-thinned-additions')
CONTROLLED = {'d3-0-51':15,'d3-2-thinned':796,'d3-0-thinned':70}
D4_COUNTS = {'d4-0-51':17,'d4-2-thinned':7059,'d4-0-thinned':491,'d4-2-thinned-additions':53529}


def publish(path,data):
    blob = compress((json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode(),compresslevel=6,mtime=0)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:
        f.write(blob)
    return sha256(blob).hexdigest()


def inputs(seal):
    design = prior.Archive(ROOT,seal)
    contract = design.read(Path('experiments')/TICKET/FAMILY/'contract.json')
    archive = prior.Archive(ROOT,SOURCE_SEAL)
    require(contract['status']=='Frozen' and contract['input_revision']==archive.seal,'wrong active design or predecessor')
    for path,digest in contract['input_sha256'].items():
        governing = design if path.startswith('research/SPLITTING-COUNTS-20261206-001') else archive
        governing.blob(path)
        require(governing.reads[path]==digest,('changed frozen dependency',path))
    archive.verify_local_legacy(tuple(PRIOR_DIR/n for n in ('archive.py','collision.py','occupancy.py')))
    return design,archive


def key(left,right):
    return min(left,right),max(left,right)


def decode_grade(full):
    return 'full' if full else 'blocked'


def exact_label(value):
    return 'infinite' if value is None else value


def direct_rows_record(part, source):
    return [source.physical[v] for v in bits(part)]


class Census:
    def __init__(self,source,retain_occurrences):
        self.source = source
        self.lower = Lower(source.base,source.n)
        self.unique = {}
        self.strata = Counter()
        self.retain = retain_occurrences
        self.occurrences = []
        self.examples = {}
        self.count = 0

    def add(self, identity, left, right, grade, reference, *, paid=None, scopes=('all',)):
        pair = key(left,right)
        entry = self.unique.get(pair)
        if entry is None:
            split = self.lower.split(*pair)
            entry = len(self.unique),split,Counter()
            self.unique[pair] = entry
        number,split,rollup = entry
        result = decode_grade(grade=='full')
        rollup[result] += 1
        self.count += 1
        group = split.hidden,exact_label(split.protected),result
        self.strata[group] += 1
        self.examples.setdefault(group,(identity,number,reference))
        if self.retain:
            self.occurrences.append([identity,number,grade,reference,paid,scopes])
        return split

    def report(self):
        def order(section):
            return sorted(section,key=lambda entry:(entry[0],entry[1]=='infinite',str(entry[1]),entry[2]))

        signatures = []
        for (a,b),(number,score,tally) in self.unique.items():
            require(number==len(signatures),'the replaying signature index changed')
            signatures.append({'measured_physical':(direct_rows_record(a,self.source),direct_rows_record(b,self.source)),
                               'minimum_hidden':score.hidden,'protected_endpoints':exact_label(score.protected),
                               'minimum_separator_physical':direct_rows_record(score.cut,self.source),
                               'forced_hidden_physical':direct_rows_record(score.mandatory,self.source),
                               'additional_maxflow':score.flow,'direct_measured_pairs_physical':[
                                   [self.source.physical[u],self.source.physical[v]] for u,v in score.direct_pairs],
                               'direct_measured_knot_rows0':score.direct_rows,'outcomes':dict(tally)})
        require(sum(self.strata.values())==sum(sum(tally.values()) for _,_,tally in self.unique.values())==self.count,
                'wrong physical denominator after memoization')
        return {'physical_encounters':self.count,'distinct_measured_role_pairs':len(self.unique),
                'strata_hidden_protected_outcome_encounters':[[*g,self.strata[g]] for g in order(self.strata)],
                'signature_inventory':signatures,
                'first_examples_hidden_protected_outcome':[[*g,self.examples[g]] for g in order(self.examples)],
                'occurrence_schema':['archived_identity','signature_index0','older_word_grade','reference','paid','eligible_scopes'],
                'occurrences':self.occurrences if self.retain else None}


def paid_index(archive,cell):
    if cell not in CONTROLLED:
        return {}
    old = archive.read(LAST_OUT/'controls.json.gz')['certified_paid_comparison']
    tag = '-'.join(cell.split('-')[1:])
    ref = f'stream-{tag}'
    officials = [r for r in old['rows'] if r['case'].startswith(ref+'-eight-')]
    result = {tuple(sorted(r['physical_variant_ids'])):{'case_id':r['case'],'disposition':r['paid_status']} for r in officials}
    require(len(result)==len(officials)==CONTROLLED[cell],('incomplete controlled eight-cause roster',cell))
    return result


def sampled_d3(archive,cell):
    read = archive.read(LAST_OUT/f'{cell}.json.gz')
    old = read['results']
    if cell=='d3-1-34':
        base = archive.read(prior.RES_D/'referee/complete_34.json.gz')['source']
        source = Source(base['roster'],base['physical_name_for_original_index'])
    else:
        _,i,target = cell.split('-')
        source,_,_ = prior.old_draws(archive,int(i),target)
    require(list(source.physical)==read['physical_names'],'the retained lower numbering changed')
    index = paid_index(archive,cell)
    paid = set()
    observer = Census(source,True)
    for oldrow in old['records']:
        sides = [mask(names) for names in oldrow['retained_indices']]
        result = index.get(tuple(sorted(oldrow['identity'])))
        if result is not None:
            require(oldrow['grade']=='full','a paid controlled case has a blocked archived original word')
            paid.add(result['case_id'])
        observer.add(oldrow['identity'],*sides,oldrow['grade'],oldrow['archive_ref'],paid=result)
    require(len(paid)==len(index) and sum(n for (h,p,g),n in observer.strata.items() if g=='full')==len(index),
            ('open cases and original paid screen disagree',cell))
    return source,observer,read['frame']


def exact_39(archive):
    path = prior.ART_D/'group_distance_2_39.json.gz'
    data = archive.read(path)
    origin = data['source_receipt']['physical_name_for_original_index']
    source = Source(data['base'],origin)
    _,variants = prior.existing_roles(archive,source,expected_variants=data['physical_variants_in_canonical_order'],
                                      expected_registry=data['parents_sha256'])
    value = next(entry for entry in data['payloads'] if entry['path'].endswith('_spellings.bin.gz'))
    blob = archive.blob(value['path'])
    require(archive.reads[value['path']]==value['sha256'] and data['spellings']['fields_little_endian']==prior.PACKED_39.format,
            'the exact role spool representation changed')
    observer = Census(source,False)
    cache = {}
    for i,(a,b,obstruction,common,_b,_d0,_d1,_roles) in enumerate(prior.packed_rows(blob),1):
        if a not in cache:
            cache[a] = mask(variants[a].names)
        if b not in cache:
            cache[b] = mask(variants[b].names)
        left,right = cache[a],cache[b]
        require((left&right)==1<<common and obstruction!=0, ('unexpected role or full word count on prior exact tape',i))
        observer.add((a,b),left,right,'blocked',i)
    require(observer.count==3127874 and len(observer.unique)==28960,'the exact prior measured-side census changed')
    frame = archive.read(LAST_OUT/'d3-2-39.json.gz')['frame']
    frame['spool_identity'] = value
    frame['signed_registry_sha256'] = data['parents_sha256']
    return source,observer,frame


class KnownGrades:
    def __init__(self):
        self.classes = Counter()


class DepthFour(Census):
    def __init__(self,source):
        super().__init__(source,True)
        self.statistics = defaultdict(KnownGrades)

    def compare(self,first,second,full,*,scopes=('all',),ref=None):
        grade,witness = self.source.classify(first.retained|second.retained,full)
        require(grade in ('direct','two'),('old depth-four original word grade is not bounded by its short certificate',ref,witness,grade))
        split = self.add([first.identity,second.identity],first.retained,second.retained,grade,ref,scopes=scopes)
        require(split.protected!=0,'full individual sides and a blocked join cannot have a protected split of zero')
        for scope in scopes:
            self.statistics[scope].classes[grade] += 1
        return grade


def depth_four(archive,cell):
    with patch.object(prior,'Comparison',DepthFour):
        if cell=='d4-2-thinned-additions':
            result = prior.d4_new(archive)
        else:
            _,i,target = cell.split('-')
            result = prior.d4_old(archive,int(i),target)
    require(result[1].count==D4_COUNTS[cell],('did not exhaust the depth-four eligible denominator',cell))
    return result


def run(cell,seal):
    started = perf_counter()
    design,archive = inputs(seal)
    if cell=='d3-2-39':
        source,observer,frame = exact_39(archive)
    elif cell.startswith('d3'):
        source,observer,frame = sampled_d3(archive,cell)
    else:
        source,observer,frame = depth_four(archive,cell)
    data = {'cell':cell,'frame':frame,'names':source.n,'knots':source.knots,'results':observer.report(),
            'design_seal':design.seal,'design_sha256':design.reads,'archive_seal':archive.seal,'archive_sha256':archive.reads,
            'new_growth_proposals':0,'elapsed_s':perf_counter()-started,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'code_sha256':{n:sha256((HERE/n).read_bytes()).hexdigest() for n in ('splitting.py','score_archive.py')}}
    path = OUT/f'{cell}.json.gz'
    digest = publish(path,data)
    print(json.dumps({'cell':cell,'path':str(path.relative_to(ROOT)),'sha256':digest,'seconds':perf_counter()-started,
                      'physical_encounters':observer.count,'distinct_signatures':len(observer.unique),
                      'hidden_minmax':[min(h for h,_,_ in observer.strata),max(h for h,_,_ in observer.strata)],
                      'protected_infinite':sum(n for (h,p,g),n in observer.strata.items() if p=='infinite')},sort_keys=True),flush=True)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--cell',choices=FRAMES,required=True)
    parser.add_argument('--seal',required=True)
    args = parser.parse_args()
    run(args.cell,args.seal)
