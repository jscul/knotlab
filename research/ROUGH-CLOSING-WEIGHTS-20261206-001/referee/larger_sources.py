"""Check the released larger dockets against their literal lower and independently drawn ranks."""

from argparse import ArgumentParser
from array import array
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from hashlib import sha256
from itertools import combinations, islice, product, zip_longest
import json
from pathlib import Path
from random import Random
from sys import byteorder

import numpy as np
from pysat.solvers import Minisat22
from scipy.sparse import csr_array
from scipy.sparse.csgraph import dijkstra

from small_controls import physical

ROOT = Path(__file__).resolve().parents[3]
TICKET = 'ROUGH-CLOSING-WEIGHTS-20261206-001E'
STRATA = ('every_cheapest_both_ways','some_cheapest_both_ways_only','neither_two_way_condition')


def read(p):
    return json.loads(gzip.decompress(p.read_bytes()))


def bits(indices):
    return sum(1 << v for v in set(indices))


def rank_hash(case, bank):
    stream = sha256()
    nominal,per_bin=(250_000,256) if case.endswith('-r64') else (2_000_000,2048)
    lengths = [('nominal', bank['full_nominal_size'], nominal)]
    cursor = 0
    bins = []
    for box in bank['per_public']:
        a, b = box['public']
        n = box['frame_size']
        lengths.append((f'public|{a},{b}', n, min(per_bin,n)))
        bins.append((cursor, n))
        cursor += n
    assert cursor == bank['full_nominal_size']
    offsets = [0, *(start for start, n in bins)]
    for offset, (token, width, count) in zip(offsets, lengths, strict=True):
        if not width:
            continue
        seed = int.from_bytes(sha256(f'{TICKET}|eight-roles|{case}|{token}'.encode()).digest(), 'big')
        rng = Random(seed)
        for start in range(0, count, 8192):
            stop = min(start + 8192, count)
            if token != 'nominal' and width <= per_bin:
                q = array('Q', range(offset + start, offset + stop))
            else:
                q = array('Q', (offset + rng.randrange(width) for _ in range(stop-start)))
            if byteorder != 'little':
                q.byteswap()
            stream.update(q)
    assert stream.hexdigest() == bank['rank_digest_little_endian_uint64_each_draw']
    return sum(count for _, n, count in lengths if n)


def side(proof):
    pins = dict(proof['signed_original_pins'])
    causes = {}
    a_context = []
    root_payers = set()
    for parent in proof['parents']:
        if parent['family'] == 'A':
            x = parent['replaced_original']
            a_context.append((x, 1-dict(parent['old_original_pins'])[x]))
        for first in parent['first_joins']:
            feeds = first['feeds']
            for i, feed in enumerate(feeds):
                cut = feed['lower_index']
                assert cut not in causes
                h = feed['hidden']
                root_payers.add(tuple(sorted((feed['measured'], h))))
                causes[cut] = ((h,0), (feeds[1-i]['hidden'],1)) if parent['family'] == 'C' else ()
    assert len(causes) == 8
    return pins, causes, a_context, root_payers


def registered_structure(sides):
    by_name, by_cut = defaultdict(int), defaultdict(int)
    for j, (word, cut, *_) in enumerate(sides):
        for n in word:
            by_name[n] |= 1 << j
        for k in cut:
            by_cut[k] |= 1 << j
    one = sixteen = 0
    for i, (word, cut, *_) in enumerate(sides):
        lower = (1 << (i+1))-1
        unavailable = lower
        for k in cut:
            unavailable |= by_cut[k]
        for x in word:
            refused = lower
            for n in word:
                if n != x:
                    refused |= by_name[n]
            exact = by_name[x] & ~refused
            one += exact.bit_count()
            sixteen += (exact & ~unavailable).bit_count()
    return one, sixteen


