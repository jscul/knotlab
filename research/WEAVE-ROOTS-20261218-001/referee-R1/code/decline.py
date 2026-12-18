from refcore import *
import numpy as np
data=load('heldout'); N=16000000
for w in W:
    why={128:{'ecc':0,'quarter':0,'clear':0,'ok':0},256:{'ecc':0,'quarter':0,'clear':0,'ok':0},512:{'ecc':0,'quarter':0,'clear':0,'ok':0}}
    traj={}
    allr=[]
    for t in TAPES['heldout']:
        row=data[w,t][N]
        for v in row['grown_names']:
            c=row['root_curves'][str(v)]
            gb=[x for x in row['grown_balls'] if x['name']==v][0]
            al={r:alpha_full(c,r,N,1) for r in (16,32,64,128,256,512)}
            allr.append((t,v,gb['selvage_at_birth'],c['clearance'],al))
            for r in (128,256,512):
                if 2*r>c['eccentricity']: why[r]['ecc']+=1
                elif c['counts'][str(2*r)]*4>N: why[r]['quarter']+=1
                elif not 2*r<c['clearance']: why[r]['clear']+=1
                else: why[r]['ok']+=1
    print('weight',w,'GROWN_HASH root exclusion at 16M by window r->2r:',why)
    # within-root: roots protected at 256->512: their readings at all windows
    sel=[x for x in allr if x[4][256] is not None]
    print('  roots protected at 256->512:',len(sel),'median readings by window', {r:round(float(np.median([x[4][r] for x in sel if x[4][r] is not None])),3) for r in (16,32,64,128,256)})
    print('    their selvage at birth median', np.median([x[2] for x in sel]), 'clearance median', np.median([x[3] for x in sel]))
    rest=[x for x in allr if x[4][256] is None and x[4][64] is not None]
    print('  roots NOT protected at 256->512 (but at 64->128):',len(rest),'median readings', {r:round(float(np.median([x[4][r] for x in rest if x[4][r] is not None])),3) for r in (16,32,64,128) if any(x[4][r] is not None for x in rest)}, 'selvage-at-birth median',np.median([x[2] for x in rest]))
    sel2=[x for x in allr if x[4][128] is not None]
    print('  roots protected at 128->256:',len(sel2),{r:round(float(np.median([x[4][r] for x in sel2 if x[4][r] is not None])),3) for r in (16,32,64,128)})
    # within-root drop 64->128 to 256->512
    dd=[x[4][256]-x[4][64] for x in sel if x[4][64] is not None]
    print('  within-root change 64->128 to 256->512: median',round(float(np.median(dd)),3),'n',len(dd), 'share negative', np.mean(np.array(dd)<0))
