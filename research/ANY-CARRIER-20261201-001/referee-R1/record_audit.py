"""Audit saved totals, controls, earlier counts, and what the positive checks observe."""
import argparse
import ast
import itertools
import json
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
RESEARCH = STUDY.parent
ROOT = RESEARCH.parent
OUT = STUDY / 'out'
WORDS = tuple(itertools.product(range(4), repeat=3))  # slot 3 means no one in a group
GROUP4 = ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))
GROUP6 = ((0, 0, 0), (1, 1, 1), (2, 2, 2), (0, 0, 1), (1, 1, 2), (2, 2, 0))


def read(path):
    return json.loads(path.read_text())


def hits(laws):
    """64-bit mask of forbidden raw words with each majority zero."""
    mask = 0
    for i, word in enumerate(WORDS):
        if any(len({w == p for w, p in zip(word, law)}) == 1 for law in laws):
            mask |= 1 << i
    return mask


def binds(laws):
    return hits(laws) == (1 << len(WORDS)) - 1


def control_laws(middle, bits, both_private):
    appearances = Counter()
    output = []
    for triple, bit in zip(middle, bits):
        blocks = [3 * g + slot for g, slot in enumerate(triple)]
        pairs = []
        for block in blocks:
            use = appearances[block]
            pair = (0, use + 1) if both_private else (use, use + 1)
            pairs.append(tuple(3 * block + slot for slot in pair))
            appearances[block] += 1
        output.extend(tuple(pair[i] for pair, i in zip(pairs, indices))
                      for indices in itertools.product(range(2), repeat=3)
                      if sum(indices) % 2 == bit)
    return output


