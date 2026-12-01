"""Referee recovery of genuine departures that timed out in the original production run."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import json
import resource
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'out'
from record_audit import archive


def planned():
    groups=defaultdict(list)
    for f in sorted((OUT/'run').glob('DEV_*.gz')):
        for r in archive(f)[0]:
            if 'rounds' not in r:
                assert r['deviation'] is not None
                groups[r['start']].append(r)
    for rows in groups.values():
        rows.sort(key=lambda r:r['history'])
    return [rows[j] for j in range(max(map(len,groups.values()))) for _,rows in sorted(groups.items()) if j<len(rows)]


def check(r):
    from replay_growth import grow
    from lower import read_stage
    from crossing import stage_crossings
    t=time.monotonic()
    g=grow(r['start'],mode='DEV',deviation=tuple(r['deviation']))
    s=g.stages.get(12)
    if not s: return dict(status='stopped before twelve')
    data=read_stage(s.rows,s.n_start)
    cross=stage_crossings(data['triples']) if data['sign_pairs'] else {}
    return dict(status='read',n=len(s.rows),distinctions=s.n_distinctions,triples=len(data['triples']),
                with_birth=data['birth_needed'],sign_pairs=data['sign_pairs'],disjoint=data['disjoint_sign_blocks'],
                max_through_sign=cross.get('max_through_sign',0),binding=cross.get('binding_sets',0),
                four_without_sign=cross.get('four_without_sign') if cross else None,
                seconds=round(time.monotonic()-t,3),peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--case',type=int)
    p.add_argument('--limit',type=int,default=52)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--out',type=Path)
    p.add_argument('--wall',type=int,default=3000)
    p.add_argument('--seconds',type=int,default=130)
    a=p.parse_args()
    cases=planned()
    if a.case is not None:
        print(json.dumps(check(cases[a.case])),flush=True)
        return
    results=[]; start=time.monotonic()
    for i,r in enumerate(cases[a.first:a.limit], start=a.first):
        if time.monotonic()-start+a.seconds>a.wall:break
        began=time.monotonic()
        proc=subprocess.Popen([sys.executable,'-B',__file__,'--case',str(i)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            output,err=proc.communicate(timeout=a.seconds)
            res=json.loads(output) if proc.returncode==0 else dict(status='reader did not return',diagnostic=err[-200:],returncode=proc.returncode)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            res=dict(status='referee case time limit')
        res.update(start=r['start'],history=r['history'],deviation=r['deviation'],elapsed=round(time.monotonic()-began,3))
        results.append(res)
        a.out.write_text(json.dumps(dict(planned=len(cases),order='ascending history within start, round-robin in ascending census order',
                                         case_seconds=a.seconds,wall_seconds=a.wall,results=results),indent=2)+'\n')
        print(i, res['status'],res.get('sign_pairs'),res.get('max_through_sign'),res['elapsed'],flush=True)

if __name__=='__main__':
    main()
