"""Referee R1: compare the reruns (out/case_*.json) and write out/compare.json.

For each registered comparison:
  * verdicts matched under the action of S's renamings on the four outputs (from out/claims.json);
  * the number of paying readers (kept by every bijection of the outputs);
  * reader prices matched under the same action;
  * descendant parts and missing-word counts, just after the drawn payments and after the spending;
  * a size-keeping bijection of groups carrying one set of parity vectors onto the other, just after
    the drawn payments (searched with colour refinement; meaningful as a renaming of the table only
    where both tables are every mixed word of their vectors);
  * whether the spent tables can be renamings of each other at all: parts are kept by every renaming
    of names and by every complement of names, so different part sizes exclude both.
Also checks each case's numbers against the author's bench/out/case_*.json.
"""
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import core  # noqa: E402

OUTD = Path(__file__).resolve().parent.parent / 'out'
AUTH = core.ROOT / 'research/DRAWN-CHOICE-20261218-001/bench/out'
COMPARE = [('UP', 'UQ'), ('UP2', 'UQ2'), ('UR', 'UQ'), ('UP-within', 'UQ-within'), ('UU', 'QQ'),
           ('UP-reverse', 'UQ-reverse'), ('wT-UP', 'wT-UQ'), ('UP-R', 'UQ-R')]


def load(n):
    f = OUTD / ('case_%s.json' % n)
    if f.exists():
        return json.loads(f.read_text())
    g = OUTD / ('case_%s.json.gz' % n)
    return json.loads(gzip.decompress(g.read_bytes())) if g.exists() else None


def main():
    claims = json.loads((OUTD / 'claims.json').read_text())
    action = claims['renamings']['action_on_outputs']
    res = {}
    for a, b in COMPARE:
        A, B = load(a), load(b)
        if not A or not B or 'verdicts' not in A or 'verdicts' not in B:
            res['%s/%s' % (a, b)] = 'not run'
            continue
        acts = action if A['transfer'] == 'across' else ['UPQR', 'PUQR', 'UPRQ', 'PURQ']
        mv, mvp = [], []
        for perm in acts:
            m = dict(zip(core.ISS, perm))
            if set(m[X] for X in A['verdicts']) != set(B['verdicts']):
                continue
            if all(A['verdicts'][X] == B['verdicts'][m[X]] for X in A['verdicts']):
                mv.append(perm)
                if all(A['reader'][X]['named'] == B['reader'][m[X]]['named'] for X in A['verdicts']):
                    mvp.append(perm)
        pv1 = {tuple(v) for v in A['_pv1']}
        pv2 = {tuple(v) for v in B['_pv1']}
        phi, why = core.group_iso(pv1, A['just after: sizes'], pv2, B['just after: sizes'])
        res['%s/%s' % (a, b)] = dict(
            verdicts=[A['verdicts'], B['verdicts']],
            paying=[sum(A['verdicts'].values()), sum(B['verdicts'].values())],
            renamings_matching_verdicts=mv, renamings_matching_verdicts_and_prices=mvp,
            parts_just_after=[A['descendant parts just after'], B['descendant parts just after']],
            words_just_after_equal=A['just after: missing words at one exterior'] == B['just after: missing words at one exterior'],
            form_just_after=[A['just after: every mixed word of the parity vectors'], B['just after: every mixed word of the parity vectors']],
            group_bijection_just_after=(phi is not None), group_bijection_search=why,
            group_bijection=({A['just after: groups'][g]: B['just after: groups'][t] for g, t in phi.items()} if phi else None),
            parts_after=[A['descendant parts after'], B['descendant parts after']],
            parts_after_equal=A['descendant parts after'] == B['descendant parts after'],
            words_after_equal=A['missing words at one exterior after'] == B['missing words at one exterior after'],
            spending_named=[A['spending']['named'], B['spending']['named']],
            newest_lists=[A['newest output lists'], B['newest output lists']],
            totals=[A['totals over each issue descendants'], B['totals over each issue descendants']])
    # agreement with the author's case files
    agree = {}
    for f in sorted(set(OUTD.glob('case_*.json')) | set(OUTD.glob('case_*.json.gz'))):
        n = f.name[5:].split('.json')[0]
        mine = load(n)
        g = AUTH / ('case_%s.json' % n)
        if not g.exists():
            agree[n] = 'no author file'
            continue
        au = json.loads(g.read_text())
        rows = dict(
            verdicts=mine.get('verdicts') == au.get('verdicts'),
            reader_prices=({X: mine['reader'][X]['named'] for X in mine.get('reader', {})} == au.get('reader prices')),
            parts_just_after=mine['descendant parts just after'] == au['descendant parts just after the drawn payments'],
            parts_after=mine.get('descendant parts after') == au.get('descendant parts after the spending'),
            words_after=mine.get('missing words at one exterior after') == au.get('missing words on the descendants at one exterior'),
            words_just_after=mine['just after: missing words at one exterior'] == au['just after: missing words on the descendants at one exterior'],
            totals=mine.get('totals over each issue descendants') == au.get('totals over each issue descendants'),
            newest_lists=(mine.get('newest output lists', {}).get('lists') == au.get('newest output lists', {}).get('lists')),
            spending_named=mine['spending']['named'] == au['spending']['named'],
            spending_pairs=mine['spending']['pairs'] == [p['pair'] for p in au['spending schedule']],
            parity_vectors_just_after=sorted(map(tuple, mine['_pv1'])) == sorted(map(tuple, au['_pv1'])))
        agree[n] = rows
    res['agreement with the author'] = agree
    (OUTD / 'compare.json').write_text(json.dumps(res, indent=1, default=list))
    for k, v in res.items():
        print(k, json.dumps(v)[:1500])


if __name__ == '__main__':
    main()