def parts(laws):
    by_support = defaultdict(list)
    for law in laws:
        support = tuple(x // 3 % 3 for x in law)
        by_support[support].append(tuple(x % 3 for x in law))
    return by_support


def check_controls(pilot):
    targets = [('L16-' + bits, control_laws(GROUP4, map(int, bits), True))
               for bits in ('0000', '1111', '0101')]
    targets.append(('C24', control_laws(GROUP6, (0,) * 6, False)))
    data = {}
    for name, laws in targets[:1 if pilot else None]:
        support = parts(laws)
        assert binds(support) and all(binds(group) for group in support.values())
        deletions = Counter()
        for k in range(len(laws)):
            reduced = parts(laws[:k] + laws[k + 1:])
            deletions['original_top_test_accepts'] += binds(reduced)
            deletions['full_family_test_rejects'] += not all(binds(v) for v in reduced.values())
        data[name] = {'laws': len(laws), 'direct_covers': len(support),
                      'all_cover_tests_pass': True, 'single_law_deletions': dict(deletions)}
    return data


def groupings():
    """All unordered partitions of nine names into three groups of three."""
    for pair in itertools.combinations(range(1, 9), 2):
        a = (0, *pair)
        remaining = sorted(set(range(9)) - set(a))
        for other in itertools.combinations(remaining[1:], 2):
            b = (remaining[0], *other)
            c = tuple(sorted(set(remaining) - set(b)))
            yield (a, b, c)


def possible_direct(laws, partitions):
    """Could this law set ever itself be a direct cover on any reading of nine names?"""
    used = sorted({x for law in laws for x in law})
    if len(used) > 9 or any(len(law) != 3 for law in laws):
        return False, False
    laws = [tuple(used.index(x) for x in law) for law in laws]
    sufficient = False
    for grouping in partitions:
        loc = {x: (group, slot) for group, block in enumerate(grouping)
               for slot, x in enumerate(block)}
        slots = [sorted(loc[x] for x in law) for law in laws]
        if any([g for g, _ in row] != [0, 1, 2] for row in slots):
            continue
        inside = [tuple(i for _, i in row) for row in slots]
        if binds(inside):
            sufficient = True
            if all(not binds(inside[:i] + inside[i + 1:]) for i in range(len(inside))):
                return True, True
    return sufficient, False


def earlier(pilot):
    evidence = RESEARCH / 'OUTSIDE-TAKE-20261201-001/referee-R1/kind_counts.json'
    archive = read(evidence)
    hist, summary, kind_rows = Counter(), Counter(), []
    partitions = list(groupings())
    assert len(partitions) == 280
    pool = archive['recount']['all']['pooled']
    for row in pool[:1 if pilot else None]:
        n = row['occurrences']
        laws = archive['catalog'][str(row['shape'])]['laws']
        hist[len(laws)] += n
        direct, minimal = possible_direct(laws, partitions)
        summary['occurrences'] += n
        summary['can_be_a_direct_cover'] += direct * n
        summary['can_be_a_minimal_direct_cover'] += minimal * n
        summary['can_be_a_direct_cover_of_five_or_more_laws'] += (direct and len(laws) >= 5) * n
        summary['can_be_a_minimal_direct_cover_of_five_or_more_laws'] += (minimal and len(laws) >= 5) * n
        kind_rows.append(dict(shape=row['shape'], laws=len(laws), occurrences=n,
                              admits_direct_reading=direct, admits_minimal_direct_reading=minimal))
    prior = read(RESEARCH / 'ONE-BLOCK-20261201-001/referee-R1/crossing_patterns.json')
    prev = Counter()
    for row in prior['small']['counts']:
        prev[row['laws']] += row['minimal']
    return {'weighting': 'one count per occurrence of a sufficient law set in the completed five-form panel',
            'counts': dict(summary), 'by_number_of_laws': dict(sorted(hist.items())), 'kinds': kind_rows,
            'earlier_minimal_middle_counts': dict(prev),
            'earlier_middle_sets_examined_for_binding_without_minimality': prior['all']['examined']}


def index(pilot):
    queries = ['crossing binding minimal covers', 'two-layer meeting rule', 'crossing triples second layer',
               'tower strict majority two holders']
    result = {}
    for query in queries[:1 if pilot else None]:
        cmd = [sys.executable, '-B', 'scripts/track.py', 'objects', query, '--until', '2026-12-01',
               '--exclude', STUDY.name, '--limit', '15', '--json']
        output = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True)
        data = json.loads(output.stdout)
        result[query] = {key: [r['id'] for r in data[key]] for key in ('index', 'other_epics')}
    return result


def saved():
    reports = []
    for file in sorted(OUT.glob('enumerate4_*.log')):
        rows = [json.loads(line) for line in file.read_text().splitlines() if line.strip()]
        for row in rows:
            ci = row['class']
            hits_file = OUT / f'enumerate4_hits_{ci}.json'
            row = {k: v for k, v in row.items() if k != 'seconds so far'}
            row['saved_hits_or_unknowns'] = len(read(hits_file))
            reports.append(row)
    controls = [ast.literal_eval(line) for line in (OUT / 'ctl_carriers.log').read_text().splitlines()
                if line.startswith('{')]
    names = ['controls.json', 'minimal_crosscheck.json', 'minimal_crosscheck.log',
             'pasch_any.json', 'pasch_any.log']
    return {'role_summaries': sorted(reports, key=lambda row: row['class']),
            'control_log': controls,
            'control_exit_124': '[exited with code 124]' in (OUT / 'ctl_carriers.log').read_text(),
            'saved_files_bytes_or_null': {n: (OUT / n).stat().st_size if (OUT / n).exists() else None
                                          for n in names}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    result = {}
    for name, check in [('saved', lambda: saved()), ('controls', lambda: check_controls(args.pilot)),
                        ('earlier', lambda: earlier(args.pilot)), ('objects', lambda: index(args.pilot))]:
        start = time.monotonic()
        result[name] = check()
        result.setdefault('seconds', {})[name] = round(time.monotonic() - start, 5)
    if not args.pilot:
        (HERE / 'record_audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'seconds': result['seconds'], 'completed_panel': result['earlier']['counts']}))
