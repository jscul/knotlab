"""Read all eight top words for the three actual disjoint strict triples."""
import argparse
import json
import random
import resource
from collections import Counter
from pathlib import Path
from time import perf_counter

from actual_top import DATA, RawCheck, SEED, bits, complete_states, disjoint_indices, majority, mask, rows, source_rows, stage_key


def read(laws, hits, bank):
    pool = {b for t in hits for b in t}
    if len({v for b in pool for v in b}) < 27:
        return {'groupings': 0}
    raw_masks = [mask(law) for law in laws]
    for state in bank:
        assert all(0 < (state & law).bit_count() < law.bit_count() for law in raw_masks)
    block_values = {b: mask(m for m, s in enumerate(bank) if (s & mask(b)).bit_count() >= 2) for b in pool}
    w = [majority(*(block_values[b] for b in t)) for t in hits]
    state_mask = (1 << len(bank)) - 1
    by_state = [mask(i for i, val in enumerate(w) if val >> m & 1) for m in range(len(bank))]
    after = disjoint_indices(hits)
    total = 0
    uncovered = Counter()
    extra = []
    extra_group_values = []
    lost = {}
    request = RawCheck(laws)
    raw = [tuple(mask(b) for b in t) for t in hits]
    for i, later in enumerate(after):
        for j in bits(later):
            thirds = later & after[j]
            if not thirds:
                continue
            total += thirds.bit_count()
            # Common complementation supplies the four patterns with first reading one.
            for target in range(4):
                j_value = target >> 1
                k_value = target & 1
                want_j = w[j] if j_value else (w[j] ^ state_mask)
                opposite_j = want_j ^ state_mask
                first_zero = (w[i] ^ state_mask) & want_j
                first_one = w[i] & opposite_j
                pending = thirds
                while pending:
                    bit = pending & -pending
                    k = bit.bit_length() - 1
                    want_k = w[k] if k_value else (w[k] ^ state_mask)
                    agreement = first_zero & want_k
                    expected = k_value
                    if not agreement:
                        agreement = first_one & (want_k ^ state_mask)
                        expected ^= 1
                    if agreement:
                        example = (agreement & -agreement).bit_length() - 1
                        if expected:
                            pending &= ~by_state[example]
                        else:
                            pending &= by_state[example]
                        continue
                    pending ^= bit
                    if any(((v >> i ^ v >> j) & 1) == j_value and ((v >> i ^ v >> k) & 1) == k_value for v in extra_group_values):
                        continue
                    group = (hits[i], hits[j], hits[k])
                    q0, q1, q2 = (request.read(t) for t in group)
                    args = [-q0, q1 if j_value else -q1, q2 if k_value else -q2]
                    state = request.state(args)
                    uncovered['direct_queries'] += 1
                    if state is None:
                        lost.setdefault((i,j,k), []).append(target)
                    else:
                        assert all(0 < (state & law).bit_count() < law.bit_count() for law in raw_masks)
                        extra_group_values.append(mask(u for u, t in enumerate(raw) if sum((b & state).bit_count() >= 2 for b in t) >= 2))
                        extra.append(hex(state))
    request.close()
    return {'groupings': total, 'all_eight': total-len(lost), 'missing': [{'grouping': [hits[i] for i in ix], 'missing_words_with_first_zero': [f'0{t:02b}' for t in targets]} for ix, targets in lost.items()], 'direct': uncovered, 'extra_states': extra}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inventory', type=Path)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--cases')
    p.add_argument('--all-stages', action='store_true')
    p.add_argument('--limit', type=int)
    args = p.parse_args()
    t = perf_counter()
    raw = {stage_key(r): r['stage'] for r in rows(DATA/'later_stages.jsonl.gz')}
    select = {tuple([f,int(i),int(j)]) for f,i,j in [s.split(',') for s in args.cases.split(';')]} if args.cases else None
    positive = {tuple(r['key']) for r in json.loads((DATA/'screen_seeded.json').read_text())}
    table = []
    for row, triples in source_rows(args):
        k = stage_key(row)
        if select is not None:
            if k not in select:
                continue
        elif not args.all_stages and not row.get('sign_pairs', int(k in positive)):
            continue
        rng = random.Random(SEED+1009*k[1]+13*k[2]+int(k[0]!='MN'))
        bank = complete_states(raw[k], 96, rng)
        hits = sorted({tuple(sorted(tuple(sorted(b)) for b in h)) for h in triples})
        table.append({'key':k, **read(raw[k], hits, bank)})
        if args.limit and len(table) >= args.limit:
            break
    doc = {'tried_models': 96, 'seed': SEED, 'rows': table, 'totals': {f: sum(r.get(f,0) for r in table) for f in ('groupings','all_eight')}, 'seconds': round(perf_counter()-t,3), 'peak_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    args.output.write_text(json.dumps(doc,separators=(',',':'))+'\n')
    print(doc['totals'], doc['seconds'], doc['peak_kib'])


if __name__ == '__main__':
    main()
