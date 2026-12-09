"""Referee R1: re-tally the study's out/*.json with my own code (no import of analyze_st.py), and compare the forward
shares with the independence baseline taken at the observed number of pairs lost.

  .venv/bin/python -B research/STRENGTHEN-20261209-001/referee-R1/ref_aggregate.py
"""
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
import json

D = Path(__file__).resolve().parents[1]
O = D / 'out'
R = Path(__file__).resolve().parent / 'out'

# independence shares of r-pair losses keeping every part free (ladder.py, exhaustive; identical for every start set)
KEEP = {32: {1: (16, 16), 2: (80, 120), 3: (160, 560), 4: (120, 1820)},
        30: {1: (10, 15), 2: (30, 105), 3: (30, 455), 4: (5, 1365)},
        28: {1: (6, 14), 2: (9, 91), 3: (2, 364), 4: (0, 1001)},
        26: {1: (3, 13), 2: (1, 78), 3: (0, 286), 4: (0, 715)}}


def lab(t, n=5):
    if t['allowed'] == 2 ** n:
        return 'free'
    if t['implied_knot']:
        return f"k{t['conditions']}" if t['conditions'] is not None else f"implied {t['allowed']}"
    return f"constrained {t['allowed']}"


def part1(law):
    rows = [r for f in sorted(O.glob(f'kinds_{law}_*.json')) for r in json.loads(f.read_text())]
    c = Counter(); lost = Counter(); ins = Counter(); first = Counter(); fresh = Counter(); union = Counter(); dele = Counter()
    after = Counter(); first_after = Counter(); writes = []; labels_seen = Counter(); fw_constrained_k = Counter()
    for r in rows:
        for s in r['sets']:
            tr = [t for t in s['trajectory'] if t['birth'] <= r['b150']]
            la = [t for t in s['trajectory'] if t['birth'] > r['b150']]
            c['kinds'] += 1
            writes.append(len(tr))
            if len(tr) == 1:
                c['one_write'] += 1
            if any(not t['implied_knot'] for t in tr):
                c['constrained_before_150'] += 1
            first[tr[0]['allowed']] += 1
            for t in tr:
                lost[t['lost']] += 1; ins[t['knot_in_set']] += 1; fresh[t['fresh_birth']] += 1
                union[t['union_before']['implied_knot']] += 1
                labels_seen[lab(t)] += 1
                if t['allowed'] in (30, 28) and t['conditions'] != {30: 4, 28: 3}[t['allowed']]:
                    c['30_or_28_not_affine'] += 1
                if t['allowed'] == 26 and t['conditions'] is not None:
                    c['26_affine'] += 1
            for d in s['deletions_at_150']:
                b, o = d['words_back'], d['own_loss']
                dele['none' if b == 0 else 'more' if b > o else 'own' if b == o else 'part'] += 1
            if la:
                c['changed_after_150'] += 1
                first_after[la[0]['allowed']] += 1
                if any(t['implied_knot'] for t in la):
                    c['implied_after_150'] += 1
            for t in la:
                after[lab(t)] += 1
    union_by_names = Counter()
    for r in rows:
        for s in r['sets']:
            for t in s['trajectory']:
                if t['birth'] <= r['b150']:
                    union_by_names[(t['union_before']['names'], t['union_before']['implied_knot'])] += 1
    return {'histories': len(rows), **c, 'writes_mean': round(sum(writes) / len(writes), 3), 'writes_hist': dict(Counter(writes)),
            'first_state_words': dict(first), 'lost': dict(sorted(lost.items())), 'knot_in_set': dict(sorted(ins.items())),
            'fresh': {str(k): v for k, v in fresh.items()}, 'union_implied': {str(k): v for k, v in union.items()},
            'union_by_names': {f'{a}|{b}': v for (a, b), v in sorted(union_by_names.items())},
            'deletions': dict(dele), 'labels_up_to_150': dict(labels_seen), 'labels_after_150': dict(after),
            'first_change_after_150_words': dict(first_after)}


