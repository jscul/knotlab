import random, sys, time
import engine
for seed in range(1, int(sys.argv[2])+1):
    t0=time.time()
    tape=engine.run_random(int(sys.argv[1]), random.Random(seed), validate=True)
    mb=max(len(b.vars) for t in tape for b in t['part'].blocks)
    print('seed',seed,'births',len(tape),'stop',engine.tape_stop[0],'losses',sum(1 for t in tape if t['lost']),'max block vars',mb,'%.1fs'%(time.time()-t0),flush=True)
