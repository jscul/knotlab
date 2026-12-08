"""Item 3: Part 1 rechecked with the referee's own code (no import of births.py, kinds.py or guard.py).

Population read straight from the two stored samples (KINDS-UP implied_knots.json; AGE-LAYER out/*.json), with stage names
normalised so that the same stage named two ways is recognised. Stages rebuilt from the tapes and histories by the source
studies' definitions (94 tapes: stored base then 300 births, 400 for openc05; one-law histories: every knot before the read
name is born, lower = knots before name 100 is born). Each set is checked to be an implied knot missing exactly its recorded
words. The fall of each missing word (all four, not only representatives) is found by a linear incremental scan, not a
binary search. Results are compared field by field with births.json.
Run from the repository root:
  prlimit --as=8589934592 .venv/bin/python -B research/SIXTEEN-TWELVE-20261208-001/referee-R1/part1.py
"""
from collections import Counter, defaultdict
from pathlib import Path
import glob
import json
import re
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ref_common import ROOT, Stage, all_words, parts_free, signed_class, two_pairs, load_tape, load_history   # noqa: E402

HERE = Path(__file__).resolve().parent
STUDY = ROOT / 'research/SIXTEEN-TWELVE-20261208-001'


def canon(stage, read):
    """A canonical stage id (family, seed, read) for either source's naming."""
    s = stage.replace('.json.gz', '').replace('.json', '')
    m = re.fullmatch(r'l94_(closed|open|openc05)_s(\d+)', s)
    if m:
        return ('l94_' + m.group(1), int(m.group(2)), 400 if m.group(1) == 'openc05' else 300)
    m = re.fullmatch(r'A_c0\.9_s(\d+)', s) or re.fullmatch(r'A_s(\d+)_b3000', s)
    if m:
        return ('A_c0.9', int(m.group(1)), read)
    m = re.fullmatch(r'A_c0\.5_s(\d+)(_b1200)?', s)
    if m:
        return ('A_c0.5', int(m.group(1)), read)
    raise ValueError(stage)


def build(cid):
    fam, seed, read = cid
    if fam.startswith('l94'):
        rule = fam[4:]
        rel = (f'research/SPARE-BITS-20261208-001/tapes/l94_openc05_s{seed}.json' if rule == 'openc05'
               else f'research/MISSING-CELLS-20261208-001/tapes/l94_{rule}_s{seed}.json')
        V, base, upper = load_tape(rel)
        return len(base), base + upper[:read]
    rel = (f'research/ONE-HISTORY-DEPTH-20261207-001/histories/A_s{seed}_b3000.json.gz' if fam == 'A_c0.9'
           else f'research/ONE-LAW-CHANCE-20261208-001/histories/A_c0.5_s{seed}_b1200.json.gz')
    start, acc = load_history(rel)
    kn = start + acc
    first = next(i for i, k in enumerate(kn) if max(k) >= 100)
    last = next(i for i, k in enumerate(kn) if max(k) >= read)
    return first, kn[:last]


def population():
    rows = []
    for r in json.loads((ROOT / 'research/KINDS-UP-20261208-001/implied_knots.json').read_text()):
        if r['size'] == 4 and r['pairs'] == 2:
            rows.append(('kinds', r['stage'], 300, tuple(r['set']), tuple(sorted(r['missing']))))
    for f in sorted(glob.glob(str(ROOT / 'research/AGE-LAYER-20261208-001/out/*.json'))):
        for r in json.loads(Path(f).read_text())['rows']:
            if r['size'] == 4 and r['pairs'] == 2:
                rows.append(('age-layer', r['stage'], r['read'], tuple(r['set']), tuple(sorted(r['missing']))))
    return rows


def falls_on(knots, sets):
    """Linear scan: for each (set, word) the index of the first knot after which the word has no state."""
    st = Stage()
    alive = {(S, w) for S, miss in sets for w in miss}
    out = {}
    for j, k in enumerate(knots):
        st.add(k)
        for (S, w) in list(alive):
            if not st.sat(dict(zip(S, map(int, w)))):
                out[(S, w)] = j
                alive.discard((S, w))
        if not alive:
            break
    st.close()
    assert not alive, f'words never fall: {alive}'
    return out


def read_set(knots, nlow, S, miss, fall_idx):
    first = {}
    for i, k in enumerate(knots):
        for v in k:
            first.setdefault(v, i)
    rec = {'class': signed_class(miss), 'falls': {}}
    idx = sorted({fall_idx[(S, w)] for w in miss})
    for w in miss:
        i = fall_idx[(S, w)]
        k = knots[i]
        rec['falls'][w] = {'index': i, 'knot': list(k), 'in_lower': i < nlow, 'shares': len(set(k) & set(S)),
                           'others': {str(v): ('old' if first[v] < i else 'fresh') for v in k if v not in S}}
    # each complementary pair must fall at one knot (flip symmetry); check it rather than assume
    pairs = {min(w, w.translate(str.maketrans('01', '10'))) for w in miss}
    pair_idx = {}
    for p in pairs:
        q = p.translate(str.maketrans('01', '10'))
        assert fall_idx[(S, p)] == fall_idx[(S, q)], ('complements fall apart', S, p)
        pair_idx[p] = fall_idx[(S, p)]
    rec['pair_falls'] = pair_idx
    rec['one_knot'] = len(idx) == 1
    rec['names_present_before'] = all(first[v] < idx[-1] for v in S)
    rec['youngest_born_at_fall'] = max(first[v] for v in S) == idx[-1]
    return rec


