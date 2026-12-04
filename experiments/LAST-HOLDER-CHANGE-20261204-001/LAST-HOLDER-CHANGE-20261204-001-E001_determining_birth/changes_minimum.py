"""Exact minimum changes of opposite holders above a common original input."""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter

from pysat.card import CardEnc, EncType
from pysat.solvers import Glucose4, Minicard, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "changes"
OLD = "FOUR-FROM-A-GROWN-LAYER-20261204-001"
SOURCE = ROOT / "artifacts" / OLD / (OLD + "-E001_independent_start") / "growth/selection.json"
SOURCE_SHA = "fcefe92e597029de1f42e53bd889b72b1aeeb1e8b89f36cd59bde084cb1d35a9"
ORIGINAL_COUNT = 27
HOLDER = 27
BEFORE = 363
PORTS = (55, 60, 74)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def mask_value(word, i):
    return (word >> i) & 1


def read_word(state, names):
    return "".join(str(mask_value(state, i)) for i in names)


def nae(word, triple):
    return len({mask_value(word, i) for i in triple}) == 2


def pre_stage():
    data = SOURCE.read_bytes()
    assert sha(data) == SOURCE_SHA
    archive = json.loads(data)
    assert archive["history_index"] == 9 and archive["holder"] == HOLDER
    assert tuple(archive["births"][BEFORE]) == PORTS
    laws = archive["base"] + archive["births"][:BEFORE]
    assert len(laws) == 395
    return laws


class Opposing:
    """SAT twins share only the original variables. Delta variables are exact XORs."""

    def __init__(self, laws):
        self.laws = laws
        self.count = max(max(t) for t in laws) + 1
        self.grown = range(ORIGINAL_COUNT, self.count)
        assert set(range(self.count)) == {v for t in laws for v in t}
        clauses = [[-self.left(HOLDER)], [self.right(HOLDER)]]
        for t in laws:
            for side in (self.left, self.right):
                c = [side(v) for v in t]
                clauses.extend([c, [-lit for lit in c]])
        for v in self.grown:
            a, b, d = self.left(v), self.right(v), self.delta(v)
            clauses.extend([[a, b, -d], [-a, -b, -d], [-a, b, d], [a, -b, d]])
        self.clauses = clauses
        self.deltas = [self.delta(v) for v in self.grown]
        self.top = max(self.deltas)
        self.one_survivor = []
        mixed = [self.top + 1, self.top + 2]
        for flag, side in zip(mixed, (self.left, self.right)):
            p, q, r = map(side, PORTS)
            # flag implies both signs occur. Inequality of an adjacent pair implies flag.
            self.one_survivor.extend([[-flag, p, q, r], [-flag, -p, -q, -r],
                                      [-p, q, flag], [p, -q, flag], [-q, r, flag], [q, -r, flag]])
        a, b = mixed
        self.one_survivor.extend([[a, b], [-a, -b]])

    @staticmethod
    def left(v):
        return v + 1

    def right(self, v):
        if v < ORIGINAL_COUNT:
            return self.left(v)
        return self.count + v - ORIGINAL_COUNT + 1

    def delta(self, v):
        return 2 * (self.count - ORIGINAL_COUNT) + v + 1

    def fixed_original(self, word):
        return [self.left(v) if mask_value(word, v) else -self.left(v) for v in range(ORIGINAL_COUNT)]

    def witness(self, model):
        positive = set(model)
        states = [sum(1 << v for v in range(self.count) if side(v) in positive)
                  for side in (self.left, self.right)]
        w = self.describe(*states)
        assert [v for v in self.grown if self.delta(v) in positive] == w["changed"]
        return w

    def describe(self, zero, one):
        assert not (zero ^ one) & ((1 << ORIGINAL_COUNT) - 1)
        assert zero.bit_length() <= self.count and one.bit_length() <= self.count
        assert not mask_value(zero, HOLDER) and mask_value(one, HOLDER)
        assert all(nae(state, t) for state in (zero, one) for t in self.laws)
        return {
            "states_hex": [hex(zero), hex(one)],
            "original_hex": hex(zero & ((1 << ORIGINAL_COUNT) - 1)),
            "joined_words": [read_word(state, PORTS) for state in (zero, one)],
            "survives_birth364": [nae(state, PORTS) for state in (zero, one)],
            "changed": [v for v in self.grown if mask_value(zero ^ one, v)]
        }

    def native(self, extra, limit=None):
        sat = Minicard(bootstrap_with=self.clauses + extra)
        if limit is not None:
            sat.add_atmost(self.deltas, limit)
        return sat

    def explicit_cnf(self, extra, limit):
        if limit is None:
            return self.clauses + extra
        top = self.top + 2 if extra else self.top
        counter = CardEnc.atmost(lits=self.deltas, bound=limit, top_id=top, encoding=EncType.seqcounter)
        return self.clauses + extra + counter.clauses

    def opposite_inputs(self):
        inputs = []
        with self.native([]) as sat:
            while sat.solve():
                satisfied = set(sat.get_model())
                word = sum(1 << v for v in range(ORIGINAL_COUNT) if self.left(v) in satisfied)
                inputs.append(word)
                sat.add_clause([-lit for lit in self.fixed_original(word)])
        return sorted(inputs)

    def minimum(self, extra, original=None, proved_lower=0):
        assume = self.fixed_original(original) if original is not None else []
        with self.native(extra) as sat:
            if not sat.solve(assumptions=assume):
                return None
        for k in range(proved_lower, len(self.deltas) + 1):
            with self.native(extra, k) as sat:
                if sat.solve(assumptions=assume):
                    w = self.witness(sat.get_model())
                    assert len(w["changed"]) == k
                    return w
        raise AssertionError("Satisfiable twin formula must attain some change bound")


