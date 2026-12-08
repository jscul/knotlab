"""Referee R1, claim 3: the reader's two depth-two credits at the last close, rechecked with the referee's own
implementations of the archived tests (written after reading readout.py `four_to_three`, `transfer_fixed_original`,
`same_original` and regrade.py `independent`; nothing imported from them).

four-to-three (archived semantics, public pins empty): pin the credit's free name to the word's last letter; find one
complete original O at which the stage before the write allows all four value pairs of the two operands (one copy per
pair, grown names free per copy); pass if found and, at O with the pin, the stage after allows exactly the three pairs
other than (sign, sign).
sibling: one complete original at which the word holds before and the word with the free letter reversed holds after.
part cut at birth i: one complete original at which the word holds before and holds on the stage after with birth i
omitted.
panel: every word on the axes allowed before; after, exactly the word and its complement lost.
causes: omitting each cause knot (index into the stage after) alone, the word is allowed.
Credits read from the author's records as data. Writes results/depth2.json."""
from itertools import product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
sys.path.insert(0, str(HERE))
from rule import key  # noqa: E402
from legality import load, cut, births  # noqa: E402
from nae import sat, sat_z3, sat_model  # noqa: E402


def units(axes, word):
    return {x: int(c) for x, c in zip(axes, word)}


def four_to_three(N, before, after, ops, free, sign):
    words = list(product((0, 1), repeat=2))
    parts = [(before, {free: sign, ops[0]: u, ops[1]: v}) for u, v in words]
    r = sat_model(N, parts)
    if r is None:
        return {'passes': False, 'stage': 'no complete original with all four pairs before', 'z3_agrees':
                not sat_z3(N, parts)}
    C, model = r
    O = {x: int((x + 1) in model) for x in range(N)}
    pre = {f'{u}{v}': sat(N, [(before, {**O, free: sign, ops[0]: u, ops[1]: v})]) for u, v in words}
    post = {f'{u}{v}': sat(N, [(after, {**O, free: sign, ops[0]: u, ops[1]: v})]) for u, v in words}
    ok = all(pre.values()) and {w for w, s in post.items() if s} == {f'{u}{v}' for u, v in words} - {f'{sign}{sign}'}
    return {'passes': ok, 'pre': pre, 'post': post}


def main():
    targets = [(10, 200, (197, 85, 45, 83, 91, 125)), (15, 100, (83, 52, 34, 51, 41, 56))]
    out = []
    for seed, N, xs in targets:
        base = [key(k) for k in cut(load(seed), N)]
        seq = births(xs, N)
        author = json.loads((STUDY / f'plant_s{seed}_n{N}.json').read_text())
        ar = next(r for r in author['results'] if tuple(r['stretch']) == xs)
        assert [key(t) for t in ar['births']] == seq
        c8 = ar['credits'][7]
        assert c8['credited'] and c8['depth'] == 2
        m, a, b = N, N + 1, N + 2
        before, after = base + seq[:7], base + seq[:8]
        axes, word, free, ops = c8['axes'], c8['word'], c8['free'], tuple(c8['operands'])
        comp = word.translate(str.maketrans('01', '10'))
        rec = {'seed': seed, 'N': N, 'stretch': xs, 'axes': axes, 'word': word, 'free': free, 'operands': ops,
               'causes': c8['causes']}
        # the word is lost at the write and allowed before
        rec['word_before_after'] = {w: [sat(N, [(before, units(axes, w))]), sat(N, [(after, units(axes, w))])]
                                    for w in (word, comp)}
        # four-to-three
        rec['four_to_three'] = {w: four_to_three(N, before, after, ops, free, int(w[-1])) for w in (word, comp)}
        # the knot holding both operands, and its third name
        rec['knots_holding_both_operands'] = [k for k in before if ops[0] in k and ops[1] in k]
        # sibling
        at = axes.index(free)
        sib = {}
        for w in (word, comp):
            s = w[:at] + ('1' if w[at] == '0' else '0') + w[at + 1:]
            parts = [(before, units(axes, w)), (after, units(axes, s))]
            sib[w] = {'sibling_word': s, 'glucose': sat(N, parts), 'z3': sat_z3(N, parts)}
        rec['sibling'] = sib
        # part cuts at births 2, 3, 6, 7 (index into `after`)
        cuts = {}
        for bi in (2, 3, 6, 7):
            omitted = [k for i, k in enumerate(after) if i != len(base) + bi - 1]
            cuts[bi] = {w: sat(N, [(before, units(axes, w)), (omitted, units(axes, w))]) for w in (word, comp)}
        rec['part_cuts_shared_original'] = cuts
        # panel and causes
        full, table = True, True
        for bits in product((0, 1), repeat=len(axes)):
            u = dict(zip(axes, bits))
            if not sat(N, [(before, u)]):
                full = False
            lost = not sat(N, [(after, u)])
            wb = ''.join(map(str, bits))
            if lost != (wb in (word, comp)):
                table = False
        rec['panel_full_before'] = full
        rec['panel_loses_exactly_word_and_complement'] = table
        rec['causes_return'] = {k: [sat(N, [([kn for i, kn in enumerate(after) if i != k], units(axes, w))])
                                    for w in (word, comp)] for k in c8['causes']}
        rec['cause_knots'] = {k: after[k] for k in c8['causes']}
        out.append(rec)
        print(json.dumps(rec, default=list), flush=True)
    (HERE / 'results/depth2.json').write_text(json.dumps(out, indent=1, default=list) + '\n')


if __name__ == '__main__':
    main()
