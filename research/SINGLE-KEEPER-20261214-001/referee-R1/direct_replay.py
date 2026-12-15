"""Independent direct conjoin-and-forget check of the two named large events."""
import argparse
import json
import sys

from tapes import HERE
from small_factored_literal import replay_factored

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('seed', type=int, choices=(80,81))
    ap.add_argument('--prefix', type=int)
    args = ap.parse_args()
    sys.setrecursionlimit(25000)
    data = json.loads((HERE / f'tape_{args.seed}.json').read_bytes())
    event = {'birth':data['birth'], 'ordered_pairs':data['pairs']}
    scenarios = ([('full80',[]),('pair80',[738,836]),('single738',[738]),('single836',[836])]
                 if args.seed == 80 else
                 [('full81',[]),('nine81',[333,395,461,462,508,718,926,977,1019])])
    snapshots = {min(s):None for _,s in scenarios if s}
    rows = []
    for key, omitted in scenarios[:1] if args.prefix else scenarios:
        literal = json.loads((HERE / f'literal_{key}.json').read_bytes())
        queries = []
        for i,p in enumerate(data['losses'],1):
            assert list(p) == literal['before']['queries'][i]['pair'] == literal['after']['queries'][i]['pair']
            queries.append({'pair':p,'before_present':True,'after_present':True,
                            'before_meets':literal['before']['queries'][i]['meets'],
                            'after_meets':literal['after']['queries'][i]['meets']})
        rows.append(replay_factored(event, omitted, queries, args.prefix, snapshots=snapshots))
        print(key,rows[-1]['checked_payments'],rows[-1]['seconds'],flush=True)
        if not args.prefix:
            (HERE / f'direct_{key}.json').write_text(json.dumps(rows[-1],indent=1)+'\n')

if __name__ == '__main__':
    main()