class Routes:
    def __init__(self, rows, colors):
        self.n = len(colors)
        arcs = {(u,v) for t in rows for u in t for v in t if u!=v}
        self.a, self.b = (np.array(v, dtype=np.int32) for v in zip(*sorted(arcs)))
        self.w = np.array([(colors[j]-colors[i])%3 for i,j in zip(self.a,self.b,strict=True)])
        self.dist = self.solve(None)

    def path_counts(self):
        predecessors = [[] for _ in range(self.n)]
        for u,v,w in zip(self.a,self.b,self.w,strict=True):
            predecessors[v].append((int(u), int(w)))
        ways = []
        for s, row in enumerate(self.dist.astype(np.int32).tolist()):
            how = [0]*self.n
            how[s] = 1
            for v in sorted(range(self.n),key=row.__getitem__):
                if v != s:
                    how[v] = sum(how[u] for u,w in predecessors[v] if row[u]+w==row[v])
                    assert how[v] > 0
            ways.append(how)
        return ways

    def solve(self, forbid):
        keep = (self.a != forbid) & (self.b != forbid) if forbid is not None else slice(None)
        matrix = csr_array((self.w[keep],(self.a[keep],self.b[keep])),shape=(self.n,self.n))
        return dijkstra(matrix)

    @lru_cache(maxsize=3)
    def avoid(self, x):
        return self.solve(x)

    def classify(self, x, left, right):
        a, b = np.ix_(sorted(set(left)-{x}), sorted(set(right)-{x}))
        d, no = self.dist, self.avoid(x)
        via = d[:,x,None]+d[None,x,:]
        weak = (bool((d[a,b] == via[a,b]).all()), bool((d[b,a] == via[b,a]).all()))
        strong = (bool((d[a,b] < no[a,b]).all()), bool((d[b,a] < no[b,a]).all()))
        return weak, strong


def flags(mask):
    while mask:
        one = mask & -mask
        yield one.bit_length()-1
        mask -= one


def check_route_census(case, issued, sides, geometry):
    """Count exact physical incidences. The proportion of exact paths through x tests strictness."""
    shared_bins = defaultdict(list)
    for i,(word,*_) in enumerate(sides):
        for x in word:
            shared_bins[x].append(i)
    paths = geometry.path_counts()
    d = geometry.dist.astype(np.int32)
    totals = Counter()
    first_by_x = {}
    for x, ids in shared_bins.items():
        if len(ids)<2:
            continue
        by_name, by_cause = defaultdict(int), defaultdict(int)
        panels = []
        for j,i in enumerate(ids):
            axes = tuple(sorted(set(sides[i][0])-{x}))
            panels.append(axes)
            for v in axes:
                by_name[v] |= 1 << j
            for k in sides[i][1]:
                by_cause[k] |= 1 << j
        all_bits = (1 << len(ids))-1
        private = tuple(by_name)
        per = Counter()
        marks = {k:[] for k in STRATA}
        tested = {}
        seen_axes = {}
        for j,(i,axes) in enumerate(zip(ids,panels,strict=True)):
            if axes not in seen_axes:
                mask = all_bits
                for v in axes:
                    mask &= ~by_name[v]
                seen_axes[axes] = mask
            allowed = seen_axes[axes] >> (j+1) << (j+1)
            per['one_measurement_shared'] += allowed.bit_count()
            for k in sides[i][1]:
                allowed &= ~by_cause[k]
            if not allowed:
                continue
            if axes not in tested:
                qa, qb = np.ix_(axes,private)
                pa = (d[qa,qb] == d[qa,x] + d[x,qb]).all(axis=0)
                pb = (d[qb,qa] == d[qb,x] + d[x,qa]).all(axis=0)
                ok = [all_bits]*4
                for t,v in enumerate(private):
                    g = pa[t] and all(paths[u][v] == paths[u][x]*paths[x][v] for u in axes)
                    h = pb[t] and all(paths[v][u] == paths[v][x]*paths[x][u] for u in axes)
                    for q, valid in enumerate((pa[t],pb[t],g,h)):
                        if not valid:
                            ok[q] &= ~by_name[v]
                tested[axes] = ok
            l,r,ls,rs = (allowed & v for v in tested[axes])
            per['one_shared_sixteen_distinct'] += allowed.bit_count()
            for key,v in zip(('some_L_to_R','some_R_to_L','every_L_to_R','every_R_to_L'),(l,r,ls,rs),strict=True):
                per[key] += v.bit_count()
            bilateral = l & r
            strict = ls & rs
            assert not strict & ~bilateral
            classifications = (strict,bilateral & ~strict,allowed & ~bilateral)
            for label, mask in zip(STRATA,classifications,strict=True):
                per[label] += mask.bit_count()
                room = 512-len(marks[label])
                if room:
                    marks[label].extend((x,i,ids[k]) for k in islice(flags(mask),room))
        observed = Counter(issued['exact_within_bank_count_by_shared_original'][str(x)])
        assert per==observed
        totals.update(per)
        first_by_x[x] = marks
    assert totals==Counter(issued['exact_within_bank_structural_count'])
    order = sorted(first_by_x,key=lambda x:(sha256(f'{TICKET}|outer-shared|{case}|{x}'.encode()).digest(),x))
    docket = []
    for k in STRATA:
        interleaved = (v for piece in zip_longest(*(first_by_x[x][k] for x in order)) for v in piece if v is not None)
        docket.extend((k, *j) for j in islice(interleaved,512))
    assert docket == [(r['stratum'],r['shared'],*r['ordered_role_ids']) for r in issued['docket']]
    return dict(sorted(totals.items()))


