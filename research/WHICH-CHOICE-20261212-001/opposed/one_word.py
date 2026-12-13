"""All subsets on one actual missing word, checked by full Boolean relations."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'combination'))
from replay import opening,step,write,missing_diagram,pin


def controls(s,g,z,h,j,l,past,retired,marked,fixed):
    n=len(past)
    d,whole=missing_diagram(s)
    settings={i:fixed for i in retired+[g[2]]}
    for group in [z,l,h[1:],j[1:],*marked]:
        for i,name in enumerate(group):
            settings[name]=int(i<(1 if group==l and fixed else 2))
    fiber=pin(d,whole,settings)
    trials=[((g[0],15),(g[1],21)),*past]
    names={item for row in trials for pair in row for item in pair}
    assert len(names)==4*n+4 and set(settings)==s.live-names
    # No outside letters or offer outcomes are free parameters here.
    bad_or=lambda x,y:d.weight([x,y],(1,2)) if not fixed else d.weight([x,y],(0,1))
    rules=[bad_or(g[0],g[1])]
    def at(i,b):
        return d.weight([i],(b,))
    for earlier,later in zip(trials,trials[1:]):
        for (_,old),(u,_) in zip(earlier,later):
            # p(W)=1 requires old != its retired fourth letter.
            rules.append(d.either(at(u,0),at(old,1-fixed)))
    assert fiber==d.all([d.parity(sorted(names),0),*rules])
    assert d.count(fiber,names)==2*3**(2*n+1)
    base={}
    for i,row in enumerate(trials):
        for u,a in row:
            base[u]=int(i==0 and not fixed)
            base[a]=int(i<n and not fixed)
    assert pin(d,fiber,base)==1
    orbit=d.all(d.parity(list(pair),sum(base[i] for i in pair)%2)
                for row in trials for pair in row)
    ordered=[x for x,y in reversed(trials)]+[y for x,y in trials]
    restrictions=[d.either(at(u,base[u]),at(v,base[v]))
                  for (u,_),(v,_) in zip(ordered,ordered[1:])]
    active=d.both(fiber,orbit)
    assert active==d.all([orbit,*restrictions])
    a,b=1,2
    for _ in ordered:
        a,b=b,a+b
    assert d.count(active,names)==a
    return dict(marked=len(names),all_rows=d.count(fiber,names),subsets=a,
                choices_total=2**len(ordered),base_word=[base[i] for i in sorted(base)],
                held_ones=[i for i in sorted(settings) if settings[i]])


def run(limit):
    s,_=opening(((1,2),(3,9),(4,10),(5,11)))
    g,z,h,j,l=[tuple(range(i,i+k)) for i,k in ((6,3),(12,3),(15,6),(21,6),(27,6))]
    past,retired,marked,output=[],[],[],[]
    ns=33
    for i in range(limit+1):
        record=[controls(s,g,z,h,j,l,past,retired,marked,b) for b in (0,1)]
        output.append({'round':i,'names':len(s.live),'two_settings':record})
        if i==limit:
            break
        retired.extend([h[3],j[3]])
        groups=[]
        for pair in ((h[1],j[1]),(h[2],j[2]),h[4:],j[4:]):
            move=step("same",pair,ns)
            ns+=6
            s,_=write(s,move)
            groups.append(move.output)
        h,j,w,v=groups
        past.append(((w[0],h[0]),(v[0],j[0])))
        marked.extend((w[1:],v[1:]))
    return output


if __name__=='__main__':
    print(json.dumps(run(int(sys.argv[1])),indent=2))
