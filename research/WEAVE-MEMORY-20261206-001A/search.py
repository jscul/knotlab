"""Enumerate reachable zero-memory patches by written count and exact isomorphism."""

from argparse import ArgumentParser
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import monotonic, process_time

from engine import Rule, SEED, Board, side


MODES = {
    'bare': Rule(), 'local': Rule(priority='local'), 'no_fifths': Rule(no_fifths=True),
    'both': Rule(priority='local', no_fifths=True),
    'strict': Rule(strict=True), 'strict_local': Rule(strict=True, priority='local'),
    'strict_no_fifths': Rule(strict=True, no_fifths=True),
    'strict_both': Rule(strict=True, priority='local', no_fifths=True),
    'primitive_both': Rule(priority='local', no_fifths=True, readiness='primitive'),
    'global': Rule(priority='global'), 'global_both': Rule(priority='global', no_fifths=True),
    'co_knotted_both': Rule(priority='local', no_fifths=True, adjacency='co_knotted'),
}
CERTIFICATES = ('locked_six', 'incompatible_fifths', 'stranded_fifth', 'coincident_development', 'empty_menu')


def observations(board, rule, menu):
    results = {}
    locked = board.locked()
    if locked:
        results['locked_six'] = {'names': locked}
    for a, b in sorted(board.boundary):
        if board.count[a] == board.count[b] == 5:
            closes = [tuple(sorted((v, *board.ends[v]))) for v in (a, b)]
            if closes[0] != closes[1]:
                results['incompatible_fifths'] = {'shared_pair': (a, b), 'required_closings': closes}
                break
    if rule.no_fifths and not locked:
        for v, others in sorted(board.ends.items()):
            if board.count[v] != 5:
                continue
            t = tuple(sorted((v, *others)))
            if menu.get(t) != 'adjacent_open_fifths' or isinstance(board.structural(t, rule, apply_fifths=False), str):
                continue
            post = board.child(t)
            for pair in sorted(post.boundary):
                if all(post.count[p] >= 5 for p in pair):
                    # A new neighbour pair is irreversible. An old boundary
                    # pair with a neighbour of v raised 4→5 cannot disappear
                    # while v holds five and that neighbour is held below five.
                    results['stranded_fifth'] = {'name':v, 'required_closing': t, 'blocking_pair': pair,
                                                   'new_pair_at_close': pair not in board.boundary,
                                                   'blocking_counts_before': [board.count[x] for x in pair],
                                                   'blocking_counts_after': [post.count[x] for x in pair]}
                    break
            if 'stranded_fifth' in results:
                break
    developed = board.development()
    assert 'inconsistent' not in developed
    if developed['collisions']:
        results['coincident_development'] = {'same_position': developed['collisions'],
                                             'developed_positions': developed['positions']}
    if board.boundary and all(isinstance(kind, str) for kind in menu.values()):
        results['empty_menu'] = {'reasons': dict(Counter(menu.values()))}
    return results


def state_digest(order):
    chain = sha256()
    for key in sorted(order):
        chain.update(key)
    return chain.hexdigest()


def history(node, ancestors):
    reversed_moves = []
    current = node
    for layer in reversed(ancestors[1:]):
        parent, move = layer[current]
        reversed_moves.append((parent, tuple(move), current))
        current = parent
    assert current == SEED
    chronological = []
    labels = [0, 1, 2]
    real = Board(SEED)
    for parent, t, child in reversed(reversed_moves):
        frame = Board(parent)
        key, forward = frame.child(t).normalize(with_relabel=True)
        assert key == child
        maps = labels + ([len(labels)] if frame.n in t else [])
        physical = tuple(sorted(maps[v] for v in t))
        chronological.append(physical)
        labels = [0] * len(maps)
        for v, canonical in enumerate(forward):
            labels[canonical] = maps[v]
        real = real.child(physical)
    assert real.normalize() == node
    return real, chronological


