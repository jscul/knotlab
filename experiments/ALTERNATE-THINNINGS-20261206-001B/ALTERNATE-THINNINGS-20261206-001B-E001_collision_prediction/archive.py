"""Recover physically named parent parts using only sealed earlier receipts."""

from collections import Counter
from gzip import GzipFile, decompress
from hashlib import sha256
from io import BytesIO
from itertools import combinations, product
import json
from pathlib import Path
from struct import Struct
from subprocess import check_output
import sys

from collision import Comparison, Slot, Part, Source, part_from_proof, require
from occupancy import mask


OLD = 'GROWN-LOWER-SUPPLY-20261206-001'
A = 'SIXTEEN-CAUSES-20261206-001A'
B_E = OLD+'B-E001_size_and_supply'
D_E = OLD+'D-E001_older_words'
ART_D = Path('artifacts')/(OLD+'D')/D_E
ART_A = Path('artifacts')/A/(A+'-E001_sixteen_roles')
RES_D = Path('research')/(OLD+'D')
RES_OLD = Path('research')/OLD
FRAMES = ('d3-1-34','d3-2-39','d3-0-39','d3-0-51','d3-2-51','d3-2-thinned','d3-0-thinned',
          'd4-0-51','d4-2-thinned','d4-0-thinned','d4-2-thinned-additions')
OLD_SEAL = '58222bf003'
PACKED_39 = Struct('<III4B16s')


class Archive:
    def __init__(self, root, seal):
        self.root = root
        self.seal = check_output(['git','rev-parse',f'{seal}^{{commit}}'],cwd=root).decode().strip()
        self.reads = {}

    def blob(self, path):
        data = check_output(['git','show',f'{self.seal}:{path}'],cwd=self.root)
        self.reads[str(path)] = sha256(data).hexdigest()
        return data

    def read(self, path):
        data = self.blob(path)
        return json.loads(decompress(data) if str(path).endswith('.gz') else data)

    def verify_local_legacy(self, paths):
        for path in paths:
            require(self.blob(path)==(self.root/path).read_bytes(), ('current helper differs from the archived registry',path))


def legacy(archive):
    here = Path('experiments')/(OLD+'B')/B_E
    archive.verify_local_legacy(tuple(here/name for name in ('screen_supply.py','screen_catalogue.py','grouped_roles.py')))
    sys.path.insert(0,str(archive.root/here))
    try:
        from grouped_roles import ParentFeasibility
        import screen_supply as screen
    finally:
        sys.path.remove(str(archive.root/here))
    return screen,ParentFeasibility


def existing_roles(archive, source, *, expected_variants=None, expected_registry=None):
    screen, cheap = legacy(archive)
    base=screen.lower_roster(source.base)
    donors=screen.pair_donors(base)
    with screen.Section(base) as board:
        catalogue,_=screen.first_source_rows(board,donors,tuple(donors),screen.FirstJoin,screen.holds_pair)
        parents,_=screen.parents_on(cheap(board),catalogue)
        variants=screen.variants_on(parents)
    if expected_variants is not None:
        require(len(variants)==expected_variants, 'archived variant roster size changed')
    if expected_registry is not None:
        require(screen.parents_digest(parents)==expected_registry,'archived live physical registry differs')
    return parents,variants


def reconstructed_part(source, parents, variants, i):
    v=variants[i]
    p=parents[v.parent]
    slots=[]
    for leaf_no, leaf in enumerate(p.leaves):
        for j,(measured,hidden) in enumerate(leaf.feeds):
            slots.append(Slot.from_role(hidden,p.cuts[2*leaf_no+j],measured,leaf.signs))
    return Part.form(i,mask(v.names),mask(n for n,_ in p.pins),slots,source)


def old_draws(archive,stream,target):
    path=ART_D/f'sample_distance_stream-{stream}-{target}-at-8000000.json.gz'
    data=archive.read(path)
    source=Source(data['base'],data['base_source']['physical_name_for_original_index'])
    return source,data,path


