"""Referee R1: compare the referee's replays (out/rep) with the study's per-tape outputs (bench/out/tape), read-only."""
import json, glob, os, sys
STUDY = '/home/jscul/p-vs-np-contact-first/research/HEIGHT-BOUND-20261218-001/bench/out/tape'
rows = []
for f in sorted(glob.glob('out/rep/*.json')):
    me = json.load(open(f))
    b = os.path.basename(f)
    sp = os.path.join(STUDY, b)
    st = {c['n']: c for c in json.load(open(sp))['checkpoints']} if os.path.exists(sp) else {}
    for c in me['checkpoints']:
        s = st.get(c['n'], {})
        diffs = []
        for mine, theirs in (('Np', 'Np'), ('C_named', 'C_named'), ('hstar', 'maxdep'), ('ecc_seed', 'ecc_seed'),
                             ('C_pair', 'C_pair_randomend'), ('M', 'M'), ('R_pair', 'R2'), ('closed', 'closed')):
            if mine in c and theirs in s:
                a, t = c[mine], s[theirs]
                if abs(float(a) - float(t)) > 1e-3 * max(1, abs(float(t))):
                    diffs.append((mine, a, t))
        rows.append((b, c['n'], me['n_illegal'], me['origin_mismatch'], len(diffs), diffs[:3]))
bad = [r for r in rows if r[2] or r[3] or r[4]]
print('checkpoints compared', len(rows), 'with any difference / illegal / origin mismatch', len(bad))
for r in bad[:20]:
    print(r)
