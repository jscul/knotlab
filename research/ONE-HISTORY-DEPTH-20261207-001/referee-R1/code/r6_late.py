"""Referee R1, claim 6: the late-write bound's ingredients, checked along the stored tapes (data files only).

For each tape and prefix W, along the accepted births after the prefix:
  - P_t (distinct held pairs) against 2 (n_t - n_0);
  - held pairs with both names on the prefix against 3 K'_t (K'_t = knots wholly on the prefix): the note's
    "at most 3K'_t of the P_t held pairs" step;
  - late writes after the prefix and where the last one falls;
and, per tape, the share of fresh offers accepted (law A tapes store offer counts).
"""
import gzip
import json
from pathlib import Path

STUDY = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parents[1] / 'results'


def load(p):
    return json.loads(gzip.decompress(p.read_bytes()))


def main():
    res = {}
    for p in sorted((STUDY / 'histories').glob('*_b*.json.gz')):
        d = load(p)
        if d.get('stalled_after_births') is not None:
            continue
        start = [tuple(sorted(k)) for k in d['start']]
        births = [tuple(sorted(k)) for k in d['accepted']]
        knots = start + births
        n0 = max(max(k) for k in start) + 1
        tag = p.name.split('_b')[0]
        row = {'n0': n0}
        if 'offers' in d:
            o = {(k, ok): v for k, ok, v in d['offers']}
            row['fresh_accept_share'] = o.get(('fresh', 1), 0) / (o.get(('fresh', 1), 0) + o.get(('fresh', 0), 0))
        # P_t >= 2(n_t - n_0) along the whole tape
        pairs, n, worst = set(), n0, None
        for k in start:
            a, b, c = k
            pairs |= {(a, b), (a, c), (b, c)}
        for k in births:
            a, b, c = k
            n = max(n, c + 1)
            pairs |= {(a, b), (a, c), (b, c)}
            slack = len(pairs) - 2 * (n - n0)
            worst = slack if worst is None else min(worst, slack)
        row['min_P_minus_2(n-n0)'] = worst
        for W in (47, 100, 200, 400):
            first = next((i for i, k in enumerate(knots) if max(k) >= W), None)
            if first is None:
                continue
            pp = {q for k in knots[:first] for q in ((k[0], k[1]), (k[0], k[2]), (k[1], k[2])) if max(q) < W}
            K = sum(1 for k in knots[:first] if max(k) < W)
            excess_max, excess_at_end, late = 0, 0, []
            n = W
            for i in range(first, len(knots)):
                k = knots[i]
                a, b, c = k
                n = max(n, c + 1)
                if c < W:
                    K += 1
                    late.append(i - first + 1)
                for q in ((a, b), (a, c), (b, c)):
                    if max(q) < W:
                        pp.add(q)
                excess_max = max(excess_max, len(pp) - 3 * K)
            row[f'W{W}'] = {'prefix_pairs_end': len(pp), 'three_K_end': 3 * K, 'max_excess_over_3K': excess_max,
                            'late_writes': len(late), 'last_late_after_prefix': late[-1] if late else None,
                            'late_within_first_500_after': sum(1 for x in late if x <= 500)}
        res[tag] = row
        print(tag, json.dumps(row))
    (OUT / 'r6_late.json').write_text(json.dumps(res, indent=1) + '\n')


if __name__ == '__main__':
    main()
