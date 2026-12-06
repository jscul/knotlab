"""Census of erased rooted views and paid reference menus across fixed histories."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import contextmanager
import gzip
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
from resource import getrusage, RUSAGE_SELF
from time import perf_counter, process_time

from histories import ROOT, NINE, FRESH, SPELLINGS, families, nine
from rooted import canonicalize, induced_views, name_graph


RADII = tuple(range(1,11))


@contextmanager
def compressed_text(path):
    pending = path.with_suffix(path.suffix+'.pending')
    with pending.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=6) as archive:
            with TextIOWrapper(archive,encoding='utf-8') as text:
                yield text
    pending.replace(path)


def dump_compressed(path, data):
    with compressed_text(path) as text:
        json.dump(data,text,separators=(',',':'))
        text.write('\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def action_kind(images):
    actions = images[0]
    if not actions:
        return 'idle'
    assert len(actions) == 1
    return 'fresh' if actions == (FRESH,) else 'old'


def scopes(cohort,written,clipped):
    if cohort == 'distinct':
        yield 'distinct_all'
        if written <= 98:
            yield 'distinct_through_98'
        if written <= 242:
            yield 'distinct_through_242'
        if written >= 3:
            yield 'distinct_after_bootstrap_age'
        return
    yield 'uniform_all'
    if written <= 98:
        yield 'uniform_through_98'
    if written <= 242:
        yield 'uniform_through_242'
    if written <= 2:
        yield 'uniform_bootstrap'
    else:
        yield 'uniform_after_bootstrap'
        if clipped:
            yield 'uniform_after_bootstrap_clipped'


class ClassRead:
    def __init__(self):
        self.counts = Counter()
        self.first = {}

    def add(self,image,amount,observer):
        self.counts[image] += amount
        self.first.setdefault(image,observer)


class Ledger:
    def __init__(self):
        self.keys = {}
        self.images = {}
        self.by_scope = defaultdict(lambda:defaultdict(dict))
        self.top_witness = {}
        self.complete = Counter()
        self.payer_rows = Counter()
        self.radius_cells = Counter()
        self.frame_data = {}

    def score(self,cohort,frames,record):
        frame = frames[0]
        self.frame_data[cohort,frame.written] = frame
        self.complete[cohort] += len(frames)
        self.payer_rows[cohort] += len(frame.singly_held)*len(frames)
        self.radius_cells[cohort] += len(frame.singly_held)*len(frames)*len(RADII)
        graph = name_graph(frame.n,frame.rows)
        oracle = frame.choices()
        all_choices = [x.choices() for x in frames]
        for payer in frame.singly_held:
            raw = oracle.get(payer,())
            panels = []
            for r,(view,inside,written) in enumerate(induced_views(frame.rows,graph,payer,RADII[-1]),1):
                view_id = self.keys.setdefault(view.key,len(self.keys))
                assert all(v == FRESH or v in view.maps[0] for v in raw)
                images = view.action_images(raw)
                image_id = self.images.setdefault(images,len(self.images))
                panels.append([view_id,image_id,inside,written])
                if len(images) > 1:
                    assert action_kind(images) == 'old'
                for scope in scopes(cohort,frame.written,inside < frame.n):
                    table = self.by_scope[scope][r]
                    cell = table.setdefault(view_id,ClassRead()) if view_id not in table else table[view_id]
                    observer = (cohort,frame.written,payer,r,images,inside,written)
                    self.update_witnesses(scope,r,cell,images,observer)
                    cell.add(images,len(frames),observer)
            for spell, choices in enumerate(all_choices):
                image = SPELLINGS[spell] if cohort == 'uniform' else tuple(range(3))
                physical = tuple(sorted(image[v] if v < 3 else v for v in payer))
                physical_menu = choices.get(physical,())
                assert tuple(sorted(image[v] if 0 <= v < 3 else v for v in raw)) == physical_menu
                record.write(json.dumps([cohort,frame.written,spell,*physical,physical_menu,panels],separators=(',',':'))+'\n')

    def update_witnesses(self,scope,r,cell,images,current):
        if len(images)>1:
            self.top_witness.setdefault((scope,r,'target_moved_by_automorphism'),(current,current))
        if images in cell.first:
            return
        kind = action_kind(images)
        for other,observed in cell.first.items():
            other_kind = action_kind(other)
            self.top_witness.setdefault((scope,r,'menu_orbit_conflict'),(observed,current))
            if (kind=='idle') != (other_kind=='idle'):
                self.top_witness.setdefault((scope,r,'act_idle_conflict'),(observed,current))
            if {kind,other_kind} == {'fresh','old'}:
                self.top_witness.setdefault((scope,r,'fresh_old_conflict'),(observed,current))
            if kind == other_kind == 'old':
                self.top_witness.setdefault((scope,r,'different_old_orbits'),(observed,current))

    def summarize(self):
        result = {}
        for scope, tables in sorted(self.by_scope.items()):
            panels = result.setdefault(scope,{})
            for r,table in sorted(tables.items()):
                metrics = Counter()
                for cell in table.values():
                    counts = cell.counts
                    members = counts.total()
                    by_kind = Counter()
                    for images,count in counts.items():
                        by_kind[action_kind(images)] += count
                    metrics['rows'] += members
                    metrics['idle'] += by_kind['idle']
                    metrics['fresh'] += by_kind['fresh']
                    metrics['old'] += by_kind['old']
                    invariant = {images[0]: count for images,count in counts.items() if len(images)==1}
                    metrics['best_invariant_exact_matches'] += max(invariant.values(),default=0)
                    metrics['invariant_exactly_decided_rows'] += members if len(counts)==len(invariant)==1 else 0
                    if list(by_kind) != ['idle'] and len(counts)==len(invariant)==1:
                        metrics['exactly_decided_enabled_rows'] += members
                    for field,has in (
                        ('act_idle_conflict', bool(by_kind['idle'] and (by_kind['fresh'] or by_kind['old']))),
                        ('action_kind_conflict', len(by_kind)>1),
                        ('fresh_old_conflict', bool(by_kind['fresh'] and by_kind['old'])),
                        ('different_old_orbits', sum(action_kind(images)=='old' for images in counts)>1),
                        ('menu_orbit_conflict', len(counts)>1),
                        ('target_moved_by_automorphism', any(len(images)>1 for images in counts)),
                    ):
                        metrics[f'classes_{field}'] += has
                        metrics[f'rows_in_{field}_classes'] += members if has else 0
                    metrics['old_rows_moved_by_automorphism'] += sum(count for images,count in counts.items() if len(images)>1)
                panels[r] = {'classes':len(table),**metrics}
        return result

    def witness_part(self,ref):
        cohort, written, payer, radius, images, inside, rows = ref
        frame = self.frame_data[cohort,written]
        graph = name_graph(frame.n,frame.rows)
        canonical,got_n,got_m = list(induced_views(frame.rows,graph,payer,radius))[-1]
        assert (got_n,got_m) == (inside,rows)
        real_actions = frame.choices().get(payer,())
        assert canonical.action_images(real_actions)==images
        return canonical, {'cohort':cohort,'written':written,'spelling':0,'payer':payer,
                           'radius':radius,'visible_names':inside,'visible_knots':rows,'source_names':frame.n,
                           'physical_actions':real_actions,'source_menu_on_payer':[x for x in frame.offers if x[0] == payer],
                           'visible_roster':[t for t in frame.rows if set(t)<=canonical.maps[0].keys()],
                           'menu_images':images,'method':canonical.branch}

    def witnesses(self):
        result = []
        for (scope,radius,kind),(u,v) in sorted(self.top_witness.items()):
            left, left_part = self.witness_part(u)
            right, right_part = self.witness_part(v)
            assert left.key == right.key
            match = right.maps[0]
            if kind == 'target_moved_by_automorphism':
                raw = left_part['physical_actions']
                inverse = {name:v for v,name in left.maps[0].items()}
                match = next(m for m in right.maps if tuple(inverse[m[v]] for v in raw)!=raw)
            reverse = {name:v for v,name in match.items()}
            relabel = {v:reverse[i] for v,i in left.maps[0].items()}
            assert {tuple(sorted(relabel[v] for v in row)) for row in left_part['visible_roster']} == set(right_part['visible_roster'])
            assert {relabel[v] for v in left_part['payer']} == set(right_part['payer'])
            from_left = tuple(sorted(relabel.get(v,v) for v in left_part['physical_actions']))
            assert from_left != right_part['physical_actions']
            result.append({'scope':scope,'radius':radius,'kind':kind,'view_id':self.keys[left.key],
                           'left':left_part,'right':right_part,'exact_left_to_right_name_map':relabel,
                           'left_actions_after_map':from_left})
        return result

    def class_rows(self):
        tables = {}
        for scope,by_radius in sorted(self.by_scope.items()):
            tables[scope] = {r:[[i,[[self.images[im],cnt] for im,cnt in sorted(cell.counts.items())]]
                                for i,cell in sorted(rows.items())] for r,rows in sorted(by_radius.items())}
        return {'key_format':'big-endian unsigned 16-bit name count followed by every sorted triple in lexical order; rooted pair {0,1}',
                'keys_hex':[key.hex() for key in self.keys],'action_image_sets':list(self.images),
                'scope_radius_class_variant_counts':tables}


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--uniform',type=int,required=True)
    ap.add_argument('--distinct',type=int,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--pilot-binding',type=Path)
    args = ap.parse_args()
    assert args.uniform >= 1 and 0 <= args.distinct
    args.out.mkdir(parents=True,exist_ok=True)
    assert not any((args.out/file).exists() for file in ('pairs.jsonl.gz','classes.json.gz','sources.json.gz','summary.json','witnesses.json.gz'))
    started, cpu = perf_counter(),process_time()
    ledger = Ledger()
    chronology = defaultdict(list)
    timing = []
    with compressed_text(args.out/'pairs.jsonl.gz') as record:
        for cohort, group in families(args.uniform,args.distinct):
            current = group[0]
            chronology[cohort].append({'written':current.written,'names':current.n,'singly_held':len(current.singly_held),
                                       'labelled_offers':current.offers,'next_reference_write':current.next_write()})
            ledger.score(cohort,group,record)
            if current.written in {98,242,args.uniform,args.distinct}:
                timing.append({'cohort':cohort,'written':current.written,'wall':perf_counter()-started,
                               'cpu':process_time()-cpu,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss})
    assert ledger.complete['uniform'] == args.uniform*len(SPELLINGS) and ledger.complete['distinct'] == args.distinct
    inputs = [NINE/'bootstrap.py',NINE/'replay.py',ROOT/nine.ARCHIVE,NINE/'checks.json',NINE/'bootstrap_checks.json',
              NINE.parent/'referee/square_physical.json',NINE.parent/'referee/global_and_seed.json']
    dump_compressed(args.out/'sources.json.gz',{'input_binding_sha256':{str(p.relative_to(ROOT)):digest(p) for p in inputs},
        'uniform_seed_maps':SPELLINGS,'all_later_names_fixed_in_every_map':True,'one_uniform_full_labelled_trace_orbit':True,
        'seed_roster':[[0,1,2]],'seed_labels':{'uniform':[[0,0],[0,0],[0,0]],'distinct':[[0,0],[1,0],[1,1]]},
        'no_act':'no offer recorded on a singly held pair','fresh_id':FRESH,'last_menu_scored_without_writing_later':True,
        'reference_offer_columns':['physical_payer','new_or_old_third','phase','fresh_residue_if_any'],
        'frames':chronology,'equivariance_checks':args.uniform*len(SPELLINGS)})
    dump_compressed(args.out/'classes.json.gz',ledger.class_rows())
    dump_compressed(args.out/'witnesses.json.gz',ledger.witnesses())
    cache = canonicalize.cache_info()
    summary = {'limits':{ 'uniform':args.uniform,'distinct':args.distinct, 'radii':RADII },'spelling_count':{'uniform':6,'distinct':1},
        'complete_physical_stages':ledger.complete,'physical_payer_rows':ledger.payer_rows,'radius_cells':ledger.radius_cells,
        'pair_row_columns':['cohort','written','spelling','payer_a','payer_b','physical_actions','ten_cells_radius_1_to_10'],
        'radius_cell_columns':['exact_view_id','action_image_set_id','visible_names','visible_written_knots'],
        'declaration':'uniform copies are transported by audited maps and carry six occurrence rows, one labelled history orbit',
        'by_scope':ledger.summarize(),'global_distinct_view_keys':len(ledger.keys),'action_image_sets':len(ledger.images),
        'canonical_cache':cache._asdict(),'computational_resources':{'wall_seconds':perf_counter()-started,
            'cpu_seconds':process_time()-cpu,'peak_rss_kib':getrusage(RUSAGE_SELF).ru_maxrss,'prefix_snapshots':timing},
        'receipts_sha256':{f:digest(args.out/f) for f in ('pairs.jsonl.gz','classes.json.gz','sources.json.gz','witnesses.json.gz')}}
    if args.pilot_binding:
        summary['pilot_timing_sha256'] = digest(args.pilot_binding)
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({'payer_rows':ledger.payer_rows,'radius_cells':ledger.radius_cells,'classes':len(ledger.keys),
                      'resources':summary['computational_resources']},indent=2))

if __name__ == '__main__':
    main()
