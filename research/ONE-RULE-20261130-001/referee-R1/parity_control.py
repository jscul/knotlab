"""Full truth tables for two fixed unsigned parity controls.

The nine distinctions are grouped as (0,1,2), (3,4,5), (6,7,8).
Run from the repository root. The canonical check receives the original
source laws and the three exact parity definitions, with the raw bits hidden.
"""

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from itertools import product
from pathlib import Path


BLOCKS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))


def parity_word(state):
    return sum(
        (sum((state >> x) & 1 for x in block) % 2) << (2 - k)
        for k, block in enumerate(BLOCKS)
    )


def canonical_check(laws):
    clauses = []
    for law in laws:
        clauses.extend(' '.join(f'{sign}x{x}' for x in law) for sign in ('', '~'))
    for output, block in zip(('A', 'B', 'C'), BLOCKS, strict=True):
        for bits in product((0, 1), repeat=3):
            # This clause excludes the sole wrong output at the specified raw word.
            literals = [f"{'~' if bit else ''}x{x}" for x, bit in zip(block, bits, strict=True)]
            literals.append(output if sum(bits) % 2 else '~' + output)
            clauses.append(' '.join(literals))
    command = [sys.executable, '-B', '-m', 'knotlab', 'check', '--cnf', '; '.join(clauses),
               '--loops', 'A', 'B', '--contact', 'C', '--witnesses', *[f'x{x}' for x in range(9)], '--json']
    result = subprocess.run(command, check=True, capture_output=True, text=True,
                            env={**os.environ, 'PYTHONPATH': 'tools'})
    return json.loads(result.stdout)


def outputs(laws):
    masks = [sum(1 << x for x in law) for law in laws]
    counts = [0] * 8
    allowed = []
    deletions = [[0] * 8 for _ in laws]
    for state in range(512):
        broken = [k for k, mask in enumerate(masks) if (state & mask) in (0, mask)]
        word = parity_word(state)
        if not broken:
            allowed.append(state)
            counts[word] += 1
        elif len(broken) == 1:
            deletions[broken[0]][word] += 1
    readable = []
    for index, block in enumerate(BLOCKS):
        for law, mask in zip(laws, masks, strict=True):
            fixed = {}
            for state in allowed:
                value = (parity_word(state) >> (2 - index)) & 1
                fixed.setdefault(state & mask, set()).add(value)
            if all(len(values) == 1 for values in fixed.values()):
                readable.append((block, law))
    canonical = canonical_check(laws)
    assert set(canonical['allowed']) == {f'{i:03b}' for i, n in enumerate(counts) if n}
    return {
        'laws in order': laws, 'blocks': BLOCKS, 'allowed states': len(allowed),
        'word counts 000 through 111': counts,
        'added 000 and 111 for each single deletion': [[d[0], d[7]] for d in deletions],
        'single-law comparisons': len(laws) * 3, 'readable block and law pairs': readable,
        'max holders': max(Counter(x for law in laws for x in law).values()),
        'strict': all(len(set(block) & set(law)) <= 1 for block in BLOCKS for law in laws),
        'canonical check with raw witnesses': canonical,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--first', action='store_true', help='Time just the strict fixture.')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    latin = [(i, 3+j, 6+(i+j) % 3) for i, j in product(range(3), repeat=2)]
    result = {'one place in each block per law': outputs(latin)}
    if not args.first:
        with_fresh = [(1, 2, 4), (1, 2, 5), (1, 7, 8), (2, 7, 8), (3, 4, 8),
                      (3, 5, 7), (4, 5, 6), (0, 3, 6)]
        record = outputs(with_fresh)
        old = {x for law in with_fresh[:-1] for x in law}
        record['distinctions introduced in the last law'] = sorted(set(with_fresh[-1]) - old)
        result['fresh distinction in final supplied law'] = record
    text = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end='')


if __name__ == '__main__':
    main()