class WitnessBank:
    def __init__(self):
        self.data = []
        self.index = {}

    def add(self, witness):
        key = tuple(witness["states_hex"])
        if key not in self.index:
            self.index[key] = len(self.data)
            self.data.append(witness)
        return self.index[key]


def name_classes(problem, extra, limit, bank):
    """Feasible sides get full witnesses. Exclusions are checked with another encoding and solver."""
    same, different = {}, {}
    with problem.native(extra, limit) as sat, Glucose4(bootstrap_with=problem.explicit_cnf(extra, limit)) as check:
        for v in problem.grown:
            for want_diff, known in ((False, same), (True, different)):
                if v in known:
                    continue
                lit = problem.delta(v) if want_diff else -problem.delta(v)
                if not sat.solve(assumptions=[lit]):
                    assert not check.solve(assumptions=[lit])
                    known[v] = None
                    continue
                witness = problem.witness(sat.get_model())
                idx = bank.add(witness)
                changed = set(witness["changed"])
                for i in problem.grown:
                    yes = different if i in changed else same
                    assert yes.get(i, idx) is not None
                    yes.setdefault(i, idx)
    assert set(same) == set(different) == set(problem.grown)
    always_change = [v for v in problem.grown if same[v] is None]
    always_agree = [v for v in problem.grown if different[v] is None]
    either = [v for v in problem.grown if same[v] is not None and different[v] is not None]
    assert len(always_agree) + len(either) + len(always_change) == len(problem.grown)
    return {"always_change": always_change, "always_agree": always_agree, "can_do_either": either,
            "name_witnesses": [[v, same[v], different[v]] for v in problem.grown]}


def optimal_sets(problem, extra, k, bank):
    by_set = []
    blocked = []
    with problem.native(extra, k) as sat:
        while sat.solve():
            w = problem.witness(sat.get_model())
            assert len(w["changed"]) == k
            by_set.append({"changed": w["changed"], "witness": bank.add(w)})
            block = [-problem.delta(v) for v in w["changed"]]
            blocked.append(block)
            sat.add_clause(block)
    with Glucose4(bootstrap_with=problem.explicit_cnf(extra, k) + blocked) as independent:
        assert not independent.solve()
    return sorted(by_set, key=lambda x: x["changed"])


def forced_change_signs(problem, extra, names):
    """Values on the holder-zero arm; each forced name takes the opposite value on the other."""
    rows = []
    with Glucose4(bootstrap_with=problem.clauses + extra) as sat:
        for v in names:
            values = [bit for bit in (0, 1)
                      if sat.solve(assumptions=[problem.left(v) * (1 if bit else -1)])]
            rows.append({"name": v, "holder_zero_arm_values": values})
    return rows


