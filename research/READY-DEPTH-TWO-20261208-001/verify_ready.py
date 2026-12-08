"""Recheck every ready write the probe found, independently, and ask the reader about it.

For one tape, read every checkpoint case file in probes/ with ready writes. At each such checkpoint rebuild the stage with
a second solver (Glucose; every lower and upper knot behind its own selector; no code shared with `probe.Oracle`) and
recheck each ready write: the word is allowed before and absent after, prime after, its panel full before and losing
exactly the word and its complement after, and each listed cause, omitted alone, returns the word. Then the advisor's
checks on separate growth:
  closing knots: omitting a part's own closing knot lets its output take the other value while the other output holds;
  upper ancestry: the upper knots whose omission alone frees each output under its own reading (before the write) are
    found for both parts, and the two sets must not meet.
Finally run the frozen reader along the tape to the checkpoint and `probe` each ready write.
Run from the repository root: .venv/bin/python -B research/READY-DEPTH-TWO-20261208-001/verify_ready.py --law A --seed 6 --W 100
"""
from argparse import ArgumentParser
from pathlib import Path
import gzip
import json
import sys

from pysat.solvers import Glucose4

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / 'research/ONE-HISTORY-DEPTH-20261207-001'
sys.path.insert(0, str(OLD / 'reader'))
sys.path.insert(0, str(OLD / 'histories'))
from growing import Growing  # noqa: E402
from prefix import reading, tape  # noqa: E402

LOWSEL, UPSEL, WSEL = 3_000_000, 4_000_000, 5_000_000


class Stage:
    def __init__(self, lower, upper, write):
        self.s = Glucose4()
        self.on = []
        for base, knots in ((LOWSEL, lower), (UPSEL, upper)):
            for i, (a, b, c) in enumerate(knots):
                g = base + i
                self.s.add_clause([a + 1, b + 1, c + 1, -g])
                self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -g])
                self.on.append(g)
        a, b, c = write
        self.s.add_clause([a + 1, b + 1, c + 1, -WSEL])
        self.s.add_clause([-(a + 1), -(b + 1), -(c + 1), -WSEL])

    def sat(self, lits, after, drop=None):
        assume = [g for g in self.on if g != drop] + [WSEL if after else -WSEL]
        return self.s.solve(assumptions=assume + list(lits))


def lit(v, b):
    return (v + 1) if b else -(v + 1)


def recheck(lower, upper, rec, P, Q):
    word, s = rec['word'], rec['sign']
    st = Stage(lower, upper, rec['write'])
    out = {'allowed_before': st.sat(word, False), 'absent_after': not st.sat(word, True)}
    out['prime'] = all(st.sat(word[:i] + word[i + 1:], True) for i in range(len(word)))
    axes = [abs(x) - 1 for x in word]
    target = tuple(x > 0 for x in word)
    comp = tuple(not x for x in target)
    full, exact = True, True
    for m in range(1 << len(axes)):
        bits = tuple(bool((m >> i) & 1) for i in range(len(axes)))
        lits = [lit(v, b) for v, b in zip(axes, bits)]
        full &= st.sat(lits, False)
        exact &= st.sat(lits, True) != (bits in (target, comp))
    out['panel_full_before'], out['exactly_the_pair_lost'] = full, exact
    out['causes_return_the_word'] = all(st.sat(word, True, drop=LOWSEL + k) for k in rec['cp'] + rec['cq'])
    oP, oQ = P['free'], Q['free']
    crossing = {}
    for name, part, own, other in (('P', P, oP, oQ), ('Q', Q, oQ, oP)):
        k = UPSEL + part['after_prefix'] - 1
        crossing[name] = st.sat(word + [lit(own, 1 - s), lit(other, s)], True, drop=k)
    out['closing_knot_frees_own_output'] = crossing
    ancestry = {}
    for name, part, own in (('P', P, oP), ('Q', Q, oQ)):
        reading_ = [lit(o, int(b) if part['bit'] == s else 1 - int(b)) for o, b in zip(part['axes'][:-1], part['word'][:-1])]
        ancestry[name] = sorted(i for i in range(len(upper))
                                if st.sat(reading_ + [lit(own, 1 - s)], False, drop=UPSEL + i))
    out['upper_ancestry_sizes'] = {k: len(v) for k, v in ancestry.items()}
    out['upper_ancestry_shared'] = sorted(set(ancestry['P']) & set(ancestry['Q']))
    st.s.delete()
    return out


def main():
    p = ArgumentParser()
    p.add_argument('--law', default='A')
    p.add_argument('--seed', type=int, required=True)
    p.add_argument('--W', type=int, required=True)
    a = p.parse_args()
    start, births = tape(a.law, a.seed)
    r = reading(start, births, a.W)
    upper = [k for _, k in r['upper']]
    parts = json.loads(gzip.decompress((HERE / 'parts' / f'{a.law}_s{a.seed}_W{a.W}.json.gz').read_bytes()))
    by_birth = {e['after_prefix']: e for e in parts['closings']}
    cases = []
    for f in sorted((HERE / 'probes').glob(f'{a.law}_s{a.seed}_W{a.W}_cp*.json.gz')):
        d = json.loads(gzip.decompress(f.read_bytes()))
        if d['checkpoint_result']['ready']:
            cases.append(d['checkpoint_result'])
    reader = Growing(r['lower'], a.W)
    done, results = 0, []
    for cp in sorted(cases, key=lambda c: c['births']):
        while done < cp['births']:
            reader.write(upper[done], max(upper[done]) == reader.n)
            done += 1
        for rec in cp['ready']:
            P, Q = by_birth[rec['parts'][0]], by_birth[rec['parts'][1]]
            P = dict(P, bit=1 - int(P['word'][-1]))
            Q = dict(Q, bit=1 - int(Q['word'][-1]))
            got = reader.probe(tuple(sorted(rec['write'])))
            row = {'checkpoint': cp['births'], 'write': rec['write'], 'parts': rec['parts'],
                   'recheck': recheck(r['lower'], upper[:cp['births']], rec, P, Q),
                   'reader': {k: got.get(k) for k in ('credited', 'depth', 'nominal_depth', 'free', 'operands', 'fails')}}
            results.append(row)
            print(json.dumps(row, default=list), flush=True)
    path = HERE / 'verified' / f'{a.law}_s{a.seed}_W{a.W}.json'
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results, indent=1, default=list) + '\n')
    print('wrote', path.name, len(results))


if __name__ == '__main__':
    main()
