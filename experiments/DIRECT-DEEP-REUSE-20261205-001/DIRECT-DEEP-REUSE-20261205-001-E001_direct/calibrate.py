"""Rehearse the current driver on the sealed indirect positive and direct bypass."""
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import json

spec=spec_from_file_location('_direct_eight_fixture',Path(__file__).with_name('job.py'))
j=module_from_spec(spec)
spec.loader.exec_module(j)


def run():
    checks={'donor_and_stream':j.growth.pilot()}
    clock=perf_counter()
    archive=j.growth.ARCHIVE
    donor=j.original.read(archive/'donors/deep-7.json')
    raw=j.original.read(archive/'later/deep-7.json')
    base=tuple(map(tuple,donor['base']))
    with TemporaryDirectory(dir=j.ROOT,prefix='.direct-deep-fixture-') as work:
        j.OUT=Path(work)
        def replay(prior,cap,observer,path):
            result=j.original._stream(base,raw['seed'],cap,observer,previous=prior)
            for key in ('births','raw'):
                assert j.original.encode(result[key])==j.original.encode(raw[key][:len(result[key])])
            j.original.write_record(path,result)
            return result
        j.growth.enroll=lambda i,*,donor,observer,path: replay(None,64,observer,path)
        j.growth.later=lambda i,*,donor,enrollment,observer,path: replay(enrollment,101,observer,path)
        formation=j.enroll(7,donor)
        assert formation['births']==26 and formation['selected']['founder']['founder_birth']==12
        result=j.later(7,donor)
        assert result['terminal_birth']==101 and result['decision'] is None
        full=j.original.read(j.path('summary',7))
        positive,=(v for v in full['losses'] if v['birth']==101 and v['axes']==[1,8,9,35] and v['signs'][0]=='0101')
        assert positive['paid_three'] and positive['all_survive'] and positive['exact_16_to_14'] and not positive['direct']
        bypass=next(v for v in full['losses'] if v['birth']==29 and v['direct'] and len(v['restore'])==3 and not v['exclusive'])
        assert bypass['all_survive'] and not bypass['primary']
        checks.update(archived_source_age=26,archived_indirect=positive,archived_direct_bypass=bypass,
                      archive_dispatch_seconds=perf_counter()-clock)
    return checks


if __name__=='__main__':
    print(json.dumps(run()))
