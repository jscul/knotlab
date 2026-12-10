"""Referee's 24-name ladders (own ladder code, archived gate, about 2.5x the authors' sampling) against the records."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(H)
mine = [json.load(open(f'{H}/runs/bank_24_{s}.json')) for s in (1, 2)]
theirs = [json.load(open(f'{A}/runs/files/ladder_24_{s}.json')) for s in (1, 2, 3)]
for m in (14, 26, 38, 50, 56, 62, 68, 74, 80, 86, 92, 98, 104):
    print(m, 'referee', [round(d['logN'].get(str(m), float('nan')), 1) for d in mine],
          'authors', [round(d['logN'].get(str(m), float('nan')), 1) for d in theirs],
          'a ref', [round(d['a'].get(str(m), float('nan')), 3) for d in mine],
          'swap acc', [round(d['shape'].get(str(m), {}).get('swap_accept', float('nan')), 3) for d in mine])
print('family referee', [round(d['log2_family'], 2) for d in mine], 'peak', [d['peak_m'] for d in mine],
      'authors', [round(d['log2_family'], 2) for d in theirs], 'peak', [d['peak_m'] for d in theirs])
