"""Compare independent crossing counts with each archived stage appearance."""

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import resource
from time import monotonic

from crossing import stage_crossings


HERE = Path(__file__).resolve().parent
RUN = HERE.parent / 'out/run'


def records(path, allow_missing_trailer=False):
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt') as stream:
        try:
            for line in stream:
                if not line.endswith('\n'):
                    raise ValueError(f"Incomplete record in {path}")
                yield json.loads(line)
        except EOFError:
            if not allow_missing_trailer:
                raise


def archive_metadata():
    metadata = {}
    for path in sorted(RUN.glob('*.gz')):
        for row in records(path, allow_missing_trailer=True):
            for st in row.get('rounds', []):
                if 'triples' not in st:
                    continue
                key = row['mode'], row['start'], row['history'], st['round']
                if key in metadata:
                    raise ValueError(f'Duplicate record {key}.')
                metadata[key] = (st['stage hash'], st['triples'], st['sign pairs'], st['sign-bearing blocks'],
                                 st.get('most compatible', 0), st.get('binding sets', 0),
                                 st.get('two disjoint sign-bearing blocks', False), 'stage' in st)
    return metadata


def tallies(rows):
    totals = Counter()
    histograms = defaultdict(Counter)
    sums = defaultdict(Counter)
    histories = defaultdict(set)
    for ref, result in rows:
        totals['stage_appearances'] += 1
        histories['histories'].add(ref[:3])
        for field in ('triples','sign_pairs','disjoint_sign_block_pairs','sign_pairs_extending_to_three',
                      'four_without_sign','compatible_pairs_sharing_two','binding_sets'):
            totals[field] += result[field]
        for field in ('max_through_sign', 'sign_blocks', 'disjoint_sign_block_pairs'):
            histograms[field][result[field]] += 1
        for field in ('by_size','by_size_with_two_realized_sign_blocks','binding_by_size',
                      'raw_overlap_between_sign_blocks','pairs_of_signs_with_distinct_focal_blocks'):
            sums[field].update(result[field])
        events = dict(three=result['max_through_sign'] >= 3, four=result['max_through_sign'] >= 4,
                      disjoint_sign_blocks=bool(result['disjoint_sign_block_pairs']),
                      two_realized_sign_blocks=bool(result['by_size_with_two_realized_sign_blocks']),
                      four_without_sign=bool(result['four_without_sign']), binding=bool(result['binding_sets']))
        for field, flag in events.items():
            if flag:
                totals['stages_' + field] += 1
                histories[field].add(ref[:3])
        for field, value in result['pairs_of_signs_with_distinct_focal_blocks'].items():
            if value:
                totals['stages_with_joint_sign_candidates_' + field] += 1
    return dict(sums=dict(sorted(totals.items())),
                sums_by_size={k:dict(sorted(v.items())) for k,v in sums.items()},
                stage_histograms={k:dict(sorted(v.items())) for k,v in histograms.items()},
                histories={k:len(v) for k,v in sorted(histories.items())})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs='+', type=Path)
    parser.add_argument('--select', choices=('all','stored'), default='all')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--details', type=Path)
    args = parser.parse_args()
    began = monotonic()
    meta = archive_metadata()
    target = {ref for ref,m in meta.items() if (m[7] if args.select == 'stored' else m[2] > 0)}
    seen, rows, comparisons, mismatches = set(), [], Counter(), []
    n_cases = 0
    reference_count = 0
    detail = gzip.open(args.details,'wt') if args.details else None
    for path in args.inputs:
        for row in records(path):
            if args.limit is not None and n_cases >= args.limit:
                break
            refs = []
            for raw in row['refs']:
                key = tuple(raw)
                if key not in meta:
                    raise ValueError(f'Unrecognized original archive key {key}.')
                # Also allow an unrecorded sign found by the new reader.
                if key in target or (args.select == 'all' and row.get('sign_pairs', 0) > 0):
                    refs.append(key)
            if not refs:
                continue
            digest = hashlib.sha1(json.dumps(sorted([sorted(law) for law in row['stage']])).encode()).hexdigest()[:16]
            assert all(meta[ref][0] == digest for ref in refs)
            assert not (seen & set(refs))
            seen.update(refs)
            result = stage_crossings(row['triples'])
            n_cases += 1
            reference_count += len(refs)
            for ref in refs:
                original = meta[ref]
                checked = dict(triples=(original[1],result['triples']), sign_pairs=(original[2],result['sign_pairs']),
                               sign_blocks=(original[3],result['sign_blocks']),
                               most_compatible=(original[4],result['max_through_sign']),
                               binding_sets=(original[5],result['binding_sets']),
                               disjoint=(original[6],bool(result['disjoint_sign_block_pairs'])))
                for name,(expected,found) in checked.items():
                    comparisons[name] += 1
                    if found != expected:
                        mismatches.append(dict(ref=ref, field=name, archived=expected, independent=found))
                rows.append((ref,result))
            if detail:
                detail.write(json.dumps(dict(refs=refs, stage_hash=digest, **result))+'\n')
    if detail:
        detail.close()
    grouped = defaultdict(list)
    for ref, result in rows:
        grouped[ref[0]].append((ref, result))
    stored = [(ref,result) for ref,result in rows if meta[ref][7]]
    missing = sorted(target - seen)
    out = dict(selection=args.select, eligible_archived_stages=len(target), distinct_inventory_rows=n_cases,
               appearances_read=reference_count, missing_archived_sign_stages=len(missing),
               missing_by_arm=dict(Counter(r[0] for r in missing)),
               disagreements=mismatches, checked_fields=dict(sorted(comparisons.items())),
               all_read=tallies(rows), stored=tallies(stored),
               by_arm={k:tallies(v) for k,v in sorted(grouped.items())},
               seconds=monotonic()-began, peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    args.output.write_text(json.dumps(out,indent=2)+'\n')
    print(f"Read {reference_count} stage appearances; {len(stored)} stored; {len(missing)} target stages outstanding.")


if __name__ == '__main__':
    main()
