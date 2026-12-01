"""Read the original files as jobs, histories, and stage appearances with separate denominators."""
import argparse
import collections
import gzip
import itertools
import json
import random
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
CENSUS = HERE.parents[1] / 'FORBID-EDITS-20261126-001' / 'starts.json'
PANEL = json.loads((OUT / 'census_sample.json').read_text())
SIGN_STARTS = json.loads((OUT / 'sign_starts.json').read_text())
STARTS = json.loads(CENSUS.read_text())
EVENTS = ('birth_needed', 'sign', 'two_blocks', 'four_through_sign', 'binding')


def archive(path, limit=None):
    # The shutdown of the 16 departure shards left some gzip trailers absent.
    result = []
    trailer = 'not examined' if limit else 'complete'
    with gzip.open(path, 'rt') as stream:
        try:
            for line in itertools.islice(stream, limit):
                if line.strip():
                    result.append(json.loads(line))
        except EOFError:
            trailer = 'missing'
    return result, trailer


def events(stage):
    counts = (stage['with a birth needed'], stage['sign pairs'], stage['two disjoint sign-bearing blocks'],
              stage.get('most compatible', 0) >= 4, stage.get('binding sets', 0))
    return {label for label, value in zip(EVENTS, counts) if value}


def summary(records):
    row = collections.Counter()
    outcomes = collections.Counter()
    counts = collections.Counter()
    by_round = collections.defaultdict(collections.Counter)
    starts = collections.defaultdict(set)
    earliest = collections.Counter()
    sign_rounds = collections.Counter()
    funded = set()
    read_hashes, saved_hashes, sign_hashes = set(), set(), set()
    signs_per_block = collections.Counter()
    sign_starts = set()
    end_sign_counts = collections.Counter()
    maximums = collections.Counter()
    logkeys = set()
    for rec in records:
        row['jobs'] += 1
        outcomes[rec['outcome']] += 1
        stages = rec.get('rounds', [])
        if not stages:
            continue
        start = rec['start']
        row['with_log'] += 1
        logkeys.add((start, tuple(take[1] for take in rec['takes'])))
        funded_here = stages[0]['knots'] > STARTS[start][0]
        if funded_here:
            funded.add(start)
        seen, first = set(), None
        read = [s for s in stages if 'triples' in s]
        row['with_a_scheduled_read'] += bool(read)
        row['with_read_at_12'] += any(s['round'] == 12 for s in read)
        row['round_appearances'] += len(stages)
        for s in read:
            label = s['round']
            hits = events(s)
            by_round[label]['reads'] += 1
            by_round[label]['strict_triples'] += s['triples']
            by_round[label]['birth_needed_rosters'] += s['with a birth needed']
            by_round[label]['pairs_sharing_two_blocks'] += s['pairs sharing two blocks']
            by_round[label]['sign_pairs'] += s['sign pairs']
            by_round[label].update(hits)
            row['stage_reads'] += 1
            row['at_least_27_distinctions'] += s['distinctions'] >= 27
            row['at_least_4_triples'] += s['triples'] >= 4
            row['at_least_27_distinctions_and_4_triples'] += s['distinctions'] >= 27 and s['triples'] >= 4
            h = s['stage hash']
            read_hashes.add(h)
            if 'sign' in hits:
                first = label if first is None else first
                sign_hashes.add(h)
                sign_rounds[label] += 1
                sign_starts.add(start)
                signs_per_block[s['sign-bearing blocks']] += 1
                maximums[s['most compatible']] += 1
                row['screen_finished'] += bool(s['screen finished'])
            if 'stage' in s:
                row['saved_stage_appearances'] += 1
                saved_hashes.add(h)
            if label == 12:
                end_sign_counts[s['sign pairs']] += 1
            seen.update(hits)
        if first is not None:
            earliest[first] += 1
        counts.update(seen)
        for e in seen:
            starts[e].add(start)
    return dict(coverage=dict(row), outcomes=outcomes, funded_starts=len(funded), events=dict(counts),
                starts={e: len(v) for e,v in starts.items()}, sign_starts=sorted(sign_starts),
                distinct_named_histories=len(logkeys), distinct_named_read_stages=len(read_hashes),
                distinct_named_sign_stages=len(sign_hashes), distinct_named_saved_stages=len(saved_hashes),
                first_sign_on_registered_read=earliest, sign_stages_by_round=sign_rounds,
                maxima_through_sign=maximums, sign_bearing_blocks_on_sign_stages=signs_per_block,
                round12_sign_counts=end_sign_counts, by_round=by_round)


def key(r):
    return (r['mode'], r['start'], r['history'])


