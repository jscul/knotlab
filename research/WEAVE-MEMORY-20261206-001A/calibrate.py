"""Check the advisor's written fans and calibrate the exact state-key machinery."""

import argparse
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
import json
import os
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter

from engine import Rule, SEED, Board, from_rows
from faith import exact_gate


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT / ('experiments/GROW-COUNT-20261111-001A/'
                  'GROW-COUNT-20261111-001A-E001_count_from_growth/census.py')
FANS = ((0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6),
        (1, 2, 7), (1, 7, 8), (1, 8, 9), (1, 9, 10), (0, 1, 6))
MODES = {
    'weak': Rule(), 'weak_local': Rule(priority='local'), 'weak_no_fifths': Rule(no_fifths=True),
    'weak_both': Rule(priority='local', no_fifths=True),
    'strict': Rule(strict=True),
}


def archived_module():
    spec = spec_from_file_location('weave_memory_archived_count', ARCHIVE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def archived_world(archive, board):
    world = archive.World()
    world.knots.clear()
    world.mult.clear()
    world.V = board.n
    for t in board.rows:
        world.add(t)
    return world


def compare_geometry(archive, board):
    world = archived_world(archive, board)
    for v in range(board.n):
        components, path_or_cycle, cycle = world.link_components(v)
        assert (components, path_or_cycle, cycle) == (1, True, v not in board.ends)
    raw = {tuple(sorted((*p, z))) for p in world.pairs(1) for z in range(board.n + 1) if z not in p}
    fast = set(board.offered())
    assert fast <= raw or all(t in board.rows for t in fast - raw)
    for t in raw:
        legal = archive.legal(world, t, 'disc')
        world.V = board.n
        if legal:
            assert t in fast
            closes = archive.closings(world, t)
            world.V = board.n
            assert sorted(closes) == sorted(board.count[v] + 1 for v in board.closings(t))
        else:
            assert board.structural(t, Rule()) == 'disc'
    return world, len(raw)


def literal_states(board):
    masks = [sum(1 << v for v in t) for t in board.rows]
    return [s for s in range(1 << board.n) if all(s & p not in (0, p) for p in masks)]


def projection(words, row):
    return {''.join(str((s >> v) & 1) for v in row) for s in words}


def knotlab_controls():
    env = dict(os.environ, PYTHONPATH=str(ROOT/'tools'))
    values = {}
    for name, clauses in {'written': 'a b c; -a -b -c', 'unwritten': 'a -a'}.items():
        proc = subprocess.run([sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', clauses,
                               '--loops', 'a', 'b', '--contact', 'c', '--json'], cwd=ROOT, env=env,
                              capture_output=True, check=True, text=True)
        values[name] = json.loads(proc.stdout)
    assert values['written']['is_knot'] and not values['unwritten']['is_knot']
    return values


def grade(board, archive, all_words=True):
    world, offers = compare_geometry(archive, board)
    gate = exact_gate(board, witness=all_words)
    assert gate['passes'] and archive.faithful(world, 'NAE')
    brute = literal_states(board) if all_words else None
    if all_words:
        for t in combinations(range(board.n), 3):
            models = gate['words'][','.join(map(str, t))]
            assert set(models) == projection(brute, t)
            assert all(int(model, 16) in brute for model in models.values())
    curvature = sum(3 - board.count[v] for v in board.ends)
    if board.boundary:
        assert curvature == 6 and len(board.rows) - len(board.owners) + board.n == 1
    return {'written_knots': len(board.rows), 'names': board.n, 'counts': board.count,
            'boundary': board.circuit(), 'closed': sorted(set(range(board.n)) - board.ends.keys()),
            'permanently_open_six': board.locked(), 'curvature': curvature, 'raw_candidates_in_oracle': offers,
            'projected_triples': len(list(combinations(range(board.n), 3))), 'exact_signature_queries': gate['queries'],
            'allowed_states': len(brute) if all_words else None}


def validate_fans():
    archive = archived_module()
    board = Board(SEED)
    frames = [grade(board, archive)]
    modes = {key: [] for key in MODES}
    for i, t in enumerate(FANS, start=1):
        for name, rule in MODES.items():
            modes[name].append(board.menu(rule).get(t, 'unpayable'))
        assert not isinstance(board.menu(Rule())[t], str)
        board = board.child(t)
        frames.append(grade(board, archive) | {'birth': i, 'written': t})
    assert frames[8]['counts'][:2] == [5, 5]
    assert frames[8]['permanently_open_six'] == []
    assert board.locked() == [1]
    moves = [t for t, result in board.menu(Rule()).items() if not isinstance(result, str) and exact_gate(board.child(t))['passes']]
    assert moves and all(1 not in t for t in moves)
    rng = random.Random(211111)
    started = perf_counter()
    key = board.normalize()
    for _ in range(300):
        p = list(range(board.n))
        rng.shuffle(p)
        assert from_rows(tuple(p[v] for v in row) for row in board.rows).normalize() == key
    canonical_time = perf_counter() - started
    return {'archived_engine_sha256': sha256(ARCHIVE.read_bytes()).hexdigest(), 'advisor_trace': FANS,
            'frames': frames, 'guard_checks_on_same_trace': modes, 'remaining_faithful_weak_moves': moves,
            'canonical_permutation_checks': 300, 'canonical_calibration_seconds': canonical_time,
            'close_stage_name': 0, 'locked_open_after_close_name': 1, 'knotlab_projections': knotlab_controls()}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    answer = validate_fans()
    args.out.write_text(json.dumps(answer, indent=2) + '\n')
    print({key: answer[key] for key in ('canonical_calibration_seconds', 'remaining_faithful_weak_moves')})