class Lower:
    def __init__(self, rows):
        self.rows = rows
        self.n = 1+max(v for t in rows for v in t)
        self.board = Minisat22()
        self.holds = defaultdict(list)
        self.guards = list(range(1+self.n, 1+self.n+len(rows)))
        for i, t in enumerate(rows):
            for p in combinations(sorted(t),2):
                self.holds[p].append(i)
            for s in (-1,1):
                self.board.add_clause([-self.guards[i], *(s*(v+1) for v in t)])

    def close(self):
        self.board.delete()

    def feasible(self, pairs, cut=None):
        pins = [((b*2)-1)*(v+1) for v,b in pairs]
        active = self.guards.copy()
        if cut is None:
            return self.board.solve(assumptions=active+pins)
        active[cut] *= -1
        return any(self.board.solve(assumptions=active+pins+[s*(v+1) for v in self.rows[cut]]) for s in (-1,1))

    def literal(self, model, pins, cut=None):
        value = int(model, 16)
        mask = (1 << self.n)-1
        assert 0 <= value <= mask
        assert all((value >> n)&1 == b for n,b in pins)
        bad = [i for i,(u,v,w) in enumerate(self.rows) if (value>>u)&1 == (value>>v)&1 == (value>>w)&1]
        assert bad == ([] if cut is None else [cut])
        return value

    def twosigns(self, models, pins, cut=None):
        a = self.literal(models[0], pins, cut)
        b = self.literal(models[1], [(n,1-v) for n,v in pins], cut)
        assert a ^ b == (1 << self.n)-1

    def source(self, raw, s):
        p = raw['proof']
        pins, causes, _, _ = s
        self.twosigns(p['complete_originals_hex'], list(pins.items()))
        assert set(causes) == {w['lower_index'] for w in p['cut_originals_hex']}
        for w in p['cut_originals_hex']:
            cut = w['lower_index']
            self.twosigns(w['states_hex'], [*pins.items(), *causes[cut]], cut)
        for parent in p['parents']:
            for first in parent['first_joins']:
                pub=tuple(first['public'])
                setting=tuple(zip(pub,map(int,first['word']),strict=True))
                feeds=[(f['measured'],f['hidden'],f['lower_index']) for f in first['feeds']]
                assert len(set(pub)|{v for m,h,_ in feeds for v in (m,h)})==6
                assert self.holds[tuple(sorted(pub))]
                for i,(m,h,cut) in enumerate(feeds):
                    om,oh,_=feeds[1-i]
                    assert any(j!=cut for j in self.holds[tuple(sorted((m,h)))])
                    assert any(j!=cut for j in self.holds[tuple(sorted((om,oh)))])
                    assert self.feasible((*setting,(m,1),(h,1)))
                    assert not self.feasible((*setting,(m,1),(h,0)))
                    assert self.feasible((*setting,(m,1),(om,1),(h,0),(oh,1)),cut)
                    assert not self.feasible((*setting,(om,1),(oh,0)),cut)
                axes=(*pub,*(m for m,h,c in feeds))
                measured=set()
                for suffix in product((0,1), repeat=3):
                    original=(0,*suffix)
                    fixed=tuple(zip(axes,original,strict=True))
                    assert self.feasible(fixed)
                    for value in (0,1):
                        if any(self.feasible((*fixed,(z,value))) for m,h,_ in feeds for z in (m,h)):
                            word=(*original,value)
                            measured.update((word,tuple(1-w for w in word)))
                assert len(measured)<32 and all(len({w[:j]+w[j+1:] for w in measured})==16 for j in range(5))

    def full_panel(self, axes):
        axes = tuple(sorted(axes))
        for suffix in product((0,1), repeat=len(axes)-1):
            assert self.feasible(zip(axes, (0,*suffix), strict=True))
        # The complement of each full assignment is also a full NAE model.
        return 1 << (len(axes)-1)

    def joint(self, x, left, right, signed):
        l, r = left[0], right[0]
        flip = l[x] ^ r[x]
        pins = dict([*l.items(), *((v,b^flip) for v,b in r.items())])
        assert pins == dict(signed['nominated_original_pins'])
        assert signed['part_outputs_aligned'] == (not flip)
        assert self.feasible(pins.items()) == signed['signed_original_intact']
        if signed['originals_hex']:
            self.twosigns(signed['originals_hex'], list(pins.items()))
        a_pins = [*pins.items(), *left[2], *((v,b^flip) for v,b in right[2])]
        assert self.feasible(a_pins) == signed['earlier_A_intact_context']
        if signed['A_context_originals_hex']:
            self.twosigns(signed['A_context_originals_hex'], a_pins)
        states = {j['index']:j['actual_originals'] for j in signed['literal_cut_states_hex']}
        failed = set()
        for role, f in ((left,0),(right,flip)):
            for cut, added in role[1].items():
                settings = [*pins.items(), *((v,b^f) for v,b in added)]
                if cut in states:
                    self.twosigns(states[cut], settings, cut)
                else:
                    assert not self.feasible(settings, cut)
                    failed.add(cut)
        assert len(states) == signed['signed_lower_returns'] == 16-len(failed)
        assert failed == set(signed['failed_starting_omissions'])
        payers = sorted(left[3] | right[3])
        assert all(self.holds[p] for p in payers)
        assert [(tuple(v['pair']), v['lower_indices']) for v in signed['specific_original_payers']] == [(v,self.holds[v]) for v in payers]
        cuts = set(left[1]) | set(right[1])
        assert [(tuple(p),i) for p,i in signed['unpaid_original_payers']] == [(p,self.holds[p][0]) for p in payers if len(self.holds[p])==1 and self.holds[p][0] in cuts]


