"""Literal rival checks and exact costs for late first-double credits."""

import argparse
import json
import sys
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from math import prod
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RESEARCH / "KEPT-CHANGES-20261214-001" / "code"))
import law3 as law


SEED = ((1, 2), (3, 9), (4, 10), (5, 11), (6, 12), (7, 8))


@dataclass(frozen=True)
class Row:
    label: str
    pair: tuple[int, int]
    rank: int

    @property
    def issue(self):
        return law.six(self.rank)


class Tape:
    def __init__(self, prefix=SEED):
        self.rows = [Row(f"seed{i}", tuple(pair), i) for i, pair in enumerate(prefix, 1)]

    def add(self, label, pair):
        next_row = Row(label, tuple(pair), len(self.rows)+1)
        self.rows.append(next_row)
        return next_row.issue


def tracked_three(waits, use_latest=False):
    precedent = RESEARCH / "COUNT-DOUBLES-20261215-001" / "replay" / "packed.json"
    record = json.loads(precedent.read_text())["clean_source_and_next_triple"]
    tape = Tape(record["prefix"])
    work = tape.add("early", record["source"])
    for i in range(1, 4):
        work = tape.add(f"main_double{i}", work[:2])
    sister_issue = None
    if waits:
        sister_issue = tape.add("sister_redeem", (55, 56))
        spare = sister_issue
        for i in range(1, waits):
            spare = tape.add(f"sister_double{i}", spare[:2])
    target = tuple(record["target"])
    if use_latest:
        target = (target[0], work[0])
    tape.add("late", target)
    watches = {"early": tuple(record["source_watch"]), "late": tuple(record["target_watch"])}
    tests = [("early", "late", tuple(record["source_rival"]))]
    return tape.rows, watches, tests, {"sister_issue": sister_issue, "uses_third_double_issue_on_target": use_latest}


def repeated(cycles):
    tape = Tape()
    even = law.six(6)
    a, b, t = tape.add("setup_A", even[:2]), tape.add("setup_B", even[2:4]), even[4:]
    w = tape.add("J0", (a[0], b[0]))
    watches = {"J0": (t[0], a[5])}
    links = []
    for i in range(cycles):
        old, h, f, new = f"J{i}", f"h{i}", f"f{i}", f"J{i+1}"
        p = tape.add(f"P{i}", (a[1], w[0]))
        q = tape.add(f"Q{i}", (a[2], w[1]))
        tape.add(h, (a[3], b[1]))
        watches[h] = (a[4], b[2])
        links.append((old, h, b[4:]))

        u = tape.add(f"live_double{i}", b[2:4])
        s = tape.add(f"h_sister_pair{i}", a[4:])
        tape.add(f"h_sister_double{i}", s[:2])
        z = tape.add(f, (b[4], p[0]))
        watches[f] = (u[0], p[1])
        links.append((h, f, w[2:4]))

        tape.add(f"f_sister_double{i}", z[:2])
        a = tape.add(f"return_A{i}", u[:2])
        b = tape.add(f"return_B{i}", u[2:4])
        t = u[4:]
        w = tape.add(new, (a[0], b[0]))
        watches[new] = (t[0], a[5])
        links.append((f, new, q[:2]))
    return tape.rows, watches, links, {"cycles": cycles}


def part_of(state, name):
    return next((p for p in state if name in p.varof), None)


def offered(state, pair):
    a, b = pair
    first, second = part_of(state, a), part_of(state, b)
    if first is None or second is None:
        return "missing"
    return "offered" if first is second and law.meets(first, a, b) else "refused"


def play(state, pair, rank):
    assert offered(state, pair) == "offered", (rank, pair, offered(state, pair))
    acting = part_of(state, pair[0])
    return tuple(p for p in state if p is not acting) + tuple(law.birth(acting, *pair, law.six(rank)))


