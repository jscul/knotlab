import hashlib
from sysenum import build
def show(k, h):
    s = build(k, h)
    return s.n_missing(), hashlib.sha1(s.missing().tobytes()).hexdigest()[:10], s.hank_key(1)[0] == None
A = [(0,1,2),(1,2,3),(0,3)]; B = [(0,1,3),(0,2,3),(1,2)]
sa, sb = build(4, A), build(4, B)
print('advisor 4-knot: missing', sa.n_missing(), sb.n_missing(), 'same hank1', sa.hank_key(1)==sb.hank_key(1), 'same hank2', sa.hank_key(2)==sb.hank_key(2), 'same table', (sa.missing()==sb.missing()).all())
A = [(0,1,2)]*3; B = [(0,1),(0,2),(1,2),(0,1,2)]
sa, sb = build(3, A), build(3, B)
print('three-knot: missing', sa.n_missing(), sb.n_missing(), 'same hank1', sa.hank_key(1)==sb.hank_key(1), 'same table', (sa.missing()==sb.missing()).all())
