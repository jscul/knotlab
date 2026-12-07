"""Cross-check whole-roster ordinary readings with A's independent native kernel."""
from hashlib import sha256
from pathlib import Path
from time import monotonic
import gzip
import json
import subprocess

from bracket_run import B, HERE, ROOT, SIZES, STUDY, TAPES, WEIGHTS


def main():
    native=ROOT/'experiments'/(STUDY+'A')/(STUDY+'A-E001_fine_weights')/'fine_accretion'
    start=monotonic()
    done=0;vectors=0;singles=0;single_cells=0
    for w in WEIGHTS:
        for t in TAPES:
            seed=int.from_bytes(sha256(f'{STUDY}A|accretion|tape_{t:02d}'.encode()).digest()[:8],'big')
            reply=subprocess.check_output([str(native),str(w),str(seed),','.join(map(str,SIZES))],text=True,timeout=45)
            for line in reply.splitlines():
                physical=json.loads(line);n=physical['names']
                path=B/'cases'/f'w{w}_s{t:02d}_n{n}.json.gz'
                if not path.exists():continue
                result=json.loads(gzip.decompress(path.read_bytes()))
                assert physical['knots']==result['knots'] and result['source']['seed_integer']==seed
                rows=result['profiles'];seed_rows=[rows[str(x)] for x in range(3)]
                hist=physical['seed_set'];ecc=hist['eccentricity']
                assert hist['clearance']==min(r['step_to_selvage'] for r in seed_rows)
                native_steps=hist['counts']
                for r in range(result['marked_reader_radius']+1):
                    local=sum(min(q['steps'][y] for q in seed_rows)<=r for y in range(n))
                    assert local==native_steps[str(min(r,ecc))]
                    vectors+=1
                for x,c in physical['root_curves'].items():
                    if x not in rows:continue
                    local=rows[x];assert c['clearance']==local['step_to_selvage']
                    for r in range(result['marked_reader_radius']+1):
                        assert local['step'][r]==c['counts'][str(min(r,c['eccentricity']))]
                        single_cells+=1
                    singles+=1
                done+=1
    output=dict(rosters=done,seed_set_step_comparisons=vectors,matched_single_root_comparisons=singles,
                matched_single_radius_cells=single_cells,seconds=round(monotonic()-start,4),
                physical_kernel_source=str(native.with_suffix('.cpp').relative_to(ROOT)),
                kernel_binary_sha256=sha256(native.read_bytes()).hexdigest(),
                distinction='The seed-set curve is the union over the three seed names. Individual root comparisons use every A grown or maximum-clearance root also present in B.')
    (HERE/'matched_steps.json').write_text(json.dumps(output,indent=2)+'\n')


if __name__=='__main__':
    main()
