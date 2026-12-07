"""Submit exactly the old final 1,280-name source and any funded physical rows."""

from pathlib import Path
from time import perf_counter
from unittest.mock import patch
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import FAMILY, OUT, ROOT, TARGET, bound_layer, file_sha, read, save, source_document
import merge

phase='source'


def setup(params):
    global phase
    phase=params['phase']
    assert phase in ('source','paid')


def cases():
    if phase=='source':
        yield TARGET,{'stage':'source-and-merge'}
    else:
        for row in read(merge.PAID_PLAN)['future_paid_cases']:
            yield row['case'],row


def run_source(case):
    assert case==TARGET
    for name,digest in read(FAMILY/'contract.json')['input_sha256'].items():
        assert file_sha(ROOT/name)==digest,name
    t=perf_counter()
    layer,payers=bound_layer(TARGET)
    if not merge.NEW_BANK.exists():
        doc=source_document(layer,payers)
        save(merge.NEW_BANK,doc)
        del doc
    bank=read(merge.NEW_BANK)
    assert bank['source_receipt']==layer.document()['source_receipt'] and bank['base_sha256']==layer.document()['base_sha256']
    details={'source_phases':bank['phase_seconds'],'ranks':bank['bank']['counters'],'rank_digest':bank['bank']['rank_digest_little_endian_uint64_each_draw'],
             'distinct_rank_count':bank['bank']['unweighted_distinct_nominal_ranks_read'],'sources':len(bank['roles']),
             'bank_sha256':file_sha(merge.NEW_BANK)}
    del bank
    if merge.PAID_PLAN.exists():
        plan=read(merge.PAID_PLAN)
    else:
        plan=merge.run()
    return details|{'seconds':perf_counter()-t,'paid_plan_sha256':file_sha(merge.PAID_PLAN),'combined':plan['combined'],
                    'paid_slots':len(plan['future_paid_cases'])}


def run_paid(case,row):
    import fifth_fast_paid_job as fast
    import fifth_paid_job as ordinary
    from fifth_payment import actual_fourth
    original=ordinary.as_paid
    def with_known_w(side, *args):
        receipt=side.get('requalified_W_on_this_lower')
        if receipt is None:
            return original(side,*args)
        assert receipt['file']==str(merge.W_PORT.relative_to(ROOT)) and receipt['sha256']==file_sha(merge.W_PORT)
        port=read(merge.W_PORT)
        assert port['fully_requalified_W'] and port['base_sha256']==args[0]['base_sha256']
        return actual_fourth(port['real_width21_read']),{'previous_fully_paid_w_on_this_lower':receipt}
    owned=OUT/'physical'
    with (patch.object(ordinary,'as_paid',with_known_w),patch.object(fast,'ACCEL',owned),
          patch.object(fast,'VERIFIED',owned/'first_verified.json')):
        return fast.run(case,row)


def run(case,payload):
    return run_source(case) if phase=='source' else run_paid(case,payload)
