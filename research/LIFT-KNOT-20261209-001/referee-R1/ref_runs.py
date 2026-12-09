"""Referee R1: recompute lift runs with my own code (ref_core) and compare with the study's stored records.

Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/LIFT-KNOT-20261209-001/referee-R1/ref_runs.py OUT.json [--all] [--workers 2]
Without --all: a fixed selection of runs (both modes, several bases and stages, both entrances, refused bases, control).
"""
from itertools import combinations, product
from pathlib import Path
from multiprocessing import Pool
import argparse
import json
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ref_core as C   # noqa: E402

ST, ORD = C.stages()
BASES = C.STUDY / 'out/bases'


def study_record(base_file, mode, stage, entrance):
    tag = Path(base_file).stem
    f = C.STUDY / 'out' / (f'{mode}_{tag}.json' if not tag.startswith('control') else 'control_seen.json')
    if not f.exists():
        return None
    for r in json.loads(f.read_text())['results']:
        if r['stage'] == stage and r['entrance'] == list(entrance):
            return r
    return None


def one(args):
    base_file, stage, entrance, mode = args
    t0 = time.time()
    b = json.loads(Path(base_file).read_text())
    base = [tuple(sorted(k)) for k in b['knots']]
    K = list(b['K']); r = b['r']
    S = [0, 1, 2, 3]
    entrance = tuple(sorted(entrance))
    far = [v for v in S if v not in entrance]
    order = ORD[(stage, entrance)]
    assert sorted(map(lambda k: tuple(sorted(k)), order)) == sorted(ST[stage]), 'order is not the stage'
    pairs = [(u, r) for u in K] if mode == 'seen' else [(K[0], K[1]), (K[0], K[2]), (K[1], K[2])]
    inc = [C.incidence_fails(base, p, q) for p, q in pairs]
    rec = {'base': Path(base_file).stem, 'stage': stage, 'entrance': list(entrance), 'mode': mode,
           'pairs': [list(p) for p in pairs], 'incidence_fail_pairs': inc, 'base_faithful': C.growth.faithful(base)}
    stage_kn = list(base)
    nxt = max(v for k in base for v in k) + 1
    fars = []
    for ci, p in enumerate(pairs):
        stage_kn2, nxt, m, fail = C.lay(stage_kn, order, entrance, p, nxt)
        if fail:
            j, why, t = fail
            rec.update({'grown': False, 'failed_copy': ci, 'failed_on': list(p), 'failed_write': j, 'reason': why,
                        'failed_knot': list(t)})
            # derivation check: for each incidence-failing (i, j), the triple (i, j, w) misses a pattern after the write
            if j == 0 and why == 'gate':
                w = [v for v in t if v not in p][0]
                after = stage_kn + [t]
                rec['derivation'] = []
                for (a, c) in inc[ci]:
                    al = C.allowed(after, [a, c, w])
                    rec['derivation'].append({'pair': [a, c], 'w': w, 'allowed_on_a_c_w': sorted(map(list, al)),
                                              'misses_a_eq_c_ne_w': all(not (x[0] == x[1] and x[2] != x[0]) for x in al)})
            break
        stage_kn = stage_kn2
        fars.append((m[far[0]], m[far[1]], m[entrance[0]], m[entrance[1]]))
    else:
        rec['grown'] = True
        F = [v for f in fars for v in f[:2]]
        rec['far_names'] = F
        rec['knots'] = len(stage_kn)
        rec['faithful'] = C.growth.faithful(stage_kn)
        al = C.allowed(stage_kn, F)
        rec['missing'] = 64 - len(al)
        dpat = lambda w: (w[0] ^ w[1], w[2] ^ w[3], w[4] ^ w[5])   # noqa: E731
        rec['allowed_distinction_patterns'] = sorted(map(list, {dpat(w) for w in al}))
        if mode == 'seen':
            exp = {w for w in product((0, 1), repeat=6) if len(set(dpat(w))) > 1}
            rec['exact_all_equal_missing'] = al == exp
            four = K + [r]
            bal = C.allowed(base, four)
            base_d = {(w[0] ^ w[3], w[1] ^ w[3], w[2] ^ w[3]) for w in bal}
        else:
            exp = {w for w in product((0, 1), repeat=6) if sum(dpat(w)) == 2}
            rec['exact_weight_two'] = al == exp
            bal = C.allowed(base, K)
            base_d = {(w[0] ^ w[1], w[0] ^ w[2], w[1] ^ w[2]) for w in bal}
        rec['base_K_r_missing'] = 2 ** (4 if mode == 'seen' else 3) - len(bal)
        pred = {w for w in product((0, 1), repeat=6) if dpat(w) in base_d}
        rec['dictionary_holds'] = al == pred
        rec['five_name_parts_missing'] = [32 - len(C.allowed(stage_kn, [v for v in F if v != u])) for u in F]
        fs, names = C.forced_space(stage_kn)
        rec['forced_dim'] = len(fs)
        copy_par = [[f[0], f[1], f[2], f[3]] for f in fars]
        rec['forced_is_copy_parities'] = C.span_equal(fs, copy_par, names)
        # K deleted
        kt = tuple(sorted(K))
        if kt in stage_kn:
            wo = [k for k in stage_kn if k != kt]
            wob = [k for k in base if k != kt]
            alw = C.allowed(wo, F)
            rec['without_K_missing'] = 64 - len(alw)
            rec['without_K_stage_faithful'] = C.growth.faithful(wo)
            rec['without_K_base_faithful'] = C.growth.faithful(wob)
            if mode == 'seen':
                bw = C.allowed(wob, K + [r])
                bwd = {(w[0] ^ w[3], w[1] ^ w[3], w[2] ^ w[3]) for w in bw}
                rec['without_K_base_K_r_missing'] = sorted(''.join(map(str, w)) for w in product((0, 1), repeat=4) if w not in bw)
                rec['without_K_dictionary_holds'] = alw == {w for w in product((0, 1), repeat=6) if dpat(w) in bwd}
        else:
            rec['without_K_missing'] = None
    st = study_record(base_file, mode, stage, entrance)
    if st is not None:
        cmp = {'grown': st['grown'] == rec['grown']}
        if rec['grown'] and st['grown']:
            cmp['missing'] = st['missing'] == rec['missing']
            cmp['far_names'] = st['far_names'] == rec['far_names']
            cmp['parts'] = st['five_name_parts_missing'] == rec['five_name_parts_missing']
            cmp['forced_dim'] = len(st['forced_parities']) == rec['forced_dim']
            cmp['forced_span'] = C.span_equal(st['forced_parities'], fs, names)
            cmp['without_K'] = st.get('without_K_missing') == rec.get('without_K_missing')
            cmp['faithful'] = st['faithful'] == rec['faithful']
        elif not rec['grown'] and not st['grown']:
            cmp['failed_on'] = st['failed_on'] == rec['failed_on']
            cmp['failed_write'] = st['failed_write'] == rec['failed_write']
        rec['agrees_with_study'] = all(v for v in cmp.values() if v is not None)
        rec['compare'] = cmp
    else:
        rec['agrees_with_study'] = None
    rec['seconds'] = round(time.time() - t0, 2)
    return rec