def expected_agreement(comparison, targets):
    observed = comparison.statistics['all'].classes
    for label, amount in targets.items():
        require(observed[label]==amount, ('an earlier archived blockage count disagrees',label,observed[label],amount))


def first_34(archive):
    path=RES_D/'referee/complete_34.json.gz'
    data=archive.read(path)
    origin=data['source']
    source=Source(origin['roster'],origin['physical_name_for_original_index'])
    numbering = {v:i for i,v in enumerate(source.physical)}
    parts={}
    for key, parent in data['parents_on_matches'].items():
        slots=[]
        for leaf_no,leaf in enumerate(parent['leaves_in_order']):
            public=tuple((numbering[n],b) for n,b in zip(leaf['public'],leaf['public_bits'],strict=True))
            for j,(m,h) in enumerate(leaf['ordered_measured_hidden']):
                slots.append(Slot.from_role(numbering[h],parent['cuts0'][2*leaf_no+j],numbering[m],public))
        E=mask(numbering[n] for n,_ in parent['pins'])
        pre=E if parent['replaced_raw'] is None else E | (1 << numbering[parent['replaced_raw']])
        parts[int(key)]=Part.form(int(key),E,pre,slots,source)
    comparison=Comparison(source)
    for left,right,axes,*_other in data['physical_matches']:
        a,b=parts[left],parts[right]
        panel=data['original_panels'][str(axes)]
        require(a.retained|b.retained==mask(numbering[n] for n in panel['raw_originals']), 'wrong old exact panel identity')
        comparison.compare(a,b,panel['full'],ref=[str(path),left,right])
    require(len(data['physical_matches'])==12,'the closed exact 34-name signed roster changed')
    expected_agreement(comparison,{'direct':12,'full':0})
    return source,comparison,{'history':1,'method':'complete signed catalogue','target':34,'signed_population':12,
                              'archived_cuts_per_pair':8,'drawn_proposals':None}


def packed_rows(blob):
    with GzipFile(fileobj=BytesIO(blob)) as stream:
        for chunk in iter(lambda:stream.read(PACKED_39.size*32768),b''):
            require(len(chunk)%PACKED_39.size==0,'incomplete archived physical spelling')
            yield from PACKED_39.iter_unpack(chunk)


def exact_39(archive, progress):
    path=ART_D/'group_distance_2_39.json.gz'
    data=archive.read(path)
    require(data['spellings']['fields_little_endian']==PACKED_39.format, 'changed exact signed spool schema')
    ref=next(p for p in data['payloads'] if p['path'].endswith('_spellings.bin.gz'))
    tape=archive.blob(ref['path'])
    require(sha256(tape).hexdigest()==ref['sha256'],'changed exact signed physical pair spool')
    source=Source(data['base'], data['source_receipt']['physical_name_for_original_index'])
    parents,variants=existing_roles(archive,source,expected_variants=data['physical_variants_in_canonical_order'],
                                    expected_registry=data['parents_sha256'])
    comparison=Comparison(source)
    roles={}
    for i,(a,b,obstruction,common,sign,_d0,_d1,_table) in enumerate(packed_rows(tape),1):
        if a not in roles:
            roles[a]=reconstructed_part(source,parents,variants,a)
        if b not in roles:
            roles[b]=reconstructed_part(source,parents,variants,b)
        left,right=roles[a],roles[b]
        require(left.retained & right.retained == 1<<common and (common,sign) in variants[a].pins and (common,sign) in variants[b].pins,
                ('archived aligned measured identity changed',i,a,b))
        comparison.compare(left,right,obstruction==0,ref=[ref['path'],i])
        if i%500000==0:
            progress(i)
    expected_agreement(comparison,{'direct':data['counts_by_obstruction_kind']['old_written_triple'],'full':0})
    require(sum(comparison.statistics['all'].classes.values())==data['counts']['signed_spellings']==3127874,'changed exact signed total')
    return source,comparison,{'history':2,'method':'complete signed catalogue','target':39,'signed_population':3127874,
                              'archived_cuts_per_pair':8,'complete_aligned_eight_distinct':data['counts']['raw_eight_distinct_total'],
                              'drawn_proposals':None}


