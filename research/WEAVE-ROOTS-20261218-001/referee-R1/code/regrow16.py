import gzip, json, subprocess, sys, hashlib, time
from pathlib import Path
B=Path(__file__).parent/'bin'; STUDY=Path('/home/jscul/p-vs-np-contact-first/research/WEAVE-ROOTS-20261218-001')
def seed_for(t): return int.from_bytes(hashlib.sha256(f'WEAVE-ROOTS-20261218-001|accretion|tape_{t:02d}'.encode()).digest()[:8],'big')
sizes=[250000,1000000,4000000,16000000]
for t in map(int,sys.argv[1:]):
    raw={r['names']:r for r in map(json.loads,gzip.open(STUDY/f'raw/heldout/w3748_t{t:02d}.jsonl.gz','rt'))}
    t0=time.time(); fine=[json.loads(l) for l in subprocess.run([str(B/'fine_accretion'),'3748',str(seed_for(t)),','.join(map(str,sizes))],capture_output=True,check=True).stdout.splitlines()]
    for n,f in zip(sizes,fine):
        bad=[k for k in f if k not in ('growth_seconds','metric_seconds') and f[k]!=raw[n][k]]
        print(f"tape {t} n={n}: archived producer vs raw, {len(f)-2} registered fields, mismatches {bad}")
    print(f"  {time.time()-t0:.0f}s")
