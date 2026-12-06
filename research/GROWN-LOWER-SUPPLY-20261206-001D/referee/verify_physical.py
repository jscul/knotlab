"""Recheck complete n34 and selected archived n39 physical roles by direct clauses and path relaxation."""
from collections import Counter
from hashlib import sha256
import gzip
from itertools import combinations, product
import json
from pathlib import Path

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EVIDENCE = ROOT/'artifacts/GROWN-LOWER-SUPPLY-20261206-001B/GROWN-LOWER-SUPPLY-20261206-001B-E001_size_and_supply'


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw)), sha256(raw).hexdigest()


def distances(rows, omit):
    ns = sorted({v for row in rows for v in row if v != omit})
    unreachable = len(ns) + 1
    d = {v: {w: (0 if v == w else unreachable) for w in ns} for v in ns}
    for row in rows:
        for u,v in combinations([n for n in row if n != omit], 2):
            d[u][v] = d[v][u] = 1
    for w in ns:
        for u in ns:
            for v in ns:
                d[u][v] = min(d[u][v],d[u][w] + d[w][v])
    return {u:{v: None if val == unreachable else val for v,val in vv.items()} for u,vv in d.items()}


def grid(rows, left, right, omit):
    d = distances(rows,omit)
    return [[d[u][v] for v in right] for u in left]


def cnf(original, cut):
    clauses = []
    for i, row in enumerate(original):
        a,b,c = [o+1 for o in row]
        if i == cut:
            clauses.extend(([-a,b],[a,-b],[-a,c],[a,-c]))
        else:
            clauses.extend(([a,b,c],[-a,-b,-c]))
    return clauses


def literals(pins):
    return [name+1 if bit else -name-1 for name,bit in pins]


def certificate(board, pins, mask):
    if not board.solve(assumptions=literals(pins)):
        return None
    return hex(mask & sum(1 << (term-1) for term in board.get_model() if term>0))


def verify(rows, p, q, panel_cache):
    ns = {v for row in rows for v in row}
    raw_mask = sum(1<<v for v in ns)
    pub = [{o for leaf in g['leaves_in_order'] for o in leaf['public']} for g in (p,q)]
    masks = [dict(g['pins']) for g in (p,q)]
    shared, = pub[0] & pub[1]
    assert set(masks[0]) & set(masks[1]) == {shared} and masks[0][shared] == masks[1][shared]
    pin = sorted((masks[0] | masks[1]).items())
    axes = tuple(v for v,_ in pin)
    if axes not in panel_cache:
        words, first_missing = 0, None
        with Glucose4(bootstrap_with=cnf(rows,None)) as board:
            for s in product((0,1),repeat=len(axes)):
                if board.solve(assumptions=literals(zip(axes,s,strict=True))):
                    words += 1
                elif first_missing is None:
                    first_missing = ''.join(map(str,s))
        panel_cache[axes] = {'raw_axes': axes,'original_words_allowed': words, 'full_size':2**len(axes),
                            'first_missing_lexicographic':first_missing,
                            'written_measured_knots0':[[d,row] for d,row in enumerate(rows) if set(row)<=set(axes)]}
    feeds = [[tuple(role) for leaf in g['leaves_in_order'] for role in leaf['ordered_measured_hidden']] for g in (p,q)]
    hidden = [v for group in feeds for _,v in group]
    donations = [row for g in (p,q) for row in g['cuts0']]
    assert len(set(donations))==8
    for ix,(d,role) in enumerate(zip(donations,feeds[0]+feeds[1],strict=True)):
        assert any(set(role)<=set(row) for n,row in enumerate(rows) if n!=d)
    m0 = grid(rows,hidden[:4],hidden[4:],None)
    m1 = grid(rows,hidden[:4],hidden[4:],shared)
    signed = []
    for sign in (0,1):
        fixed = [(v,b^sign) for v,b in pin]
        with Glucose4(bootstrap_with=cnf(rows,None)) as board:
            intact = certificate(board,fixed,raw_mask)
            all_h = certificate(board,[*fixed,*[(h,1^sign) for h in hidden]],raw_mask)
            assert intact is not None
        returned = []
        for i,d in enumerate(donations):
            g = p if i<4 else q
            with Glucose4(bootstrap_with=cnf(rows,d)) as board:
                required = fixed if g['kind']=='A' else [*fixed,(hidden[i],sign),(hidden[i^1],1^sign)]
                basic = certificate(board,required,raw_mask)
                assert basic is not None
                attribution = [(name,(1^sign)^(j==i)) for j,name in enumerate(hidden)]
                strong = certificate(board,[*fixed,*attribution],raw_mask)
                old_meas = [(part['replaced_raw'], 1^sign) for part in (p,q) if part['replaced_raw'] is not None]
                stronger = certificate(board,[*fixed,*attribution,*old_meas],raw_mask)
                returned.append({'erased_row0':d,'registered':basic,
                                 'seven_crossed':strong if all_h else None,'also_old_substituted_measured':stronger if all_h else None})
        signed.append({'fixed':fixed,'intact':intact,'intact_with_eight_hidden':all_h,'cut_states':returned})
    return {'shared_raw':shared,'axes':axes,'hidden_in_slot_order':hidden,'distances':m0,
            'distances_without_shared':m1,'targets_and_eight_exact_single_cut_states':signed}


