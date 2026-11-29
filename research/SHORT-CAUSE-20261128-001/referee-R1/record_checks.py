"""Compare the freeze, rerun the prior-work searches, and check the counting units."""
import argparse
import gzip
import itertools
import json
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import track

FREEZE = 'dffa62ab0'
CLOSE = '1669afdc3b'
ROLLUP = 'a2d198baf4'
CENSUS = next((ROOT/'artifacts/GROW-COUNT-20261111-001A').glob('*/census.json'))


def command(*argv, ok=(0,)):
    p = subprocess.run(argv,cwd=ROOT,capture_output=True,text=True)
    if p.returncode not in ok:
        raise RuntimeError((argv,p.returncode,p.stderr))
    return p.returncode,p.stdout


def original(commit,name):
    return command('git','show',commit+':'+str((STUDY/name).relative_to(ROOT)))[1]


def main():
    original_readme = original(FREEZE,'README.md')
    path = (STUDY/'README.md').relative_to(ROOT)
    gate_code,gate = command(sys.executable,'-B','scripts/track.py','objects-gate',str(path),ok=(0,1))
    own_query = 'faithful overlapping grown bases at two and three steps bond distance shortages'
    own = json.loads(command(sys.executable,'-B','scripts/track.py','objects',own_query,
                             '--until','2026-11-27','--limit','5','--json')[1])
    pattern = 'shortcuts? at three steps|three.step shortcuts?|bond distance exceeds steps|excess over steps|shortcuts?.{0,40}unfilled cycles?'
    hits = command('rg','-i','-l',pattern,'research','--glob','*.md','--glob','!**/referee*/**')[1]
    prior = track.prior_work_section(original_readme)
    commands = track.prior_work_commands(prior)
    parser = argparse.ArgumentParser()
    track.objects_arguments(parser)
    import shlex
    declared = parser.parse_args(shlex.split(commands[0])[2:])
    with sqlite3.connect(':memory:') as historic:
        historic.row_factory = sqlite3.Row
        historic.executescript(command('git','show',FREEZE+':research/tracking.sql')[1])
        historic_hits = track.search_objects(declared,con=historic)['index'][:3]
    out = {'freeze':FREEZE,'closing_study_files':CLOSE,'closing_shared_records':ROLLUP,
           'frozen_readme_is_unchanged_prefix':original(CLOSE,'README.md').startswith(original_readme),
           'frozen_reader_unchanged':original(FREEZE,'shortcause.py')==original(CLOSE,'shortcause.py'),
           'working_readme_matches_closing':(STUDY/'README.md').read_text()==original(CLOSE,'README.md'),
           'gate_exit_code':gate_code,'gate_messages':gate.splitlines(),
           'replayable_queries_in_frozen_prior_work_section':len(commands),
           'declared_query_top_three_using_freeze_index_and_current_search':[x['epic'] for x in historic_hits],
           'independent_objects_query':own_query,'independent_objects_top_rows':[r['id'] for r in own['index']],
           'full_text_exp':pattern,'full_text_records':sorted(h for h in hits.splitlines() if str(path.parent) not in h)}
    d = defaultdict(lambda: defaultdict(set))
    with gzip.open(STUDY/'rows.jsonl.gz','rt') as file:
        for line in file:
            r=json.loads(line)
            key=(r['bias'],r['seed'])
            for b in r['bonds']:
                f = tuple(sorted(b['bond']))
                bucket=d[r['rule']]
                bucket['pairs'].add((key,r['x'],r['y']))
                bucket['pair_bond_incidences'].add((key,r['x'],r['y'],f))
                bucket['distinct_bonds'].add((key,f))
                for c in b['cores']:
                    k=tuple(tuple(t) for t in c['knots'])
                    bucket['distinct_core_knot_sets'].add((key,k))
    out['archive_counts_by_unit']={r:{k:len(v) for k,v in b.items()} for r,b in d.items()}
    curvature = []
    lengths = defaultdict(Counter)
    euler = defaultdict(Counter)
    for r in json.loads(CENSUS.read_text())['runs']:
        if r['rule']!='disc':
            continue
        t = r['T']
        counts=Counter(v for knot in t for v in knot)
        pairs=Counter(tuple(sorted(e)) for knot in t for e in itertools.combinations(knot,2))
        selvage={v for e,n in pairs.items() if n==1 for v in e}
        sixths=sum((3 if v in selvage else 6)-n for v,n in counts.items())
        chi=len(counts)-len(pairs)+len(t)
        group = r['law']+'_'+('retained_size' if len(t)==80 else 'smaller_size')
        euler[group][chi]+=1
        lengths[group].update(counts[v] for v in counts.keys()-selvage)
        if r['law']=='NAE' and len(t)==80:
            curvature.append({'bias':r['bias'],'seed':r['seed'],'sixths_of_a_turn':sixths,'euler_count':chi})
        assert sixths==6*chi
    out['disc_total_curvature']=curvature
    out['disc_cycles_by_length']=lengths
    out['disc_bases_by_euler_count']=euler
    (HERE/'record_checks.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
