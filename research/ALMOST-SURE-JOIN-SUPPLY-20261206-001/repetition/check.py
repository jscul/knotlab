"""Check the dormant payer and the example of an offer changed by a disjoint write."""

from hashlib import sha256
from pathlib import Path
from time import perf_counter
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FAMILY = ROOT/'artifacts/FIFTH-JOIN-TAIL-20261206-001C/FIFTH-JOIN-TAIL-20261206-001C-E001_native_modules'
sys.path.insert(0, str(ROOT/'research/ROUGH-WEAVE-20261206-001A'))
from accretion import Growth


def eligible_old_at_one(g):
    return [list(row) for row in sorted(g.close.cards) if 1 in row]


def main():
    start=perf_counter()
    g=Growth()
    old_offers=[]
    for row in ((0,2,3),(0,3,4),(0,4,5)):
        assert row in g.offered_knots()
        g.write(row)
        old_offers.append(eligible_old_at_one(g))
    assert old_offers==[[],[[0,1,4]],[]]
    data_path=FAMILY/'module.json'
    module=json.loads(data_path.read_text())['source_module']
    base=module['base']
    owning=[(i,r) for i,r in enumerate(base) if 35 in r and 44 in r]
    assert len(owning)==1 and owning[0][1]==[30,35,44]
    assert set((35,44)).isdisjoint((module['x'],module['entry'],module['exit']))
    histories={}
    for depth in (3,5):
        path=FAMILY/f'depth{depth}.json'
        d=json.loads(path.read_text())
        for c in d['modules']:
            a,b=(c['original_map'][v] for v in (35,44))
            assert sum(a in r and b in r for r in d['lower'])==1
        histories[str(depth)]={'modules_checked':len(d['modules']),'prior_source_sha256':sha256(path.read_bytes()).hexdigest()}
    facts={'disjoint_example_old_offers_at_one':old_offers,'module_sha256':sha256(data_path.read_bytes()).hexdigest(),
           'local_dormant_pair':[35,44],'sole_local_holder_index_and_knot':owning[0],
           'archived_dormant_pairs':histories,'seconds':perf_counter()-start}
    print(json.dumps(facts,indent=2))


if __name__=='__main__':
    main()