def record(node, ancestors, rule, kind):
    original, writes = history(node, ancestors)
    menu = original.menu(rule)
    measured = observations(original, rule, menu)
    assert kind in measured
    return {'knots': len(original.rows), 'births_from_seed': len(writes), 'writes': writes, 'end': original.rows,
            'degree': original.count, 'boundary': original.circuit(), 'canonical_hex': node.hex(),
            'observable': measured[kind], 'other_at_this_same_state': sorted(measured.keys() - {kind}),
            'full_next_menu': [{'offer':t,'verdict':v} for t,v in menu.items()]}


def expand(layer, next_keys, rule):
    counts = Counter()
    for parent in sorted(layer):
        board = Board(parent)
        menu = board.menu(rule)
        for t, closes in menu.items():
            if isinstance(closes, str):
                counts[closes] += 1
                continue
            child = board.child(t)
            key = child.normalize()
            next_keys.setdefault(key, (parent, bytes(t)))
            counts['fresh' if board.n in t else 'held_third'] += 1
    return counts


def search(mode, max_knots, targets, seconds):
    rule = MODES[mode]
    layers = [{SEED: None}]
    found, progress = {}, []
    began = monotonic()
    cpu = process_time()
    for size in range(1, max_knots+1):
        layer = layers[-1]
        stats = Counter()
        for i, key in enumerate(sorted(layer)):
            if i % 128 == 0 and monotonic() - began > seconds:
                return finish(mode, rule, found, progress, 'time_before_complete_layer', began, cpu,
                              {'partial_size':size, 'states_assessed':i, 'whole_layer_size':len(layer)})
            board = Board(key)
            seen = observations(board, rule, board.menu(rule))
            stats.update(seen.keys())
            for kind in seen:
                if kind not in found:
                    found[kind] = record(key, layers, rule, kind)
        cell = {'knots':size,'classes':len(layer),'class_sha256':state_digest(layer),'observations':dict(stats)}
        progress.append(cell)
        print(mode, size, len(layer), dict(stats), round(monotonic()-began,3), flush=True)
        if targets <= found.keys():
            return finish(mode, rule, found, progress, 'targets_met', began, cpu)
        if not layer:
            return finish(mode, rule, found, progress, 'frontier_empty', began, cpu)
        if size == max_knots:
            break
        next_keys, counts = {}, Counter()
        # Keep the refusal counts and partial fan-out separate from complete layers.
        ordered = sorted(layer)
        for i in range(0, len(ordered), 128):
            if monotonic() - began > seconds:
                return finish(mode, rule, found, progress, 'time_during_next_frontier', began, cpu,
                              {'parent_size':size,'parents_expanded':i,'whole_layer_size':len(ordered),
                               'partial_children':len(next_keys),'partial_moves':dict(counts)})
            counts.update(expand(ordered[i:i+128], next_keys, rule))
        cell['all_candidate_decisions_from_layer'] = dict(counts)
        cell['children_before_next_class_reduction'] = counts['fresh'] + counts['held_third']
        layers.append(next_keys)
    return finish(mode, rule, found, progress, 'knots_cap', began, cpu)


def finish(mode, rule, found, progress, stop, began, cpu, incomplete=None):
    return {'mode':mode, 'rule':asdict(rule), 'minimum_verified_knots_by_certificate': {k:v['knots'] for k,v in found.items()},
            'complete_layers':progress, 'certificates':found, 'stopped':stop, 'unsearched':incomplete,
            'wall_seconds':monotonic()-began, 'cpu_seconds':process_time()-cpu}


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--mode', required=True, choices=MODES)
    ap.add_argument('--max-knots', type=int, default=30)
    ap.add_argument('--seconds', type=float, default=3300)
    ap.add_argument('--until', nargs='+', choices=CERTIFICATES, required=True)
    ap.add_argument('--out',type=Path,required=True)
    args = ap.parse_args()
    found = search(args.mode,args.max_knots,set(args.until),args.seconds)
    args.out.write_text(json.dumps(found,indent=2)+'\n')


if __name__ == '__main__':
    main()
