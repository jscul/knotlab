"""Referee R1, item 4: per-write counts for comparing the one-law arms with the stopped-lower arms of the spare-bits
study, and Fisher tests. JSON only (nothing of the authors' imported); scipy for the tests.
Run from the repository root:
  .venv/bin/python -B research/ONE-LAW-CHANCE-20261208-001/referee-R1/r1_compare.py
"""
from collections import defaultdict
from pathlib import Path
import glob, json
from scipy.stats import fisher_exact, binom

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
SB = ROOT / 'research/SPARE-BITS-20261208-001'
PAST_FULL = {'table', 'causes', 'parents', 'four_three', None}


def arm_counts(folder, pattern, split):
    out = defaultdict(lambda: defaultdict(int))
    for c in sorted(glob.glob(str(folder / 'census' / pattern))):
        name = Path(c).stem
        arm = split(name)
        cen = json.loads(Path(c).read_text())
        tape = json.loads((ROOT / cen['tape']).read_text())
        V = tape['lower']
        read = cen['windows'][-1]['births'] if cen['windows'] else 0
        acc = tape['accepted'][:read]
        o = out[arm]
        o['tapes'] += 1
        o['births_read'] += read
        o['old_writes'] += sum(1 for k, kind in acc if kind == 'old')
        o['old_three_upper'] += sum(1 for k, kind in acc if kind == 'old' and min(k) >= V)
        o['old_wholly_lower'] += sum(1 for k, kind in acc if kind == 'old' and max(k) < V)
        o['lower_knots'] += len(tape.get('base') or [])
        rows = json.loads((folder / 'rows' / (name + '.json')).read_text())['rows']
        o['nominal_two'] += len(rows)
        o['past_full'] += sum(1 for r in rows if r['first_failing'] in PAST_FULL)
        o['paid'] += sum(1 for r in rows if r['first_failing'] is None)
        o['tapes_paid'] += int(any(r['first_failing'] is None for r in rows))
        o['reader_depth_two'] += sum(1 for r in cen['closings'] if r['depth'] >= 2)
    return {k: dict(v) for k, v in out.items()}


def main():
    one = arm_counts(STUDY, '*.json', lambda n: n.rsplit('_', 1)[0])
    sb = arm_counts(SB, '*.json', lambda n: n.rsplit('_', 1)[0])
    tests = {}
    for a in ('l94_openc05', 'l139_openc05'):
        k = sb[a]['tapes_paid']
        for tag, x in (('ladder_0', 0), ('with_reader_join_1', 1)):
            tab = [[x, 16 - x], [k, sb[a]['tapes'] - k]]
            tests[f'A_c0.5 {tag} vs {a}'] = {'table': tab, 'p_one_sided_less': fisher_exact(tab, alternative='less')[1]}
    pooled = sb['l94_openc05']['tapes_paid'] + sb['l139_openc05']['tapes_paid']
    for tag, x in (('ladder_0', 0), ('with_reader_join_1', 1)):
        tab = [[x, 16 - x], [pooled, 64 - pooled]]
        tests[f'A_c0.5 {tag} vs pooled stopped 1/2'] = {'table': tab, 'p_one_sided_less': fisher_exact(tab, alternative='less')[1]}
    # rows past the full rung: one-law 1/2 against the stopped 1/2 arms (rows with a pairing)
    for a in ('l94_openc05', 'l139_openc05'):
        o = one['A_c0.5']
        tab = [[o['past_full'], o['nominal_two'] - o['past_full']], [sb[a]['past_full'], sb[a]['nominal_two'] - sb[a]['past_full']]]
        tests[f'rows past full: A_c0.5 vs {a}'] = {'table': tab, 'p_one_sided_less': fisher_exact(tab, alternative='less')[1]}
    # power of the frozen rule (>= 2 of 16) if a history joined at the stopped arms' per-tape rate
    power = {f'p={p:.4f}': 1 - binom.cdf(1, 16, p) for p in (3 / 32, 4 / 32, 6 / 32, 12 / 64)}
    res = {'one_law': one, 'spare_bits': sb, 'tests': tests, 'power_2_of_16': power,
           'fisher_frozen_rule_if_reader_join_counted': fisher_exact([[1, 15], [0, 16]], alternative='greater')[1]}
    (HERE / 'r1_compare.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
