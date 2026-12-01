"""Read one round earlier in every history and round where disjoint sign-bearing blocks were saved."""
import argparse
from collections import Counter,defaultdict
import json
from pathlib import Path
import subprocess
import sys
import time
from record_audit import HERE, OUT, archive
from replay_growth import replay


def cases():
    groups=defaultdict(list)
    for name in ('ROUTES','DEV'):
        for p in sorted((OUT/'run').glob(name+'_*.gz')):
            for r in archive(p)[0]:
                prev=[s['round']-1 for s in r.get('rounds',[]) if 'stage' in s]
                if not prev:continue
                g=replay(r)
                for t in prev:
                    groups[g.stages[t].rows].append((name,r['start'],r['history'],t))
    # Primary ordering is by arm, census entry, history number and round.
    return sorted(groups.items(),key=lambda item:min(item[1]))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--one',action='store_true')
    p.add_argument('--first',type=int,default=0);p.add_argument('--limit',type=int,default=157)
    p.add_argument('--wall',type=int,default=1500);p.add_argument('--seconds',type=int,default=80)
    p.add_argument('--out',type=Path);a=p.parse_args()
    if a.one:
        from timeout_strict import strict_cross
        print(json.dumps(strict_cross(json.load(sys.stdin))));return
    cs=cases()
    print(len(cs),'distinct stages,',sum(len(v) for _,v in cs),'references',flush=True)
    t0=time.monotonic();completed=[]
    for stage,refs in cs[a.first:a.limit]:
        if time.monotonic()-t0+a.seconds>a.wall:break
        t=time.monotonic()
        run=subprocess.Popen([sys.executable,'-B',__file__,'--one'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
        try:
            output,err=run.communicate(json.dumps(stage),timeout=a.seconds)
            row={'status':'read',**json.loads(output)} if run.returncode==0 else dict(status='failed',diagnostic=err[-250:])
        except subprocess.TimeoutExpired:
            run.kill();run.communicate();row=dict(status='case time limit')
        row.update(refs=refs,elapsed=round(time.monotonic()-t,3));completed.append(row)
        a.out.write_text(json.dumps(dict(possible_appearances=sum(len(v) for _,v in cs),distinct_stages=len(cs),
            first=a.first,limit=a.limit,wall=a.wall,per_case=a.seconds,stages=completed),indent=1)+'\n')
        if row.get('most_through_sign',0)>=4 or row.get('binding',0):break
    print(len(completed),'stages attempted in',round(time.monotonic()-t0,2),flush=True)
if __name__=='__main__':
    main()
