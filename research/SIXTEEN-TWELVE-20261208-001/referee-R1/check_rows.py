"""Item 1 and the Part 2 tallies: recheck every kept row of Part 2 by definition with the referee's own SAT code.

For each stage in jobs.txt, rebuild the stage, walk the upper writes in order with one incremental MiniSat solver, and at each
reported row check: the write is the row's write at that position; all three of its names are present before it; the set
holds exactly the row's two names of the write; all 16 words on the set have a state before the write; exactly the row's four
words are missing after; they are two complementary pairs; every three-name part is free after; the signed class matches.
Also checks the reduction's premise on each row (the stage before, with a = b = 0 and t = 1, forces c xor d and neither c
nor d) and the five-name fact for (0, 2) rows, and recounts old writes, later-born names and first old-write index.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/check_rows.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import ROOT, Stage, all_words, parts_free, signed_class, two_pairs, lit, load_tape, load_history   # noqa: E402

STUDY = ROOT / 'research/SIXTEEN-TWELVE-20261208-001'
HERE = Path(__file__).resolve().parent


def arm(out):
    n = Path(out).name
    return 'closed 94' if 'closed' in n else 'open 94' if 'open' in n else 'one law 9/10' if 'c0.9' in n else 'one law 1/2'


def main():
    t0 = time.time()
    jobs = [l.split() for l in (STUDY / 'jobs.txt').read_text().splitlines() if l.strip()]
    report, problems = defaultdict(lambda: Counter()), []
    firsts = defaultdict(list)
    b394_like = []
    for tape, births, out in jobs:
        births = int(births)
        d = json.loads((ROOT / out).read_text())
        rows = [r for r in d['falls'] if r['kept']]
        assert all(r['kept'] for r in d['falls']), 'non-kept rows present'
        if tape.endswith('.json.gz'):
            base, upper = load_history(tape)
            originals = set(range(100))
        else:
            V, base, upper = load_tape(tape)
            originals = {v for k in base for v in k}
        by_birth = defaultdict(list)
        for r in rows:
            by_birth[r['birth']].append(r)
        st = Stage(base)
        born = {v: -1 for v in st.names}
        a = report[arm(out)]
        a['stages'] += 1
        old_idx = 0
        first = None
        for i, K in enumerate(upper[:births]):
            old = set(K) <= st.names
            if old:
                old_idx += 1
                a['old_writes'] += 1
            rs = by_birth.get(i, [])
            checks = []
            for r in rs:
                if tuple(r['write']) != tuple(K):
                    problems.append(('write mismatch', out, i, r['write'], K)); continue
                if not old:
                    problems.append(('not an old write', out, i)); continue
                S = r['set']; A, B = r['pair']; t = r['third']
                if sorted(S) != S or set(S) & set(K) != {A, B} or set(K) != {A, B, t}:
                    problems.append(('set/pair mismatch', out, i, S)); continue
                c, dd = [v for v in S if v not in (A, B)]
                before = st.words(S)
                # reduction premise on Q = before with A = B = 0, t = 1
                q = [lit(A, 0), lit(B, 0), lit(t, 1)]
                forced_xor = [x for x in (0, 1) if not st.s.solve(assumptions=q + [lit(c, 0), lit(dd, 1 - x)]) and not st.s.solve(assumptions=q + [lit(c, 1), lit(dd, x)])]
                neither = all(st.s.solve(assumptions=q + [lit(v, b)]) for v in (c, dd) for b in (0, 1))
                five = None
                if len(forced_xor) == 1 and forced_xor[0] == 1:
                    # five-name fact: a = b and c = d force t = a   (no state with a = b = c... any sign)
                    five = all(not st.s.solve(assumptions=[lit(A, x), lit(B, x), lit(c, y), lit(dd, y), lit(t, 1 - x)]) for x in (0, 1) for y in (0, 1))
                    # is a four-name part of it already implied?  c = d force t = a (dropping a = b), or t = b
                    four_a = all(not st.s.solve(assumptions=[lit(A, x), lit(c, y), lit(dd, y), lit(t, 1 - x)]) for x in (0, 1) for y in (0, 1))
                    four_b = all(not st.s.solve(assumptions=[lit(B, x), lit(c, y), lit(dd, y), lit(t, 1 - x)]) for x in (0, 1) for y in (0, 1))
                else:
                    four_a = four_b = None
                checks.append((r, S, c, dd, before, forced_xor, neither, five, four_a, four_b))
            st.add(K)
            for (r, S, c, dd, before, forced_xor, neither, five, four_a, four_b) in checks:
                after = st.words(S)
                miss = sorted(all_words(4) - after)
                ok = (before == all_words(4) and miss == sorted(r['missing_after']) and two_pairs(miss) and parts_free(after)
                      and list(signed_class(miss)) == r['signed_class'] and len(forced_xor) == 1 and neither)
                cls = signed_class(miss)
                pred = (0, 2) if forced_xor == [1] else (1, 1) if forced_xor == [0] else None
                a['rows'] += 1
                a['rows_ok'] += ok
                a[f'class {cls}'] += 1
                a['class matches forced relation'] += (pred == cls)
                a['later-born'] += bool(set(S) - originals)
                if five is not None:
                    a['(0,2) five-name fact holds'] += five
                    a['(0,2) four-name part c=d->t=a already implied'] += four_a
                    a['(0,2) four-name part c=d->t=b already implied'] += four_b
                # B394-like: both write names in the set born at most 5 births before the write, inside the upper
                ages = [i - born[v] for v in r['pair']]
                if all(born[v] >= 0 for v in r['pair']) and max(ages) <= 5:
                    a['pair names both born within 5 births before'] += 1
                    b394_like.append({'stage': out, 'birth': i, 'write': list(r['write']), 'set': S, 'class': list(cls), 'ages': ages})
                if not ok:
                    problems.append(('row failed', out, i, S, miss, r['missing_after'], forced_xor, neither))
                if first is None:
                    first = old_idx
            for v in K:
                born.setdefault(v, i)
        if first is not None:
            a['stages_with_one'] += 1
            firsts[arm(out)].append(first)
        st.close()
    res = {'per_arm': {k: dict(v) for k, v in report.items()}, 'first_old_write_index': dict(firsts),
           'problems': problems, 'b394_like_rows': b394_like, 'seconds': round(time.time() - t0, 1)}
    (HERE / 'check_rows.json').write_text(json.dumps(res, indent=1) + '\n')
    for k, v in res['per_arm'].items():
        print(k, v)
    print('firsts', dict(firsts))
    print('problems', len(problems), problems[:5])
    print('b394-like', len(b394_like), res['seconds'], 's')


if __name__ == '__main__':
    main()
