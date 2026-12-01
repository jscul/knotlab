"""Check both passes, the frozen reading, related indexed records and the two-study overlap flag."""
import argparse
import ast
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
FREEZE = '97313b1cb5'
CLOSE = '1def1b6279'
FORMS = ('QO','QN','QB')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git_file(rev, path):
    return subprocess.check_output(['git','show',f'{rev}:{path.relative_to(ROOT).as_posix()}'],cwd=ROOT)


def classified(stage):
    flag = stage.get('not read')
    if flag is None:
        assert [stage[k] for k in ('strict bound triples','every law needed','a birth needed','two triples sharing a block','example')] == [0,0,0,False,None]
        return 'read'
    assert flag is True or flag == 'time'
    return 'size' if flag is True else 'time'


def load(folder, form, roster, chunks):
    stages = {}
    starts = {}
    for chunk in range(chunks):
        path = folder/f'{form}_{chunk}.jsonl'
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        assert [r['start'] for r in rows] == roster[chunk::12][:len(rows)]
        for r in rows:
            i = r['start']
            assert i not in starts
            starts[i] = r
            for t,stage in enumerate(r['rounds'],1):
                assert t == stage['round'] and (i,t) not in stages
                stages[i,t] = stage
    return starts, stages


def summarize(starts,stages):
    keys = {k: classified(s) for k,s in stages.items()}
    counts = Counter(keys.values())
    read = {k for k,v in keys.items() if v == 'read'}
    return {'starts_completed':len(starts),'starts_funded':sum(bool(s['rounds']) for s in starts.values()),
            'starts_with_completed_read':len({i for i,t in read}),
            'starts_with_reread':sum(any(t['reread so far'] for t in s['rounds']) for s in starts.values()),
            'stage_counts':dict(counts),'max_holders_recorded':max((s['most holders'] for s in stages.values()),default=0),
            'max_holders_on_read':max((stages[k]['most holders'] for k in read),default=0),
            'read_stages_with_reread':sum(stages[k]['reread so far'] for k in read),
            'read_stages_fewer_than_nine':sum(stages[k]['distinctions']<9 for k in read),
            'read_stages_distinctions':dict(sorted(Counter(stages[k]['distinctions'] for k in read).items())),
            'largest_whole_start_seconds':max(s['seconds'] for s in starts.values()),
            'stage_readings_weighted_once_per_completed_form_start_round':len(read)}


def freeze():
    files = {}
    for line in (STUDY/'frozen.sha256').read_text().splitlines():
        expected, name = line.split()
        path = ROOT/name
        files[path.name] = {'manifest':expected,'at_freeze':sha(git_file(FREEZE,path)),'at_close':sha(git_file(CLOSE,path)),'present':sha(path.read_bytes())}
        assert files[path.name]['at_freeze'] == expected
    source_path = STUDY/'holder_law.py'
    def defs(data):
        return {node.name:ast.dump(node) for node in ast.parse(data).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
    old = defs(git_file(FREEZE,source_path)); new = defs(git_file(CLOSE,source_path))
    assert all(old[k]==new[k] for k in old)
    for name,path in [('strict_reader','research/ONE-RULE-20261130-001/strict_blocks.py'),('frozen_growth','research/ONE-PARENT-REREAD-20261123-001/thread_checks/rule_q_engine.py')]:
        f = ROOT/path
        files[name] = {rev:sha(git_file(rev,f)) for rev in (FREEZE,CLOSE)}
        files[name]['present'] = sha(f.read_bytes())
        assert len(set(files[name].values()))==1
    return {'file_hashes':files,'all_frozen_function_and_class_bodies_unchanged':True,'added_function_names':sorted(new.keys()-old.keys()),'post_directory_present':(STUDY/'post').exists()}


def earlier(n):
    queries = ['strict majority growth','one-parent re-reading shared distinction','birth takes shared distinction none parents holds','co-knotted pair strict block']
    records = {}
    for query in queries[:n]:
        raw = subprocess.check_output([sys.executable,'-B','scripts/track.py','objects',query,'--until','2026-11-30','--limit','7','--json'],cwd=ROOT)
        records[query] = [{'id':r['id'],'record':r['record']} for r in json.loads(raw)['index']]
    return records


def check_relation():
    checks = []
    for contact in 'ABC':
        loops = [x for x in 'ABC' if x != contact]
        import os
        env = dict(os.environ,PYTHONPATH=str(ROOT/'tools'))
        data = subprocess.check_output([sys.executable,'-B','-m','knotlab','check','--cnf','A B C; ~A ~B ~C','--loops',*loops,'--contact',contact,'--json'],cwd=ROOT,env=env)
        result = json.loads(data)
        assert result['is_knot']
        checks.append({'contact':contact,'K1':result['binding'],'K2':result['invisible_in_parts'],'K3':result['coexistence']})
    return checks


def shared_blocks():
    from serial_comparison import successful_readings
    controls = {'five_knot_control':[(1,4,7),(2,5,8),(0,4,8),(0,5,7),(0,3,6)],
                'six_knot_control':[(0,3,6),(1,3,6),(1,4,8),(1,5,7),(2,4,8),(2,5,7)]}
    result = {}
    for name,supports in controls.items():
        rosters = [set(h['blocks']) for h in successful_readings(supports)]
        pairs = [(a,b) for a,b in combinations(rosters,2) if a & b]
        compatible = [(a,b) for a,b in pairs if all(set(x).isdisjoint(y) for x,y in combinations(a|b,2))]
        result[name] = {'rosters':len(rosters),'pairs_sharing_a_block':len(pairs),'pairs_in_one_disjoint_roster':len(compatible)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    t0 = perf_counter(); roster = sorted(Random(20261201).sample(range(7075),1000))
    result = {'record_checks':freeze(),'overlap_flag_controls':shared_blocks(),'forms':{},'prior_index_matches':earlier(1 if args.pilot else 4),'canonical_six_word_relation':check_relation()}
    first_keys = set(); last_keys = set(); fsids = set(); lsids = set()
    for form in FORMS[:1 if args.pilot else 3]:
        chunks = 1 if args.pilot else 12
        s0, v0 = load(STUDY/'out/first_pass',form,roster,chunks)
        s1, v1 = load(STUDY/'out',form,roster,chunks)
        a = {k for k,v in v0.items() if classified(v)=='read'}; b = {k for k,v in v1.items() if classified(v)=='read'}
        assert all(v0[k]['knots'] == v1[k]['knots'] and v0[k]['distinctions'] == v1[k]['distinctions'] for k in v0.keys() & v1.keys())
        result['forms'][form] = {'first_pass':summarize(s0,v0),'last_pass':summarize(s1,v1),'read_by_both_passes':len(a&b),'read_first_only':len(a-b),'read_last_only':len(b-a),'read_by_either_pass':len(a|b),'first_only_last_status':dict(Counter(classified(v1[k]) if k in v1 else 'cutoff' for k in a-b))}
        first_keys.update((form,*k) for k in a); last_keys.update((form,*k) for k in b)
        fsids.update(s0); lsids.update(s1)
    result['both_passes'] = {'first_form_start_round_read':len(first_keys),'final_form_start_round_read':len(last_keys),'read_twice':len(first_keys&last_keys),'distinct_either':len(first_keys|last_keys),'distinct_start_ids_completed_first':len(fsids),'distinct_start_ids_completed_final':len(lsids)}
    result['seconds'] = round(perf_counter()-t0,2)
    print(json.dumps({'both_passes':result['both_passes'],'seconds':result['seconds']}))
    if not args.pilot:
        (HERE/'record_counts.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