def decoded(tx, row):
    ids=tx['source_receipt']['physical_name_for_original_index']
    parents=[]
    for p in row['parents']:
        parent={'kind':p['family'],'replaced_raw':None if p['replaced_original'] is None else ids[p['replaced_original']],
                'pins':[[ids[n],b] for n,b in p['original_pins']],'cuts0':[], 'leaves_in_order':[]}
        for leaf in p['first_joins']:
            parent['cuts0'].extend(f['lower_index'] for f in leaf['feeds'])
            parent['leaves_in_order'].append({'public':[ids[n] for n in leaf['public']],
                     'public_bits':tuple(map(int,leaf['word'])),
                     'ordered_measured_hidden':[(ids[f['measured']],ids[f['hidden']]) for f in leaf['feeds']]})
        parents.append(parent)
    return parents


def run():
    data, hash34 = read(HERE/'complete_34.json.gz')
    src = data['source']
    rows = [tuple(src['physical_name_for_original_index'][i] for i in r) for r in src['roster']]
    p34, cases34 = {}, []
    for a,b,p,g,intact,attrs in data['physical_matches']:
        parents = [data['parents_on_matches'][str(i)] for i in (a,b)]
        observed = verify(rows,*parents,p34)
        context = data['original_panels'][str(p)]
        assert observed['axes']==tuple(context['raw_originals'])
        geom = data['geometries'][str(g)]
        assert observed['distances']==geom['whole']['four_by_four']
        assert observed['distances_without_shared']==geom['without_shared_public']['four_by_four']
        for signed in observed['targets_and_eight_exact_single_cut_states']:
            assert int(signed['intact_with_eight_hidden'] is not None)==intact
            assert sum(1<<i for i,r in enumerate(signed['cut_states']) if r['seven_crossed'] is not None)==attrs
        cases34.append({'parent_ids':(a,b),**observed})
    assert len(cases34) == len(set((a,b) for a,b,*_ in data['physical_matches'])) == sum(x['signed_physical'] for x in data['by_family'].values())
    p39, cases39, prov = {}, [], {}
    for name in ('screen-seek-0-39.json.gz','grouped_stream0_39_group_probe.json.gz'):
        archived, prov[name] = read(EVIDENCE/name)
        raw = archived['source_receipt']['physical_name_for_original_index']
        rows=[tuple(raw[v] for v in row) for row in archived['base']]
        for offered in archived['passing_candidates']:
            parents = decoded(archived,offered)
            observed = verify(rows,*parents,p39)
            cases39.append({'source':name,'archive_case_id':offered['case_id'],'archives_rank':offered['rank'],
                            'parents':parents,**observed})
    return {'sampled_0_39_scope':'The three physical cases in the sealed paid-seek handoff plus the first grouped probe. Selected controls only.',
            'sources_sha256':{'complete_34.json.gz':hash34,**prov},'panels_34':list(p34.values()),'cases_34':cases34,
            'panels_0_39':list(p39.values()),'selected_0_39':cases39}


if __name__=='__main__':
    result = run()
    out = gzip.compress(json.dumps(result,separators=(',',':')).encode(),mtime=0)
    (HERE/'direct_checks.json.gz').write_bytes(out)
    print('sha256',sha256(out).hexdigest())
    for k in ('panels_34','panels_0_39'):
        print(k,result[k])
    for c in result['selected_0_39']:
        print(c['archive_case_id'], min(v for row in c['distances'] for v in row if v is not None),
              min(v for row in c['distances_without_shared'] for v in row if v is not None),
              sum(r['seven_crossed'] is not None for r in c['targets_and_eight_exact_single_cut_states'][0]['cut_states']))
