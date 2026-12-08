"""The stock census's job list, one line per (history, read, window): HISTORY READ LO OUT. Run from the repository root:
  .venv/bin/python -B research/FOLLOW-FOUR-20261208-001/jobs.py > research/FOLLOW-FOUR-20261208-001/jobs.txt
Law A at 9/10: the eight stored histories. The walk law at 9/10: the first eight stored histories by seed that did not
stall (the stall fills the four triples on the first four names). Reads at names 200, 400 and 600; windows are the
cohorts of 100 names below the read. Every job runs wide (tied pairs over every name below the read) with 64 samples.
"""
OUT = 'research/FOLLOW-FOUR-20261208-001/out'
H = [(f'A_s{s}', f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{s}_b3000.json.gz') for s in (0, 2, 6, 8, 9, 10, 15, 16)]
H += [(f'W_s{s}', f'research/SELF-LAYER-LAW-20261208-001/histories/W0.5_c0.9_s{s}_b1600.json.gz') for s in (1, 3, 4, 6, 7, 8, 9, 10)]
for name, path in H:
    for read in (200, 400, 600):
        for lo in range(0, read, 100):
            print(f'{path} {read} {lo} {OUT}/{name}_r{read}_w{lo}.json --wide --samples 64')
