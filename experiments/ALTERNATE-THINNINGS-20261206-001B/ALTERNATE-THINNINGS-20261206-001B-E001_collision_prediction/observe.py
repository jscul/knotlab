"""Rebuild one registered physical archive cell under the frozen comparison."""

from argparse import ArgumentParser
from gzip import compress
from hashlib import sha256
import json
from pathlib import Path
import resource
from time import perf_counter

from archive import Archive, FRAMES, OLD_SEAL, d4_new, d4_old, eighth_sample, exact_39, first_34
from collision import require
from occupancy import calibrate


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = 'ALTERNATE-THINNINGS-20261206-001B'
OUT = ROOT/'artifacts'/TICKET/HERE.name
DESIGN = '29611abc0b30be5642dae0bc950a209fa276f3aa'


def publish(path, result):
    data = (json.dumps(result,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
    if path.suffix=='.gz':
        data=compress(data,mtime=0)
    with path.open('xb') as stream:
        stream.write(data)
    return sha256(data).hexdigest()


def elapsed_report(cell):
    started=perf_counter()
    science=Archive(ROOT,DESIGN)
    for name in ('preregistration.md','fit_design.md'):
        science.blob(Path('research')/TICKET/name)
    archive=Archive(ROOT,OLD_SEAL)
    print(json.dumps({'cell':cell,'phase':'reconstruct_archived_roles'}),flush=True)
    if cell=='d3-1-34':
        stage,check,frame=first_34(archive)
    elif cell=='d3-2-39':
        def progress(done):
            print(json.dumps({'cell':cell,'role_pairs_done':done,'seconds':perf_counter()-started}),flush=True)
        stage,check,frame=exact_39(archive,progress)
    elif cell=='d4-2-thinned-additions':
        stage,check,frame=d4_new(archive)
    else:
        depth, stream, target=cell.split('-')
        selected=eighth_sample if depth=='d3' else d4_old
        stage,check,frame=selected(archive,int(stream),target)
    result=check.report()
    return {'cell':cell,'depth':int(cell[1]),'stage':{'names':stage.n,'knots':stage.knots,'physical_originals':stage.physical},
            'frame':frame,'results':result,'source_seal':archive.seal,'source_sha256':archive.reads,
            'design_seal':science.seal,'registration_sha256':science.reads,
            'code_sha256':{n:sha256((HERE/n).read_bytes()).hexdigest() for n in ('archive.py','collision.py','occupancy.py','observe.py')},
            'elapsed_seconds':perf_counter()-started,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'new_physical_growth_proposals':0}


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--cell',choices=FRAMES)
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    if args.self_test:
        print(json.dumps(calibrate()),flush=True)
        return
    require(args.cell is not None,'specify one registered archival cell')
    OUT.mkdir(parents=True,exist_ok=True)
    file=OUT/f'{args.cell}.json.gz'
    require(not file.exists(),'the archival comparison cell already exists')
    data=elapsed_report(args.cell)
    summed=data['results']['statistics']['all']
    value=publish(file,data)
    print(json.dumps({'cell':args.cell,'classes':summed['blocker_classes'],'actual_counts':summed['physical_pairs'],
                      'predicted_clear':summed['predicted_clear_at_recorded_size'],'seconds':data['elapsed_seconds'],
                      'peak_kib':data['peak_rss_kib'],'path':str(file.relative_to(ROOT)),'sha256':value}),flush=True)


if __name__=='__main__':
    main()
