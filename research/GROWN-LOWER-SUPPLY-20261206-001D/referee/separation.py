"""Complete physical signed catalogue and retained-knot distances at the first positive size."""
from collections import Counter, defaultdict, deque
from functools import lru_cache
from hashlib import sha256
import gzip
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys
from time import process_time

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / 'GROWN-LOWER-SUPPLY-20261206-001' / 'referee'
sys.path.insert(0, str(OLD))
from interpolate import first_prefix
from lower_supply import Snapshot, all_feeds, four_cause_parents, make_parent, merged, unrestricted_sources
from panel_filter import panel_projection
from signed_group import Allowed, Group, count_pair, names, pair_of_masks


def inventory(snapshot):
    leaf_counts, leaves = unrestricted_sources(snapshot, sorted(snapshot.donors))
    parents = four_cause_parents(snapshot, leaves)
    groups = {'A': {}, 'C': {}}
    spellings = []
    for p in parents:
        feeds = all_feeds(p)
        public = sum(1 << v for v in p['public'])
        for drop in (None, *sorted({m for m, _ in feeds})):
            kind = 'C' if drop is None else 'A'
            variant = p if drop is None else make_parent(p['sources'], p['cuts'], kind, drop)
            pins = pair_of_masks(variant['pins'])
            key = public, pins
            if key not in groups[kind]:
                g = Group(public, pins)
                g.physical = defaultdict(list)
                groups[kind][key] = g
            group = groups[kind][key]
            # A cut releases one replaced reading. Its physical h persists in the catalogue,
            # although that weaker original-return test does not pin h.
            roles = tuple(sorted((d, 1 << feeds[i][1], 1 << feeds[i ^ 1][1]) if kind == 'C' else (d, 0, 0)
                                 for i, d in enumerate(p['cuts'])))
            group.variants[roles] += 1
            group.physical[roles].append(len(spellings))
            spellings.append(variant)
    return leaf_counts, len(parents), {k: list(v.values()) for k, v in groups.items()}, spellings


class OriginalPaths:
    def __init__(self, snapshot):
        self.neighbors = defaultdict(dict)
        for d, knot in enumerate(snapshot.roster):
            for x, y in combinations(knot, 2):
                self.neighbors[x].setdefault(y, d)
                self.neighbors[y].setdefault(x, d)

    @lru_cache(maxsize=None)
    def paths(self, start, omit):
        assert start != omit
        found = {start: ((start,), ())}
        waiting = deque([start])
        while waiting:
            old = waiting.popleft()
            path, rows = found[old]
            for new, row in sorted(self.neighbors[old].items()):
                if new != omit and new not in found:
                    found[new] = (*path, new), (*rows, row)
                    waiting.append(new)
        return found

    def matrix(self, left, right, omit):
        table = [[self.paths(a, omit).get(b) for b in right] for a in left]
        finite = [(len(p[1]), i, j, p) for i, row in enumerate(table) for j, p in enumerate(row) if p is not None]
        best = min(finite) if finite else None
        return [[None if p is None else len(p[1]) for p in row] for row in table], best


def passing(own, other, oracle):
    answers = {}
    zero, one = own.zero | other.zero, own.one | other.one
    for roles in own.variants:
        for d, z, o in roles:
            key = d, z, o
            if key not in answers:
                answers[key] = (not (zero & o or one & z) and bool(
                    oracle.panel(d, own.zero | z, own.one | o) & oracle.panel(d, other.zero, other.one)))
            if not answers[key]:
                break
        else:
            yield sum(1 << d for d, _, _ in roles), own.physical[roles]


def encode_parent(p):
    return {'kind': p['kind'], 'replaced_raw': p['dropped'], 'pins': p['pins'], 'cuts0': p['cuts'],
            'leaves_in_order': [{'public': pub, 'public_bits': w, 'ordered_measured_hidden': feeds}
                                for pub, w, feeds in p['sources']]}


