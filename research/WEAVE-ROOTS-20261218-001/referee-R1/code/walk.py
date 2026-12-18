from refcore import *
import numpy as np
data=load('heldout'); N=16000000
for w in W:
    comp=[]; wr=0; rho=0; mu={}
    for t in TAPES['heldout']:
        a=data[w,t][4000000]; b=data[w,t][N]
        comp.append(1-2*(b['expected_old_sum']-a['expected_old_sum'])/(b['knots']-a['knots']))
        db=b['drift_bins']
        wr+=sum(db['writes'][10:]); rho+=sum(db['rho_sum'][10:])
        for k in range(2,20):
            if db['writes'][k]: mu.setdefault(k,[0,0]); mu[k][0]+=db['writes'][k]; mu[k][1]+=db['mu_sum'][k]
    s=order_ci(comp,.95)
    print(w,'compensator drift median %.3e [%.3e, %.3e]'%(s['median'],s['lo'],s['hi']),'1/E[C/L|L>=1024] %.5f'%(wr/rho),
          'mu by floor log2 L:',{2**k:round(v[1]/v[0],5) for k,v in sorted(mu.items())})
