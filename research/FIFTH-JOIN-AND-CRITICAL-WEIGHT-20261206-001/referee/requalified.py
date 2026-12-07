"""Bind the two extended native lowers to the former paid chronology and verify all actual controls."""
from contextlib import contextmanager
from itertools import combinations, product
from pathlib import Path
from unittest.mock import patch
import json
import sys

from paid import canonical
from saved_fifths import D, ROOT, digest, read
from literal_cover import cover, native_prefixes
import wide_paid as gate


@contextmanager
def strengthened():
    """Check both monochrome words before every distinct old physical write on all matched forks."""
    trace=gate.trace
    seen=set()
    tally={'independent_old_prewrites_with_both_constant_words':0,'old_prewrites_with_repeated_prefixes':0}
    def before_and_after(start,moves,receipts,count):
        out=trace(start,moves,receipts,count)
        for index,(move,written) in enumerate(zip(moves,gate.laws(moves),strict=True)):
            if move[2]:
                continue
            tally['old_prewrites_with_repeated_prefixes']+=1
            key=(receipts[index]['stage_sha256'],written)
            if key in seen:
                continue
            prior=out[:len(start)+index]
            with gate.Cadical195(bootstrap_with=gate.cnf(prior)) as board:
                assert gate.admitted(board,written,'000') and gate.admitted(board,written,'111'),(len(prior),written)
            seen.add(key)
            tally['independent_old_prewrites_with_both_constant_words']+=1
        return out
    with patch.object(gate,'trace',before_and_after),patch.object(gate,'native_prefixes',native_prefixes):
        yield tally


def calibrations():
    eight=tuple(product((0,1),(2,3),(4,5)))
    fano=((0,1,2),(0,3,4),(0,5,6),(1,3,5),(1,4,6),(2,3,6),(2,4,5))
    outcomes=[]
    for name,rows in [('all eight',eight),('only seven',eight[:-1]),('six Fano triples',fano[:-1]),('all Fano triples',fano)]:
        n=max(max(r) for r in rows)+1
        legal=[v for v in range(1<<n) if gate.valid(v,rows)]
        missing={}
        for triple in combinations(range(n),3):
            got={gate.output(v,triple) for v in legal}
            allowed={''.join(w)for w in product('01',repeat=3)}-({'000','111'} if triple in rows else set())
            if got!=allowed:missing[triple]=sorted(allowed-got)
        try:cover(rows);actual=True
        except AssertionError:actual=False
        assert actual==(not missing)
        outcomes.append({'calibration':name,'literal_assignments':len(legal),'unwritten_or_written_projections_failing':len(missing),'passed':actual})
    return outcomes


def check_port(n):
    here=Path(__file__).resolve().parent.parent/'paid_cost'
    old=next((ROOT/'artifacts/ROUGH-CLOSING-WEIGHTS-20261206-001E').glob('*/paid_aligned/w100-n320/0009.json.gz'))
    tape=D/'growth/w100-s00-through1280.json.gz'
    leg=here/f'W{n}_receipt.json';receipt=read(leg)
    detail=here/receipt['proof_file'];q=read(detail)
    assert digest(old)==receipt['old_W_sha256']==q['old_W_sha256']
    assert digest(tape)==receipt['growth_sha256']==q['growth_sha256']
    assert digest(detail)==receipt['proof_sha256'] and receipt['fully_requalified'] and q['fully_requalified_W']
    physical=read(tape)['checkpoints'];base=tuple(map(tuple,physical[str(n)]['base']))
    assert base[:len(physical['320']['base'])]==tuple(map(tuple,physical['320']['base']))
    assert gate.digest(base)==q['base_sha256']==receipt['base_sha256']
    prior=read(old)
    left=[prior['verified']]+[s['results'][0]['top']['winner'] for s in prior['parent_checks']]
    right=[q['real_width21_read']]+q['previous_depth3_parents_on_this_lower']
    def lift(x):return x if x<320 else x+n-320
    all_roles=[]
    with strengthened() as counts:
        for i,(a,b,r) in enumerate(zip(left,right,receipt['roles'],strict=True)):
            pub=a['proposal'];new=b['proposal']
            expected=[(tuple(map(lift,p)),lift(z),fresh) for p,z,fresh in map(canonical,pub['tape'])]
            assert tuple(expected)==tuple(map(canonical,new['tape']))
            for field in ('axes','outputs'):assert list(map(lift,pub[field]))==new[field]
            assert lift(pub['third'])==new['third'] and pub['losses']==new['losses']
            assert sorted(pub['losses'])==sorted(r['after_missing']) and a['raw']['interventions']==b['raw']['interventions']
            data=gate.check(base,n,b,16 if i==0 else 8)
            assert data['signed']['width']==r['width'] and data['physical_and_matched']['matched_arms']==r['decoded']
            all_roles.append(data)
    return {'original_names':n,'source_sha256':digest(tape),'archived_positive_sha256':digest(old),
            'portable_producer_receipt':digest(leg),'portable_detailed_proof':digest(detail),
            'same_enrolled_payers_and_physical_names_after_literal_renaming':True,
            'reconstructed_paid_roles':all_roles,'all_matched_prebirths':counts}

if __name__=='__main__':
    result=calibrations() if sys.argv[1]=='controls' else check_port(int(sys.argv[1]))
    print(json.dumps(result,indent=2))
