"""Test an older four and an alternative to the final intact six."""
import importlib.util
from pathlib import Path

path = Path(__file__).parents[1] / 'inside/all.py'
spec = importlib.util.spec_from_file_location('joint',path)
joint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(joint)
R = joint.R


def run(length, index, interior):
    state,_ = R.opening()
    v = 39

    def emit(state, pair):
        nonlocal v
        entry = R.step('new pair',pair,v+6)
        v += 6
        return R.write(state,entry)[0], entry.output

    state,a = emit(state,(39,40))
    state,b = emit(state,(41,42))
    for j in range(length):
        if j == index:
            four = a[2:]
        state,a = emit(state,a[:2])
    omit = state
    hit = four[0] if interior else a[0]
    assert joint.offered(state,(43,a[2]))
    state,d = emit(state,(hit,b[0]))
    assert not joint.offered(state,(43,a[2]))
    if interior:
        # Two uses then a double on the last three B letters.
        steps = [(b[1],four[1]),(b[2],v+6),(b[3],b[4])]
    else:
        steps = [(four[0],b[1]),(four[1],v+6)]
    pair = (four[2],b[2])
    for n,inputs in enumerate(steps):
        row = R.step('retained', inputs, v+6)
        v += 6
        if not interior and n==1:
            assert joint.offered(state,pair) and joint.offered(omit,pair)
        state,_ = R.write(state,row)
        omit,_ = R.write(omit,row)
    if interior:
        for current,parities in [(state,(2,4)),(omit,(1,2,3,4,5))]:
            dd,full = R.missing_diagram(current)
            part,h = R.FIRST.project(dd,full,set(row.output))
            assert part.copy_to(h,dd) == dd.weight(row.output,parities)
    else:
        assert not joint.offered(state,pair) and joint.offered(omit,pair)
    print('passed',length,index+1,'earlier close' if interior else 'older four')


if __name__=='__main__':
    import sys
    for length in ([1] if '--pilot' in sys.argv else [1,2,3]):
        for index in range(length):
            for interior in (False,True):
                run(length,index,interior)
