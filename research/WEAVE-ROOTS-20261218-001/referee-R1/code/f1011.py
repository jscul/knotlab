from claim4 import *
v=[alpha_full(hd[3748,t][N]['seed_set'],64,N,3) for t in TAPES['heldout']]
print('F10 seed mean %.3f median %.3f'%(np.mean(v),np.median(v)))
# F11: within root drop a(32->64)-a(64->128) vs 1/S at radius 128, pooled distinct roots (no deepest) over weights
byroot={}
for q in hobs:
    row=hd[q['w'],q['t']][N]
    if q['grp']=='GROWN' and q['name'] not in row['grown_names']: continue
    byroot.setdefault((q['w'],q['t'],q['name']),{})[q['r']]=q
drop=[];inv=[]
for k,d in byroot.items():
    if 32 in d and 64 in d:
        drop.append(d[32]['alpha']-d[64]['alpha']); inv.append(1/d[64]['S'])
print('F11 n',len(drop),'spearman',stats.spearmanr(drop,inv)[0])