def pilot_comparison(pilots, original):
    bykey = {key(r): r for r in original}
    counts = collections.Counter()
    for p in pilots:
        counts['pilot_jobs'] += 1
        for s in p.get('rounds', []):
            if 'triples' in s:
                counts['pilot_reads'] += 1
                counts.update(events(s))
        q = bykey.get(key(p))
        if not q or 'rounds' not in q:
            continue
        counts['same_record_key'] += 1
        common = min(len(p['rounds']), len(q['rounds']))
        if common and all(p['rounds'][j]['stage hash'] == q['rounds'][j]['stage hash'] for j in range(common)):
            counts['same_all_common_growth_hashes'] += 1
            for a,b in zip(p['rounds'], q['rounds']):
                if 'triples' in a and 'triples' in b:
                    counts['same_read_at_freeze'] += 1
                    counts.update('overlap_' + e for e in events(a))
    return dict(counts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--limit-per-file', type=int)
    ap.add_argument('--output', type=Path)
    args = ap.parse_args()
    t0 = time.monotonic()
    sample = sorted(random.Random(20261202).sample(range(len(STARTS)), 1000))
    result = dict(census_size=len(STARTS), seeded_sample_matches=sample==PANEL, arms={}, gzip_trailers={})
    records = []
    arms = {}
    for arm in ('W1','ROUTES','DEV'):
        group = []
        for path in sorted((OUT/'run').glob(arm+'_*.jsonl.gz')):
            rs, status = archive(path, args.limit_per_file)
            group.extend(rs)
            result['gzip_trailers'][path.name] = status
        records.extend(group)
        arms[arm] = group
        result['arms'][arm] = summary(group)
    if len({key(r) for r in records}) != len(records):
        raise ValueError('duplicate job key')
    dev = arms['DEV']
    true_dev = [r for r in dev if r['deviation'] is not None]
    result['actual_departures'] = summary(true_dev)
    result['included_newest_controls'] = summary([r for r in dev if r['deviation'] is None])
    newest, _ = archive(OUT/'check_newest.jsonl.gz')
    byid = {r['start']:r for r in newest}
    all_jobs = []
    by_start = {}
    for start in SIGN_STARTS:
        kxs = [(j,x) for j,(k,ch,*_) in enumerate(byid[start]['takes']) for x in range(k) if x != ch]
        js = [(start,h,d) for h,d in enumerate([None]+kxs)]
        all_jobs.extend(js)
        local = [r for r in dev if r['start']==start]
        by_start[start] = dict(scheduled_departures=len(kxs), scheduled_including_control=len(js),
                               saved=len(local),timed_out=sum('rounds' not in r for r in local),
                               read_at_12=sum(any(s['round']==12 and 'triples' in s for s in r.get('rounds',[])) for r in local),
                               selected_history_max=max((r['history'] for r in local),default=None))
    result['per_departure_start'] = by_start
    order = {(i,h):(n,d) for n,(i,h,d) in enumerate(all_jobs)}
    done=set()
    for r in dev:
        n,d=order[r['start'],r['history']]
        assert d == (tuple(r['deviation']) if r['deviation'] is not None else None)
        done.add(n)
    first_missing = next((i for i in range(len(all_jobs)) if i not in done),len(all_jobs))
    result['departure_order'] = dict(scheduled=len(all_jobs), true_departures=len(all_jobs)-len(SIGN_STARTS),
        global_prefix_jobs=first_missing, rows_after_first_gap=sum(n>first_missing for n in done),
        highest_zero_based_position=max(done), not_saved=len(all_jobs)-len(done),
        jobs_below_highest_missing=max(done)+1-len(done),
        per_shard_is_prefix=all(sorted(n for n in done if n%16==s)==list(range(s,s+16*sum(n%16==s for n in done),16)) for s in range(16)))
    result['pilots']={}
    for arm,file in [('W1','pilot_W1'),('ROUTES','pilot_R'),('DEV','pilot_dev'),('NEWEST','check_newest')]:
        ps,_=archive(OUT/(file+'.jsonl.gz'))
        result['pilots'][arm]=pilot_comparison(ps,records)
        result['pilots'][arm]['pilot_rounds']=sorted({s['round'] for r in ps for s in r['rounds'] if 'triples' in s})
    p,q = (set(result['arms'][m]['sign_starts']) for m in ('W1','ROUTES'))
    result['weighted_sign_starts'] = dict(union=sorted(p|q),intersection=sorted(p&q),
                                          newest_also=sorted((p|q)&set(SIGN_STARTS)))
    for arm in ('W1','ROUTES'):
        hist=collections.defaultdict(set)
        for r in arms[arm]:
            hist[r['start']].add(tuple(t[1] for t in r['takes']))
        result['arms'][arm]['different_take_logs_per_start'] = collections.Counter(map(len,hist.values()))
    result['seconds']=round(time.monotonic()-t0,3)
    if args.output:
        args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    else:
        print(json.dumps({k:v['coverage'] for k,v in result['arms'].items()}),result['seconds'])

if __name__=='__main__':
    main()
