"""Competing fixing orders under an arbitrary independent positive rate."""
from fractions import Fraction as F
from stock import SCALE, up


def phase_price(rate,T,G,U,steps=12,bound=80):
    nr,dr=rate.as_integer_ratio()
    def large(h,b):
        return U+G*min(h//2,b)
    def row(h,b,x,y):
        own,side,cross=h*(h-1),b*(b-1),2*h*b
        return up(dr*(own*x+side*y+cross*U),dr*(own+side+cross)+nr*(h+b-1))
    post={}
    for n in reversed(range(steps)):
        nxt={}
        for h in range(4,24+4*n,2):
            for b in range(4,bound+5+4*n,2):
                x=max(b*G,post.get((h+4,b),large(h+4,b)))
                y=post.get((h,b+4),large(h,b+4))
                z=max(row(h,b,x,y),U,nxt.get((h-2,b),0),nxt.get((h,b-2),0))
                nxt[h,b]=min(z,post.get((h,b),large(h,b)))
        post=nxt
    def L(h,b):
        return post.get((h,b),large(h,b))
    def after(can_fix):
        upper={b:L(18,b) for b in range(4,bound+5,2)}
        for n in range(20):
            nxt={}
            for b in range(4,bound+1,2):
                y=upper.get(b+4,large(18,b+4))
                z=max(row(h,b,max(b*G if can_fix else 0,L(h+4,b)),y)
                      for h in range(4,19,2))
                nxt[b]=min(upper[b],max(z,U,nxt.get(b-2,0)))
            upper=nxt
        return upper
    safe,unsafe=after(False),after(True)
    a=(6+rate)/6
    b2=a*(10+rate)/10
    stage1=U+9*rate*U/30
    stage2=stage1+(80*(stage1-U)+13*rate*stage1)/90
    invoice=T*b2*(14+rate)/14-F(24,455)*SCALE
    def end(b,reserve):
        return (182*(invoice+reserve)+28*b*U)/(182+28*b+rate*(13+b))
    charges=[end(b,F(319*safe[b]+136*unsafe[b],455))
             for b in range(4,bound+1,2)]
    charges += [end(bound+2,large(18,bound+2)),28*U/(28+rate)]
    return max(F(T,U), a*T/stage1, b2*T/stage2, max(charges)/stage2)
