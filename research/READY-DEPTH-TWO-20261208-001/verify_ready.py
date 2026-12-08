"""Recheck every ready write a probe found, independently, and ask the reader about it.

For each checkpoint with ready writes in a probe output: rebuild the stage (base lower plus the births so far) and recheck
each ready write with a second solver (Glucose, no shared code with `probe.Oracle`): the word is allowed before and absent
after the write, prime after it, its panel full before and losing exactly the word and its complement after, and each
listed cause, omitted alone, returns the word. Also record whether the two parts' closings share a name (operands or
output), a proxy for shared upper history. Then run the frozen reader along the tape to the checkpoint and `probe` each
ready write: credited, depth and nominal depth.
Run from the repository root: .venv/bin/python -B research/READY-DEPTH-TWO-20261208-001/verify_ready.py PROBE.json.gz PARTS.json.gz
"""
from pathlib import Path
import gzip
import json
import sys

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001'
sys.path.insert(0, str(OLD / 'reader'))
sys.path.insert(0, str(OLD / 'histories'))
from growing import Growing  # noqa: E402
from prefix import reading, tape  # noqa: E402

SEL = 3_000_000


def solver(lower, upper, write):
    s = Glucose4()
    for i, (a, b, c) in enumerate(lower):
        s.add_clause([a + 1, b + 1, c + 1, -(SEL + i)])
        s.add_clause([-(a + 1), -(b + 1), -(c + 1), -(SEL + i)])
    for a, b, c in upper:
        s.add_clause([a + 1, b + 1, c + 1])
        s.add_clause([-(a + 1), -(b + 1), -(c + 1)])
    a, b, c = write
    w = SEL * 2
    s.add_clause([a + 1, b + 1, c + 1, -w])
    s.add_clause([-(a + 1), -(b + 1), -(c + 1), -w])
    on = [SEL + i for i in range(len(lower))]

    def sat(lits, after, drop=None):
        assume = [x for x in on if x != SEL + drop] if drop is not None else list(on)
        return s.solve(assumptions=assume + [w if after else -w] + list(lits))
    return s, sat


def recheck(lower, upper, rec):
    word = rec['word']
    s, sat = solver(lower, upper, rec['write'])
    out = {'allowed_before': sat(word, False), 'absent_after': not sat(word, True)}
    out['prime'] = all(sat(word[:i] + word[i + 1:], True) for i in range(len(word)))
    axes = [abs(x) - 1 for x in word]
    target = tuple(x > 0 for x in word)
    comp = tuple(not x for x in target)
    full, exact = True, True
    for m in range(1 << len(axes)):
        bits = tuple(bool((m >> i) & 1) for i in range(len(axes)))
        lits = [(v + 1) if b else -(v + 1) for v, b in zip(axes, bits)]
        full &= sat(lits, False)
        exact &= sat(lits, True) != (bits in (target, comp))
    out['panel_full_before'], out['exactly_the_pair_lost'] = full, exact
    out['causes_return_the_word'] = all(sat(word, True, drop=k) for k in rec['cp'] + rec['cq'])
    s.delete()
    return out


def main():
    probe = json.loads(gzip.decompress(Path(sys.argv[1]).read_bytes()))
    parts = json.loads(gzip.decompress(Path(sys.argv[2]).read_bytes()))
    start, births = tape(probe['law'], probe['seed'])
    r = reading(start, births, probe['W'])
    upper = [k for _, k in r['upper']]
    by_birth = {e['after_prefix']: e for e in parts['closings']}
    results = []
    reader = Growing(r['lower'], probe['W'])
    done = 0
    for cp in probe['checkpoints']:
        if not cp['ready']:
            continue
        while done < cp['births']:
            reader.write(upper[done], max(upper[done]) == reader.n)
            done += 1
        for rec in cp['ready']:
            P, Q = by_birth[rec['parts'][0]], by_birth[rec['parts'][1]]
            shared = ({P['free'], *P['operands']} & {Q['free'], *Q['operands']})
            got = reader.probe(tuple(sorted(rec['write'])))
            results.append({'checkpoint': cp['births'], 'write': rec['write'], 'sign': rec['sign'], 'parts': rec['parts'],
                            'part_names_shared': sorted(shared),
                            'recheck': recheck(r['lower'], upper[:cp['births']], rec),
                            'reader': {k: got.get(k) for k in ('credited', 'depth', 'nominal_depth', 'free', 'operands')}})
            print(json.dumps(results[-1]), flush=True)
    path = Path(sys.argv[1]).with_name(Path(sys.argv[1]).name.replace('.json.gz', '_verified.json'))
    path.write_text(json.dumps(results, indent=1, default=list) + '\n')
    print('wrote', path.name, len(results))


if __name__ == '__main__':
    main()