def part3(law):
    srows = [r for f in sorted(O.glob(f'sample_{law}_*.json')) for r in json.loads(f.read_text())]
    share = defaultdict(Counter); kinds = defaultdict(Counter); samp_counts = Counter(); dup_free = 0
    for r in srows:
        N = comb(r['names_below_40'], 5)
        tot = sum(r['sample'].values())
        for key, v in r['sample'].items():
            st, band = key.split('|')
            share[st][int(band)] += v / tot * N
            samp_counts[st] += v
        for k in r['kinds_below_40']:
            kinds[k['state_100']][k['exposure_100'] // 20 * 20] += 1
    rates = {}
    for st in sorted(set(share) | set(kinds)):
        nk = sum(kinds[st].values()); ns = sum(share[st].values())
        rates[st] = {'kinds': nk, 'sets': round(ns), 'rate': nk / ns if ns else None, 'sampled': samp_counts[st],
                     'bands': {b: [kinds[st][b], round(share[st][b]), (kinds[st][b] / share[st][b]) if share[st][b] else None]
                               for b in sorted(set(share[st]) | set(kinds[st]))}}
    # the forward reads, with the independence baseline at the observed number of pairs lost
    fw = Counter()
    for r in srows:
        for key, v in r['forward_100_to_150'].items():
            fw[key] += v
    fwd = {}
    for w0 in (32, 30, 28, 26):
        rowsw = {k: v for k, v in fw.items() if int(k.split('|')[0]) == w0}
        unchanged = rowsw.get(f'{w0}|unchanged', 0)
        losses = {k: v for k, v in rowsw.items() if not k.endswith('unchanged')}
        n_loss = sum(losses.values())
        keep = sum(v for k, v in losses.items() if 'implied knot' in k)
        expected = 0.0
        by_r = Counter()
        for k, v in losses.items():
            w1 = int(k.split('|')[1].split()[0])
            rr = (w0 - w1) // 2
            by_r[rr] += v
            a, b = KEEP[w0].get(rr, (0, 1))
            expected += v * a / b
        fwd[w0] = {'sets': unchanged + n_loss, 'lost_words': n_loss, 'share_losing': n_loss / (unchanged + n_loss) if unchanged + n_loss else None,
                   'kept_implied': keep, 'observed_share': keep / n_loss if n_loss else None,
                   'pairs_lost_hist': dict(sorted(by_r.items())),
                   'independence_single_pair_share': KEEP[w0][1][0] / KEEP[w0][1][1],
                   'independence_at_observed_pairs_lost': expected / n_loss if n_loss else None,
                   'expected_kept_at_observed_pairs_lost': round(expected, 1)}
        # same, only single-pair losses
        one = {k: v for k, v in losses.items() if int(k.split('|')[1].split()[0]) == w0 - 2}
        n1 = sum(one.values()); k1 = sum(v for k, v in one.items() if 'implied knot' in k)
        fwd[w0]['single_pair_losses'] = [k1, n1]
    return {'histories': len(srows), 'rates': rates, 'forward': fwd, 'forward_raw': dict(sorted(fw.items()))}


def part2(law):
    frows = [r for f in sorted(O.glob(f'forward_{law}_*.json')) for r in json.loads(f.read_text())]
    fs = [s for r in frows for s in r['sets']]
    c = Counter()
    for s in fs:
        c['sets'] += 1
        c['changed'] += bool(s['trajectory'])
        if s['trajectory'] and s['trajectory'][-1]['implied_knot']:
            c['implied_after'] += 1
        if min(s['five_parts_at_end'].values()) <= 24:
            c['part24'] += 1
        st = s['state_150']
        c[f"state150 {st['allowed']} {st['implied_knot']} {st['conditions']}"] += 1
        if s['control']:
            c['controls'] += 1
            c['control_changed'] += bool(s['control']['trajectory'])
            if min(s['control']['five_parts_at_end'].values()) <= 24:
                c['control_part24'] += 1
            cs = s['control']['state_150']
            c[f"control150 {lab(cs, 6)}"] += 1
        if s.get('pin_triple'):
            c[f"triple admitted {s['pin_triple']['admitted_at_150']} written {s['pin_triple']['written_by_650']}"] += 1
        sg = (s['P1'][2], s['P2'][2])
        c[f'signs {sg}'] += 1
    return dict(c)


def main():
    out = {law: {'part1': part1(law), 'part3': part3(law), 'part2': part2(law)} for law in ('A', 'walk')}
    (R / 'aggregate.json').write_text(json.dumps(out, indent=1) + '\n')
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
