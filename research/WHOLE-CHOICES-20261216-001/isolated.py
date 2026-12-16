"""Two supplied controls with identical minimum words and an isolated inactive factor."""
from pathlib import Path
import json,sys,os,subprocess


def check(n,missing):
    names=list('abcdefghijkl'[:n])
    cnf='; '.join(' '.join(('~' if b=='1' else '')+x for x,b in zip(names,w)) for w in sorted(missing))
    call=[sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',*names[:-1],'--contact',names[-1],'--json']
    p=subprocess.run(call,env={**os.environ,'PYTHONPATH':'tools'},capture_output=True,text=True)
    d=json.loads(p.stdout)
    assert set(d['allowed'])=={format(k,'0'+str(n)+'b') for k in range(1<<n)}-missing
    return {k:d[k] for k in ['variables','binding','invisible_in_parts','coexistence','is_knot']}



def run(pilot,extra_only):
    common={'0'*8,'1'*8}
    extra={'0'*4+'1'*4,'1'*4+'0'*4}
    words=[{format(j,'04b')+a for j in range(16) if j.bit_count()%2 for a in Z}
           for Z in (common,common|extra)]
    assert words[0]<words[1]
    assert {x for x in words[0] if x.count('1')==1}=={x for x in words[1] if x.count('1')==1}
    c=[check(12,W) for W in (words[:1] if pilot else words[1:] if extra_only else words)]
    assert all(z['is_knot'] for z in c)
    return c


if __name__=='__main__':
    print(json.dumps(run('--pilot' in sys.argv,'--extra' in sys.argv),sort_keys=True,indent=1))
