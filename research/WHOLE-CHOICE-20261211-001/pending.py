"""Extra check after the repeated replay. Allow a separate claim at initialization."""
from pathlib import Path
from random import Random
from runpy import run_path

test = run_path(str(Path(__file__).resolve().parent / 'repeat/check.py'))
base = test['BASE']


def check(core):
    trace = base.Trace(cyclic=core == 5).line(6)
    h = ('H', 4, 0)
    prefix = sorted((k for k in trace.raw if max(k) < trace.name(h)), key=max)
    offers = test['decode_roles'](prefix, core).pairs
    lists = [test['earlier'](trace, i) for i in (2, 4)]
    trials = 0
    private = 100001
    assert private not in set().union(*prefix)
    for proposal in offers:
        if trace.a in proposal:  # A finish uses the common name.
            continue
        rows = prefix + [(*proposal, private), trace.birth[h].knots[1]]
        assert frozenset(rows[-1][:2]) in test['decode_roles'](rows[:-1], core).pairs
        Random(481).shuffle(rows)
        common, thirds, finishing, makers, pending = base.raw_makers(rows)
        assert private in pending
        missing = base.prior_missing_words(rows, lists)
        a, heads, initial, older = base.recover_requirements(
            lists, missing, common, thirds, finishing, makers)
        roots = {initial, *older}
        test['verify_initial'](a, roots, heads, test['decode_roles'](rows, core))
        assert test['decide'](rows, a, roots)['offer'] is None
        trials += 1
    return trials


if __name__ == '__main__':
    for start in (5, 6):
        print('Start', start, 'pending claims checked', check(start))
