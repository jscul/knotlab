"""Check B's fixed original components and denominators without replaying its classifiers."""

from collections import Counter, defaultdict
from functools import cache
from gzip import open as gzopen, decompress
from hashlib import sha256
from itertools import combinations
import json
from subprocess import check_output

from check import HERE, ROOT, Cadical195, clauses, load, table


STUDY = 'LAST-TWENTY-TWO-20261206-001B'
PRIOR = 'ALTERNATE-THINNINGS-20261206-001B'
LOWER = 'GROWN-LOWER-SUPPLY-20261206-001'
SIXTEEN = 'SIXTEEN-CAUSES-20261206-001A'
DESIGN = 'bc47567754b30aae093cb3f97422c6d3c2bd061e'
SOURCE = 'debb3048e0285c6b01958c8695505a0191c65991'
D4 = {'d4-0-51': 17, 'd4-2-thinned': 7059, 'd4-0-thinned': 491, 'd4-2-thinned-additions': 53529}
D3 = ('d3-1-34', 'd3-2-39', 'd3-0-39', 'd3-0-51', 'd3-2-51', 'd3-2-thinned', 'd3-0-thinned')
ALIAS_34 = f'research/{LOWER}D/referee/complete_34.json.gz'
FROZEN_39 = f'artifacts/{LOWER}D/{LOWER}D-E001_older_words/group_distance_2_39.json.gz'


def art(ticket, slug, leaf=''):
    return f'artifacts/{ticket}/{ticket}-E001_{slug}/{leaf}'


def prior_case(stream, target):
    return art(LOWER+'D','older_words',f'sample_distance_stream-{stream}-{target}-at-8000000.json.gz')


@cache
def frozen(path, revision=SOURCE):
    stored = check_output(['git','show',f'{revision}:{path}'],cwd=ROOT)
    return json.loads(decompress(stored) if path.endswith('.gz') else stored), sha256(stored).hexdigest()


def digest(value):
    return sha256(json.dumps(value,separators=(',',':')).encode()).hexdigest()


def components(rows, removed=None):
    """Literal two-type incidence, with one name vertex removed and all knots kept."""
    events = defaultdict(set)
    for i,row in enumerate(rows):
        for name in row:
            if name != removed:
                events[name].add(i)
    remaining = set(events)
    parts = []
    while remaining:
        active, names, used = [min(remaining)], set(), set()
        while active:
            name = active.pop()
            if name in names:
                continue
            names.add(name)
            for row in events[name] - used:
                used.add(row)
                active.extend(v for v in rows[row] if v != removed)
        remaining.difference_update(names)
        parts.append((names,used))
    assert sum(len(seen) for _,seen in parts) == len(rows)
    return sorted(parts,key=lambda group: (-len(group[1]),min(group[0])))


@cache
def roster(stream, target):
    special = target == '34' or (stream,target)==('2','39')
    old_path = (ALIAS_34 if target == '34' else FROZEN_39) if special else prior_case(stream,target)
    packet, packet_hash = frozen(old_path)
    source = packet.get('base_source') or packet.get('source_receipt') or packet['source']
    compact = packet.get('base',source.get('roster'))
    names = tuple(source['physical_name_for_original_index'])
    rows = tuple(tuple(names[i] for i in knot) for knot in compact)
    assert set(names)=={v for row in rows for v in row}
    assert digest(compact)==(packet.get('base_sha256') or source['roster_sha256'])
    assert digest(rows)==source['physical_roster_sha256']
    old_growth, growth_hash = frozen(str((ROOT/source['path']).relative_to(ROOT)))
    assert old_growth['seed']==source['seed'] and source['sha256']==growth_hash
    size = target if target == 'thinned' else int(target)
    if target != '34':
        snapshot, = (s for s in old_growth['snapshots'] if size in s['target_sizes'])
        assert (compact,list(names),len(rows)) == (snapshot['roster'],snapshot['physical_name_for_original_index'],snapshot['birth_count'])
    if target != 'thinned':
        assert [list(knot) for knot in rows] == old_growth['all_retained_raw_knots'][:len(rows)]
        assert len({v for knot in rows[:-1] for v in knot}) < size <= len(names)
    else:
        assert old_growth['outcome']=='complete' and snapshot['state']=='completed and thinned'
    all_fixed = {r:components(rows,r) for r in names}
    ambient = components(rows)
    island = None
    for r,parts in all_fixed.items():
        assert [(a-{r},b) for a,b in ambient] == parts
    if len(ambient)>1:
        assert target=='39' and len(ambient)==2 and len(ambient[1][1])==1 and len(ambient[1][0])==3
        island = {'physical_names':sorted(ambient[1][0]),'zero_based_law':min(ambient[1][1])}
        with Cadical195(bootstrap_with=clauses(rows)) as board:
            pairs = {pair for row in rows for pair in combinations(row,2)}
            assert all(len(table(board,pair))==4 for pair in pairs)
        island['held_pair_full_checks'] = len(pairs)
    return packet, packet_hash, source, rows, names, all_fixed, island, old_path


