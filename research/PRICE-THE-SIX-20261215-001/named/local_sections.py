"""Check what the plain suffix imposes on either mixed entrance parity."""

from dataclasses import replace
import json

from switch import Decisions, State, apply, build, exact_factor, offers, ordinary, run, seed
from replay import Stage


def family_tapes(rows, cut, inputs):
    owners = {n: i for i, names in enumerate(inputs) for n in names}
    tapes = [[], []]
    for row in rows[cut:]:
        side = owners[row.pair[0]]
        assert owners[row.pair[1]] == side
        owners.update(dict.fromkeys(row.issue, side))
        tapes[side].append(row)
    return tapes


def local_section(names, local, bit, watch):
    d = Decisions()
    stage = Stage((), names, d.negate(ordinary(d, (names,), bit)))
    watches = {}
    erased_group = None
    for row in local:
        assert offers(d, stage, row.pair)
        after = apply(d, stage, row.pair, row.issue)
        if row.tag in watch:
            fixed = watch[row.tag]
            watches[row.tag] = (offers(d, stage, fixed), offers(d, after, fixed))
        if row.tag == "erase_double":
            erased_group = row.issue
        if row.tag == "erase_single_4":
            pair = erased_group[4:]
            assert exact_factor(d, after, pair, ordinary(d, (pair,), 1)) == 2
        if row.tag == "erase_redeem":
            assert exact_factor(d, after, row.issue, ordinary(d, (row.issue,), 0)) == 30
        stage = after
    assert all(x[0] for x in watches.values())
    assert all(x[1] == (key == "test_1_J" and bit == 1) for key, x in watches.items())
    return {"entrance_parity": bit, "plain_payments": [r.pair for r in local], "watches": watches,
            "terminal_missing_words": d.word_count(d.negate(stage.allowed), tuple(sorted(stage.live)))}


def check():
    rows, cut, inputs, old_issue, watch, replacement = build(True, True, "erase")
    sublists = family_tapes(rows, cut, inputs)
    assert tuple(map(len, sublists)) == (3, 11)
    sections = [[local_section(group, local, bit, watch) for bit in (0, 1)]
                for group, local in zip(inputs, sublists, strict=True)]
    end_check = {}
    for sensitive in (True, False):
        prefix, _, _, _, watches, _ = build(sensitive, True, "erase")
        frames = {}
        for altered in (False, True):
            d = Decisions()
            tape = [replace(r, pair=replacement) if altered and r.tag == "source_J" else r for r in prefix]
            end, _ = run(d, seed(d), State.seed(), tape, watches, True)
            frames["rival" if altered else "actual"] = {name: offers(d, end, w) for name, w in watches.items() if set(w) <= set(end.live)}
        assert frames["rival"]["test_1_J"] == sensitive
        assert not frames["rival"]["test_2_J"]
        assert all(not yes for yes in frames["actual"].values())
        end_check[str(int(sensitive))] = frames
    d = Decisions()
    before_source, _ = run(d, seed(d), State.seed(), rows[:8], {}, True)
    assert set(old_issue[:2]).isdisjoint(before_source.live)
    return {"local_lists": sections, "watches_still_offered_at_28": end_check,
            "if_source_omitted": {"first_requested_pair": old_issue[:2], "missing": old_issue[:2]}}


if __name__ == "__main__":
    print(json.dumps(check(), separators=(",", ":")))