def dimacs(clauses):
    n = max(abs(x) for c in clauses for x in c)
    body = "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
    return (f"p cnf {n} {len(clauses)}\n" + body).encode("ascii")


def verify_rup(clauses, proof):
    """Retain every proved clause. Each addition must follow by unit propagation alone."""
    additions = 0
    empty = False
    with Minisat22(bootstrap_with=clauses) as propagation:
        for line in proof.splitlines():
            if line.startswith("d "):
                continue
            row = list(map(int, line.split()))
            assert row[-1] == 0 and 0 not in row[:-1]
            c = row[:-1]
            assert not propagation.propagate(assumptions=[-lit for lit in c])[0]
            propagation.add_clause(c)
            additions += 1
            empty = empty or not c
    assert empty
    return additions


def prove_bound(problem, extra, k, tag):
    cnf = problem.explicit_cnf(extra, k)
    data = dimacs(cnf)
    with Glucose4(bootstrap_with=cnf, with_proof=True) as sat:
        assert not sat.solve()
        proof = "\n".join(sat.get_proof()) + "\n"
    n = verify_rup(cnf, proof)
    cname, pname = f"lower_{tag}.cnf", f"lower_{tag}.drup"
    (OUT / cname).write_bytes(data)
    (OUT / pname).write_text(proof)
    return {"excluded_at_most": k, "cnf": cname, "cnf_sha256": sha(data),
            "proof": pname, "proof_sha256": sha(proof.encode()), "checked_rup_additions": n}


def assemble():
    started = perf_counter()
    problem = Opposing(pre_stage())
    bank = WitnessBank()
    classes = {}
    for tag, extra in (("all", []), ("exactly_one_survivor", problem.one_survivor)):
        w = problem.minimum(extra)
        k = len(w["changed"])
        classes[tag] = {
            "minimum": k, "example": bank.add(w),
            "lower_bound": prove_bound(problem, extra, k - 1, tag),
            "all_pairs": name_classes(problem, extra, None, bank),
            "optimal_pairs": name_classes(problem, extra, k, bank),
            "all_optimal_change_sets": optimal_sets(problem, extra, k, bank)
        }
        names = classes[tag]["all_pairs"]["always_change"]
        classes[tag]["forced_change_signs"] = forced_change_signs(problem, extra, names)
    input_rows = []
    for word in problem.opposite_inputs():
        row = {"original_hex": hex(word)}
        for tag, extra in (("all", []), ("exactly_one_survivor", problem.one_survivor)):
            lower = classes[tag]["minimum"]
            w = problem.minimum(extra, word, lower)
            # These observed optima inherit the global lower bound of their class.
            if w is not None:
                assert len(w["changed"]) == lower
            row[tag] = {"minimum": len(w["changed"]), "witness": bank.add(w)} if w is not None else None
        input_rows.append(row)
    result = {
        "scope": "Two independently completed states after birth 363, sharing the same original word at 0..26, with holder 27 equal to 0 in the first state and 1 in the second.",
        "source": str(SOURCE.relative_to(ROOT)), "source_sha256": SOURCE_SHA,
        "contract_sha256": sha((HERE / "contract.json").read_bytes()), "producer_sha256": sha(Path(__file__).read_bytes()),
        "pre_stage_sha256_compact_json": sha(json.dumps(problem.laws, separators=(",", ":")).encode()),
        "births": BEFORE, "knots": len(problem.laws), "total_names": problem.count,
        "grown_names": len(problem.grown), "holder": HOLDER, "joined_names_in_order": PORTS,
        "reading": "Each states_hex entry is a complete raw-name bit mask, name zero least significant. The two masks are ordered by holder 0 then 1. Joined words put name 55 first. Each name_witnesses entry is [name, can-agree witness index, can-differ witness index]. Null is an exact UNSAT query. The rows classify name and change-set types and do not count state pairs.",
        "classes": classes, "per_ambiguous_original": input_rows, "witnesses": bank.data,
        "timing_note": "Single process elapsed seconds for native minimum, enumeration, cross-solver falsifications, proof generation and unit-propagation checking.",
        "elapsed_s": round(perf_counter() - started, 6)
    }
    path = OUT / "minimum.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    return result


