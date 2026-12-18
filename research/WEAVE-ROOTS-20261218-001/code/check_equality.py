"""Registered fields of weave_roots equal fine_accretion's output on a separate equality namespace.

usage: check_equality.py <fine_accretion binary> <weave_roots binary>"""
import json, subprocess, sys, hashlib, time
FINE, ROOTS = sys.argv[1], sys.argv[2]
def seed_of(text): return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],'big')
cases=[(3748,'a',[62500,250000,1000000]),(3747,'b',[62500,250000]),(3749,'c',[62500,250000]),(1000,'d',[62500]),(8000,'e',[62500,250000])]
ok=True
for w,tag,sizes in cases:
    seed=seed_of(f'WEAVE-ROOTS-20261218-001|equality|{tag}')
    arg=','.join(map(str,sizes))
    t=time.time();a=subprocess.run([FINE,str(w),str(seed),arg],capture_output=True,check=True).stdout.splitlines();ta=time.time()-t
    t=time.time();b=subprocess.run([ROOTS,str(w),str(seed),arg],capture_output=True,check=True).stdout.splitlines();tb=time.time()-t
    for la,lb in zip(a,b,strict=True):
        ra=json.loads(la);rb=json.loads(lb)
        for k in ra:
            if k in ('growth_seconds','metric_seconds'):continue
            if ra[k]!=rb[k]:
                ok=False;print('MISMATCH',w,tag,k)
        # truncated ball of the seed set and of registered roots must agree with the full curves where both exist
        full=ra['seed_set']['counts'];tr=rb['seed_set_ball']['counts']
        for r,c in tr.items():
            if r in full and full[r]!=c: ok=False;print('BALL MISMATCH seed',r)
        for g in rb['grown_balls']:
            full=ra['root_curves'][str(g['name'])]['counts']
            for r,c in g['ball']['counts'].items():
                if r in full and full[r]!=c: ok=False;print('BALL MISMATCH root',g['name'],r)
            assert g['clearance']==ra['root_curves'][str(g['name'])]['clearance']
    print(w,tag,sizes,'fine %.2fs'%ta,'roots %.2fs'%tb)
print('ALL EQUAL' if ok else 'FAILED')
