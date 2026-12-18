from refcore import *
import numpy as np
data=load('heldout'); N=16000000
for w in W:
    ex={}
    for lo in (16,64,256,1024):
        v=[]
        for t in TAPES['heldout']:
            sh=np.array(data[w,t][N]['seed_shells'],float)
            if len(sh)>=4*lo: v.append(np.log2(sh[2*lo:4*lo].mean()/sh[lo:2*lo].mean()))
        ex[lo]=(round(float(np.median(v)),3),len(v))
    rat={h:round(float(np.median([data[w,t][N]['seed_shells'][h]/h for t in TAPES['heldout'] if len(data[w,t][N]['seed_shells'])>h])),3) for h in (64,256,1024,4096)}
    # whole-range fit: slope of log mean shell over [16,4096)
    sl=[]
    for t in TAPES['heldout']:
        sh=np.array(data[w,t][N]['seed_shells'],float); h=np.arange(len(sh))
        m=(h>=16)&(h<4096)&(sh>0); sl.append(np.polyfit(np.log2(h[m]),np.log2(sh[m]),1)[0])
    print(w,'exponents',ex,'S(h)/h',rat,'per-history LS slope 16..4096 median',round(float(np.median(sl)),3),'IQR',np.round(np.percentile(sl,[25,75]),3))
# heights and selvage
for w in W:
    print(w,'median L 1M/4M/16M',[int(np.median([data[w,t][n]['selvage'] for t in TAPES['heldout']])) for n in (1000000,4000000,16000000)],
          'median H 16M',int(np.median([data[w,t][N]['seed_set']['eccentricity'] for t in TAPES['heldout']])))