def eighth_sample(archive,stream,target):
    source,data,path=old_draws(archive,stream,target)
    parents,variants=existing_roles(archive,source,expected_variants=data['physical_variants'])
    chosen={i for draw in data['signed_draws'] for i in draw['variant_indices']}
    roles={i:reconstructed_part(source,parents,variants,i) for i in chosen}
    del parents
    comparison=Comparison(source)
    for draw in data['signed_draws']:
        a,b=draw['variant_indices']
        left,right=roles[a],roles[b]
        common,sign=draw['public']
        panel=data['original_projections'][draw['projection_index']]
        require(left.retained & right.retained == 1<<common and (common,sign) in variants[a].pins and (common,sign) in variants[b].pins
                and left.retained | right.retained==mask(panel['axes'])
                and [tuple(s.hidden for s in p.slots) for p in (left,right)]==list(map(tuple,draw['hidden_roles'])),
                ('the two physical roles do not reproduce the sampled archived masks',draw['draw']))
        comparison.compare(left,right,panel['status']=='full',ref=[str(path),draw['draw']])
    counts=data['whole_sample_counts']
    require(sum(comparison.statistics['all'].classes.values())==len(data['signed_draws'])==counts['signed_eight'],'archived signed sample denominator changed')
    expected_agreement(comparison,{'full':counts.get('full',0)})
    return source,comparison,{'history':stream,'method':'uniform nominal archived ranks with replacement, conditional on original enrollment',
                              'target':target,'signed_population':None,'signed_sample':len(data['signed_draws']),
                              'distinct_sampled_signed_spellings':data['distinct_sampled_signed_spellings'],
                              'complete_aligned_eight_distinct':data['old_structural_count']['eight_distinct'],
                              'complete_nominal_rank_population':data['old_structural_count']['nominal'],
                              'archived_cuts_per_pair':8,'drawn_proposals':data['raw_nominal_draws'],
                              'sample_aligned_eight_distinct':counts['aligned_eight_distinct']}


def full_part_record(proof,source,paid):
    public=mask(v for p in proof['parents'] for leaf in p['first_joins'] for v in leaf['public'])
    signs=mask(v for v,b in proof['signed_original_pins'] if b)
    return part_from_proof(proof,source),public,signs,paid


def d4_old(archive,stream,target):
    source,data,path=old_draws(archive,stream,target)
    earlier=archive.read(RES_OLD/'next_supply.json')[data['roster_id']]
    receipts=archive.read(ART_D/'paid_native'/'rollup.json.gz')
    paid_ids={row['case_id'] for row in receipts['wins'] if row['roster']==data['roster_id']}
    parts=tuple(full_part_record(p,source,p['case_id'] in paid_ids) for p in data['native_paid_candidates'])
    comparison=Comparison(source)
    counts=Counter()
    for (left,lp,lstate,lpaid),(right,rp,rstate,rpaid) in combinations(parts,2):
        common=left.retained & right.retained
        counts['raw_pairs'] += 1
        if common.bit_count()!=1:
            continue
        counts['one_common_measurement']+=1
        if left.cuts & right.cuts:
            continue
        scopes=['all']
        if lpaid and rpaid:
            scopes.append('both_depth3_parents_paid')
        if not (lstate^rstate)&common:
            scopes.append('aligned')
            if common&lp&rp:
                scopes.append('aligned_and_public')
        comparison.compare(left,right,False,scopes=tuple(scopes),ref=[str(path),left.identity,right.identity])
    def check_table(computed,other):
        total=other['sixteen_causes_and_one_common_measured_original']
        prior=other['also_free_of_entire_written_original_knots']
        require(computed['direct']==total-prior and computed['two']==prior and sum(computed.values())==total,'archived old/old finite classification disagrees')
    check_table(comparison.statistics['all'].classes,earlier['all_original_panel_full'])
    check_table(comparison.statistics['both_depth3_parents_paid'].classes,earlier['verified_paid'])
    require(counts['raw_pairs']==earlier['all_original_panel_full']['pairs'],'archived raw old/old pairing count changed')
    return source,comparison,{'history':stream,'method':'all old/old pairs in selected individually full depth-three list',
                              'target':target,'archived_cuts_per_pair':16,'raw_pairs':counts['raw_pairs'],
                              'one_shared_measured_name':counts['one_common_measurement'],
                              'eligible_reported':earlier['all_original_panel_full']['sixteen_causes_and_one_common_measured_original'],
                              'both_parent_paid_eligible':earlier['verified_paid']['sixteen_causes_and_one_common_measured_original'],
                              'sixteen_literal_signed_omission_denominator':None}


