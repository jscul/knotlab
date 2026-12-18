import gzip, json, subprocess, sys, hashlib, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
B=Path(__file__).parent/'bin'; STUDY=Path('/home/jscul/p-vs-np-contact-first/research/WEAVE-ROOTS-20261218-001')
def seed_for(t): return int.from_bytes(hashlib.sha256(f'WEAVE-ROOTS-20261218-001|accretion|tape_{t:02d}'.encode()).digest()[:8],'big')
sizes=[250000,1000000,4000000,16000000]
def one(t):
    raw={r['names']:r for r in map(json.loads,gzip.open(STUDY/f'raw/heldout/w3748_t{t:02d}.jsonl.gz','rt'))}
    out=subprocess.run([str(B/'fine_accretion'),'3748',str(seed_for(t)),','.join(map(str,sizes))],capture_output=True,check=True).stdout.splitlines()
    fine=[json.loads(l) for l in out]
    bad=[(n,k) for n,f in zip(sizes,fine) for k in f if k not in ('growth_seconds','metric_seconds') and f[k]!=raw[n][k]]
    Path(f'regrown/w3748_t{t:02d}.jsonl').write_bytes(b'\n'.join(out)+b'\n')
    return t,bad
Path('regrown').mkdir(exist_ok=True)
t0=time.time()
with ThreadPoolExecutor(3) as ex:
    res=list(ex.map(one,range(16,64)))
print('tapes',len(res),'with mismatches',[r for r in res if r[1]], f'{time.time()-t0:.0f}s')