def controls():
    founder = [(0, 2, 4), (0, 3, 4), (1, 2, 4), (1, 3, 4)]
    seven = [(0, 1, 2), (0, 2, 3), (1, 2, 4), (2, 3, 4), (0, 2, 5), (0, 5, 6), (0, 4, 6)]
    out = {}
    for name, kn, S in (('founder', founder, (0, 1, 2, 3)), ('seven {0,1,3,6}', seven, (0, 1, 3, 6)), ('seven {1,3,4,6}', seven, (1, 3, 4, 6))):
        st = Stage(kn)
        present = st.words(S)
        st.close()
        miss = tuple(sorted(all_words(4) - present))
        fi = falls_on(kn, [(S, miss)])
        rec = read_set(kn, 0, S, miss, fi)
        rec['missing'] = list(miss)
        rec['implied_knot'] = two_pairs(miss) and parts_free(present)
        # 16 before the (last) fall knot, 12 after, parts free after
        j = max(rec['pair_falls'].values())
        st = Stage(kn[:j]); b = st.words(S); st.add(kn[j]); a = st.words(S); st.close()
        rec['before_after'] = (len(b), len(a), parts_free(a))
        rec['class'] = list(rec['class'])
        out[name] = rec
    return out


def main():
    t0 = time.time()
    pop = population()
    by_key = {}
    dup_across = []
    for src, stage, read, S, miss in pop:
        cid = canon(stage, read)
        key = (cid, S)
        if key in by_key:
            if by_key[key]['src'] != src:
                dup_across.append((src, stage, read, S))
            continue
        by_key[key] = {'src': src, 'stage': stage, 'read': read, 'cid': cid, 'set': S, 'missing': miss}
    # the authors' dedupe key (stage name as written, read, set)
    authors = len({(stage, read, S) for src, stage, read, S, miss in pop})
    by_stage = defaultdict(list)
    for key, r in by_key.items():
        by_stage[r['cid']].append(r)
    results = []
    for cid, rs in sorted(by_stage.items()):
        nlow, knots = build(cid)
        st = Stage(knots)
        for r in rs:
            present = st.words(list(r['set']))
            r['recomputed_missing'] = tuple(sorted(all_words(4) - present))
            r['implied_knot'] = two_pairs(r['recomputed_missing']) and parts_free(present)
        st.close()
        fi = falls_on(knots, [(r['set'], r['recomputed_missing']) for r in rs])
        for r in rs:
            rec = read_set(knots, nlow, r['set'], r['recomputed_missing'], fi)
            # one-knot sets: 16 words just before the knot, 12 after, parts free after
            if rec['one_knot']:
                j = max(rec['pair_falls'].values())
                s2 = Stage(knots[:j]); b = s2.words(list(r['set'])); s2.add(knots[j]); a = s2.words(list(r['set'])); s2.close()
                rec['before_after'] = (len(b), len(a), parts_free(a))
            results.append({**{k: v for k, v in r.items() if k != 'cid'}, 'cid': list(cid), 'nlow': nlow, **rec})
    # compare with births.json
    theirs = json.loads((STUDY / 'births.json').read_text())
    tmap = {}
    for t in theirs['sets']:
        tmap.setdefault((canon(t['stage'], t['read']), tuple(t['set'])), []).append(t)
    mismatches = []
    for r in results:
        ts = tmap.get((tuple(r['cid']), tuple(r['set'])), [])
        if not ts:
            mismatches.append(('missing in births.json', r['stage'], r['set'])); continue
        for t in ts:
            if tuple(t['signed_class']) != r['class'] or t['one_knot'] != r['one_knot'] or t['names_present_before'] != r['names_present_before']:
                mismatches.append(('flag mismatch', r['stage'], r['set']))
            for w, f in t['falls'].items():
                mine = r['falls'][w]
                if (f['index'], f['knot'], f['in_lower'], f['shares'], f['others']) != (mine['index'], mine['knot'], mine['in_lower'], mine['shares'], mine['others']):
                    mismatches.append(('fall mismatch', r['stage'], r['set'], w, f, mine))
    falls = [(r['set'], p, i) for r in results for p, i in r['pair_falls'].items()]
    shares = Counter()
    in_lower = 0
    for r in results:
        for p in r['pair_falls']:
            shares[r['falls'][p]['shares']] += 1
            in_lower += r['falls'][p]['in_lower']
    one = [r for r in results if r['one_knot']]
    summary = {
        'population_rows': len(pop), 'authors_distinct_key_count': authors, 'distinct_after_normalising_stage_names': len(results),
        'duplicates_across_sources': dup_across, 'births_json_sets': len(theirs['sets']),
        'all_implied_knots_with_recorded_missing': all(r['implied_knot'] and tuple(r['missing']) == r['recomputed_missing'] for r in results),
        'by_class': dict(Counter(str(r['class']) for r in results)),
        'one_knot': [{k: r[k] for k in ('stage', 'read', 'set', 'class', 'falls', 'names_present_before', 'youngest_born_at_fall', 'before_after')} for r in one],
        'two_knot_by_class': dict(Counter(str(r['class']) for r in results if not r['one_knot'])),
        'falls': len(falls), 'falls_by_shares': dict(shares), 'falls_in_lower': in_lower,
        'mismatches_with_births_json': mismatches,
        'controls': controls(),
        'seconds': round(time.time() - t0, 1),
    }
    (HERE / 'part1.json').write_text(json.dumps({'summary': summary, 'sets': results}, indent=1, default=list) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k not in ('one_knot', 'controls')}, indent=1, default=list))
    for r in one:
        print('one knot', r['stage'], r['read'], r['set'], r['class'], {w: (f['index'], f['knot'], f['shares']) for w, f in r['falls'].items()}, r.get('before_after'))
    for k, v in summary['controls'].items():
        print('control', k, v['one_knot'], v['names_present_before'], v['missing'], v['pair_falls'], v['before_after'], v['class'])


if __name__ == '__main__':
    main()
