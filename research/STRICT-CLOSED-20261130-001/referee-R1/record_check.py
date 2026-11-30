"""Check the freeze, cross-study controls, raw post-reading and the earlier object index."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent
PRIOR = STUDY.parent / 'ONE-RULE-20261130-001'
sys.path.insert(0, str(STUDY.parent / 'NAE-LAYER-20261127-001/referee-R1'))
from growth_rule import advance

BLOCKS = ((0, 5, 6), (1, 9, 10), (2, 3, 4))
BASE = ((0, 1, 2), (0, 3, 4), (1, 5, 6))
QUERIES = ['strict block majorities', 'pair free not-all-equal', 'closed stages forbidding cuts',
           'free growth co-knotted pair', 'random meeting patterns']


def get(*cmd):
    return subprocess.check_output(cmd, cwd=ROOT, text=True)


def manifest():
    records = []
    for line in (STUDY / 'frozen.sha256').read_text().splitlines():
        expected, path = line.split()
        actual = sha256((ROOT / path).read_bytes()).hexdigest()
        committed = subprocess.check_output(['git', 'show', f'f590ea9c8e:{path}'], cwd=ROOT)
        assert sha256(committed).hexdigest() == actual == expected
        records.append(dict(path=path, sha256=actual))
    return records


def posts(rounds):
    """Sum over the first-stage assignments. Each second-stage birth has private fresh places."""
    archive = json.loads((PRIOR / 'post/first_hit.json').read_text())
    first = advance(BASE).supports
    stages = [first, advance(first).supports][:rounds]
    raw = {x for k in first for x in k}
    assert raw == set(range(15))
    bitmasks = [sum(1 << x for x in k) for k in first]
    blockmasks = [sum(1 << x for x in b) for b in BLOCKS]
    rows = {}
    for t, stage in enumerate(stages, 1):
        extensions = []
        fresh_seen = set()
        for k in stage[len(first):]:
            old = tuple(x for x in k if x in raw)
            fresh = tuple(x for x in k if x not in raw)
            assert old and fresh and not fresh_seen.intersection(fresh)
            fresh_seen.update(fresh)
            extensions.append((sum(1 << x for x in old), len(fresh)))
        words = Counter()
        restored = [set() for _ in stage]
        fibers = [[defaultdict(set) for k in stage] for b in BLOCKS]
        for s in range(1 << len(raw)):
            bad = [i for i, m in enumerate(bitmasks) if s & m in (0, m)]
            if len(bad) > 1:
                continue
            readings = [int((s & m).bit_count() >= 2) for m in blockmasks]
            word = sum(v << (2-i) for i, v in enumerate(readings))
            if bad:
                if word in (0, 7):
                    restored[bad[0]].add(word)
                continue
            mass = 1
            for m, f in extensions:
                mass *= (1 << f) - int(s & m in (0, m))
            words[word] += mass
            for i, k in enumerate(stage):
                # Fix all old places at this knot. Fresh identities occur here only,
                # so every local nonconstant completion extends independently.
                if all(len(fibers[j][i].get(-1, ())) == 2 for j in range(3)):
                    continue
                m = sum(1 << x for x in k if x in raw)
                new_count = sum(x not in raw for x in k)
                for tail in range(1 << new_count):
                    if (not (s & m) and tail == 0) or ((s & m) == m and tail + 1 == 1 << new_count):
                        continue
                    key = ((s & m) << new_count) + tail
                    for j, value in enumerate(readings):
                        fibers[j][i][key].add(value)
                        if len(fibers[j][i][key]) == 2:
                            fibers[j][i][-1] = {0, 1}
        # Dropping a later law has no effect on the old projection since every
        # first-stage assignment already extends across every later law.
        assert all(len(values) in (0, 2) for values in restored)
        required = [i for i, v in enumerate(restored) if v]
        measured = dict(knots=list(map(list, stage)), **{'start knots': len(BASE),
                        'states': sum(words.values()), 'words': sorted(words),
                        'exactly not-all-equal': sorted(words) == list(range(1, 7)), 'laws needed': required,
                        'births needed': [list(stage[i]) for i in required if i >= len(BASE)],
                        'read at a single knot': [any(-1 not in f for f in b) for b in fibers]})
        assert measured == archive[f'round {t}']
        rows[f'round {t}'] = dict(allowed=measured['states'], upper_words=dict(sorted(words.items())),
                                   essential=required, largest_overlap_within_block=max(
                                       len(set(k) & set(b)) for k in stage for b in BLOCKS))
    env = dict(os.environ, PYTHONPATH=str(ROOT / 'tools'))
    args = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', 'a b c; ~a ~b ~c',
            '--loops', 'a', 'b', '--contact', 'c', '--json']
    canonical = json.loads(subprocess.check_output(args, cwd=ROOT, env=env))
    assert canonical['is_knot'] == archive['knot checker on not-all-equal of the three majorities'] is True
    return rows


def draw_witnesses(pilot):
    record = json.loads((HERE / 'laws_uniform.json').read_text())['histories from zero knots']
    result = []
    for expected in list(record.values())[:1 if pilot else None]:
        rng = Random(expected['seed'])
        draws = []
        while len(draws) < 6:
            proposal = sorted(rng.sample(range(9), 3))
            if proposal not in draws:
                draws.append(proposal)
        assert draws == expected['draw order']
        stage = [set(k) for k in draws]
        groups = set(range(9))
        assert all(sum(x in k for k in stage) == 2 for x in groups)
        blocks = [set(b) for b in combinations(groups, 3) if all(len(set(b) & k) <= 1 for k in stage)]
        states = [set(x for x in groups if s >> x & 1) for s in range(512)]
        bad = [{i for i, k in enumerate(stage) if not 0 < len(s & k) < 3} for s in states]
        witnesses = []
        for bs in combinations(blocks, 3):
            if len(set.union(*bs)) != 9:
                continue
            words = [tuple(int(len(s & b) >= 2) for b in bs) for s in states]
            allowed_words = {w for w, broken in zip(words, bad) if not broken}
            if len(allowed_words) != 6 or any(len(set(w)) == 1 for w in allowed_words):
                continue
            critical = {next(iter(broken)) for w, broken in zip(words, bad) if len(set(w)) == 1 and len(broken) == 1}
            assert critical == set(range(6))
            witnesses.append(sorted(map(sorted, bs)))
        assert sorted(witnesses) == sorted(sorted(map(sorted, r['blocks'])) for r in expected['strict bound triples'])
        result.append(dict(seed=expected['seed'], allowed=sum(not x for x in bad), strict_partitions=witnesses))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    pilot = parser.parse_args().pilot
    start = perf_counter()
    queries = {}
    for q in QUERIES[:1 if pilot else None]:
        found = json.loads(get(sys.executable, '-B', 'scripts/track.py', 'objects', q, '--json', '--limit', '8'))
        queries[q] = [r['id'] for r in found['index']]
    out = dict(frozen_files=manifest(), object_queries=queries, prior_unrestricted_post=posts(1 if pilot else 2),
               checked_uniform_draws=draw_witnesses(pilot),
               subject_outputs=sorted(str(p.relative_to(STUDY)) for p in (STUDY / 'out').glob('*')),
               subject_has_post_directory=(STUDY / 'post').is_dir())
    out['seconds'] = perf_counter() - start
    if not pilot:
        (HERE / 'record_counts.json').write_text(json.dumps(out, indent=2) + '\n')
    print(out['prior_unrestricted_post'], out['seconds'])


if __name__ == '__main__':
    main()
