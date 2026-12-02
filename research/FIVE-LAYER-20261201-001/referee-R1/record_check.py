"""Compare deposited summaries and retrieve prior results from the objects index."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STUDY = HERE.parent
QUERIES = (
    'direct cover crossing carrier middle triples one take',
    'minimal crossing triples five triple bindings free block majorities',
    'five-law minimal direct cover strict block majorities',
    'second layer actual states joint carrier two takes',
)


def search(query):
    flags = ['--until','2026-12-01','--exclude',STUDY.name,'--limit','12','--json']
    args = [sys.executable, '-B', 'scripts/track.py', 'objects', query, *flags]
    result = json.loads(subprocess.check_output(args, cwd=ROOT))
    # Keep references rather than duplicating the searchable records.
    return {key: [r['id'] for r in rows] for key, rows in result.items() if rows}


def records():
    path = STUDY / 'out'
    dfs = json.loads((path / 'dfs5.json').read_text())
    log_file = path / 'dfs5.log'
    comparison = None
    exit_record = None
    if log_file.exists():
        log = log_file.read_text()
        summary, end = json.JSONDecoder().raw_decode(log)
        comparison = {k: dfs[k] == v for k,v in summary.items()}
        assert all(comparison.values())
        exit_record = log[end:].strip()
    assert dfs['admitted'] == []
    opts = [dfs['stats']['options '+s] for s in ('t1','t2','t4','t5','t3')]
    counts = {}
    prefixes = 1
    for i in range(5):
        attempts = dfs['stats'][f'tried at level {i}']
        kept = dfs['stats'][f'kept at level {i}']
        bad_order = dfs['stats'][f'failed C2 at level {i}']
        assert prefixes * opts[i] == attempts
        counts[i+1] = dict(options=opts[i], tried=attempts, failed_C1=attempts-kept-bad_order,
                           failed_C2_after_passing_C1=bad_order, passed_both=kept)
        prefixes = kept
    with sqlite3.connect(f'file:{ROOT}/research/tracking.db?mode=ro', uri=True) as db:
        begin, finish = db.execute('select started,status from long_running where id=?',
                                   ('FIVE-LAYER-RUN',)).fetchone()
    elapsed = (datetime.strptime(finish[5:21], '%Y-%m-%d %H:%M') -
               datetime.strptime(begin[:16], '%Y-%m-%d %H:%M')).total_seconds()
    file_hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(path.iterdir())
                   if p.is_file()}
    return {
        'source_sha256':file_hashes, 'growth_log_exit':exit_record,
        'log_fields_match_json':comparison, 'rows_by_level_from_source':counts,
        'full_generated_survivors_reported':dfs['survivors'],
        'saved_survivor_rows':len(dfs['survivor_list']),
        'reported_growth_results':{k:v for k,v in dfs['stats'].items() if k.startswith('roles ')},
        'reported_non_rejections':len(dfs['admitted']),
        'reported_control_results':dfs['C3 cross-check on a sample of 200 C3 failures (roles.py)'],
        'search_seconds':dfs['seconds'], 'registered_start_utc':begin, 'registered_finish_status':finish,
        'minutes_after_DFS_both_growth_batches_and_overhead': round((elapsed-dfs['seconds'])/60,1),
        'reported_stage_checks':json.loads((path/'ctl_peel.json').read_text()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    start = time.monotonic()
    record = records()
    queries = QUERIES[:1] if args.pilot else QUERIES
    record['prior_index_searches'] = {query: search(query) for query in queries}
    record['seconds'] = round(time.monotonic()-start,2)
    if not args.pilot:
        (HERE / 'record_counts.json').write_text(json.dumps(record,indent=2)+'\n')
    print('queries',len(queries),'seconds',record['seconds'])


if __name__ == '__main__':
    main()
