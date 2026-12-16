"""Canonical test of the two-group countercontrol used in first.md."""
import json,sys,os,subprocess
names=list('abcdefghijkl')
g=[('000000','111111'),('111000','000111')]
missing={u+v for words in g for u in words for v in words}
cnf='; '.join(' '.join(('~' if bit=='1' else '')+name for name,bit in zip(names,w)) for w in sorted(missing))
args=[sys.executable,'-B','-m','knotlab','check','--cnf',cnf,'--loops',*names[:-1],'--contact',names[-1],'--json']
ans=json.loads(subprocess.check_output(args,env={**os.environ,'PYTHONPATH':'tools'}))
assert ans['is_knot'] and set(ans['allowed'])=={format(i,'012b') for i in range(4096)}-missing
assert min(sum(c!=d for c,d in zip(u,v)) for u in missing for v in missing if u!=v)>2
print(json.dumps({k:ans[k] for k in ['variables','is_knot','binding','coexistence','invisible_in_parts']},sort_keys=True))
