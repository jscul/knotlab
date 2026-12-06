"""Stratified estimate for distinct, paid four-draw histories with a certified joint reading."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations
import json
from math import log, sqrt
from pathlib import Path
from random import Random
import subprocess
import sys
from time import perf_counter

from frame_audit import ARMS, ROOT, SEAL, SOURCES

EPIC = "CHANGING-READINGS-20261206-001"
B = EPIC+"B"
sys.path.insert(0, str(ROOT / "experiments" / B / (B+"-E001_separate_parts")))
from template import registered_cases, score
from grown_controls import native_gate

NAMESPACE = "first-four-raw-paid-joins:v1:CHANGING-READINGS-20261206-001"
PILOT_REV = "da460c2d9ee8286ef9a3f38826939674cb9eb4f8"
REFERENCE = "GROWN-RECURSION-20261205-001J"
PILOT_PATH = f"artifacts/{REFERENCE}/{REFERENCE}-E001_unselected/donors/group-0.json"

def read_base(arm, index):
    if arm == 'pilot':
        record = json.loads(subprocess.check_output(['git','show',PILOT_REV+':'+PILOT_PATH],cwd=ROOT))
        return tuple(tuple(y) for y in record['base']), PILOT_REV
    path = f'{SOURCES}/{arm}/root-{index}.json.gz'
    raw = subprocess.check_output(['git','show',SEAL+':'+path],cwd=ROOT)
    data = json.loads(gzip.decompress(raw))
    assert data['family']==index and data['bias']==arm and data['lower']['status']=='enrolled'
    return tuple(tuple(y) for y in data['real_start']),sha256(raw).hexdigest()

def held(stage):
    return {p for k in stage for p in combinations(k,2)}

def draw_mass(base, sequence):
    stage = base
    product = Fraction(1)
    for pair, third in sequence:
        pairs = held(stage)
        names = {v for law in stage for v in law}
        new = third not in names
        assert pair in pairs
        product *= Fraction(1,10*len(pairs)) if new else Fraction(9,10*len(pairs)*len(names))
        stage += (tuple(sorted((*pair,third))),)
    return product

def choose(args):
    arm, index, size = args
    start = perf_counter()
    base, source = read_base(arm,index)
    groups = defaultdict(list)
    for cand in registered_cases(base):
        signature = tuple((w.payer,w.third) for w in cand['offer'].writes)
        groups[signature].append(cand)
    domain = sorted(groups)
    m = len(held(base))
    n = len({x for law in base for x in law})
    unit = Fraction(81,10000*(n+1)*(n+2)*m*(m+2)*(m+4)*(m+6))
    mix = sha256(f'{NAMESPACE}/{arm}/{index}'.encode()).digest()
    rng = Random(int.from_bytes(mix,'big'))
    trials = []
    stats = Counter()
    for _ in range(size if domain else 0):
        rank = rng.randrange(len(domain))
        seq = domain[rank]
        assert unit == draw_mass(base,seq)
        current = base
        checked = 0
        outcome = None
        for pair, third in seq:
            current += (tuple(sorted((*pair,third))),)
            if not native_gate(current)['passes']:
                break
        else:
            for alias in groups[seq]:
                checked += 1
                event = score(base,alias)['outcome']
                if event['passes']:
                    outcome = {'axes':event['axes'],'lost':event['signed_lost_words'],'cuts':event['selected_lower_indices']}
                    break
        stats['qualified'] += int(outcome is not None)
        stats['aliased_draws'] += int(len(groups[seq])>1)
        trials.append(dict(rank=rank,sequence=seq,roles=len(groups[seq]),roles_checked=checked,certificate=outcome))
    return {'source_arm':arm,'index':index,'source':source,'held_pairs':m,'width':n,'draws':len(trials),
            'domain':len(domain),'role_count':sum(map(len,groups.values())),'unit_mass':str(unit),
            'gross_mass':str(len(domain)*unit),'qualified':stats['qualified'],'trials':trials,
            'candidate_ranks_sha256':sha256(json.dumps(domain,separators=(',',':')).encode()).hexdigest(),'seconds':perf_counter()-start}

def summary(rows, size):
    n=len(rows)
    weights = [Fraction(row['gross_mass']) for row in rows]
    mean = sum((w*Fraction(r['qualified'],size) for w,r in zip(weights,rows,strict=True)),Fraction())/n
    maximum = sum(weights,Fraction())/n
    radius = sqrt(log(40)*float(sum(w*w for w in weights))/(2*size))/n
    return dict(roots=n,samples_per_root=size,proposals=sum(r['draws'] for r in rows),hits=sum(r['qualified'] for r in rows),
                physical_spellings=sum(r['domain'] for r in rows),role_aliases=sum(r['role_count'] for r in rows),
                probability=float(mean),gross_probability=float(maximum),absolute_radius_95=radius,
                interval_95=[max(0,float(mean)-radius),min(float(maximum),float(mean)+radius)],
                mass_weighted_passing_fraction=float(mean/maximum) if maximum else None,
                conditional_on='Equal weight on the fixed 256 archived lower layers and this four-draw path family.')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    ap.add_argument('--per-donor',type=int,required=True)
    ap.add_argument('--jobs',type=int,default=1)
    ap.add_argument('--out',type=Path,required=True)
    opts=ap.parse_args()
    planned=[('pilot',0,opts.per_donor)] if opts.pilot else [(a,i,opts.per_donor) for a in ARMS for i in range(128)]
    tic=perf_counter()
    if opts.jobs==1:
        rows=[choose(task) for task in planned]
    else:
        with ProcessPoolExecutor(opts.jobs,max_tasks_per_child=12) as pool:
            rows=list(pool.map(choose,planned))
    data=dict(estimand='First four raw offers, paid ordered four-spelling family, exact signed two-lower witness.',
              lower_seal=SEAL,settings=dict(namespace=NAMESPACE,per_donor=opts.per_donor,pilot=opts.pilot),seconds=perf_counter()-tic,
              summary=summary(rows,opts.per_donor),donors=rows)
    opts.out.parent.mkdir(parents=True,exist_ok=True)
    opts.out.write_bytes(gzip.compress((json.dumps(data,separators=(',',':'))+'\n').encode(),mtime=0))
    print(data['seconds'], data['summary'])
if __name__=='__main__':
    main()
