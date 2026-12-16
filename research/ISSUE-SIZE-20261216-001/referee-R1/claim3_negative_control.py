import sys; sys.path.insert(0,'.')
import mdd, claim3
mg=mdd.M(); se,_=claim3.cut(mg,0); so,_=claim3.cut(mg,1)
tr=list(se.groups)
print('form at cut, correct tracking:', claim3.form_check((se,so),tr,3))
print('wrong h (parity offset):', claim3.form_check((se,so),tr,4))
# double inside a tracked group: R,U must leave tracking; keep them tracked (wrong)
A=tr[0]; x,y=se.groups[A][0],se.groups[A][1]; U=se.gid
a,b=se.pay(x,y),so.pay(x,y)
print('after a same-group double, keeping R and U tracked (wrong):', claim3.form_check((a,b),tr+[U],4))
print('after a same-group double, untracking R, U (rule):', claim3.form_check((a,b),[g for g in tr if g!=A],4))