def verify_saved():
    data = json.loads((OUT / "minimum.json").read_text())
    problem = Opposing(pre_stage())
    assert data["producer_sha256"] == sha(Path(__file__).read_bytes())
    assert data["contract_sha256"] == sha((HERE / "contract.json").read_bytes())
    assert data["source_sha256"] == SOURCE_SHA
    bank = data["witnesses"]
    for w in bank:
        assert w == problem.describe(*(int(s, 16) for s in w["states_hex"]))
    for tag, group in data["classes"].items():
        extra = problem.one_survivor if tag == "exactly_one_survivor" else []
        lower = group["lower_bound"]
        k = group["minimum"]
        assert lower["excluded_at_most"] == k - 1 and len(bank[group["example"]]["changed"]) == k
        cnf = problem.explicit_cnf(extra, k - 1)
        raw = (OUT / lower["cnf"]).read_bytes()
        proof = (OUT / lower["proof"]).read_bytes()
        assert raw == dimacs(cnf) and sha(raw) == lower["cnf_sha256"] and sha(proof) == lower["proof_sha256"]
        assert verify_rup(cnf, proof.decode()) == lower["checked_rup_additions"]
        signs = group["forced_change_signs"]
        assert [r["name"] for r in signs] == group["all_pairs"]["always_change"]
        with problem.native(extra) as sat:
            for row in signs:
                values = [bit for bit in (0, 1)
                          if sat.solve(assumptions=[problem.left(row["name"]) * (1 if bit else -1)])]
                assert values == row["holder_zero_arm_values"]
        for key, bound in (("all_pairs", None), ("optimal_pairs", k)):
            c = group[key]
            with Glucose4(bootstrap_with=problem.explicit_cnf(extra, bound)) as query:
                for v, yes_same, yes_diff in c["name_witnesses"]:
                    for is_diff, ix in ((False, yes_same), (True, yes_diff)):
                        if ix is None:
                            assert not query.solve(assumptions=[problem.delta(v) * (1 if is_diff else -1)])
                        else:
                            w = bank[ix]
                            assert (v in w["changed"]) == is_diff
                            assert bound is None or len(w["changed"]) <= bound
                            assert not extra or sum(w["survives_birth364"]) == 1
            assert c["always_change"] == [v for v, s, d in c["name_witnesses"] if s is None]
            assert c["always_agree"] == [v for v, s, d in c["name_witnesses"] if d is None]
            assert c["can_do_either"] == [v for v, s, d in c["name_witnesses"] if s is not None and d is not None]
            assert [row[0] for row in c["name_witnesses"]] == list(problem.grown)
        with Glucose4(bootstrap_with=problem.explicit_cnf(extra, k)) as query:
            for row in group["all_optimal_change_sets"]:
                w = bank[row["witness"]]
                assert w["changed"] == row["changed"] and len(row["changed"]) == k
                assert not extra or sum(w["survives_birth364"]) == 1
                query.add_clause([-problem.delta(v) for v in row["changed"]])
            assert not query.solve()
    assert [int(r["original_hex"], 16) for r in data["per_ambiguous_original"]] == problem.opposite_inputs()
    for row in data["per_ambiguous_original"]:
        for tag, extra in (("all", []), ("exactly_one_survivor", problem.one_survivor)):
            record = row[tag]
            if record is None:
                with Glucose4(bootstrap_with=problem.explicit_cnf(extra, None)) as sat:
                    assert not sat.solve(assumptions=problem.fixed_original(int(row["original_hex"], 16)))
            else:
                w = bank[record["witness"]]
                assert w["original_hex"] == row["original_hex"]
                assert record["minimum"] == len(w["changed"]) == data["classes"][tag]["minimum"]
                assert not extra or sum(w["survives_birth364"]) == 1
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="verify the persisted proof, witnesses and exclusions")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if not args.verify:
        assemble()
    result = verify_saved()
    for group, summary in result["classes"].items():
        print(group, summary["minimum"], summary["all_pairs"]["always_change"], summary["all_optimal_change_sets"])
    print("Fixed original words", len(result["per_ambiguous_original"]),
          "Witnesses", len(result["witnesses"]), "Elapsed", result["elapsed_s"])
