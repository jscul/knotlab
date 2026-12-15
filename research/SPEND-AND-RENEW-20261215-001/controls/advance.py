"""Two more spent-source losses, using quartets made by the retirements."""

from collections import Counter
import json

from renew import Payment, Tape, literal_parts, spare_pair, trace, witness


def convert(tape, groups, issued, size, tag):
    old = next(g for g in groups if len(g) == size and g != issued)
    groups.remove(old)
    groups.remove(issued)
    fresh = tape.pay(f"{tag}_converter_first", issued[0], old[0])
    if size == 6:
        groups.append(fresh)
        fresh = tape.pay(f"{tag}_converter_second", issued[1], old[1])
        next_i = 2
    else:
        next_i = 1
    for i in range(next_i, 4):
        groups.append(fresh[1:])
        fresh = tape.pay(f"{tag}_continue_{i+1}", issued[i], fresh[0])
    groups.append(fresh)
    made = old[size - 4:]
    groups.append(made)
    tape.pay(f"{tag}_issue_pair", *issued[4:])
    return made


def check(size):
    initial = witness("L", 4)
    rows = initial["rows"]
    tape = Tape(rows)
    groups = list(initial["groups"]["L"])
    t = initial["t"]
    old_active = initial["last_partner"][1:]
    terminal_source = initial["last_issue"]
    shape = Counter(map(len, groups))
    original_four_count = shape[4]
    quartet = convert(tape, groups, terminal_source, size, "t")
    # Observe the independent redemption of the two old names as well.
    tape.pay("redeem_old_t_pair", *initial["opposed_pairs"][-1])
    before_h = tuple(groups)
    issue_h = tape.pay("h", old_active[0], quartet[0])
    h = len(tape.rows)
    groups.remove(old_active)
    groups.remove(quartet)
    groups.extend((quartet[1:], issue_h))
    assert Counter(map(len, groups))[4] == original_four_count
    following_quartet = convert(tape, groups, issue_h, 6, "h")
    tape.pay("redeem_old_h_pair", *old_active[1:])
    tape.pay("i", quartet[1], following_quartet[0])
    i = len(tape.rows)

    ranks = {t - 1, t, h - 1, h, i - 1, i}
    spent = {n for row in tape.rows[t:] for n in row.pair}
    z = next(n for cohort in initial["groups"]["R"][1:] for n in cohort if n not in spent)
    watches = {t: initial["watches"][t], h: (old_active[1], z), i: (quartet[2], z)}
    blocked = tuple(n for pair in watches.values() for n in pair)
    # Prior ordinary quartets and helpers have actual rank-ordered origins.
    generated = {*quartet, *following_quartet}
    t_alternate_groups = [g for g in initial["groups"]["L"] if len(g) >= 4 and g != terminal_source and not set(g) & generated]
    alternatives = {t: spare_pair(t_alternate_groups, tape.rows[t:], blocked),
                    h: spare_pair([q for q in before_h if q not in (old_active, quartet) and not set(q) & set(following_quartet)],
                                  tape.rows[h:], blocked)}
    result = {}
    for changed in (None, t, h):
        tested_rows = [Payment(r.tag, alternatives[j], r.issue) if j == changed else r
                       for j, r in enumerate(tape.rows, 1)]
        d, states, prices, failure = trace(tested_rows, ranks)
        assert failure is None, failure
        actual = {}
        for birth, watch in watches.items():
            result_bits = [d.meet(states[r][0], watch) for r in (birth - 1, birth)]
            assert result_bits == [True, birth == changed or (changed, birth) in ((t, h), (h, i))]
            actual[birth] = result_bits
        assert not set(terminal_source) & states[h - 1][1]
        assert not set(issue_h) & states[i - 1][1]
        result[str(changed)] = {"watches": actual, "prices_after_t": prices[t - 1:],
                                "last_part_sizes": sorted(map(len, literal_parts(d, states[i])))}
    return {"converter_size": size, "ranks": (t, h, i), "watch_names": watches, "alternatives": alternatives,
            "converted_quartets": (quartet, following_quartet), "actual_and_changes": result}


if __name__ == "__main__":
    print(json.dumps({size: check(size) for size in (5, 6)}, default=str, separators=(",", ":")))