def check_literal(rows, watches, tests, actual_lost, sister_issue=None, prep_controls=()):
    sys.path.insert(0, str(RESEARCH / "OLDER-CAUSES-20261215-001" / "menus"))
    from replay import Diagram, Row as WordRow, SEED as NAMES, factor, literal_play, names_mask, reverse_payment

    word = Diagram()
    states = [(word.primitive(NAMES), frozenset(NAMES))]
    by_label = {r.label: r for r in rows}

    def step(state, row, paid=None, reverse=False):
        pair = row.pair if paid is None else paid
        assert set(pair) <= state[1] and word.meet(state[0], pair)
        record = WordRow(*pair, row.issue, names_mask(row.issue))
        updated = literal_play(word, *state, (record,))
        if reverse:
            reverse_payment(word, state, updated, record)
        return updated

    for row in rows:
        pre = states[-1]
        states.append(step(pre, row))
        if row.label in watches:
            watch = watches[row.label]
            assert word.meet(pre[0], watch) and not word.meet(states[-1][0], watch)
    checks = []
    for source, target, rival in tests:
        e, f = by_label[source], by_label[target]
        alternate = step(states[e.rank-1], e, rival, reverse=True)
        assert word.meet(alternate[0], watches[source])
        for row in rows[e.rank:f.rank]:
            previous = alternate
            alternate = step(alternate, row, reverse=True)
            if sister_issue and row.label == "sister_redeem":
                factor(word, alternate, sister_issue, {2, 4})
                factor(word, states[row.rank], sister_issue, {2, 4})
        assert word.meet(previous[0], watches[target]) and word.meet(alternate[0], watches[target])
        assert tuple(sorted(watches[target])) in actual_lost[target]
        checks.append((source, target, len(rows[e.rank:f.rank])))
    for changed, target, rival in prep_controls:
        e, f = by_label[changed], by_label[target]
        alternate = step(states[e.rank-1], e, rival, reverse=True)
        for row in rows[e.rank:f.rank]:
            previous = alternate
            alternate = step(alternate, row, reverse=True)
        assert word.meet(previous[0], watches[target]) and word.meet(alternate[0], watches[target])
    return checks


def trace(rows, watches):
    state = [(law.seed_part(),)]
    entries, actual_lost, first_double = {}, {}, {}
    uses = set()
    for row in rows:
        before = state[-1]
        home = part_of(before, row.pair[0])
        c = len(home.names)
        n = sum(len(p.names) for p in before)
        assert n == 8+4*(row.rank-1)
        after = play(before, row.pair, row.rank)
        state.append(after)
        entries[row.label] = {"rank": row.rank, "part": frozenset(home.names), "pair": row.pair,
                              "issue": row.issue, "source_size": c, "whole_size": n,
                              "global_price": F(2, n*(c-1))}
        lost = [p for p in combinations(sorted(set(home.names) - set(row.pair)), 2)
                if offered(after, p) != "offered"]
        actual_lost[row.label] = lost
        if row.label in watches:
            watch = tuple(sorted(watches[row.label]))
            assert offered(before, watch) == "offered" and watch in lost
        elif not row.label.startswith("seed"):
            assert not lost, (row.label, lost)
        r, q = map(law.origin, row.pair)
        if r == q:
            if r not in uses and r:
                remaining = sum(n in home.varof for n in law.six(r))
                if remaining >= 4:
                    first_double[row.label] = (r, remaining)
            uses.add(r)
    return state, entries, actual_lost, first_double


def family_window(rows, entries, source, target):
    root = entries[source]
    cap = entries[target]["rank"]
    tracked = root["part"].difference(root["pair"]).union(root["issue"])
    data = []
    for row in rows[root["rank"]:cap]:
        there = set(row.pair) & tracked
        if not there:
            continue
        assert len(there) == 2
        c, v = entries[row.label]["source_size"], len(tracked)
        data.append({"label": row.label, "family_names": v, "paying_names": c,
                     "price": F(2, v*(c-1))})
        tracked = tracked.difference(row.pair).union(row.issue)
    return data


def ancestry(rows, entries, beginning, end):
    """All current-part services ancestral to the terminal payment."""
    names = entries[end]["part"]
    found = [end]
    for row in reversed(rows[entries[beginning]["rank"]:entries[end]["rank"]-1]):
        old = entries[row.label]["part"]
        output = old.difference(row.pair).union(row.issue)
        if names & output:
            assert names <= output
            found.append(row.label)
            names = old
    return tuple(reversed(found))


def rank_debt(rows, entries, opening, ending, watches, doubles, tests):
    from_start = ancestry(rows, entries, opening, ending)
    chronological = [opening, *(label for label in from_start if label in watches)]
    first_rank = entries[opening]["rank"]
    incoming = {(source, target) for source, target, _ in tests}
    result = []
    for label in from_start:
        if label not in doubles or doubles[label][0] < first_rank:
            continue
        rank = entries[label]["rank"]
        later = next(k for k in chronological if entries[k]["rank"] > rank)
        earlier = [k for k in chronological if entries[k]["rank"] < rank]
        options = {}
        for source in earlier:
            window = family_window(rows, entries, source, later)
            ages = {r["label"]: i for i, r in enumerate(window, 1)}
            assert label in ages and later in ages
            options[source] = (ages[label], ages[later])
        assignee = next(k for k in reversed(earlier) if (k, later) in incoming)
        assert options[assignee][1] > 3 and options[assignee][0] <= 3
        assert all(ages[1] > 3 for ages in options.values())
        result.append({"double": label, "first_reached_descendant": later,
                       "earliest_actual_loss_ages": options, "working_sponsor": assignee})
    return from_start, result


