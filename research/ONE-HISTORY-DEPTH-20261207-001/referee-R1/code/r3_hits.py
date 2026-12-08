"""Referee R1, claim 3 follow-up: are the two parts of each two-per-side prime lost pair depth-one parts?

For a hit at write t = (p, q, f) with word (L, f = s), each side x in {p, q}:
  - necessary upper knots: every upper knot (birth after the prefix, before t) whose omission alone breaks
    "L and f = s force x = s" on the stage before t;
  - one minimal sufficient set of upper knots, by deletion;
  - each upper knot labelled 'fresh' (a birth of a new name), 'credited' (an old write the reader credited, with depth)
    or 'old' (an old write not credited).
A side is a depth-one part in the reader's sense only if its forcing goes through a credited closing; the clean test
used here: some credited old write is necessary for that side. A hit is a candidate depth-two closing the reader missed
when both sides need a credited closing, no upper knot is necessary for both sides, and the cause sides Bp, Bq hold
two knots each with four in all; the panel and prime conditions were checked when the hit was found.

Modes: 'A' recomputes the brief's targeted test (joins of earlier closings' readings) and analyses its hits;
'B' analyses the sampler's hits saved by r3_search.py.
Usage: r3_hits.py LAW SEED W MODE
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from r3_search import Stage, examine_word, lit, prime_subwords  # noqa: E402  (this referee's own module)
from satstage import STUDY, load, prefix_split, tape  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'results'


def side_info(st, upper, word, x, s, labels):
    base = word + [-lit(x, s)]
    assert not st.sat(base, after=False)
    nu = len(upper)
    necessary = [j for j in range(nu) if st.sat(base, after=False, omit_up=(j,))]
    keep = set(range(nu))
    for j in range(nu):
        trial = keep - {j}
        if not st.sat(base, after=False, omit_up=[u for u in range(nu) if u not in trial]):
            keep = trial
    nec = [labels[j] for j in necessary]
    return {'name': x, 'necessary_upper': nec, 'minimal_upper': [labels[j] for j in sorted(keep)],
            'needs_credited_closing': any(l[2] == 'credited' for l in nec),
            'necessary_idx': necessary}


def analyse(st, upper, labels, t, f, word, s, h, extra):
    p, q = [x for x in t if x != f]
    ip = side_info(st, upper, word, p, s, labels)
    iq = side_info(st, upper, word, q, s, labels)
    shared = sorted(set(ip.pop('necessary_idx')) & set(iq.pop('necessary_idx')))
    Bp, Bq = set(h['Bp']), set(h['Bq'])
    disjoint_two = len(Bp - Bq) >= 2 and len(Bq - Bp) >= 2
    info = dict(extra)
    info.update({'f': f, 's': s, 'word': word, 'N': h['N'], 'Bp': h['Bp'], 'Bq': h['Bq'], 'p': ip, 'q': iq,
                 'shared_necessary_upper': shared, 'two_per_side_disjoint_causes': disjoint_two})
    info['candidate_missed_depth2'] = (ip['needs_credited_closing'] and iq['needs_credited_closing'] and not shared
                                       and disjoint_two)
    return info


def main():
    law, seed, W, mode = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    run = load(STUDY / 'runs' / f'{law}_s{seed}_W{W}_frozen.json.gz')
    rows = {w[0]: w for w in run['old_writes']}
    cred = {c['after_prefix']: c for c in run['closings']}
    start, births = tape(law, seed)
    knots, first = prefix_split(start, births, W)
    lower = knots[:first]
    # labels for upper knots, by births after the prefix
    names, labels_all = W, []
    for j, k in enumerate(knots[first:]):
        a = j + 1
        if max(k) >= names:
            names = max(k) + 1
            labels_all.append([a, list(k), 'fresh', 0])
        elif a in cred:
            labels_all.append([a, list(k), 'credited', cred[a]['depth']])
        else:
            labels_all.append([a, list(k), 'old', 0])
    out = []
    t0 = time.time()
    if mode == 'B':
        res = json.loads((OUT / f'r3_search_{law}_s{seed}_W{W}_to3W.json').read_text())
        for rec in res['partB']:
            for L, h in rec['hits']:
                ap = rec['write_after_prefix']
                i = first + ap - 1
                t = knots[i]
                upper = knots[first:i]
                st = Stage(lower, upper, t)
                word = list(L) + [lit(rec['f'], 0)]
                info = analyse(st, upper, labels_all[:len(upper)], t, rec['f'], word, 0, h,
                               {'write': ap, 'knot': t, 'run_row': rows.get(ap),
                                'credited_depth_here': cred[ap]['depth'] if ap in cred else 0})
                st.s.delete()
                out.append(info)
                print('B', ap, t, 'f', rec['f'], 'p closing', info['p']['needs_credited_closing'],
                      'q closing', info['q']['needs_credited_closing'], 'shared', len(info['shared_necessary_upper']),
                      'disjoint 2+2', info['two_per_side_disjoint_causes'], 'MISSED', info['candidate_missed_depth2'],
                      round(time.time() - t0, 1), flush=True)
    else:
        n = W
        for i in range(first, len(knots)):
            t = knots[i]
            if max(t) >= n:
                if n + 1 > 3 * W:
                    break
                n = max(t) + 1
                continue
            if max(t) < W:
                continue
            ap = i - first + 1
            outputs = {}
            for c in run['closings']:
                if c['after_prefix'] < ap:
                    outputs.setdefault(c['free'], []).append(c)
            upper = knots[first:i]
            st = None
            for f in t:
                if f < W:
                    continue
                p, q = [x for x in t if x != f]
                if p not in outputs or q not in outputs:
                    continue
                st = st or Stage(lower, upper, t)
                for cp in outputs[p]:
                    for cq in outputs[q]:
                        Tp = [lit(v, int(b)) for v, b in zip(cp['axes'][:-1], cp['word'][:-1])]
                        vp = 1 - int(cp['word'][-1])
                        Tq = [lit(v, int(b)) for v, b in zip(cq['axes'][:-1], cq['word'][:-1])]
                        vq = 1 - int(cq['word'][-1])
                        if vq != vp:
                            Tq = [-x for x in Tq]
                        s = vp
                        T = set(Tp) | set(Tq)
                        if any(-x in T for x in T) or not st.sat(sorted(T, key=abs), after=False):
                            continue
                        for sub in prime_subwords(st, sorted(T, key=abs), lit(f, s)) or []:
                            word = list(sub) + [lit(f, s)]
                            h = examine_word(st, word, p, q, s)
                            if not h.get('two_per_side'):
                                continue
                            info = analyse(st, upper, labels_all[:len(upper)], t, f, word, s, h,
                                           {'write': ap, 'knot': t, 'run_row': rows.get(ap),
                                            'credited_depth_here': cred[ap]['depth'] if ap in cred else 0,
                                            'closing_p': cp['after_prefix'], 'closing_q': cq['after_prefix'],
                                            'sub_uses_only_p_reading': set(sub) <= set(Tp),
                                            'sub_uses_only_q_reading': set(sub) <= set(Tq)})
                            out.append(info)
                            print('A', ap, t, 'f', f, 'closings', cp['after_prefix'], cq['after_prefix'], 'word', word,
                                  'N', h['N'], 'Bp', h['Bp'], 'Bq', h['Bq'],
                                  'p closing', info['p']['needs_credited_closing'], info['p']['minimal_upper'],
                                  'q closing', info['q']['needs_credited_closing'], info['q']['minimal_upper'],
                                  'shared', info['shared_necessary_upper'], 'MISSED', info['candidate_missed_depth2'],
                                  'run row', info['run_row'], flush=True)
            if st is not None:
                st.s.delete()
    (OUT / f'r3_hits_{mode}_{law}_s{seed}_W{W}.json').write_text(json.dumps(out, indent=1, default=list) + '\n')
    print('hits', len(out), 'candidate missed depth two', sum(o['candidate_missed_depth2'] for o in out),
          'both sides through a closing', sum(o['p']['needs_credited_closing'] and o['q']['needs_credited_closing'] for o in out),
          'one side through a closing', sum(o['p']['needs_credited_closing'] != o['q']['needs_credited_closing'] for o in out))


if __name__ == '__main__':
    main()
