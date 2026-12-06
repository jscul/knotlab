"""Read the frozen older histories and the complete older donor dictionary."""

from collections import Counter, defaultdict
from gzip import open as gzopen
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
EARLIER = RESEARCH / 'GROWN-ORDER-20261206-001'
sys.path.insert(0, str(EARLIER / 'referee'))
from physical import Language, Patch, decoded, opposite, side, tape, tri
from terminal import reading


def fresh_exception(patch, pair):
    if pair not in patch.boundary or any(patch.counts[v] != 3 for v in pair):
        return None
    existing, = patch.owners[pair]
    third = opposite(*pair, existing)
    return {'payer': pair, 'kind': 'fresh', 'third_position': third,
            'collision': third in patch.counts, 'row': tri((*pair, third)),
            'donor_class': 'added fresh count (3,3)'}


def audit_terminals(language):
    source = RESEARCH / 'GROWN-ORDER-20261206-001A/full_search.json.gz'
    with gzopen(source, 'rt') as stream:
        earlier = json.load(stream)
    reports = []
    for group in earlier['four_children']:
        for order in group['oldest_schedules']:
            start = group['common_written']
            patch = Patch.reference(start)
            for move in order['history']:
                names = {index: pos for pos, index in patch.labels.items()}
                pair = side(*(names[v] for v in move['payer']))
                action = patch.offer(pair, language)
                assert action and not action['collision']
                assert fresh_exception(patch, pair) is None
                third = -1 if action['kind'] == 'fresh' else patch.labels[action['third_position']]
                assert third == move['third']
                patch = patch.add(action)
                reading(patch)
            inherited = []
            new = []
            for pair in sorted(patch.boundary):
                if patch.offer(pair, language):
                    inherited.append(pair)
                exc = fresh_exception(patch, pair)
                if exc:
                    if not exc['collision']:
                        reading(patch.add(exc))
                    new.append({'payer': sorted(patch.labels[v] for v in pair),
                                'developed_third': exc['third_position'],
                                'developed_position_previously_occupied': exc['collision']})
            rows = sorted(sorted(patch.labels[v] for v in t) for t in patch.rows)
            fingerprint = sha256(json.dumps(rows, separators=(',', ':')).encode()).hexdigest()
            assert fingerprint == order['last_roster_sha256'] and not inherited
            reports.append({'common_knots': start, 'first_payer': order['history'][0]['payer'],
                            'actual_end': len(patch.rows), 'singly_held': len(patch.boundary),
                            'old_offers': len(inherited), 'new_offers': len(new),
                            'new_paid_pairs': new, 'roster_sha256': fingerprint})
    return {'input_sha256': sha256(source.read_bytes()).hexdigest(), 'terminals': reports}


def actual_development(rows):
    owners = defaultdict(list)
    for i, row in enumerate(rows):
        for pair in combinations(row, 2):
            owners[pair].append(i)
    dual = {i: set() for i in range(len(rows))}
    for kept in owners.values():
        if len(kept) == 2:
            a, b = kept
            dual[a].add(b)
            dual[b].add(a)
        else:
            assert len(kept) == 1
    assert all(dual[i] == set((i-1, i+1)) & set(dual) for i in dual)
    positions = dict(zip(rows[0], ((0, 0), (1, 0), (1, 1))))
    for prev, nxt in zip(rows, rows[1:]):
        pair = set(prev) & set(nxt)
        assert len(pair) == 2
        old, = set(prev) - pair
        new, = set(nxt) - pair
        assert new not in positions
        positions[new] = opposite(*(positions[v] for v in pair), positions[old])
    return positions


def audit_sixteen(language):
    recorded = RESEARCH / 'WEAVE-MEMORY-20261206-001/referee/global_and_seed.json'
    rows = [tuple(t) for t in json.loads(recorded.read_bytes())['global_chain']['rows']]
    points = actual_development(rows)
    aliases = [[a,b] for a,b in combinations(points, 2) if points[a] == points[b]]
    assert aliases == [[1,17]]
    reachable = {(i, i) for i in range(len(rows))}
    evidence = []
    for width in range(1, len(rows)):
        for left in range(len(rows)-width+1):
            right = left+width-1
            interval = rows[left:right+1]
            names = set(v for t in interval for v in t)
            assert len({points[v] for v in names}) == len(names)
            patch = Patch([tri(points[v] for v in t) for t in interval],
                          {points[v]: v for v in names})
            reading(patch)
            for nexti in (left-1, right+1):
                if not 0 <= nexti < len(rows):
                    continue
                nxt = rows[nexti]
                oldpair = sorted(names & set(nxt))
                assert len(oldpair) == 2
                payer = side(*(points[v] for v in oldpair))
                assert payer in patch.boundary
                held = patch.offer(payer, language)
                exc = fresh_exception(patch, payer)
                assert not (held and exc)
                candidate = held or exc
                target, = set(nxt)-names
                accepted = bool(candidate and candidate['kind'] == 'fresh' and
                                candidate['third_position'] == points[target])
                previous = (left,right) in reachable
                if accepted and previous:
                    reachable.add((min(left,nexti),max(right,nexti)))
                evidence.append({'present_rows_inclusive': [left,right],
                                 'append_row': nexti, 'payer_names': oldpair,
                                 'endpoint_counts': sorted(patch.counts[v] for v in payer),
                                 'physically_present_prefix_reachable': previous,
                                 'allowed_at_prefix': accepted,
                                 'inherited_donor': bool(held), 'added_exception': bool(exc)})
    return {'source_sha256': sha256(recorded.read_bytes()).hexdigest(), 'rows': rows,
            'final_coincident_names': aliases, 'dual_is_path': True,
            'all_nonempty_intervals': len(rows)*(len(rows)+1)//2,
            'rooted_tests': len(evidence), 'reachable_intervals': sorted(reachable),
            'by_number_of_rows': sorted(Counter(b-a+1 for a,b in reachable).items()),
            'historical_word_reachable': (0,len(rows)-1) in reachable,
            'extensions': evidence}


if __name__ == '__main__':
    language = Language(full=True)
    print(json.dumps({'old_classes': len(language.keys), 'earlier_terminals': audit_terminals(language),
                      'all_orders_for_archived_sixteen': audit_sixteen(language)}, indent=2))