def run(panel, count, literal, use_latest=False):
    rows, watches, tests, extra = repeated(count) if panel == "repeat" else tracked_three(count, use_latest)
    states, entries, lost, doubles = trace(rows, watches)
    by_label = {row.label: row for row in rows}
    processes = []
    for source, target, rival in tests:
        e, f = by_label[source], by_label[target]
        alternate = play(states[e.rank-1], rival, e.rank)
        assert offered(alternate, watches[source]) == "offered"
        for row in rows[e.rank:f.rank]:
            previous = alternate
            alternate = play(alternate, row.pair, row.rank)
        assert (offered(previous, watches[target]), offered(alternate, watches[target])) == ("offered", "offered")
        window = family_window(rows, entries, source, target)
        descent = set(ancestry(rows, entries, source, target))
        late_all = sum(F(1, item["paying_names"]-1) for item in window[3:])
        late_desc = sum(F(1, item["paying_names"]-1) for item in window[3:] if item["label"] in descent)
        processes.append({"source": source, "target": target, "rival": rival, "family_services": window,
                          "price": prod(r["price"] for r in window), "late_all": late_all,
                          "late_descent_only": late_desc})
    opening, closing = tests[0][0], tests[-1][1]
    kept, deferred = rank_debt(rows, entries, opening, closing, watches, doubles, tests)
    initial_reserve = entries[opening]["source_size"]//2 - 1
    age = entries[opening]["rank"]
    evidence = {"tape": [{"label": row.label, "pair": row.pair, "issue": row.issue,
                           **{k: v for k,v in entries[row.label].items() if k not in ("part", "pair", "issue")},
                           "loss_count": len(lost[row.label])} for row in rows],
                "watches": watches, "positive_links": processes, "kept_ancestry": kept, "deferred_doubles": deferred,
                "first_doubles_by_paid_issue_and_surviving_size": doubles,
                "counts_and_prices": {"initial_reserve": initial_reserve,
                                      "from_opening_consecutive_global": prod(e["global_price"] for e in entries.values() if e["rank"] > age),
                                      "full_consecutive_global": prod(e["global_price"] for e in entries.values()),
                                      "from_opening_whole_family": prod(e["price"] for e in family_window(rows, entries, opening, closing)),
                                      "successive_link_families": prod(entry["price"] for entry in processes)},
                **extra}
    prep_controls = []
    if panel == "repeat":
        # J and f pay on groups that do not complete clean fourths. First h
        # uses the old A group issued before J0. Later h lose on new A's pair.
        unclean = tuple(label for label in kept if label in watches and (label.startswith(("f", "J")) or label == "h0"))
        assert len(unclean) == 2*count+1
        assert [len(t["family_services"]) for t in processes] == [3, 4, 4]*count
        # In the first block the B issue was born before J0. All later live
        # doubles and all first U doubles use issues born at or after J0.
        assert len(deferred) == 2*count - 1
        if count == 3:
            assert len(unclean) > initial_reserve
        evidence["exceptional_sources"] = unclean
        evidence["rank_would_fail_without_deferred_doubles"] = len(unclean) > initial_reserve
        evidence["same_payer_preparation_controls"] = []
        for i in range(count):
            source, target = by_label[f"live_double{i}"], by_label[f"f{i}"]
            other = by_label[f"h{i}"].issue[:2]
            alternative = play(states[source.rank-1], other, source.rank)
            for row in rows[source.rank:target.rank]:
                pre = alternative
                alternative = play(alternative, row.pair, row.rank)
            statuses = (offered(pre, watches[target.label]), offered(alternative, watches[target.label]))
            assert statuses == ("offered", "offered")
            prep_controls.append((source.label, target.label, other))
            evidence["same_payer_preparation_controls"].append({"actual_double": source.pair,
                                                                 "changed_double": other,
                                                                 "matched_target": target.pair,
                                                                 "watch": watches[target.label],
                                                                 "watch_before_after": statuses})
    else:
        assert len(deferred) == 3 and len(processes[0]["family_services"]) == 4+count
    if literal:
        evidence["literal_comparisons"] = check_literal(rows, watches, tests, lost,
                                                         extra.get("sister_issue"), prep_controls)
    return evidence


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    result = {"no_sister_draw": run("triple", 0, True), "real_sister_work": run("triple", 3, True),
              "latest_issue_as_payer": run("triple", 0, True, use_latest=True),
              "repeated_rank_challenge": run("repeat", 1 if args.pilot else 3, True)}
    args.output.write_text(json.dumps(result, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
