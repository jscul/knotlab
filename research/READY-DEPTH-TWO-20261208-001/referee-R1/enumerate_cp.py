"""Referee R1, claim 2 (and the negative controls of claim 6): my own enumeration at one checkpoint.

Every pair of live parts, every legal third, my own test (rtest) and the exact gate (rlib) for writes passing steps 3-6.
Compares with the probe's checkpoint record: tallies of pair failures, compatible pairs, legal offers, ready writes.
Negative controls: pairs refused only for separateness are pushed through the rest of the test (no gate unless they pass
every other step), and every non-prime write's greedy prime sub-word is classed by which part's letters it keeps.
Also counts compatible pairs whose outputs are held together (the only pairs a fresh third could serve).

Usage: python -B enumerate_cp.py --law A --seed 8 --W 100 --cp 5
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
import gzip
import json
import sys
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rtest import (Stage, stage_at, load_parts, make_part, joined, thirds, ready_test, lit, live_parts,  # noqa: E402
                   separate_reason, pairs_of)

STUDY = HERE.parent


class Fans:
    """The law's three-held-laws refusal, re-derived from its docstring (used only to order the tally like the author;
    readiness is decided by the exact gate, which every such refusal also fails)."""

    def __init__(self, knots):
        self.fans, self.centres = {}, {}
        for k in knots:
            self.add(k)

    def add(self, t):
        for p, z in zip(pairs_of(t), (t[2], t[1], t[0])):
            self.fans.setdefault(p, set()).add(z)
            self.centres.setdefault(z, set()).add(p)

    def remove(self, t):
        for p, z in zip(pairs_of(t), (t[2], t[1], t[0])):
            self.fans[p].discard(z)
            self.centres[z].discard(p)

    def bad(self, t):
        for (x, y), z in zip(pairs_of(t), (t[2], t[1], t[0])):
            for v in self.fans.get((x, y), ()):
                if v == z:
                    continue
                link = (min(v, z), max(v, z))
                if any(w not in (x, y) for w in self.fans.get(link, ())):
                    return True
            for p in self.centres.get(x, set()) & self.centres.get(y, set()):
                if z not in p:
                    return True
        return False


def main():
    ap = ArgumentParser()
    ap.add_argument('--law', default='A')
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--W', type=int, required=True)
    ap.add_argument('--cp', type=int)
    ap.add_argument('--births', type=int, help='a stage between checkpoints (no claim to compare)')
    ap.add_argument('--no-negative', action='store_true')
    a = ap.parse_args()
    if a.births:
        claim = {'births': a.births, 'tally': {}, 'legal_offers_tested': None, 'ready': [], 'hazard_per_raw_draw': None}
        tag = f'b{a.births}'
    else:
        d = json.loads(gzip.decompress((STUDY / 'probes' / f'{a.law}_s{a.seed}_W{a.W}_cp{a.cp:02d}.json.gz').read_bytes()))
        claim = d['checkpoint_result']
        tag = f'cp{a.cp:02d}'
    births = claim['births']
    t0 = perf_counter()
    lower, upper, _ = stage_at(a.law, a.seed, a.W, births)
    st = Stage(lower, upper)
    fans = Fans(st.knots)
    closings = load_parts(a.law, a.seed, a.W)['closings']
    parts, live = live_parts(st, closings, births)
    tally = Counter(parts=len(parts), live_parts=len(live))
    ready, offers, held_together, compat = {}, 0, 0, []
    neg = {'separateness_only_failures': [], 'nonprime_classes': Counter(), 'nonprime_examples': []}
    sep_pairs = []
    for P, Q in combinations(live, 2):
        tally['pairs'] += 1
        reason, J = joined(st, P, Q)
        if reason:
            tally[reason] += 1
            if reason in ('same_output_or_shared_cause', 'output_is_operand_of_other_closing',
                          'output_born_on_other_output') and P['out'] != Q['out']:
                sep_pairs.append((P, Q, reason))
            continue
        tally['compatible_pairs'] += 1
        compat.append((P['birth'], Q['birth']))
        if (min(P['out'], Q['out']), max(P['out'], Q['out'])) in st.held:
            held_together += 1
        for g in thirds(st, P, Q, a.W):
            offers += 1
            t = tuple(sorted((P['out'], Q['out'], g)))
            fans.add(t)
            fan_bad = fans.bad(t)
            fans.remove(t)
            if fan_bad:
                tally['gate_refuses_three_held_laws'] += 1
                continue
            res = ready_test(st, P, Q, J, g)
            if res['fail'] == 'not_lost_after':
                raise AssertionError(('a joined reading forcing both outputs did not lose the word', t))
            tally[res['fail'] or 'READY'] += 1
            if res['fail'] == 'joined_word_not_prime':
                T = res['shrunk']
                names = {abs(x) - 1 for x in T}
                sp, sq = {o for o, _ in P['S']}, {o for o, _ in Q['S']}
                cls = ('one_part_P' if names - {g} <= sp else 'one_part_Q' if names - {g} <= sq else 'both_parts')
                cls += '' if g in names else '_without_g'
                neg['nonprime_classes'][cls] += 1
                if len(neg['nonprime_examples']) < 6:
                    neg['nonprime_examples'].append({'write': t, 'parts': (P['birth'], Q['birth']), 'shrunk': T,
                                                     'class': cls})
            if res.get('ready'):
                ready.setdefault(t, []).append({'parts': (P['birth'], Q['birth']), 'cp': res['cp'], 'cq': res['cq'],
                                               'word': res['word'], 'gate_seconds': res['gate_info']['seconds_total']})
    t1 = perf_counter()
    # negative control: pairs refused only for separateness, pushed through every other step
    if not a.no_negative:
        for P, Q, reason in sep_pairs:
            r2, J = joined(st, P, Q, check_separate=False)
            if J is None:
                continue
            for g in thirds(st, P, Q, a.W):
                t = tuple(sorted((P['out'], Q['out'], g)))
                fans.add(t)
                fan_bad = fans.bad(t)
                fans.remove(t)
                res = ready_test(st, P, Q, J, g, run_gate=not fan_bad, all_steps=False)
                if fan_bad and res['fail'] is None:
                    res['fail'] = 'gate_refuses_three_held_laws'
                neg['separateness_only_failures'].append({
                    'write': t, 'parts': (P['birth'], Q['birth']), 'separate_reason': reason,
                    'shared_causes': sorted(P['causes'] & Q['causes']),
                    'rest_of_test': res['fail'] or 'passes', 'cp': res.get('cp'), 'cq': res.get('cq')})
    mine = sorted(ready)
    theirs = sorted({tuple(r['write']) for r in claim['ready']})
    ct = claim['tally']
    out = {'law': a.law, 'seed': a.seed, 'W': a.W, 'checkpoint': a.cp, 'births': births, 'n': st.n,
           'held_pairs': len(st.held), 'my_tally': dict(tally), 'their_tally': ct,
           'my_legal_offers': offers, 'their_legal_offers': claim['legal_offers_tested'],
           'my_ready': [list(t) for t in mine], 'their_ready': [list(t) for t in theirs], 'ready_match': mine == theirs,
           'my_ready_records': sum(len(v) for v in ready.values()), 'their_ready_records': len(claim['ready']),
           'pair_tally_match': {k: (tally.get(k, 0), ct.get(k, 0)) for k in set(tally) | set(ct)
                                if tally.get(k, 0) != ct.get(k, 0)},
           'compatible_pairs_outputs_held_together': held_together,
           'hazard_mine': sum(sum(p in st.held for p in pairs_of(t)) / len(st.held) * 0.9 / st.n for t in mine),
           'hazard_theirs': claim['hazard_per_raw_draw'],
           'ready_detail': {' '.join(map(str, k)): v for k, v in ready.items()},
           'negative': {'separateness_only': Counter(x['rest_of_test'] for x in neg['separateness_only_failures']),
                        'separateness_only_passing_rest': [x for x in neg['separateness_only_failures']
                                                           if x['rest_of_test'] == 'passes'],
                        'separateness_only_examples': neg['separateness_only_failures'][:8],
                        'nonprime_classes': dict(neg['nonprime_classes']),
                        'nonprime_examples': neg['nonprime_examples']},
           'seconds_main': round(t1 - t0, 1), 'seconds_total': round(perf_counter() - t0, 1), 'sat_calls': st.calls}
    (HERE / f'enum_{a.law}_s{a.seed}_W{a.W}_{tag}.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print(json.dumps({k: out[k] for k in ('my_tally', 'their_tally', 'my_legal_offers', 'their_legal_offers', 'my_ready',
                                          'their_ready', 'ready_match', 'pair_tally_match', 'hazard_mine',
                                          'hazard_theirs', 'compatible_pairs_outputs_held_together', 'seconds_total')},
                     default=list), flush=True)
    print(json.dumps(out['negative'], default=list), flush=True)


if __name__ == '__main__':
    main()
