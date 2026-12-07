"""Short-cycle pruning on the same named public-pair subframe."""

from collections import Counter, defaultdict
from itertools import permutations
from time import perf_counter
from unittest.mock import patch

import numpy as np

from directed_cost import DirectedCosts
from earlier import ARTIFACTS, FirstJoin, Section, file_sha, holds_pair, pair_donors, save
from job import lower_input
import recovery_job


cases = recovery_job.cases
setup = recovery_job.setup
reference = recovery_job.first_source_rows


def short_rows(board, donors, public_pairs, first_join, pair_held):
    """Keep all possible feeders and their real rows for each enrolled payer."""
    d = DirectedCosts(board.base).distances
    already = tuple(sorted(donors))
    left, right = np.asarray(already, dtype=np.int32).T
    at = defaultdict(list)
    for p, q in already:
        at[p].append((p, q))
        at[q].append((p, q))
    rows, counters = [], Counter()
    for public in public_pairs:
        p, q = public
        least = np.full(len(already), 7, dtype=np.int32)
        for a, b, c in permutations((q, left, right)):
            np.minimum(least, d[p, a] + d[a, b] + d[b, c] + d[c, p], out=least)
        support = (least <= 6) & (left != p) & (left != q) & (right != p) & (right != q)
        available = {already[int(i)] for i in np.flatnonzero(support)}
        for cut in donors[public]:
            centre, = set(board.base[cut]) - {p, q}
            available.update(pair for pair in at[centre] if p not in pair and q not in pair)
        # Only the feeder iteration changes. Every retained feeder keeps all
        # of its actual donor rows, and all SAT queries see the entire lower.
        short = {pair: donors[pair] for pair in sorted(available)}
        batch, counts = reference(board, short, (public,), first_join, pair_held)
        rows.extend(batch)
        counters.update(counts)
        counters['eligible_short_or_written_feeder_pairs'] += len(short)
    return tuple(rows), dict(counters)


def run(case, payload):
    with patch.object(recovery_job, 'first_source_rows', short_rows):
        return recovery_job.run(case, payload)


def benchmark_issued_recovery():
    """Compare exact typed source order on the completed old recovery frame."""
    lower = lower_input(800, 160)
    donors = pair_donors(lower.rows)
    held = tuple(sorted(donors))
    selected = tuple(held[((2 * i + 1) * len(held)) // 128] for i in range(64))
    rows, timings, reports = [], [], []
    for stage in (reference, short_rows):
        t = perf_counter()
        with Section(lower.rows) as board:
            output, result = stage(board, donors, selected, FirstJoin, holds_pair)
        rows.append(output)
        timings.append(perf_counter() - t)
        reports.append(result)
    assert rows[0] == rows[1]
    units = ('two_forced_feeders', 'proper_source_reading', 'two_crossed_lower_cuts', 'source_cut_assignments')
    assert all(reports[0][k] == reports[1][k] for k in units)
    assert len(rows[0]) == 1_019 and reports[0]['source_cut_assignments'] == 29_898
    found = ARTIFACTS / 'calibration/r64_answer_identical_short_sources.json'
    save(found, {'closed_primary_recovery': 'w800-n160-r64', 'ordered_first_sources_compared': len(rows[0]),
                 'all_source_rows_identical': True, 'ratios': timings, 'reference_counts': reports[0], 'short_counts': reports[1]})
    print(found, file_sha(found), 'seconds baseline and short', timings, flush=True)


if __name__ == '__main__':
    benchmark_issued_recovery()
