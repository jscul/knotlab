"""Recheck a separately persisted real fourth payment, bound to its prospective position."""
from argparse import ArgumentParser
import json
from pathlib import Path

from deep_paid import D, ROOT, digest, fourth, read
from requalified import strengthened


def main(path):
    plan=D/'w100-s00-n640-C-topology_paid.json'
    m,=[s for s in read(plan)['future_paid_cases'] if s['case']==path.parent.name]
    source=ROOT/m['source']['file']; bank_path=ROOT/m['bank']['file']
    assert digest(source)==m['source']['sha256'] and digest(bank_path)==m['bank']['sha256']
    nominal=read(source); bank=read(bank_path)
    position=m['signed_position'];side=int(path.name.split('.')[0].split('-')[1])-1
    selected=nominal['fifth_signed'][position-1]
    target=nominal['fourth_signed_reads'][str(selected['fourth_indices'][side])]
    saved=read(path)
    assert saved['actually_paid'] and target==saved['bound_real_role']==saved['scientific_result']['conditional_route_row']
    base=tuple(map(tuple,bank['base'])); candidate=saved['scientific_result']; n=bank['n']
    assert candidate['status']=='full_paid_fourth_level'
    assert set(target['physical_lower_cuts'])=={k for k,t in candidate['verified']['raw']['interventions'].values() if k is not None}
    ancestors={}
    with strengthened() as count:
        result=fourth(base,n,candidate,ancestors)
    return {'supplemental_partial_receipt_sha256':digest(path),'source_sha256':digest(source),'bank_sha256':digest(bank_path),
            'candidate_signed_position':position,'paid_side_in_order':side+1,'all_matched_prewrites':count,
            'checked_fourth':result,'each_actual_earlier_paid_parent':list(ancestors.values())}

if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('receipt',type=Path)
    print(json.dumps(main(a.parse_args().receipt),indent=2))