def conduct(source):
    t = process_time()
    snapshot = Snapshot(source)
    try:
        counts, parent_count, books, spellings = inventory(snapshot)
        paths = OriginalPaths(snapshot)
        oracle = Allowed(snapshot)
        for groups in books.values():
            for g in groups:
                g.finish(oracle)
        print('indexed', parent_count, {k: len(v) for k, v in books.items()}, round(process_time()-t,2), flush=True)
        panels, parents, geometries, matches, summaries = {}, {}, {}, [], {}
        unsigned_id, geometry_id = {}, {}
        target_tested = set()
        examples = {}
        profile = Counter()
        stricter = Counter()

        def panel(names_mask):
            if names_mask not in unsigned_id:
                pid = len(unsigned_id)
                unsigned_id[names_mask] = pid
                qs = tuple(names(names_mask))
                test = panel_projection(snapshot.roster, qs)
                if not test['full']:
                    core = tuple(tuple(x) for x in test['missing_subword'])
                    assert not snapshot.permits(core)
                    assert not snapshot.permits(tuple((v, 1-b) for v, b in core))
                panels[pid] = {'raw_originals': qs, **test}
            return unsigned_id[names_mask]

        def geom(hidden_a, hidden_b, shared):
            key = hidden_a, hidden_b, shared
            if key not in geometry_id:
                gid = len(geometries)
                geometry_id[key] = gid
                record = {'left_ordered_hidden': hidden_a, 'right_ordered_hidden': hidden_b, 'shared_public': shared}
                for omit, tag in ((None,'whole'), (shared,'without_shared_public')):
                    mat, close = paths.matrix(hidden_a, hidden_b, omit)
                    record[tag] = {'four_by_four': mat, 'minimum': None if close is None else close[0],
                                   'nearest_slots': None if close is None else close[1:3],
                                   'nearest_path_raw_names_and_rows0': None if close is None else close[3]}
                geometries[gid] = record
            return geometry_id[key]

        @lru_cache(maxsize=131072)
        def strong(d, own, others, zero, one):
            # A fixed given shared with another role cannot both reverse and stay intact.
            return bool(oracle.panel(d, zero | (1 << own), one | others))

        def record(a_id,b_id,shared):
            a,b = spellings[a_id], spellings[b_id]
            for idx, p in ((a_id,a), (b_id,b)):
                if idx not in parents:
                    parents[idx] = encode_parent(p)
            ha,hb = (tuple(h for _, h in all_feeds(p)) for p in (a,b))
            fixed = merged(a['pins'], b['pins'])
            zero,one = pair_of_masks(fixed)
            if fixed not in target_tested:
                # Distinct direct SAT check of both target words on this original lower.
                assert snapshot.permits(fixed) and snapshot.permits(tuple((v,1-t) for v,t in fixed))
                target_tested.add(fixed)
            pid = panel(zero | one)
            gid = geom(ha, hb, shared)
            geom_row = geometries[gid]
            dmin = geom_row['whole']['minimum']
            dcut = geom_row['without_shared_public']['minimum']
            h = ha + hb
            cuts = a['cuts'] + b['cuts']
            all_one = sum(1 << v for v in set(h))
            # A replacement need not fix its dropped old name. For causal attribution add all
            # intact hidden signs to the common input before grading each actual reversal.
            intact_h = bool(oracle.panel(-1, zero, one | all_one))
            released = sum(1 << i for i, (d, name) in enumerate(zip(cuts,h,strict=True))
                           if intact_h and h.count(name)==1 and strong(d, name, all_one ^ (1 << name), zero, one))
            full = panels[pid]['full']
            group = (a['kind']+b['kind'], dmin, dcut, full)
            profile[group] += 1
            stricter[(dmin,dcut, int(intact_h), released.bit_count())] += 1
            row = (a_id,b_id,pid,gid,int(intact_h),released)
            matches.append(row)
            if group not in examples:
                examples[group] = row

        for lh, rh in (('C','C'),('A','C'),('A','A')):
            phase = lh + rh
            before = len(matches)
            metrics = Counter()
            left, right = books[lh], books[rh]
            by_shared = defaultdict(list)
            for j, group in enumerate(right):
                for v in names(group.pub):
                    by_shared[v, bool(group.one & (1 << v))].append((j, group))
            for i, a in enumerate(left):
                for s in names(a.pub):
                    for j, b in by_shared[s, bool(a.one & (1 << s))]:
                        if (lh == rh and j <= i) or (a.names & b.names) != 1 << s:
                            continue
                        multiplicity = count_pair(a,b)
                        if not multiplicity:
                            continue
                        metrics['eight_distinct'] += multiplicity
                        if not a.intact & b.intact:
                            continue
                        metrics['intact_physical'] += multiplicity
                        valid_a = tuple(passing(a,b,oracle))
                        if not valid_a:
                            continue
                        any_joint = False
                        for cut_b, ids_b in passing(b,a,oracle):
                            for cut_a, ids_a in valid_a:
                                if cut_a & cut_b:
                                    continue
                                any_joint = True
                                metrics['signed_group_and_role_keys'] += 1
                                for aid, bid in product(ids_a, ids_b):
                                    record(aid,bid,s)
                        metrics['signed_setting_group_pairs'] += any_joint
            metrics['signed_physical'] = len(matches) - before
            summaries[phase] = dict(metrics)
            print(phase, dict(metrics), round(process_time()-t,2), flush=True)
        def ordering(item):
            return str(item[0])
        return {'source':source,'role_parent_inventory': {'first':dict(counts),'base_four_cause':parent_count,
                'group_sizes': {k:len(v) for k,v in books.items()}, 'parent_spelling_count':len(spellings)},
                'by_family':summaries,'checked_distinct_signed_original_contexts_up_to_complement':len(target_tested),
                'each_checked_original_target_and_complement_allowed':True,
                'physical_match_columns':['left_parent_id','right_parent_id','unsigned_original_panel_id','ordered_geometry_id',
                                          'all_hidden_one_intact_on_common_input','own_one_zero_seven_one_cut_mask'],
                'physical_matches':matches,'parents_on_matches':parents,'original_panels':panels,'geometries':geometries,
                'distance_and_original_projection':[[*k,v] for k,v in sorted(profile.items(),key=ordering)],
                'distance_and_strong_returns':[[*k,v] for k,v in sorted(stricter.items(),key=ordering)],
                'representatives':[[*k,v] for k,v in sorted(examples.items(),key=ordering)],
                'cpu_seconds':round(process_time()-t,3)}
    finally:
        snapshot.close()


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
    result=conduct(first_prefix(1,34))
    data=gzip.compress(json.dumps(result,separators=(',',':')).encode(),mtime=0)
    out=HERE/'complete_34.json.gz'
    out.write_bytes(data)
    print('saved',len(data),sha256(data).hexdigest(),result['distance_and_original_projection'],flush=True)
