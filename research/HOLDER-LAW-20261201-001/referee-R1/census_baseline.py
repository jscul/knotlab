"""Check the initial stage of every census start with the independent strict reader."""
import argparse
from collections import Counter
import json
from pathlib import Path
from time import perf_counter

from growth_replay import CENSUS, independent, load_sample
from strict_recount import inspect_stage

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pilot',action='store_true')
    args = parser.parse_args()
    started = perf_counter()
    sample = load_sample()
    catalogue = json.loads(CENSUS.read_text())
    results = {'all census starts':Counter(), 'thousand-start sample':Counter()}
    for i in range(0,len(catalogue),100 if args.pilot else 1):
        s = independent.supports_of(catalogue[i]); result = inspect_stage(s,len(s))
        for key in ('all census starts', 'thousand-start sample') if i in sample else ('all census starts',):
            counts=results[key]
            counts['starts']+=1
            counts['admitting any three disjoint strict blocks']+=int(result['eligible'])
            counts['strict rosters excluding an equal word']+=result['zero_excluding']
    out={'initial stages only':results,'seconds':round(perf_counter()-started,3)}
    print(out)
    if not args.pilot:
        (HERE/'baseline_counts.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
