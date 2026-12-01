"""Count stages passing a necessary eligibility test for a strict reading that needs every law."""
import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import perf_counter
import json

from growth_replay import FORMS, iter_stages, load_sample, required_for_all_laws

HERE = Path(__file__).resolve().parent


def admissible(supports):
    ownership = Counter(d for s in supports for d in s)
    loose = required_for_all_laws(supports)
    if len(loose) > 9 or any(len(loose.intersection(s))>3 for s in supports):
        return False
    if len(ownership) < 9:
        return False
    pairs = {tuple(sorted(p)) for s in supports for p in combinations(s,2)}
    bits = {v:1<<v for v in ownership}
    forced = sum(bits[v] for v in loose)
    possible = []
    containing = {v:[] for v in loose}
    for x,y,z in combinations(sorted(ownership),3):
        if (x,y) in pairs or (x,z) in pairs or (y,z) in pairs:
            continue
        m = bits[x] | bits[y] | bits[z]
        possible.append(m)
        for v in (x,y,z):
            if v in containing:
                containing[v].append(m)
    @lru_cache(maxsize=None)
    def fill(taken, remaining):
        missing = forced & ~taken
        if missing.bit_count()>3*remaining:
            return False
        if remaining == 0:
            return True
        options = containing[(missing & -missing).bit_length()-1] if missing else possible
        return any(not (m & taken) and fill(taken|m,remaining-1) for m in options)
    return fill(0,3)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pilot',action='store_true')
    args = p.parse_args()
    sample = load_sample(); started=perf_counter()
    result = {}
    for f in FORMS:
        archived = {}
        for path in HERE.parent.joinpath('out').glob(f'{f}_*.jsonl'):
            for line in path.read_text().splitlines():
                r=json.loads(line)
                for s in r['rounds']:
                    archived[r['start'],s['round']] = ('time' if s.get('not read')=='time' else 'size' if s.get('not read') else 'read')
        counts = {}
        for i,start in list(sample.items())[:6 if args.pilot else None]:
            for t,supports in iter_stages(start,f):
                if not t:
                    continue
                status = archived.get((i,t),'cutoff')
                size = max(x for knot in supports for x in knot)+1
                outcome = admissible(supports)
                for key in ('all',status,'at most 21' if size<=21 else 'above 21'):
                    row=counts.setdefault(key,Counter());row['stages']+=1
                    row['three disjoint strict blocks including every mandatory distinction']+=int(outcome)
        result[f]=counts
    print(json.dumps({f:g['all'] for f,g in result.items()}))
    if not args.pilot:
        (HERE/'opportunity_counts.json').write_text(json.dumps({'scope':'Unsigned NAE, three strict blocks. If a final loose distinction is unread its sole law can always be repaired after deletion, since the other places are fixed. Any distinction with exactly two holders that share another distinction must also be read: if unread it can be set opposite the other distinction and repair both laws. This condition alone does not establish a hit. Repeated stages count once per form, start and round.','forms':result,'seconds':round(perf_counter()-started,3)},indent=2)+'\n')


if __name__=='__main__':
    main()
