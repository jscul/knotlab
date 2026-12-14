"""All signatures, then all exceptional older placements, in one exact run."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from importlib.util import spec_from_file_location, module_from_spec
spec=spec_from_file_location("normalized",Path(__file__).with_name("shapes.py"))
normalized=module_from_spec(spec)
spec.loader.exec_module(normalized)
generate,append_shape=normalized.generate,normalized.append_shape

here=Path(__file__).resolve().parent
denominators={6:6,8:21,10:69,12:293,14:1294,16:6372,18:32898,20:178657,22:1003421}
def run(n,k):
    name=box/f'{n}-{k}'
    with name.open('rb') as stream:
        trial=subprocess.run(['timeout','180s','prlimit','--as=268435456','--',
                  str(box/'certificate'),str(n),str(here/'prices.txt'),'trace'],
                  stdin=stream,capture_output=True,text=True)
    if trial.returncode or trial.stdout!='[]\n':
        raise RuntimeError((name,trial.stderr,trial.stdout[:3000]))
    a=trial.stderr.split()
    assert int(a[0])==n and a[1::2]==['descriptions','tests','first','refinements','second','deeper','third','failed','max']
    assert a[-1]==a[-3]=='0'
    return list(map(int,a[2:-3:2]))

def check(n,pool):
    pieces={18:6,20:60,22:96}.get(n,1)
    with ExitStack() as files:
        streams=[files.enter_context((box/f'{n}-{k}').open('wb')) for k in range(pieces)]
        for i,shape in enumerate(generate(n)):
            data=bytearray()
            append_shape(shape,data)
            streams[i%pieces].write(data)
    tasks=[pool.submit(run,n,k) for k in range(pieces)]
    vals=[sum(v) for v in zip(*(task.result() for task in tasks),strict=True)]
    assert vals[0]==denominators[n] and (n!=22 or vals[1]==1086331)
    print(n,*vals,0,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--jobs',type=int,default=6)
    parser.add_argument('--size',type=int,choices=denominators)
    args=parser.parse_args()
    assert 1<=args.jobs<=12
    with TemporaryDirectory() as tmp,ThreadPoolExecutor(max_workers=args.jobs) as pool:
        box=Path(tmp)
        subprocess.run(['timeout','45s','prlimit','--as=1073741824','--','g++','-std=c++20','-O3',
                        '-Wall','-Wextra','-Werror',str(here/'three.cpp'),'-o',str(box/'certificate')],check=True)
        print('size descriptions tests first two_service_tests second three_service_tests third failed')
        for n in [args.size] if args.size else denominators:
            check(n,pool)
