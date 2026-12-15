"""Pilot only on old ranks. Test the frozen producer and forecast wrapper."""
import sys
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import resource

here = Path(__file__).resolve().parents[1]
ticket = here.name+'B'
p = here.parents[1]/'experiments'/ticket/(ticket+'-E001_four_meetings')
sys.path.insert(0,str(p))
import census as k
import compare


def test():
    k.validate_sources()
    with TemporaryDirectory() as folder:
        # Never allow a repeat run to clobber output.
        try:
            k.run(4, False, Path(folder))
        except FileExistsError:
            pass
        else:
            raise AssertionError('run output overwritten')
        # Feed a mathematically different script input through the digest gate.
        old = k.HERE
        data = json.loads((p/'contract.json').read_text())
        data['source_sha256']['research/'+here.name+'/design.md'] = '0'*64
        (Path(folder)/'contract.json').write_text(json.dumps(data))
        k.HERE = Path(folder)
        try:
            k.validate_sources()
        except ValueError:
            pass
        else:
            raise AssertionError('bad source digest accepted')
        finally:
            k.HERE = old
    print('Refused existing destination and changed digest')
    print(json.dumps(k.controls()))
    from cross_check import relation_code
    # Every earlier direct H code must induce the same partition as the new cofactor one.
    old = json.loads((k.BASE/'cases/cross.json').read_text())['coverage']
    cells = []
    for u in old:
        r,F=u['arity'],tuple(u['missing_weights'])
        rows=list(k.census(r,F,3))
        assert [len(x['classes']) for x in rows]==u['relations_by_rank']
        assert all(not x['matches'] for x in rows)
        cells.extend(rows)
    print('Reproduced',len(cells),'old law-level cells.',sum(len(c['classes']) for c in cells),'unnamed relations.')
    for r,F in [(6,(2,4)),(8,(2,4,6)),(10,(2,4,6,8))]:
        start=perf_counter()
        active=[k.Packed(r,F,(r,),[(t,) for t in F])]
        for rank in range(4):
            left,right={},{}
            for s in active:
                code=relation_code(s)
                new=k.hcode(s)
                assert left.setdefault(code,new)==new
                assert right.setdefault(new,code)==code
            if rank<3:
                active=[b for a in active for _,b in k.legal_counts(a)]
        print('All origin histories before deduplication at three',r,len(active),len(left),
              round(perf_counter()-start,4),'seconds')
        k.State.pair.cache_clear()
    f=(0,2,6,8)
    assert compare.compare(8,f,[[1,2]],[[7,8]])['separation'] is None
    assert compare.compare(8,f,[[1,2]],[[1,2],[3,4]])['separation']=='two'
    # Both D zero, but the records distinguish immediate stop from one more meeting.
    assert compare.compare(8,f,[[1,2],[3,4]],[[1,2],[3,9]])['separation']=='three'
    print('Price controls on recoding, two-payment and stop distinctions passed.')
    print('peak_KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == '__main__':
    test()
