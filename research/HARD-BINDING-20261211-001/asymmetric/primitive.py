"""K1–K3 by forgetting for the asymmetric six-name starting law."""
from itertools import product
import json, subprocess,sys,os
names=list('abcdef')
cnf='; '.join(' '.join(('~' if b else '')+x for x,b in zip(names,w)) for w in product([0,1],repeat=6) if w[0] and sum(w[1:])%2)
cmd=[sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',*names[:-1],'--contact',names[-1],'--json']
result=subprocess.check_output(cmd,env={**os.environ,'PYTHONPATH':'tools'})
print(json.dumps(json.loads(result),indent=2))
