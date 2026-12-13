"""Check current-state marker reads, full physical growth, and worst prefix sizes."""

import argparse
import importlib.util
import json
import sys
from itertools import accumulate, product
from pathlib import Path


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("parity_in_one_order", HERE.parent / "parity_replay/check.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
R = P.R
reader = R.FIRST.READER
sys.setrecursionlimit(12000)


def size_bounds():
    rows = json.loads((HERE.parent / "selection/check.json").read_text())
    assert {(r["a"], r["b"]) for r in rows} == set(product(range(2), repeat=2))
    sizes = [[23 + 4*i - sum(parts) for i, parts in enumerate(r["separate_part_sizes_by_stage"])] for r in rows]
    assert {len(a) for a in sizes} == {34}
    result = list(accumulate((min(x[i+1]-x[i] for x in sizes) for i in range(33)), initial=0))
    assert min(result) == 0 and result[-1] == 56
    return result


def f(i):
    return i+max(0, i//2-1)


def schedule(depth):
    for xs in product(range(2), repeat=depth):
        marks, reports, answer = [], [0], 0
        for i, raw in enumerate(xs, 1):
            expected = reports[-1] ^ raw
            for extra in range(f(i)-f(i-1)):
                for j in range(2*len(marks)):
                    marks[j//2] += 4
                    assert all(u > v for u, v in zip(marks, marks[1:]))
                bits = [((v-14)//4) % 2 for v in marks]
                assert answer == sum(bits) % 2
                if extra:
                    index = (i-2)//2
                    b = sum(bits[:f(index)]) % 2
                    expected ^= reports[index]
                else:
                    b = raw
                marks.append(14+4*b)
                answer ^= b
            assert answer == expected
            reports.append(answer)
    return 2**depth


def inspect(state):
    d, h = R.missing_diagram(state)
    pairs = reader.meeting_pairs(d, h, sorted(state.live))
    parts = sorted(reader.components(state.live, pairs), key=lambda g: (-len(g), min(g)))
    return d, h, parts


def project_away(d, root, names):
    remove = set(names)
    result = {0: 0, 1: 1}
    for u in d.reachable(root):
        x, lo, hi = d.nodes[u]
        a, b = result[lo], result[hi]
        result[u] = d.either(a, b) if x in remove else d.node(x, a, b)
    return result[root]


def marker_pair(d, h, part):
    n = len(part)
    if n == 6:
        assert reader.mixed_even_factor(d, h, part)
        return sorted(part)[:2]
    inside = project_away(d, h, {d.nodes[v][0] for v in d.reachable(h)} - set(part))
    groups = sorted(reader.exchange_classes(d, inside, part), key=len)
    t = (n-14)//4
    assert list(map(len, groups)) == ([4, 6] if n == 10 else [3]+[4]*t+[5, 6])
    outside = project_away(d, h, part)
    mixed = [d.weight(g, range(1, len(g))) for g in groups]
    assert h == d.all([outside, d.parity(sorted(part), t % 2), *mixed])
    return groups[-2][0], groups[-1][0]


def enact(word):
    state, keep, _ = P.opening(0)
    marks, reports, rows = [], [0], []
    def fresh_at(rank, index):
        # Place new names beside earlier writes of this part to keep diagram size down.
        assert 0 <= index < 20
        return 1000+400*rank+280+6*index
    for i, raw in enumerate(word, 1):
        for extra in range(f(i)-f(i-1)):
            k = len(marks)
            assert len(state.live) == 40 + 4*(35*k+k*(k-1))
            for s in range(2*k):
                d, h, parts = inspect(state)
                assert len(parts[0]) >= 38+56*k
                assert list(map(len, parts[1:k+1])) == marks
                j = s//2
                pair = marker_pair(d, h, parts[j+1])
                state, _ = P.write(state, R.step("age", pair, fresh_at(j+1, 2*(k-j)+s%2)))
                marks[j] += 4
            d, h, parts = inspect(state)
            read = list(map(len, parts[1:k+1]))
            assert read == marks
            a = sum((v-14)//4 for v in read) % 2
            b = sum((v-14)//4 for v in read[:f(i//2-1)]) % 2 if extra else int(raw)
            if extra:
                assert b == reports[i//2-1]
            plan = P.make_plan(keep, k+1)
            state, _, _, result = P.execute_round(state, plan, a, b, (), a, controls=False)
            keep = plan.keep
            for s in range(2):
                d, h, parts = inspect(state)
                assert len(parts[0]) >= 38+56*(k+1)
                part = parts[k+1] if b or s else max((g for g in parts if len(g) == 6), key=min)
                assert len(part) == 6+4*(s+b)
                pair = marker_pair(d, h, part)
                state, _ = P.write(state, R.step("retain", pair, fresh_at(k+1, s)))
            d, h, parts = inspect(state)
            marks.append(14+4*b)
            marker_pair(d, h, parts[k+1])
            assert list(map(len, parts[1:k+2])) == marks
            rows.append(dict(physical_input=b, names=len(state.live), markers=marks.copy(),
                             free=result["input"]["observed"], payment=result["final_report"]["observed"]))
        reports.append(a ^ b)
    return dict(inputs=word, reports=reports[1:], rounds=rows)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--depth", type=int, choices=range(1, 5), default=4)
    depth = args.parse_args().depth
    print(json.dumps(dict(minimum_prefix=size_bounds(), arithmetic_words_at_twelve=schedule(12),
                         physical=[enact(x[:depth]) for x in ("1100", "0110")]), indent=2))


if __name__ == "__main__":
    main()
