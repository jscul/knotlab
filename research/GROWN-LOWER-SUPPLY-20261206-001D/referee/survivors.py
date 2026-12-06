"""Original-only necessary projection after retaining every qualifying older A closing."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import gzip
import json
from pathlib import Path

from pysat.solvers import Glucose4
from verify_physical import HERE, ROOT, cnf, decoded, literals, read, verify

ARCH=ROOT/'artifacts/GROWN-LOWER-SUPPLY-20261206-001D/GROWN-LOWER-SUPPLY-20261206-001D-E001_older_words'
HISTORIES=('0-51','2-51','2-thinned','0-thinned')


def inventory():
    for history in HISTORIES:
        summary, digest=read(ARCH/f'sample_distance_stream-{history}-at-8000000.json.gz')
        origin=summary['base_source']
        assert sha256(Path(origin['path']).read_bytes()).hexdigest()==origin['sha256']
        ids=origin['physical_name_for_original_index']
        rows=[tuple(ids[n] for n in k) for k in summary['base']]
        assert sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()==origin['physical_roster_sha256']
        receipts=summary['survivor_receipts']
        yield history,summary,digest,ids,rows,receipts


def old_word(p):
    if p['kind']!='A': return None
    return tuple(sorted([*map(tuple,p['pins']), (p['replaced_raw'],1)]))


def forbid(word):
    lits=literals(word)
    return [[-v for v in lits],lits]


def original_post(rows, axes, words):
    """Check all E words that can match an A restricted word; all others lift automatically."""
    axi=set(axes)
    projected=set()
    for w in words:
        for sign in (0,1):
            pin={n:v^sign for n,v in w if n in axi}
            rest=sorted(axi-set(pin))
            for supplement in product((0,1),repeat=len(rest)):
                wanted=pin|dict(zip(rest,supplement,strict=True))
                candidate=tuple(wanted[v] for v in axes)
                if candidate[0]==0:
                    projected.add(candidate)
    with Glucose4(bootstrap_with=cnf(rows,None)+[clause for w in words for clause in forbid(w)]) as board:
        missing=[]
        for bits in sorted(projected):
            if not board.solve(assumptions=literals(zip(axes,bits,strict=True))):
                missing.append(''.join(map(str,bits)))
    return {'width':len(axes),'tested_up_to_complement':len(projected),'blocked_words':2*len(missing),
            'first_missing':missing[0] if missing else None}


def necessary_exclusion(p,q):
    return tuple(sorted(w for w in (old_word(p), old_word(q)) if w is not None))


def run():
    outcomes={}
    for history,summary,summary_sha,ids,rows,receipts in inventory():
        p_cache={}
        earliest=None
        grouped={}
        tally=Counter()
        physical=[]
        for entry in receipts:
            path=Path(entry['path'])
            raw,sha=read(path)
            assert sha==entry['sha256']
            case,=raw['passing_candidates']
            parents=decoded({'source_receipt':raw['base_source']},case)
            fixed=tuple(sorted(set(tuple(p) for par in parents for p in par['pins'])))
            axes=tuple(n for n,_ in fixed)
            old=necessary_exclusion(*parents)
            key=axes,old
            if key not in grouped:
                grouped[key]=original_post(rows,axes,old)
            verdict=grouped[key]
            if earliest is None:
                literal=verify(rows,*parents,p_cache)
                row=next(d for d in summary['signed_draws'] if d['variant_indices']==case['physical_variant_indices'])
                assert literal['distances']==row['profile'] and literal['distances_without_shared']==row['profile_avoiding_shared_name']
                assert p_cache[axes]['original_words_allowed']==p_cache[axes]['full_size']==raw['original_projection']['original_words_verified_independently']
                earliest={'path':path.name,'sha':sha,'draw':row['draw'],'family':case['family'],'F':fixed,'old_A_words':old,
                          'older_A_projection':verdict,'literal_original_projection':p_cache[axes],
                          'all_steps_and_true_signed_lower_returns':literal,'survives_old_A_on_F':case['A_old_context_both_signs_live']}
            particular='already blocks F' if not case['A_old_context_both_signs_live'] else 'F lives'
            key=(case['family'],particular,'some E lost' if verdict['blocked_words'] else 'E full')
            tally[key]+=1
            physical.append([path.name,case['family'],particular,verdict['blocked_words'],verdict['first_missing']])
        outcomes[history]={'source_summary_sha':summary_sha,'summary_draws':summary['raw_nominal_draws'],'distinct_receipts':len(receipts),
                           'distinct_joint_A_projections':len(grouped),'summary_by_physical_receipt':[[*k,v] for k,v in sorted(tally.items())],
                           'earliest':earliest,'per_receipt':physical}
        print(history,len(receipts),outcomes[history]['summary_by_physical_receipt'],flush=True)
    return outcomes


if __name__=='__main__':
    out=run()
    raw=gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0)
    (HERE/'survivor_projection.json.gz').write_bytes(raw)
    print(sha256(raw).hexdigest())
