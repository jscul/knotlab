"""Run the same suffix grader with the original archived SAT-session prefix."""

from argparse import ArgumentParser
from pathlib import Path
from unittest.mock import patch

import tail_source as source


def grade_with_archived_prefix(base, bank, fourths, tail_ids):
    original = source.read(source.OLD_TOPOLOGY)
    prefix = source.issued_ids(original)
    reads, results = original_grade(base, bank, fourths, prefix + tail_ids)
    assert source.normal(results[:source.OLD_N]) == original['fifth_signed']
    assert all(source.normal(reads[int(k)]) == v for k, v in original['fourth_signed_reads'].items())
    used = {i for row in tail_ids for i in row['fourth_indices']}
    return {k: v for k, v in reads.items() if k in used}, results[source.OLD_N:]


original_grade = source.grades


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path, default=source.SIGNED)
    args = cli.parse_args()
    with patch.object(source, 'grades', grade_with_archived_prefix):
        result = source.grade_tail(source.ORDER, args.output)
    print(result['summary'], 'seconds', result['seconds'])
    print(args.output, source.file_sha(args.output), flush=True)


if __name__ == '__main__':
    main()
