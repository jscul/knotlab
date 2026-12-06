"""Authenticate the native ternary prefixes of the three fixed paid winners."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import gzip
import json
from math import comb
from pathlib import Path
from time import process_time

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CASE = "GROWN-LOWER-SUPPLY-20261206-001D"
PAID = ROOT / "artifacts" / CASE / (CASE + "-E001_older_words") / "paid_native"
WINNERS = {
    "51": ("stream-0-51-48006-113019", "8f931cb2fbff02d01422ce4ceaddd02f7af985c27ad2dfdebc7a8e847ab18215", 152, 24, (11, 11)),
    "80": ("stream-2-thinned-232665-562068", "5c022d5fc271e184622f7c09150cf18ce51a030fd76a20b3d49654d508a45d6e", 165, 22, (10, 10)),
    "81": ("stream-0-thinned-672635-2227288", "06bd88fc530f665d072c3955277c37be1f5b4f43b85b3c02f2c32ee022425624", 170, 23, (10, 11)),
}


def law(move):
    pair, third, _ = move
    return tuple(sorted((*pair, third)))


def moves(raw):
    return tuple((tuple(pair), third, fresh) for pair, third, fresh in raw)


def names(stage):
    return {v for row in stage for v in row}


def holds(m, stage):
    return any(set(m) <= set(row) for row in stage)


def add(stage, trace):
    move = (tuple(trace["payer"]), trace["third"], trace["fresh"])
    row = law(move)
    assert tuple(trace["knot"]) == row and len(set(row)) == 3 and row not in stage
    active = names(stage)
    assert move[1] == max(active)+1 if move[2] else move[1] in active
    assert holds(move[0], stage)
    return stage + (row,)


def staged_rows(stage, rows):
    for row in rows:
        stage = add(stage, row)
    return stage


def allowed(state, stage):
    return all(0 < sum(state >> v & 1 for v in row) < 3 for row in stage)


def shift(values, pivot):
    return tuple(v+2 if v >= pivot else v for v in values)


def shift_move(move, pivot):
    pair, third, fresh = move
    return (shift(pair, pivot), shift((third,), pivot)[0], fresh)


def ternary(stage, focus):
    """Prove one sign per allowed complementary pair by direct CaDiCaL queries."""
    active = names(stage)
    assert set(focus) <= active
    active = sorted(active)
    written = set(stage)
    distinct_rows = [(k, s) for k in sorted(written) for s in (1, -1)]
    clauses = [tuple((v+1)*s for v in k) for k, s in distinct_rows]
    triples = queries = 0
    with Cadical195(bootstrap_with=clauses) as board:
        for key in combinations(active, 3):
            if focus and all(v not in focus for v in key):
                continue
            a, b, c = (v+1 for v in key)
            expected = ((-a, -b, c), (-a, b, -c), (-a, b, c))
            if key not in written:
                expected += ((-a, -b, -c),)
            for word in expected:
                if not board.solve(assumptions=word):
                    raise AssertionError((key, word, focus, len(stage)))
            triples += 1
            queries += len(expected)
    assert triples == (comb(len(active), 3) - comb(len(active)-len(focus), 3) if focus else comb(len(active), 3))
    return triples, queries


class Audit:
    def __init__(self):
        self.cache = {}
        self.counts = defaultdict(Counter)

    def confirmed(self, stage, focus, section):
        normalized = tuple(sorted(stage))
        key = normalized, tuple(focus)
        tally = self.counts[section]
        tally["prefixes"] += 1
        if key not in self.cache:
            self.cache[key] = ternary(normalized, focus)
            tally["new_SAT_prefix_keys"] += 1
            tally["new_SAT_triples"] += self.cache[key][0]
            tally["new_SAT_calls"] += self.cache[key][1]
        tally["direct_triple_checks_including_repeats"] += self.cache[key][0]
        tally["inherited_triples"] += comb(len(names(stage)), 3) - self.cache[key][0]

    def literal(self, paid, base, tape, group):
        original = paid["literal"]["intact"]
        assert len(original["trace"]) == len(tape)
        by_age = {0: base}
        self.confirmed(base, (), group+"_intact_original")
        for age, (trace, move) in enumerate(zip(original["trace"], tape, strict=True), 1):
            assert trace["birth"] == age and law(move) == tuple(trace["knot"])
            stage = add(by_age[age-1], trace)
            # A fresh NAE third can always be chosen for any old state.
            focus = (move[1],) if move[2] else ()
            self.confirmed(stage, focus, group+"_intact_upper")
            by_age[age] = stage
        assert tuple(map(tuple, original["stage"])) == by_age[len(tape)]
        all_roles = {"intact": by_age}
        for role, item in paid["literal"].items():
            if role == "intact":
                continue
            kind, index = role.split("_")
            i = int(index)
            if kind == "lower":
                stage, omitted = base[:i]+base[i+1:], base[i]
            else:
                assert kind == "birth" and not tape[i-1][2]
                stage, omitted = base, law(tape[i-1])
            proof = item["native_cut_justification"]
            assert tuple(proof["omitted"]) == omitted
            terminal = tuple(map(tuple, item["stage"]))
            states = tuple(int(s, 16) for s in proof["witnesses"])
            assert all(allowed(s, terminal) for s in states)
            assert {tuple(s >> v & 1 for v in omitted) for s in states} == {(0, 0, 0), (1, 1, 1)}
            recorded = {row["birth"]: row for row in item["trace"]}
            real = {}
            for age in range(len(tape)+1):
                if age in recorded:
                    stage = add(stage, recorded[age])
                expected = by_age[age]
                if kind == "lower" or age >= i:
                    expected = tuple(row for row in expected if row != omitted)
                assert stage == expected
                if kind == "lower" or age != i:
                    assert all(allowed(s, stage) for s in states)
                    tally = self.counts[group+"_cut"]
                    tally["prefixes"] += 1
                    tally["inherited_triples"] += comb(len(names(stage)), 3)
                    tally["omitted_triple_words_proved_by_real_states"] += 2 * (omitted not in stage and set(omitted) <= names(stage))
                real[age] = stage
            assert stage == terminal
            all_roles[role] = real
        return all_roles

    def fork(self, section, fork, prefix, marked, tails, targets, ages):
        assert fork["passes"]
        p, q = fork["private"]
        a, b = fork["anchor"]
        assert p == max(names(prefix))+1 and q == p+1
        assert len(fork["sponsors"]) == 2
        first, second = (law(((a, b), p, True)), law(((a, p), q, True)))
        stage = add(prefix, fork["sponsors"][0])
        assert stage[-1] == first
        self.confirmed(stage, (p,), section+"_sponsors")
        stage = add(stage, fork["sponsors"][1])
        assert stage[-1] == second
        self.confirmed(stage, (p, q), section+"_sponsors")
        assert fork["lift_opposite_real_names"] == [a, marked[1]] and marked[1] in names(prefix)
        endpoints = {}
        for arm in ("true", "fresh"):
            group = fork["arms"][arm]
            assert group["passes"] and len(group["trace"]) == 1+len(tails)
            current = stage
            offered = marked if arm == "true" else ((p, q), marked[1], False)
            private_rows = {first, second} | ({law(offered)} if arm == "fresh" else set())
            for item, move, age in zip(group["trace"], (offered, *tails), ages, strict=True):
                assert item["birth"] == age and (tuple(item["payer"]), item["third"], item["fresh"]) == move
                current = add(current, item)
                complement = tuple(k for k in current if p not in k and q not in k)
                assert complement == tuple(shift(k, p) for k in targets[arm][age])
                assert {k for k in current if p in k or q in k} == private_rows
                # The sponsor rows lift with p=1-a. The neutral row lifts with q=1-marked third.
                self.confirmed(current, (p, q), section+"_arms")
            endpoints[arm] = current
        return endpoints

    def paid(self, paid, base, tape, group):
        assert paid["passes"]
        roles = self.literal(paid, base, tape, group)
        print(group, "all literal prefixes certified", flush=True)
        assert len(paid["final_forks"]) == len(roles)
        assert len(paid["earlier_forks"]) == len(roles)-1 and len(paid["nested_forks"]) == 2*(len(roles)-1)
        last = len(tape)
        for role, fork in paid["final_forks"].items():
            full = roles[role][last]
            assert full[-1] == law(tape[-1])
            prior = full[:-1]
            self.fork(group+"_final", fork, prior, tape[-1], (), {"true": {last: full}, "fresh": {last: prior}}, (last,))
        earlier_end = {}
        for role, fork in paid["earlier_forks"].items():
            kind, raw_index = role.split("_")
            index = int(raw_index)
            mark = 0 if kind == "lower" else index
            assert fork["mark_age"] == mark
            prior = roles[role][0] if kind == "lower" else roles["intact"][mark-1]
            item = fork["arms"]["true"]["trace"][0]
            marked = tuple(item["payer"]), item["third"], item["fresh"]
            assert law(marked) == (base[index] if kind == "lower" else law(tape[index-1]))
            pivot = fork["private"][0]
            tails = tuple(shift_move(move, pivot) for move in tape[mark:])
            # Reinstallation of an original row appends it after the other original rows.
            # Use that same order in the projection comparison.
            true = {i: roles["intact"][i] for i in range(mark, last+1)}
            if kind == "lower":
                true = {i: prior+(base[index],)+value[len(base):] for i, value in true.items()}
            targets = {"true": true, "fresh": roles[role]}
            earlier_end[role] = self.fork(group+"_earlier", fork, prior, marked, tails, targets, tuple(range(mark, last+1)))
        for key, fork in paid["nested_forks"].items():
            role, former = key.rsplit("_", 1)
            stage = earlier_end[role][former]
            prior = stage[:-1]
            marked = shift_move(tape[-1], paid["earlier_forks"][role]["private"][0])
            assert stage[-1] == law(marked)
            self.fork(group+"_nested", fork, prior, marked, (), {"true": {last: stage}, "fresh": {last: prior}}, (last,))


def run(winner_id, selection):
    started = process_time()
    stem, expected_sha, lower_count, count, parent_counts = WINNERS[winner_id]
    path = PAID / (stem + ".json.gz")
    blob = path.read_bytes()
    assert sha256(blob).hexdigest() == expected_sha
    doc = json.loads(gzip.decompress(blob))
    winner = doc["results"][0]["top"]["winner"]
    top = moves(winner["proposal"]["tape"])
    base = tuple(map(tuple, winner["paid"]["literal"]["intact"]["stage"][:-len(top)]))
    assert len(top) == count and len(base) == lower_count and doc["n"] == int(winner_id)
    assert names(base) == set(range(doc["n"]))
    assert sha256(json.dumps(base, separators=(",", ":")).encode()).hexdigest() == doc["base_sha256"]
    jobs = {"top": (winner["paid"], top)}
    for i, row in enumerate(winner["both_paid_parents"]):
        tape = moves(row["physical_parent"]["moves"])
        assert len(tape) == parent_counts[i]
        jobs[f"parent{i}"] = (row["paid"], tape)
    audit = Audit()
    for name in ("top", "parent0", "parent1"):
        if selection in {name, "all"}:
            audit.paid(jobs[name][0], base, jobs[name][1], name)
            print(winner_id, name, "all private prefixes certified", flush=True)
    result = {"receipt": str(path.relative_to(ROOT)), "receipt_sha256": expected_sha, "selection": selection,
              "cpu_seconds": round(process_time()-started, 3), "counts": dict(audit.counts)}
    if selection == "all":
        (HERE / f"proof_paid_stages_{winner_id}.json").write_text(json.dumps(result, indent=2) + "\n")
    print(winner_id, "CPU seconds", result["cpu_seconds"])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=("all", "parent0", "parent1", "top"), default="all")
    parser.add_argument("--winner", choices=tuple(WINNERS), action="append")
    args = parser.parse_args()
    for winner_id in args.winner or WINNERS:
        run(winner_id, args.case)


if __name__ == "__main__":
    main()
