"""Audit raw denominators and separate local ties from whole-roster symmetries."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import cache
import gzip
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
import sys
from time import perf_counter

from census import scopes
from histories import ROOT, NINE, Frame, FRESH, SPELLINGS, changed_offer
from rooted import canonicalize


def read_gzip(path):
    with gzip.open(path,'rt',encoding='utf-8') as f:
        return json.load(f)


def recovered(tape):
    out = {}
    for family, events in tape['frames'].items():
        rows = {tuple(t) for t in tape['seed_roster']}
        stored = dict(enumerate(map(tuple,tape['seed_labels'][family])))
        for stage in events:
            assert len(rows) == stage['written'] and len(stored) == stage['names']
            multiplicity = Counter(pair for law in rows for pair in combinations(law,2))
            payers = tuple(sorted(p for p,k in multiplicity.items() if k == 1))
            assert len(payers) == stage['singly_held']
            assert max(multiplicity.values()) <= 2
            offers = tuple((tuple(p),v,phase,None if tag is None else tuple(tag)) for p,v,phase,tag in stage['labelled_offers'])
            next_birth = stage['next_reference_write']
            chosen = None
            if next_birth is not None:
                payer,law,phase,tag = next_birth
                third, = set(law)-set(payer)
                value = FRESH if third == len(stored) else third
                chosen = (tuple(payer),value,phase,None if tag is None else tuple(tag))
                assert chosen in offers
            out[family,stage['written']] = Frame(stage['written'],tuple(stored[v] for v in range(len(stored))),
                tuple(sorted(rows)),payers,offers,chosen)
            if next_birth is not None:
                assert tuple(law) not in rows
                if value == FRESH:
                    stored[third] = tuple(tag)
                else:
                    assert third in stored and tag is None
                rows.add(tuple(law))
    return out


def tagged(frame,family,spelling):
    seed = SPELLINGS[spelling] if family == 'uniform' else (0,1,2)
    image = (*seed,*range(3,frame.n))
    assert set(image) == set(range(frame.n))
    labels = tuple(frame.labels[image.index(i)] for i in range(frame.n))
    rows = tuple(sorted(tuple(sorted(image[v] for v in t)) for t in frame.rows))
    payers = {tuple(sorted(image[v] for v in p)) for p in frame.singly_held}
    menu = {}
    for act in frame.offers:
        pair,third,_,_ = changed_offer(act,image)
        assert pair not in menu
        menu[pair] = [third]
    return (labels,rows),payers,menu


def denoms(frames,pair_archive,classes):
    key_n = [int(x[:4],16) for x in classes['keys_hex']]
    key_m = [(len(x)-4)//12 for x in classes['keys_hex']]
    lookup = classes['action_image_sets']
    observed = defaultdict(Counter)
    totals = Counter()
    per_radius = defaultdict(Counter)
    physical_unique = Counter()
    repeated_bootstrap = {}
    peers = defaultdict(dict)
    stamp = None
    with gzip.open(pair_archive,'rt',encoding='utf-8') as source:
        for line in source:
            family,m,rep,a,b,raw,panels = json.loads(line)
            payer = (a,b)
            if (family,m) != stamp:
                if stamp is not None:
                    assert len(set().union(*seen.values())) > 0
                    assert all(seen[k] == slots[k][1] for k in slots)
                stamp = (family,m)
                frame = frames[stamp]
                slots = {i:tagged(frame,family,i) for i in range(6 if family=='uniform' else 1)}
                unique = {part[0]:part[1] for part in slots.values()}
                count = sum(map(len,unique.values()))
                physical_unique[family] += count
                if m <= 2:
                    repeated_bootstrap[f'{family}/{m}'] = {'labelled_prefixes':len(unique),'distinct_payers_on_labelled_prefixes':count}
                seen = defaultdict(set)
            assert payer in slots[rep][1] and payer not in seen[rep]
            seen[rep].add(payer)
            assert raw == slots[rep][2].get(payer,[])
            totals[family] += 1
            assert len(panels) == 10
            for r,(tag,image,n,w) in enumerate(panels,1):
                assert (n,w) == (key_n[tag],key_m[tag]) and n <= frame.n and w <= m
                assert (n == frame.n) == (w == m)
                # An old target may be permuted but may not disappear or become fresh.
                if not raw or raw[0]==FRESH:
                    assert lookup[image] == [raw]
                else:
                    assert all(len(t)==1 and 2<=t[0]<n for t in lookup[image])
                for scope in scopes(family,m,n < frame.n):
                    observed[scope,r][tag,image] += 1
                    per_radius[scope][r] += 1
            if family == 'uniform' and rep == 0 and m >= 3:
                peers[m][payer] = (tuple(raw),panels[-1])
    assert stamp is not None and all(seen[k] == slots[k][1] for k in slots)
    by_scope = classes['scope_radius_class_variant_counts']
    assert set(observed) == {(scope,int(r)) for scope,rs in by_scope.items() for r in rs}
    for scope,rs in by_scope.items():
        for r,rows in rs.items():
            expected = Counter({(entry,image):count for entry,images in rows for image,count in images})
            assert observed[scope,int(r)] == expected
    return {'physical_rows_by_cohort':totals,'physical_rows_after_exact_labelled_prefix_dedup':physical_unique,
            'bootstrap_repetitions':repeated_bootstrap,'radius_denominators':per_radius,
            'all_compact_class_tables_checked':True},peers


@cache
def historical_referee():
    p = NINE.parent/'referee'
    original_path = sys.path[:]
    try:
        sys.path.insert(0,str(p))
        import square_physical
    finally:
        sys.path[:] = original_path
    return square_physical


def prior_control(frames):
    referee = historical_referee()
    results = {}
    for last in (98,242,578):
        if ('distinct',last) not in frames:
            continue
        certified = referee.check(last//2)
        if last == 98:
            assert certified == json.loads((NINE.parent/'referee/square_physical.json').read_bytes())
        recorded = Counter()
        for age in range(1,last):
            act, = frames['distinct',age].offers
            _,third,phase,_ = act
            recorded[f'{phase}_{"fresh" if third == FRESH else "old"}'] += 1
        assert recorded == certified['physical_births_after_seed']
        assert certified['names'] == frames['distinct',last].n
        results[last] = certified
    return results


def rosters_related(rows_a,payer_a,rows_b,payer_b):
    return canonicalize(rows_a,payer_a).key == canonicalize(rows_b,payer_b).key


def normal_whole(rows):
    ownership = Counter(p for t in rows for p in combinations(t,2))
    return min(canonicalize(rows,payer).key for payer,c in ownership.items() if c==1)


def boundary_word(rows,root=None):
    at_name = Counter(v for t in rows for v in t)
    at_pair = Counter(p for t in rows for p in combinations(t,2))
    boundary = defaultdict(list)
    for (a,b),count in at_pair.items():
        if count==1:
            boundary[a].append(b)
            boundary[b].append(a)
    assert all(len(ends)==2 for ends in boundary.values())
    def read(start,step):
        first = start
        word = [at_name[start]]
        while step!=first:
            word.append(at_name[step])
            (next_,) = (x for x in boundary[step] if x!=start)
            start,step = step,next_
        assert len(word)==len(boundary)
        return tuple(word)
    if root is not None:
        a,b = root
        return min(read(a,b),read(b,a))
    return min(read(a,b) for a,ns in boundary.items() for b in ns)


@cache
def disc_archive():
    path = ROOT/'experiments/GROW-COUNT-20261111-001A/GROW-COUNT-20261111-001A-E001_count_from_growth/census.py'
    spec = spec_from_file_location('read_pairs_disc_source',path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def faithful_disc(parent,payer,knot):
    """Direct archived structural gate plus even-patch criterion on the hypothetical successor."""
    archive = disc_archive()
    w = archive.World()
    w.knots.clear()
    w.mult.clear()
    w.V = parent.n
    for t in parent.rows:
        w.add(t)
    assert w.mult[payer] == 1 and set(payer) <= set(knot)
    if not archive.legal(w,knot,'disc'):
        return {'passes':False,'block':'disc'}
    w.add(knot)
    count = Counter(x for row in w.knots for x in row)
    open_ = []
    for x in range(w.V):
        components,path_or_cycle,cycle = w.link_components(x)
        assert components == 1 and path_or_cycle
        if count[x] > 6 or cycle != (count[x] == 6):
            return {'passes':False,'block':'strict_six','name':x,'count':count[x], 'closed':cycle}
        if not cycle:
            open_.append(x)
    assert w.V-len(w.mult)+len(w.knots) == 1
    from pysat.solvers import Glucose4
    cnf = [[sign*(v+1) for v in row] for row in sorted(w.knots) for sign in (-1,1)]
    words = []
    with Glucose4(bootstrap_with=cnf) as solver:
        for bits in product((0,1),repeat=3):
            if solver.solve(assumptions=[(v+1)*(2*b-1) for v,b in zip(knot,bits,strict=True)]):
                words.append(''.join(map(str,bits)))
    assert words==['001','010','011','100','101','110']
    return {'passes':True,'even_patch':True,'open_names':len(open_),'knots':len(w.knots),'names':w.V,
            'written_knot_exact_words':words}


def induced(frame,payer,r):
    hit = set(payer)
    for _ in range(r):
        hit |= {v for t in frame.rows if hit.intersection(t) for v in t}
    return tuple(t for t in frame.rows if set(t)<=hit)


def pinned(frame,left,right,r):
    a,b = induced(frame,left,r),induced(frame,right,r)
    first,second = canonicalize(a,left),canonicalize(b,right)
    assert first.key == second.key
    names = []
    for label in second.maps:
        inverse = {v:k for k,v in label.items()}
        image = {i:inverse[v] for i,v in first.maps[0].items()}
        assert {tuple(sorted(image[v] for v in t)) for t in a} == set(b)
        assert {image[v] for v in left} == set(right)
        names.append(image)
    return names,a,b


def local_only(frames,peers):
    counters = Counter()
    witnesses = {}
    for age,offers in sorted(peers.items()):
        frame = frames['uniform',age]
        if frame.chosen is None:
            continue
        (left,) = [p for p,(a,_) in offers.items() if a]
        raw,anchor = offers[left]
        for right,(other,view) in offers.items():
            if other or view[0] != anchor[0] or view[2] == frame.n:
                continue
            counters['same_prefix_two_clipped_views_act_idle'] += 1
            relates = rosters_related(frame.rows,left,frame.rows,right)
            key = 'also_whole_roster_related' if relates else 'cannot_extend_to_whole_roster'
            counters[key] += 1
            if relates and key in witnesses:
                continue
            if not relates and 'different_unlabelled_successors' in witnesses:
                continue
            candidates,a,b = pinned(frame,left,right,10)
            data = {'written':age,'physical_names':frame.n,'active_pair':left,'idle_pair':right,
                    'visible_names':anchor[2],'visible_knots':anchor[3],'rooted_whole_rosters_isomorphic':relates,
                    'exact_radius_ten_map':candidates[0],'actual_third':raw[0],
                    'active_visible_written':a,'idle_visible_written':b}
            witnesses.setdefault(key,data)
            if relates:
                left_whole,right_whole = canonicalize(frame.rows,left),canonicalize(frame.rows,right)
                reverse = {v:k for k,v in right_whole.maps[0].items()}
                image = {i:reverse[v] for i,v in left_whole.maps[0].items()}
                assert {tuple(sorted(image[v] for v in t)) for t in frame.rows}==set(frame.rows)
                assert {image[v] for v in left}==set(right)
                data['whole_roster_automorphism'] = image
                continue
            v, = raw
            actual = tuple(sorted((*left,frame.n if v==FRESH else v)))
            accepted = faithful_disc(frame,left,actual)
            assert accepted['passes']
            source_next = tuple(sorted((*frame.rows,actual)))
            known = set()
            for image in candidates:
                new = tuple(sorted((*right,frame.n if v==FRESH else image[v])))
                if new in known:
                    continue
                known.add(new)
                counter = faithful_disc(frame,right,new)
                if not counter['passes']:
                    counters['transported_action_rejected'] += 1
                    continue
                counters['transported_action_physically_valid'] += 1
                alternate = tuple(sorted((*frame.rows,new)))
                akey,bkey = normal_whole(source_next),normal_whole(alternate)
                if akey != bkey:
                    witnesses['different_unlabelled_successors'] = data | {'compared_exact_map':image,
                        'actual_write':actual,'alternative_write':new,'actual_disc':accepted,'alternative_disc':counter,
                        'initial_rooted_boundary_words':[boundary_word(frame.rows,left),boundary_word(frame.rows,right)],
                        'successor_unrooted_boundary_words':[boundary_word(source_next),boundary_word(alternate)],
                        'successor_exact_keys_hex':[akey.hex(),bkey.hex()]}
                    break
    return {'scope':'uniform representative, same prefix and two strict radius-ten induced views, before the recorded final stage; actual control at most first distinct paid analogue',
            'counts':counters,'witnesses':witnesses}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--in',dest='args_in',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a = p.parse_args()
    before = perf_counter()
    source = a.args_in/'sources.json.gz'
    classes = a.args_in/'classes.json.gz'
    rows = a.args_in/'pairs.jsonl.gz'
    tape = read_gzip(source)
    frames = recovered(tape)
    certify, peers = denoms(frames,rows,read_gzip(classes))
    prior = prior_control(frames)
    separated = local_only(frames,peers)
    answer = {'binds_sha256':{x.name:sha256(x.read_bytes()).hexdigest() for x in (source,classes,rows)},
              'receipt_arithmetic':certify,'archived_independent_geometry_control':prior,
              'clipped_vs_whole':separated,'elapsed_wall_seconds':perf_counter()-before}
    a.out.write_text(json.dumps(answer,indent=2)+'\n')
    print(a.out,answer['elapsed_wall_seconds'],list(separated['witnesses']))


if __name__ == '__main__':
    main()
