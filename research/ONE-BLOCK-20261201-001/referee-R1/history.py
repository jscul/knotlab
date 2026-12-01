"""Prior record search, attribution, dated scope and the two recorded screens."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = HERE.parents[2]
CLOSE = '3f58f065ba'
QUERIES = (
    'crossing bound triples sharing exactly one block',
    'strict block majority free readings parity covering two layers',
    'newest meeting rule outside parent shared distinctions chain of births',
    'keeping loose distinctions changed release hold crossing',
    'two coupled offshoot chains two exchanges newest paired births',
)
RELATED = (
    ('OUTSIDE-TAKE-20261201-001', 'Six-round growth under five forms. The referee supplied the six-round absence, sign necessity, changed-release witness and two-copy control.'),
    ('TWO-STACK-20261130-001', 'Built stages gave the crossing construction, and its referee distinguished the within-block reading.'),
    ('HOLDER-LAW-20261201-001', 'A weaker shared-block flag gave seven pairs on small controls. Their other blocks overlapped.'),
    ('PARTS-MEET-AGAIN-20261124-001', 'Supplied the growth rule.'),
)


def record(pilot):
    start = perf_counter()
    searches = {}
    queries = QUERIES[:1] if pilot else QUERIES
    for query in queries:
        args = [sys.executable, '-B', 'scripts/track.py', 'objects', query, '--until', '2026-12-01',
                '--exclude', STUDY.name, '--limit', '10', '--json']
        out = json.loads(subprocess.check_output(args, cwd=ROOT))
        searches[query] = [dict(id=r['id'], record=r['record'], score=round(r['score'],3)) for r in out['index']]
    source_inventory = {}
    for name in ('README.md','decision.md','gen_stages.py','reader.py','first_layer_search.cpp','screen_later.py',
                 'screen_seeded.py','seeded_controls.py','chain_sign.py','pairs_anatomy.py','hold_witness.py','shared_holders.py'):
        path = STUDY / name
        blob = subprocess.check_output(['git','show',f'{CLOSE}:{path.relative_to(ROOT)}'],cwd=ROOT)
        source_inventory[name] = hashlib.sha256(blob).hexdigest()
    read_dir=STUDY/'out'
    with gzip.open(read_dir/'later_stages.jsonl.gz','rt') as stream:
        records = [json.loads(line) for line in stream]
    sizes = {(r['form'],r['start'],r['round']):len(set().union(*r['stage'])) for r in records}
    tabs = defaultdict(Counter)
    seen = set()
    for f in sorted((read_dir/'later').glob('read_*.jsonl.gz')):
        with gzip.open(f,'rt') as stream:
            for line in stream:
                d = json.loads(line)
                ident = d['form'],d['start'],d['round']
                if sizes[ident]>63 or ident in seen:
                    raise ValueError(ident)
                seen.add(ident)
                stats = tabs[f'{ident[0]} round {ident[2]}']
                stats['read'] += 1
                stats['two or more triples'] += len(d['hits'])>=2
                stats['at least four triples and 27 distinctions'] += len(d['hits'])>=4 and sizes[ident]>=27
                stats['unordered pairs of triples'] += len(d['hits'])*(len(d['hits'])-1)//2
                stats['pairs sharing exactly one whole block'] += d['pairs_sharing_one_block']
                stats['sign stages'] += d['sign_pairs']>0
                stats['sign pairs'] += d['sign_pairs']
    assert {k for k,v in sizes.items() if v<=63}==seen
    screens = {}
    for name in ('screen_later','screen_seeded'):
        rows=json.loads((read_dir/(name+'.json')).read_text())
        data={}
        for form in sorted({r['key'][0] for r in rows}):
            rr=[r for r in rows if r['key'][0]==form]
            data[form]=dict(stages=len(rr), finished=sum(r['finished'] for r in rr),
                            covering=sum(r['covering'] for r in rr), four_law_class=sum(r['Pasch'] for r in rr),
                            exact_checks=sum(len(r.get('checks',[])) for r in rr),
                            most_if_seeded=dict(Counter(r['most compatible triples'] for r in rr if 'most compatible triples' in r)))
        screens[name]=data
    return dict(closed_snapshot=CLOSE, source_sha256_at_close=source_inventory, queries=searches,
                cited_records=dict(RELATED), published_narrow_coverage=tabs, recorded_screens=screens,
                seconds=round(perf_counter()-start,3))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    opt=p.parse_args()
    result=record(opt.pilot)
    (HERE/('history_pilot.json' if opt.pilot else 'history.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(result['seconds'])