def side(proof):
    return (tuple(proof['physical_variant_indices']),
            {v for v,_ in proof['signed_original_pins']},
            {f['lower_index'] for p in proof['parents'] for j in p['first_joins'] for f in j['feeds']})


def record(parts, names, raw):
    s = raw['shared_original_index']
    assert {s}==set.intersection(*map(set,raw['retained_indices']))
    r = names[s]
    a,b = parts[r][0]
    assert all({names[i] for i in side if i!=s} <= a for side in raw['retained_indices'])
    assert all(set(side) <= b for side in raw['required_knot_indices'])
    assert raw['required_components']==raw['measured_components']==[1,1]


def d3_population(cell, packet, old, summary):
    if cell=='d3-1-34':
        return len(packet['physical_matches']),{'full':0}
    if cell=='d3-2-39':
        spool, = (row for row in packet['payloads'] if row['path'].endswith('_spellings.bin.gz'))
        path = ROOT/spool['path']
        assert sha256(path.read_bytes()).hexdigest()==spool['sha256']
        with gzopen(path,'rb') as stream:
            total = sum(len(chunk) for chunk in iter(lambda:stream.read(1<<22),b''))
        count, remainder = divmod(total,packet['spellings']['bytes_per_record'])
        assert not remainder and count==packet['counts']['signed_spellings']==3127874
        return count,{'direct':packet['counts_by_obstruction_kind']['old_written_triple'],'full':0}
    draws = packet['signed_draws']
    assert len({tuple(item['variant_indices']) for item in draws})==packet['distinct_sampled_signed_spellings']
    assert packet['raw_nominal_draws']==old['frame']['drawn_proposals']==8000000
    assert sha256(packet['seed_domain'].encode('ascii')).hexdigest()==packet['seed_sha256_hex']
    assert all(t['eligible_index0']==i and t['archive_ref'][1]==draws[i]['draw'] and t['identity']==draws[i]['variant_indices']
               and t['shared_original_index']==draws[i]['public'][0] for i,t in enumerate(summary['records']))
    return len(draws),{'full':sum(packet['original_projections'][x['projection_index']]['status']=='full' for x in draws)}


