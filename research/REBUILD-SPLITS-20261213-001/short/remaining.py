"""Follow a loss through the surviving five, without first obtaining a separate six."""
from check_wide import R, joint
import sys


def plan(mode,reverse=False):
    rows = []
    watches = {}

    def emit(pair, watch=None):
        row = R.step(f"slot {len(rows)+1}", pair, 9 + 6*len(rows))
        rows.append(row)
        if watch:
            watches[len(rows)] = watch
        return row.output

    for pair in ((1,2),(3,9),(4,10),(5,11),(6,12),(7,8)):
        q = emit(pair)

    def prepare(source):
        a = emit(source[:2])
        b = emit(source[2:4])
        fours = []
        for _ in range(abs(mode)):
            fours.append(a[2:])
            a = emit(a[:2])
        return fours, b, a

    def loss(source,fours,b,tip):
        emit((fours[-1][0],b[0]), (source[4],tip[2]))

    a,b,tip = prepare(q)
    loss(q,a,b,tip)
    if mode == -1:
        v = emit((b[1],tip[0]))
        emit((a[0][1],v[0]),(a[0][2],b[2]))
        u = emit((v[1],b[2]))
        c = emit((v[2],u[0]))
        pull, watch = v[3],(v[4],b[3])
    elif mode == 1:
        u = emit((b[1],a[0][1]))
        v = emit((b[2],u[0]))
        emit((b[3],v[0]),(b[4],u[1]))
        c = emit((v[1],u[1]))
        z = emit((v[2],u[2]))
        pull, watch = v[3],(v[4],z[0])
    elif mode == 2:
        v = emit((a[0][0],b[1]))
        emit((a[0][1],v[0]),(a[0][2],b[2]))
        c = emit((v[1],b[2]))
        z = emit((v[2],b[3]))
        pull, watch = v[3],(v[4],z[0])
    else:
        r_s,r_t,r_i,_ = a
        if reverse:
            r_s,r_t = r_t,r_s
        c = emit((r_i[0],r_s[0]))
        emit((r_i[1],r_t[0]),(r_i[2],b[1]))
        pull, watch = r_t[1],(r_t[2],b[2])
    # The two child parities of one nine-birth cell.
    private = emit(c[:2])
    trial = emit(c[2:4])
    right = emit(c[4:])
    p = emit(private[:2])
    s = emit(private[2:4])
    t = emit(p[:2])
    w = emit((private[4],p[2]))
    emit((t[0],w[0]))
    emit((s[0],p[3]))
    n = emit(trial[:2])
    a,b,tip = prepare(right)
    emit((pull,n[0]),watch)
    loss(right,a,b,tip)
    return rows, watches


def run(mode,skip, pilot=False,reverse=False):
    rows,watches = plan(mode,reverse)
    state = R.POLICY.seed()
    result = []
    slots = list(watches)
    for j,row in enumerate(rows,1):
        if j in watches:
            assert joint.offered(state,watches[j]),(skip,j,'before')
        if j != skip:
            state,_ = R.write(state,row)
        if j in watches:
            open_now = joint.offered(state,watches[j])
            earlier = reverse and skip == slots[0] and j == slots[2]
            direct = j != slots[0] and slots[slots.index(j)-1] == skip
            assert open_now == (j == skip or direct or earlier), (skip,j,open_now,reverse)
            result.append(int(open_now))
        if pilot and j == slots[1]:
            break
    print('reversed' if reverse else 'ordered','omitted',skip,'slots',slots[:len(result)],'available after',result)


if __name__ == '__main__':
    pilot = '--pilot' in sys.argv
    for mode in (-1,1,2,4):
        for omitted in [0]+list(plan(mode)[1])[:1 if pilot else 3]:
            run(mode,omitted,pilot)
    for omitted in [0]+list(plan(4)[1])[:1 if pilot else 3]:
        run(4,omitted,pilot,True)
