"""Referee R1, claim 1: rebuild the stage of chosen ready records and check every step with my own code (rtest).

Takes the record (tape, checkpoint births, write, parts' after_prefix) from probes/ as the claim, finds the two parts in
parts/ by after_prefix, and decides: parts present and live, separate, joined reading equal to the claimed word, legal
offer, (J, g) allowed before and lost after, prime, panel exact, causes with the crossing, the whole-stage gate (rlib),
the omission of each part's own closing knot (frees its own output while the other holds, after the write) and the
upper ancestry of each output under its own reading (upper knots whose omission alone frees it), which must not meet.

Usage: python -B claim1.py <label> law:seed:W:cpNN:write_index ...   (write_index into that checkpoint's ready list)
"""
import gzip
import json
import sys
from pathlib import Path
from time import perf_counter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rtest import Stage, stage_at, load_parts, make_part, joined, thirds, ready_test, lit  # noqa: E402

STUDY = HERE.parent


def main():
    label, specs = sys.argv[1], sys.argv[2:]
    groups = {}
    for spec in specs:
        law, seed, W, cp, idx = spec.split(':')
        groups.setdefault((law, int(seed), int(W), cp), []).append(int(idx))
    rows = []
    for (law, seed, W, cp), idxs in groups.items():
        d = json.loads(gzip.decompress((STUDY / 'probes' / f'{law}_s{seed}_W{W}_{cp}.json.gz').read_bytes()))
        births = d['checkpoint_result']['births']
        t0 = perf_counter()
        lower, upper, _ = stage_at(law, seed, W, births)
        st = Stage(lower, upper)
        closings = {e['after_prefix']: e for e in load_parts(law, seed, W)['closings']}
        print(law, seed, W, cp, 'births', births, 'n', st.n, 'held pairs', len(st.held), 'stage built',
              round(perf_counter() - t0, 1), flush=True)
        for i in idxs:
            rec = d['checkpoint_result']['ready'][i]
            t1 = perf_counter()
            P, Q = (make_part(closings[b]) for b in rec['parts'])
            row = {'tape': f'{law}_s{seed}_W{W}', 'checkpoint': cp, 'births': births, 'claimed_write': rec['write'],
                   'parts': rec['parts'], 'outputs': [P['out'], Q['out']]}
            # the closing knots of the parts are on the tape at after_prefix
            row['closing_knots_match'] = all(tuple(sorted([X['out'], *X['operands']])) == upper[X['birth'] - 1]
                                             for X in (P, Q))
            row['parts_born_by_checkpoint'] = P['birth'] <= births and Q['birth'] <= births
            row['live'] = [st.allowed([lit(o, b) for o, b in X['S']]) for X in (P, Q)]
            reason, J = joined(st, P, Q)
            row['pair_reason'] = reason
            if J is None:
                rows.append(row)
                print(json.dumps(row), flush=True)
                continue
            g = rec['third']
            t = tuple(sorted((P['out'], Q['out'], g)))
            row['write_matches'] = list(t) == sorted(rec['write'])
            row['legal_offer'] = st.legal(t) and g >= W and g < st.n
            row['held_pairs_in_write'] = sum(p in st.held for p in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2])))
            row['outputs_held_together'] = tuple(sorted((P['out'], Q['out']))) in st.held
            row['g_in_my_thirds'] = g in thirds(st, P, Q, W)
            res = ready_test(st, P, Q, J, g)
            row['word_matches'] = sorted(res['word']) == sorted(rec['word'])
            row.update({k: res.get(k) for k in ('allowed_before', 'lost_after', 'prime', 'panel_full_before',
                                                 'panel_exact_after', 'cp', 'cq', 'causes_ok', 'gate', 'gate_info',
                                                 'fail', 'ready')})
            row['causes_match_claim'] = (res.get('cp') == sorted(rec['cp']) and res.get('cq') == sorted(rec['cq']))
            word = res['word']
            # own closing knot omitted: own output takes the other value while the other output holds (after the write)
            row['closing_knot_frees_own'] = {
                side: st.allowed_drop(word + [lit(A['out'], 1), lit(B['out'], 0)], t, drop_upper=(A['birth'] - 1,))
                for side, A, B in (('P', P, Q), ('Q', Q, P))}
            # control: with nothing omitted the crossing must be impossible after the write
            row['crossing_blocked_intact'] = not st.allowed_after(word + [lit(P['out'], 1), lit(Q['out'], 0)], t)
            # upper ancestry under each part's own reading (before the write)
            anc = {}
            for side, A in (('P', P), ('Q', Q)):
                R = [lit(o, b) for o, b in A['S']] + [lit(A['out'], 1 - A['bit'])]
                anc[side] = [i for i in range(len(upper)) if st.allowed_drop(R, None, drop_upper=(i,))]
            row['upper_ancestry'] = anc
            row['ancestry_is_own_closing_only'] = anc['P'] == [P['birth'] - 1] and anc['Q'] == [Q['birth'] - 1]
            row['shared_measured_originals'] = len({o for o, _ in P['S']} & {o for o, _ in Q['S']})
            row['seconds'] = round(perf_counter() - t1, 1)
            rows.append(row)
            print(json.dumps(row), flush=True)
        st.delete()
    (HERE / f'claim1_{label}.json').write_text(json.dumps(rows, indent=1) + '\n')


if __name__ == '__main__':
    main()