def selection():
    out = []
    sel_stages = ['even12_21', 'even12_20', 'even12_lex_4', 'even12_lex_5', 'even12_lex_9', 'even13_n13_0',
                  'even12_lexout_2', 'even12_lexout_0']
    for bf in sorted(BASES.glob('base_*.json')):
        for st in sel_stages:
            held = [p for p in combinations(range(4), 2) if any(set(p) <= set(k) for k in ST[st])]
            for e in held:
                for mode in ('seen', 'own'):
                    out.append((str(bf), st, e, mode))
    for st in ('even12_21', 'even13_n13_0'):
        held = [p for p in combinations(range(4), 2) if any(set(p) <= set(k) for k in ST[st])]
        for e in held:
            out.append((str(BASES / 'control_A_s0_b300.json'), st, e, 'seen'))
    return out


def everything():
    out = []
    for bf in sorted(BASES.glob('base_*.json')):
        for st in ST:
            held = [p for p in combinations(range(4), 2) if any(set(p) <= set(k) for k in ST[st])]
            for e in held:
                for mode in ('seen', 'own'):
                    out.append((str(bf), st, e, mode))
    for st in ST:
        held = [p for p in combinations(range(4), 2) if any(set(p) <= set(k) for k in ST[st])]
        for e in held:
            out.append((str(BASES / 'control_A_s0_b300.json'), st, e, 'seen'))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--workers', type=int, default=2); ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    jobs = everything() if a.all else selection()
    if a.limit:
        jobs = jobs[:a.limit]
    t = time.time()
    with Pool(a.workers) as pool:
        res = pool.map(one, jobs, chunksize=1)
    Path(a.out).write_text(json.dumps({'runs': res, 'seconds': round(time.time() - t, 1)}, indent=1) + '\n')
    print(len(res), 'runs in', round(time.time() - t, 1), 's')


if __name__ == '__main__':
    main()
