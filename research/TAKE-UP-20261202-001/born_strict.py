"""born_strict.py: can the taking-up rule grow the strict form of two layers if only its born laws must be needed?
TAKE-UP-20261202-001.

Under the taking-up rule a taken-up law is needed for nothing (proof.md, Theorem 1), so "every law needed" fails at
every uptake.  A weaker reading for this rule asks it of the born laws only: the born set B binds every crossing triple
and the top, and deleting any one born law frees the top.  Since the allowed states are B's own, that is a property of
B as a set of laws.  PAIR-TOWER's referee (`referee-R1/spare_fixed.py`, `exact_search` with the top and all seven
crossings) excluded every such subset of the 49-law stage that is connected by shared pairs.  A born set need not be
connected by its own pairs (a birth may share its pair with a taken-up knot), so this reruns the same exact search
with the connectivity cuts removed (`pair_components` returns one part).  If it still excludes every subset, no born
set of the taking-up rule meets the reading either.  If it finds one, its growth under the taking-up rule is tested.
Usage: born_strict.py LIMIT"""
import sys, json, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
REF = ROOT / 'research/PAIR-TOWER-20261202-001/referee-R1'
sys.path.insert(0, str(REF))
_argv = sys.argv[:]
import spare_audit
import spare_fixed
sys.argv = _argv


def one_part(keep):
    return [tuple(keep)]


if __name__ == '__main__':
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    t0 = time.time()
    reader = spare_audit.Reading()
    spare_audit.reading_control(reader)
    with_cuts = spare_fixed.exact_search(reader, (spare_audit.TOP, *spare_audit.CROSSING), limit)
    spare_fixed.pair_components = one_part
    without = spare_fixed.exact_search(reader, (spare_audit.TOP, *spare_audit.CROSSING), limit)
    out = {'with connectivity cuts (the referee\'s search, rerun)': {'status': with_cuts['status'],
                                                                      'candidates': len(with_cuts['candidates'])},
           'without connectivity cuts': {'status': without['status'], 'candidates': len(without['candidates']),
                                         'last candidate': without['candidates'][-1] if without['candidates'] else None},
           'seconds': round(time.time() - t0, 1)}
    print(json.dumps(out, indent=1))
    json.dump(out, open(HERE / 'out/born_strict.json', 'w'), indent=1)
