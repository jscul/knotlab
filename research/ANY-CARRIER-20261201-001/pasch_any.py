"""pasch_any.py: the four-triple middle layer (the minimum binding, one class) with ANY direct covers of its triples
(any sets of raw crossing laws binding each triple: four-, five-, six-law and larger covers alike), carrier and growth
roles solved together (carriers.py, out mode, FLOOR0, any start), with an hour's limit."""
import sys, json, time
import carriers
T = carriers.triples()
four = {T.index(t) for t in [(0, 3, 6), (0, 4, 7), (1, 3, 7), (1, 4, 6)]}
res = carriers.solve('out', 'FLOOR0', census=False, seconds=int(sys.argv[1]) if len(sys.argv) > 1 else 3600, fix_triples=four)
print(json.dumps({k: v for k, v in res.items() if k not in ('roles', 'outside')}), flush=True)
json.dump(res, open('out/pasch_any.json', 'w'), indent=1)