def d4_new(archive):
    path=ART_A/'scan.json.gz'
    receipt=archive.read(path)
    p=ART_A/'enrollment.json.gz'
    data=archive.read(p)
    require(archive.reads[str(p)]==receipt['authoritative_enrollment']['sha256'],'new pair identities lack their archived bank')
    original,_,_=old_draws(archive,2,'thinned')
    source=Source(data['base'],original.physical)
    old_paid=[]
    old_other=[]
    for row in data['old_roles']:
        target=old_paid if 'known_paid' in row else old_other
        target.append(full_part_record(row['proof'],source,'known_paid' in row)[0])
    new=[full_part_record(row['proof'],source,False)[0] for row in data['new_roles']]
    iterators=(product(old_paid,new),product(old_other,new),combinations(new,2))
    counts=Counter()
    comparison=Comparison(source)
    eligible=iter(receipt['eligible_pairs'])
    raw_total=0
    for block, group in zip(('paid_old_new','other_old_new','new_new'),iterators,strict=True):
        for left,right in group:
            raw_total+=1
            common=left.retained & right.retained
            if common.bit_count()!=1:
                continue
            counts['one_shared_measured_original']+=1
            if left.cuts & right.cuts:
                continue
            rank,label,a,b,shared,proj,flags,signed_cut_count,*_rest=next(eligible)
            require((rank,label,tuple(a),tuple(b),1<<shared)==(raw_total,block,left.identity,right.identity,common),'new-list eligible frame changed')
            projection=receipt['original_projections'][proj]
            require(left.retained|right.retained==mask(projection['axes']),'wrong new-list original panel identity')
            scopes=['all',block]
            for label, present in zip(('ancestral_public','both_eight_cause_public','aligned','signed_original_intact','earlier_A_intact_context','unpaid_payer'), flags, strict=True):
                if present:
                    scopes.append(label)
            if flags[0] and flags[2]:
                scopes.append('aligned_and_public')
            if signed_cut_count==16:
                scopes.append('all_sixteen_literal_signed_returns')
                if flags[2] and flags[3] and flags[4] and not flags[5]:
                    scopes.append('all_crossing_necessary_conditions')
            result=comparison.compare(left,right,projection['status']=='full',scopes=tuple(scopes),ref=[str(path),rank])
            before=projection.get('cause',projection['status'])
            require(result=={'contained_original_knot':'direct','opposite_demands_on_hidden_original':'two','full':'full'}[before],
                    ('independent new four-level blocker disagrees',rank,result,before))
    require(next(eligible,None) is None and raw_total==receipt['counts']['physical_pairs_reached'] and
            counts['one_shared_measured_original']==receipt['counts']['one_shared_measured_original'],'incomplete new-list raw census')
    require(sum(comparison.statistics['all'].classes.values())==receipt['counts']['sixteen_distinct_and_one_measured_shared']==53529,
            'changed full new-involving eligible set')
    return source,comparison,{'history':2,'method':'all compatible pairs in frozen new-involving eight-cause banks on one lower',
                              'target':'thinned-additions','archived_cuts_per_pair':16,'raw_pairs':raw_total,
                              'one_shared_measured_name':counts['one_shared_measured_original'],
                              'eligible_reported':len(receipt['eligible_pairs']),'archived_signed_and_paid_gates':receipt['counts']}
