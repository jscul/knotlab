"""Original-input census and direct canonical check of the changed-generation witness."""
from pathlib import Path
from itertools import product
import json, gzip, subprocess, time, os, sys
from check import ROOT, frame, base_input

sys.path.insert(0,str(ROOT/"research/CHANGING-READINGS-20261206-001K/independent"))
from cohorts import enumerate_lower


def measure():
    prior_file = ROOT/"artifacts/DEEPER-GROWN-JOINS-20261206-001C/DEEPER-GROWN-JOINS-20261206-001C-E001_grown_before_close/source.json.gz"
    found = json.loads(gzip.decompress(prior_file.read_bytes()))["cases"][0]
    left, right, first, names = frame(found["private_shared"], found["source_order_reversed"])
    base = base_input()
    words = found["relation"]["lost"]
    originals = enumerate_lower(base)
    counts = {w: {"before": 0, "both_before": 0, "opposite_survives": 0} for w in words}
    # The fresh preparation holds the new output on (first feeder,first older output).
    # Enumerate all nine new Boolean roles under each local set of eight feeder signs once.
    def fiber(feeds):
        a,b,c,d,e,f,h,j = feeds
        sets = [set(),set()]
        nae = lambda *vs: len(set(vs))>1
        for i,k,x,l,m,y,g in product((0,1),repeat=7):
            if not all((nae(a,b,i),nae(c,d,k),nae(a,i,x),nae(i,x,k),nae(e,f,l),nae(h,j,m),nae(e,l,y),nae(l,y,m),nae(i,x,g))): continue
            sets[0].add(g)
            if nae(x,g,y):sets[1].add(g)
        return sets
    full_cache = {key:fiber(key) for key in product((0,1),repeat=8)}
    for key,(pre,post) in full_cache.items():
        assert pre=={0,1}
        assert post==({1-key[0]} if len(set(key))==1 else {0,1})
    for U in originals:
        pre,post = full_cache[tuple((U>>v)&1 for v in left.pair_roots+right.pair_roots)]
        public = ''.join(str(U>>v&1) for v in names)
        for w in words:
            if w[:-1]!=public:continue
            t=int(w[-1]); counts[w]["before"]+=t in pre;counts[w]["both_before"]+=pre=={0,1};counts[w]["opposite_survives"]+=(post=={1-t})
    variables=[f"v{i}" for i in names]+["g"]
    clauses=[' '.join(('-' if b=='1' else '')+v for v,b in zip(variables,w)) for w in words]
    check=subprocess.run([sys.executable,'-B','-m','knotlab','check','--cnf',';'.join(clauses),'--loops',*variables[:-1],'--contact','g','--json'],cwd=ROOT,env=dict(os.environ,PYTHONPATH=str(ROOT/'tools')),capture_output=True,check=True,text=True)
    verdict=json.loads(check.stdout)
    assert verdict['is_knot'] and verdict['minimum_width']==len(variables)
    return dict(originals=len(originals),input_counts=counts,canonical_verdict=verdict,source_reads=256)
if __name__=='__main__':
    print(json.dumps(measure(),indent=2))

