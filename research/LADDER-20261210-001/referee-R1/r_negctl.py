"""Referee R1: negative control for the SAT pipeline: the media with every kind linked directly (no middle blocks),
so no sign exists; SAT may then forbid more than the closure.  Usage: r_negctl.py W"""
import json, sys, copy
import rmed, r_sat
W = int(sys.argv[1]); out = {}
for name in ('rung2', 'rung3', 'control'):
    med = copy.deepcopy(rmed.MEDIA[name]); med['middle'] = []
    rmed.MEDIA[name + '_direct'] = med
    r = r_sat.main(name + '_direct', W)
    out[name + '_direct'] = {k: r[k] for k in ('signed', 'stream', 'middle', 'inner', 'seconds')}
    print(name, json.dumps(out[name + '_direct']))
json.dump(out, open(f'out/negctl_{W}.json', 'w'), indent=1)