def check(pair_path):
    bank_path = pair_path.with_name(pair_path.name.replace('-pairs.', '-bank.'))
    bank, issued = read(bank_path), read(pair_path)
    assert sha256(bank_path.read_bytes()).hexdigest() == issued['bank_artifact_sha256']
    rows = [tuple(t) for t in bank['base']]
    original = ROOT / bank['source_receipt']['path']
    assert sha256(original.read_bytes()).hexdigest() == bank['source_receipt']['sha256']
    raw = [tuple(t) for t in read(original)['knots']]
    n = bank['n']
    assert rows == raw[:1+next(j for j,t in enumerate(raw) if n-1 in t)]
    assert bank['base'] == issued['base']
    colors, _ = physical(rows)
    rank_count = rank_hash(bank['roster_id'],bank['bank'])
    sides = [side(row['proof']) for row in bank['roles']]
    physical_roles=[tuple(r['proof']['physical_variant_indices']) for r in bank['roles']]
    assert physical_roles==sorted(set(physical_roles))
    one, sixteen = registered_structure(sides)
    sr = issued['exact_within_bank_structural_count']
    assert (one,sixteen) == (sr.get('one_measurement_shared',0), sr.get('one_shared_sixteen_distinct',0))
    board = Lower(rows)
    bounded=bank.get('recovery_as_bounded_subframe')
    if bounded:
        assert bank['roster_id'].endswith('-r64')
        payers=sorted(board.holds)
        k=min(64,len(payers))
        ranks=[(len(payers)*(2*j+1))//(2*k) for j in range(k)]
        assert bounded['opened_payer_ranks']==ranks and bounded['all_held_payers']==len(payers)
        allowed={payers[i] for i in ranks}
        assert all(tuple(f['public']) in allowed for r in bank['roles'] for p in r['proof']['parents'] for f in p['first_joins'])
    used = sorted({i for row in issued['docket'] for i in row['ordered_role_ids']})
    fixed_upper=set(issued['fixed_upper_search_positions'])
    finalists={i for row in issued['docket'] if row['position'] in fixed_upper for i in row['ordered_role_ids']}
    sample=(used[:10]+used[-10:]) if used else list(range(min(10,len(sides))))
    checked_roles = sorted(set(sample)|finalists)
    for i in checked_roles:
        board.source(bank['roles'][i],sides[i])
    geometry = Routes(rows,colors)
    all_routes = check_route_census(bank['roster_id'],issued,sides,geometry)
    by_x = sorted(issued['docket'],key=lambda row:row['shared'])
    tally = Counter()
    missing = set()
    route_parents = {}
    other_full = set()
    qualified = defaultdict(list)
    for row in by_x:
        x = row['shared']
        i,j = row['ordered_role_ids']
        assert (physical_roles[i],physical_roles[j])==(tuple(row['left_physical']),tuple(row['right_physical']))
        a,b = sides[i],sides[j]
        left,right=a[0],b[0]
        assert left.keys() & right.keys() == {x} and not a[1].keys() & b[1].keys()
        weak,strong=geometry.classify(x,left,right)
        want = ('every_cheapest_both_ways' if all(strong) else 'some_cheapest_both_ways_only' if all(weak) else 'neither_two_way_condition')
        assert want == row['stratum']
        orig = row['originals']
        assert set(orig['axes']) == left.keys() | right.keys()
        tally[(want,orig['status'])] += 1
        if orig['status']=='missing':
            pins=tuple(map(tuple,orig['forbidden_pins']))
            if pins not in missing:
                assert set(n for n,_ in pins) <= set(orig['axes'])
                for f in (0,1):
                    assert not board.feasible((n,b^f) for n,b in pins)
                missing.add(pins)
        if orig['status']=='full':
            if all(weak):
                for word in (left,right):
                    key = tuple(sorted(word))
                    if key not in route_parents:
                        route_parents[key] = board.full_panel(key)
            elif tuple(orig['axes']) not in other_full:
                key=tuple(orig['axes'])
                if orig['method']=='independently_replayed_existential_resolution':
                    from wide_paid import residual
                    assert not residual(rows,key,{'pivots':[(v+1,) for v in orig['elimination_order']]})
                else:
                    assert len(key)<=13
                    board.full_panel(key)
                other_full.add(key)
            board.joint(x,a,b,row['signed'])
            criteria=row['signed']
            failures=[k for k in ('part_outputs_aligned','signed_original_intact','earlier_A_intact_context') if not criteria[k]]
            if criteria['signed_lower_returns']!=16:
                failures.append('sixteen_literal_signed_lower_returns')
            if criteria['unpaid_original_payers']:
                failures.append('every_actual_original_payer_on_all_cuts')
            assert failures==row['failed_pre_top_criteria']
            if not failures:
                qualified[want].append(row['position'])
    order=[p for name in STRATA for p in sorted(qualified[name])[:8]]
    assert order==issued['fixed_upper_search_positions']
    for name in STRATA:
        states=Counter({'joint_original_'+s:v for (k,s),v in tally.items() if k==name})
        admissions=len(qualified[name])
        if admissions:
            states['all_signed_and_payers']=admissions
            states['outside_fixed_paid_quota']=max(admissions-8,0)
        assert states==Counter(issued['outcomes'].get(name,{}))
    board.close()
    return {'case':bank['roster_id'],'base_knots':len(rows),'input_sha256':sha256(pair_path.read_bytes()).hexdigest(),
            'source_frame':'64 registered public-pair midpoint ranks' if bounded else 'all public held pairs',
            'regenerated_nominal_and_bin_slots':rank_count,'individual_roles':len(sides),
            'individual_eight_cut_signed_roles_replayed':checked_roles,'exactly_one_shared':one,
            'sixteen_distinct':sixteen,'route_and_original_status_on_all_listed':{'|'.join(k):v for k,v in sorted(tally.items())},
            'census_by_exact_shortest_path_multiplicities':all_routes,
            'route_distinct_complete_parent_panels':len(route_parents),
            'route_parent_complement_representatives_proved_by_literal_lower_SAT':sum(route_parents.values()),
            'exact_full_no_route_panels_replayed':len(other_full),
            'all_pre_upper_qualifiers_by_stratum':{name:len(qualified[name]) for name in STRATA},
            'physical_docket_positions':order,
            'distinct_missing_subwords_dual_SAT':len(missing),'signed_and_payment_checks_on_all_full':sum(v for (_,s),v in tally.items() if s=='full')}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('pairs', nargs='+', type=Path)
    args=parser.parse_args()
    print(json.dumps([check(p) for p in args.pairs],indent=2))
