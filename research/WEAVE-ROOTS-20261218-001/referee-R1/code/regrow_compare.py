"""Regrow held-out tapes at 3.748 with the archived fine_accretion and the study driver; compare to raw rows."""
import gzip, json, subprocess, sys, hashlib, time
from pathlib import Path
B=Path(__file__).parent/'bin'; STUDY=Path('/home/jscul/p-vs-np-contact-first/research/WEAVE-ROOTS-20261218-001')
def seed_for(t): return int.from_bytes(hashlib.sha256(f'WEAVE-ROOTS-20261218-001|accretion|tape_{t:02d}'.encode()).digest()[:8],'big')
TIMING={'growth_seconds','metric_seconds'}
sizes=[250000,1000000]
for t in map(int,sys.argv[1:]):
    raw={r['names']:r for r in map(json.loads,gzip.open(STUDY/f'raw/heldout/w3748_t{t:02d}.jsonl.gz','rt'))}
    man=[c for c in json.load(open(STUDY/'raw/heldout_manifest.json'))['cases'] if c['tape']==t and c['weight']==3748][0]
    assert man['seed']==seed_for(t)
    t0=time.time(); fine=[json.loads(l) for l in subprocess.run([str(B/'fine_accretion'),'3748',str(seed_for(t)),','.join(map(str,sizes))],capture_output=True,check=True).stdout.splitlines()]; tf=time.time()-t0
    t0=time.time(); drv=[json.loads(l) for l in subprocess.run([str(B/'weave_roots'),'3748',str(seed_for(t)),','.join(map(str,sizes))],capture_output=True,check=True).stdout.splitlines()]; td=time.time()-t0
    for n,f,d in zip(sizes,fine,drv):
        r=raw[n]
        bad_f=[k for k in f if k not in TIMING and f[k]!=r[k]]
        bad_d=[k for k in r if k not in TIMING and d[k]!=r[k]]
        print(f"tape {t} n={n}: archived fine_accretion vs raw registered fields: {len(f)-2} compared, mismatches {bad_f}; driver vs raw: {len(r)-2} fields compared, mismatches {bad_d}; write_hash {r['write_hash']}")
    print(f"  times fine {tf:.1f}s driver {td:.1f}s")
