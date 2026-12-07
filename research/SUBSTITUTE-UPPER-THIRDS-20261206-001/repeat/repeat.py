"""Close the same two paid parents a second time on the 47-original source.

After the ten archived births, the first join N(49,53,52) makes the pair (49,52) of the two
parent outputs held. Write a third g on (49,52), either a fresh g first introduced on (49,53)
(the advisor's proposal) or any present name legal there, and grade it with the unchanged
paid pipeline of the four-write family: exact signed table on the parent's axes with g in place
of 53, standalone first joins, lower-knot and parent-mark omissions at a common complete
original, the four-to-three test on the two outputs, source-only reimposition, the native
whole-stage replay and the matched true/fresh comparisons.
Run from the repository root: .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/repeat/repeat.py
"""
from dataclasses import replace
from pathlib import Path
from time import perf_counter
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'extensions'))
from relay import old, R, stored  # noqa: E402


def grade(source, extra, g):
    t0 = perf_counter()
    n, base, leaf = source.n, source.base, source.leaves[0]
    assert leaf.axes[-1] == 53 and leaf.mark == 10
    tape = leaf.moves + extra
    axes = leaf.axes[:-1] + (g,)
    branch = replace(leaf, moves=tape, output=g, axes=axes, mark=len(tape))
    meta = {'g': g, 'tape': tape, 'axes': axes, 'losses': branch.losses}

    def done(status, **kw):
        return meta | kw | {'status': status, 'elapsed': round(perf_counter() - t0, 4)}
    if g in leaf.axes[:-1] or g in (49, 52):
        return done('g_on_axes')
    raw = R.parent_raw(n, base, branch)
    if not raw['passes']:
        return done(raw['stage'], raw=raw)
    t = raw['table']
    if not (t['before_full'] and t['after_count'] == (1 << len(axes)) - 2 and t['newly_excluded_exactly_signed_pair']):
        return done('other_words_lost', raw=raw)
    before, after = base + old.menus.laws(tape[:-1]), base + old.menus.laws(tape)
    independent = []
    for i, word in enumerate(branch.losses):
        pins = {4: int(word[axes.index(4)])}
        independent.append(R.four_to_three(n, before, after, (49, 52), g, int(word[-1]), pins))
    if not all(x['passes'] and x['complete_original'] != raw['signs'][i]['original'] for i, x in enumerate(independent)):
        return done('distinct_four_to_three', raw=raw, independent=independent)
    for row in raw['signs']:
        pins = R.units(axes, row['word'])
        for label, (cut, birth) in raw['interventions'].items():
            erased = R.literal_stage(base, tape, cut, birth)
            own = [(sc, loss) for start, stop, sc, loss, cuts in branch.leaf_checks if cut in cuts or birth == stop]
            if own:
                sc, loss = own[0]
                with R.Exact(erased, R.reimpose(sc, loss)) as bound:
                    if bound.model(pins):
                        return done('source_only_reimposition', raw=raw, cut=label)
    observer = old.EarlierWords()
    with old.exact_only(observer):
        native = old.faithful.NativeReplay(base)
        actual = native.replay(tape)
        if not actual['passes']:
            return done('native', raw=raw, first=actual['first_refusal'])
        out = old.matched_width.paid_controls(native, n, base, tape, axes, raw['signs'], raw['interventions'])
    if not out['passes']:
        return done('paid_' + out['stage'], raw=raw, first=out.get('failed_role'))
    return done('paid', raw=raw, independent=independent, paid=out, actual_receipt=actual)


def main():
    source = old.sources()[47]
    rows = []
    fresh = 54
    first = grade(source, (((49, 53), fresh, True), ((49, 52), fresh, False)), fresh)
    stored(HERE / 'fresh_g54.json.gz', first)
    rows.append({'third': fresh, 'kind': 'fresh on (49,53) then old on (49,52)', 'status': first['status'],
                 'elapsed': first['elapsed'], 'arms': first.get('paid', {}).get('decoded_comparisons')})
    print(rows[-1], flush=True)
    for g in range(54):
        if g in (49, 52):
            continue
        res = grade(source, (((49, 52), g, False),), g)
        rows.append({'third': g, 'kind': 'present name on (49,52)', 'status': res['status'],
                     'elapsed': res['elapsed'], 'arms': res.get('paid', {}).get('decoded_comparisons')})
        if res['status'] == 'paid':
            stored(HERE / f'old_g{g}.json.gz', res)
    (HERE / 'ledger.json').write_text(json.dumps(rows, indent=1) + '\n')
    from collections import Counter
    print(Counter(r['status'] for r in rows[1:]))


if __name__ == '__main__':
    main()
