"""The same centred reduced descriptions, after removing the two-change tables."""
from functools import cache
from pathlib import Path
import sys
from itertools import islice

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'OFFERED-RETURNS-20261214-001'/'sizes'))
from sizes import append_shape

def normalized(shape):
    n,kind,r,children=shape
    return (kind or r+(n%2)+sum(child[0]%2 for child in children)!=2) and all(map(normalized,children))

@cache
def branches(n,kind):
    return tuple(grow(n,kind,False))

def grow(n,kind,root):
    def visit(children,r,odd):
        degree=len(children)+int(not root)
        if degree+r>=3 and (kind or
                (r+2*degree+odd<=8 and r+odd!=2 and (r+degree>3 or r+odd==0))):
            yield n,kind,r,children
        if not kind and 2*(degree+1)+odd>8:return
        for m in range(children[-1][0] if children else 2, min(r,n//2 if root else n-1)+1):
            if not kind and 2*(degree+1)+odd+m%2>8:continue
            for child_kind in ((0,) if kind else (0,1)):
                for child in branches(m,child_kind):
                    if children and child<children[-1]:continue
                    if root and 2*m==n and (m,kind,r-m,children)>child:continue
                    yield from visit(children+(child,),r-m,odd+m%2)
    yield from visit((),n,0 if root else n%2)

def generate(n):
    assert n>=6 and n%2==0
    for kind in (0,1):
        yield from grow(n,kind,True)

if __name__=='__main__':
    n=int(sys.argv[1])
    cap=int(sys.argv[2]) if len(sys.argv)>2 else None
    count=0
    data=bytearray()
    for count,shape in enumerate(islice(generate(n),cap),1):
        append_shape(shape,data)
        if len(data)>2**18:
            sys.stdout.buffer.write(data)
            data.clear()
    sys.stdout.buffer.write(data)
    print(n,count,file=sys.stderr)