def midpoint(records, total):
    count = min(total,256)
    assert [x['eligible_index0'] for x in records]==[(2*j+1)*total//(2*count) for j in range(count)]
    return count


def d4_population(cell, packet, summary):
    records = summary['records']
    count = midpoint(records,D4[cell])
    if cell.endswith('additions'):
        scan, _ = frozen(art(SIXTEEN,'sixteen_roles','scan.json.gz'))
        bank, bank_hash = frozen(art(SIXTEEN,'sixteen_roles','enrollment.json.gz'))
        assert scan['authoritative_enrollment']['sha256']==bank_hash and bank['base']==packet['base']
        sides = {k:(names,cuts) for k,names,cuts in (side(row['proof']) for row in bank['old_roles']+bank['new_roles'])}
        eligible = scan['eligible_pairs']
        assert len(eligible)==scan['counts']['sixteen_distinct_and_one_measured_shared']
        for record in records:
            rank, _, a, b, shared, projection, _, _, failed_cuts, *_ = eligible[record['eligible_index0']]
            expected = scan['original_projections'][projection]
            assert record['identity']==[a,b] and shared==record['shared_original_index'] and rank==record['archive_ref'][1]
            assert list(map(set,record['required_knot_indices']))==[sides[tuple(a)][1],sides[tuple(b)][1]]
            assert list(map(set,record['retained_indices']))==[sides[tuple(a)][0],sides[tuple(b)][0]]
            assert set(failed_cuts)<=set().union(*map(set,record['required_knot_indices']))
            assert set(expected['axes'])==set().union(*map(set,record['retained_indices'])) and expected['status']=='missing'
        return len(eligible),count
    sides = [side(proof) for proof in packet['native_paid_candidates']]
    eligible = [(a,b) for a,b in combinations(sides,2) if len(a[1]&b[1])==1 and not a[2]&b[2]]
    for record in records:
        a,b = eligible[record['eligible_index0']]
        assert record['identity']==[list(a[0]),list(b[0])]
        assert list(map(set,record['retained_indices']))==[a[1],b[1]]
        assert list(map(set,record['required_knot_indices']))==[a[2],b[2]]
    return len(eligible),count


def verify_frame(cell):
    depth, stream, target = cell.split('-',2)
    packet, packet_hash, source, rows, names, parts, island, input_path = roster(stream,target.removesuffix('-additions'))
    current, output_hash = load(ROOT/art(STUDY,'separation',cell+'.json.gz'))
    old, _ = frozen(art(PRIOR,'collision_prediction',cell+'.json.gz'))
    assert current['archive_sha256'][input_path]==packet_hash and current['frame']==old['frame']
    assert current['physical_names']==list(names) and current['knots']==len(rows)
    out = current['results']
    flags = [out['flag_order'].index(k) for k in ('required_knots_separated','retained_measurements_separated')]
    grouped = Counter()
    for s,grade,features,count in out['groups_by_shared_original_grade_flags']:
        assert not any(features[k] for k in flags)
        assert sorted(out['component_original_indices_by_fixed_index'][str(s)]) == sorted(sorted(names.index(v) for v in a) for a,_ in parts[names[s]])
        grouped[grade] += count
    for row in out['records'] or out['examples']:
        record(parts,names,row)
    if depth=='d3':
        total, expected = d3_population(cell,packet,old,out)
        observed = total
        assert all(grouped[k]==v for k,v in expected.items())
        assert len(out['records'])==total if out['records'] is not None else cell=='d3-2-39'
    else:
        total,observed = d4_population(cell,packet,out)
        assert grouped['full']==0 and total==D4[cell]
    assert sum(grouped.values())==observed==out['compared_roles'] and total==out['population_roles']
    assert out['population_grade_counts']==old['results']['statistics']['all']['blocker_classes']
    return {'cell':cell,'growth_seed':source['seed'],'growth_sha256':source['sha256'],'originals':len(names),'knots':len(rows),
            'all_physical_fixed_names_tested':len(parts),'connected_fixed_name_count':sum(len(x)==1 for x in parts.values()),
            'unused_one_knot_component':island,'frame_population':total,'compared':observed,'observed_grades':dict(grouped),
            'both_separation_counts':0,'receipt_sha256':output_hash,'enrolled_frame':current['frame'],
            'nominal_draw_seed_sha256':packet.get('seed_sha256_hex') if depth=='d3' else None,
            'nominal_draw_rank_sha256':packet.get('nominal_rank_sha256_le_u64') if depth=='d3' else None}


def paid_controls():
    rollup,path_hash = frozen(art(LOWER+'D','older_words','paid_native/rollup.json.gz'))
    check,_ = frozen(f'research/{LOWER}D/referee/all_paid_word_tables.json')
    controlled, controlled_hash = load(ROOT/art(STUDY,'separation','controls.json.gz'))
    observed = controlled['certified_paid_comparison']
    ledger = {row['case_id']:row for row in rollup['by_file'].values()}
    replayed = {row['case']:row for row in check['cases']}
    assert rollup['unreplayed']==0 and check['ledger_sha256']==path_hash
    assert rollup['unique_case_count']==len(ledger)==len(rollup['by_file'])==881
    assert set(replayed)=={v['case_id'] for v in rollup['wins']} and len(replayed)==check['count']==214
    controls = {row['case']:row for row in observed['rows']}
    assert len(controls)==len(observed['rows']) and controls.keys()==ledger.keys()
    decoded, status = {}, Counter()
    for stream, target in [('0','51'),('0','thinned'),('2','thinned')]:
        packet, _, _, rows, names, parts, _, _ = roster(stream,target)
        for proof in packet['native_paid_candidates']:
            name = proof['case_id']
            ref,row = ledger[name],controls[name]
            panel = packet['original_projections'][proof['projection_index']]
            assert panel['status']=='full' and row['recorded_original_joint_full'] is True
            assert ref['rank']==proof['rank'] and ref['family']==proof['family'] and ref['roster']==packet['roster_id']
            assert ref['disposition']==row['paid_status']
            assert (name in replayed)==(row['independent_paid_record'] is not None)
            r = proof['shared_public'][0]
            retained = [[v for v,_ in p['original_pins']] for p in proof['parents']]
            required = [[f['lower_index'] for j in p['first_joins'] for f in j['feeds']] for p in proof['parents']]
            assert set(panel['axes'])==set().union(*map(set,retained))
            geo = row['current_geometry']
            assert list(map(set,geo['required_knot_indices']))==list(map(set,required))
            assert geo['retained_physical_names']==[[names[v] for v in sorted(x)] for x in retained]
            assert names[r]==geo['shared_physical_name'] and not geo['flags']['required_knots_separated'] and not geo['flags']['retained_measurements_separated']
            record(parts,names,{'shared_original_index':r,'retained_indices':retained,'required_knot_indices':required,
                                 'required_components':geo['required_components'],'measured_components':geo['retained_measured_components']})
            assert tuple(ref[key] for key in ('roster','rank')) not in decoded
            decoded[ref['roster'],ref['rank']] = name
            status[ref['roster'],ref['disposition']] += 1
    assert len(decoded)==881
    earlier, _ = frozen(f'research/{LOWER}/native_tops.json')
    fourteen, _ = frozen(f'research/{LOWER}/native_fourteen.json')
    aliases = []
    for row in [*earlier,fourteen]:
        name = decoded[row['history'],row['role_draw']]
        assert (row['before'],row['after'])==(replayed[name]['before'],replayed[name]['after'])
        aliases.append({'originals':row['lower_size'],'case':name,'rank':row['role_draw']})
    assert [x['case'] for x in aliases]==[x['already_in_paid_cohort'] for x in observed['separately_reported_native_endpoint_aliases']]
    return {'admissions':len(ledger),'independently_paid':len(replayed),'dispositions':[[*k,n] for k,n in sorted(status.items())],
            'published_aliases':aliases,'controls_sha256':controlled_hash,'ledger_sha256':path_hash}


def main():
    contract,_ = frozen(f'experiments/{STUDY}/{STUDY}-E001_separation/contract.json',DESIGN)
    assert contract['input_revision']==SOURCE
    frames = [verify_frame(cell) for cell in (*D3,*D4)]
    result = {'design':DESIGN,'source':SOURCE,'frames':frames,'paid_controls':paid_controls()}
    result['mixed_signed_roles'] = sum(x['compared'] for x in frames if x['cell'] in D3)
    result['depth_four_midpoints'] = sum(x['compared'] for x in frames if x['cell'] in D4)
    assert result['depth_four_midpoints']==785
    (HERE/'archive_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['mixed_signed_roles'],result['depth_four_midpoints'])


if __name__=='__main__':
    main()
