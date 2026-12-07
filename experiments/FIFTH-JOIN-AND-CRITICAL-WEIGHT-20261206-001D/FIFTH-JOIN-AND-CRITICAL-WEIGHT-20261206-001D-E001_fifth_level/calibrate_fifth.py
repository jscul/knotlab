"""Time already issued fourth-level replays and a supplied fifth-level control."""

from resource import RUSAGE_SELF, getrusage
from time import perf_counter

from fifth_payment import PaidFourth, actual_fourth, try_fifth
from fourth_archive import PREVIOUS, RESULTS, faithful_replay, file_sha, matched_width, paid_search, read, save, wide_reading


menus = faithful_replay.menus


def issued_native():
    started = perf_counter()
    p = PREVIOUS / 'paid_aligned/w100-n320/0009.json.gz'
    base_path = PREVIOUS / 'sources/w100-n320-bank.json.gz'
    issued = read(p)
    n, base = 320, tuple(map(tuple, read(base_path)['base']))
    verify = issued['verified']
    fourth = actual_fourth(verify)
    tape = fourth.branch.moves
    raw, original = verify['raw'], verify['proposal']
    before, after = (base + menus.laws(tape[:age]) for age in (49, 50))
    whole = wide_reading.exact_table(before, after, fourth.branch.axes, fourth.branch.losses)
    assert whole['passes'] and whole['before_count'] == 1 << 21 and whole['after_count'] == (1 << 21) - 2
    assert wide_reading.independent_words(n, base, original, raw)['passes']
    paid = matched_width.paid_controls(faithful_replay.NativeReplay(base), n, base, tape, fourth.branch.axes,
                                      raw['signs'], {key: tuple(value) for key, value in raw['interventions'].items()})
    assert paid['passes'] and paid['decoded_comparisons'] == 146
    return {'history_sha256': file_sha(p), 'lower_sha256': file_sha(base_path), 'width': whole['width'],
            'exact_closing_table': whole, 'decoded_comparisons': paid['decoded_comparisons'], 'seconds': perf_counter()-started}


def supplied_copies():
    p = PREVIOUS / 'calibration/supplied_fourth.json.gz'
    saved = read(p)['supplied']
    source = tuple(map(tuple, saved['base']))
    n = saved['real_original_count']
    original = saved['proposal']
    raw = dict(saved['raw'])
    raw['interventions'] = {k: tuple(v) for k, v in raw['interventions'].items()}
    original_tape = tuple((tuple(pay), third, fresh) for pay, third, fresh in original['tape'])
    original = dict(original) | {'tape': original_tape}
    scope = saved | {'proposal': original, 'raw': raw,
                     'surviving_output_and_recurrence': paid_search.surviving_output(source, original, raw)}
    paid = actual_fourth(scope)
    anchor = 11
    full_n = 2*n-1
    lower, sides, pins = (), [], {}
    for slot in (0, 1):
        original_map = {x:y for x,y in enumerate(range(n))} if not slot else {anchor: anchor} | {
            x: n + i for i, x in enumerate(k for k in range(n) if k != anchor)}

        def name(v):
            return original_map[v] if v < n else full_n + v - n

        branch = paid.branch
        axes = tuple(map(name, branch.axes))
        ending = menus.Branch(menus.translate(branch.moves, name), name(branch.output), axes, branch.losses,
                             tuple(cut + slot*len(source) for cut in branch.cuts), branch.mark, branch.ancestors,
                             (), None, 'supplied_depth_four')
        sides.append(PaidFourth(ending, tuple(sorted(map(name, paid.retained_pair)))))
        lower += tuple(tuple(sorted(map(name, r))) for r in source)
        pins.update((x, int(bit)) for x, bit in zip(axes[:-1], ending.losses[0][:-1], strict=True))
    assert len(pins) == 41 and set(v for row in lower for v in row) == set(range(full_n))
    return p, full_n, lower, sides, pins, (anchor, pins[anchor])


def supplied():
    started = perf_counter()
    archive, n, base, sides, pins, shared = supplied_copies()
    result = try_fifth(n, base, sides, pins, shared)
    assert result['stage'] == 'fully_paid_fifth_level'
    full = result['first_witness']
    raw = full['raw']; assert raw['table']['width'] == 42 and len(full['proposal']['tape']) == 94
    assert len(raw['interventions']) == 34 and full['paid']['decoded_comparisons'] == 274
    assert sum(len(s['cuts']) for s in raw['signs']) == 68
    return {'artificial_shared_original': shared, 'source_sha256': file_sha(archive), 'n': n, 'base': base,
            'same_paid_route_control': result, 'seconds': perf_counter()-started}


def main():
    old, copied = issued_native(), supplied()
    result = {'issued_320_fourth': old, 'supplied_fifth': copied, 'peak_rss_kib': getrusage(RUSAGE_SELF).ru_maxrss}
    path = RESULTS / 'calibration/fourth_and_synthetic_fifth.json.gz'
    save(path, result)
    print(path, file_sha(path), 'seconds', old['seconds'], copied['seconds'], 'peak kib', result['peak_rss_kib'], flush=True)


if __name__ == '__main__':
    main()
