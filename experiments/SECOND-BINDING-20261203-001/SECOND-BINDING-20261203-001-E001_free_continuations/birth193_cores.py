"""Law removals and sufficient subsets for the recorded determination at birth 193.

Two independently allowed states must agree on the declared inputs. A pair
with outputs 0 and 1 disproves determination. Every stored pair is checked
by direct evaluation of the original NAE laws. No new growth is run.
"""

from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Solver


EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[2]
OLDER = "REUSE-GROWN-20261203-001"
SOURCE = ROOT / "artifacts" / OLDER / (OLDER + "-E001_free_births") / "witness_grown.json"
OUT = ROOT / "artifacts" / EXP.parent.name / EXP.name / "birth193"
EXPECTED = "498a6e193762e5d808c6988e3746cf4926f52447ded102cc50afd8f777b0cb41"
OUTPUT = 37
NBASE = 33


def incidence(indices):
    return {"starting_indices_zero_based": [i for i in indices if i < NBASE],
            "births_one_based": [i - NBASE + 1 for i in indices if i >= NBASE]}


def valid(mask, knot):
    return len({(mask >> v) & 1 for v in knot}) == 2


class TwoStates:
    def __init__(self, stage, shared):
        self.stage = stage
        self.shared = tuple(shared)
        self.n = max(max(k) for k in stage) + 1
        self.left = tuple(range(1, self.n + 1))
        self.right = tuple(self.left[x] if x in shared else self.n + x + 1 for x in range(self.n))
        controls = 2 * self.n + 1
        self.switches = (tuple(range(controls, controls + len(stage))),
                         tuple(range(controls + len(stage), controls + 2 * len(stage))))
        clauses = []
        for lookup, switches in zip((self.left, self.right), self.switches):
            for guard, knot in zip(switches, stage):
                row = [lookup[x] for x in knot]
                clauses += [[-guard, *row], [-guard, *(-v for v in row)]]
        self.solver = Solver(name="m22", bootstrap_with=clauses)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def possible(self, left, right=None, *, pins=(), outputs=(0, 1)):
        # The two globally complementary output orientations are equivalent.
        right = left if right is None else right
        acts = [self.switches[0][i] for i in left]
        acts.extend(self.switches[1][i] for i in right)
        acts.extend((self.left[OUTPUT] if outputs[0] else -self.left[OUTPUT],
                     self.right[OUTPUT] if outputs[1] else -self.right[OUTPUT]))
        acts.extend(self.left[x] if bit else -self.left[x] for x, bit in pins)
        return self.solver.solve(assumptions=acts)

    def certificate(self, left, right=None, *, opposite=True):
        right = left if right is None else right
        true = {lit for lit in self.solver.get_model() if lit > 0}
        a, b = [sum(1 << x for x, lit in enumerate(names) if lit in true)
                for names in (self.left, self.right)]
        if ((a ^ b) >> OUTPUT) & 1 != int(opposite):
            raise AssertionError("wrong output relationship in the two saved states")
        if any((a ^ b) & (1 << x) for x in self.shared):
            raise AssertionError("states disagree on a fixed input")
        for mask, kept in ((a, left), (b, right)):
            if not all(valid(mask, self.stage[i]) for i in kept):
                raise AssertionError("saved state violates a retained knot")
        return [hex(a), hex(b)]


def omit(indices, row):
    return tuple(k for k in indices if k != row)


def single_deletions(oracle, held):
    needed, saved = [], {}
    for row in held:
        rest = omit(held, row)
        if not oracle.possible(rest):
            continue
        pair = oracle.certificate(rest)
        if all(valid(int(mask, 16), oracle.stage[row]) for mask in pair):
            raise AssertionError("opposite outputs survive the omitted knot too")
        needed.append(row)
        saved[str(row)] = pair
    return needed, saved


def shrink(oracle, held, reverse):
    core = tuple(held)
    for row in sorted(held, reverse=reverse):
        rest = omit(core, row)
        if not oracle.possible(rest):
            core = rest
    if oracle.possible(core):
        raise AssertionError("candidate core permits opposite outputs")
    indispensable, certificates = single_deletions(oracle, core)
    if tuple(indispensable) != core:
        raise AssertionError("retained core has a dispensable law")
    return core, certificates


def local_census(oracle, held):
    final_names = set(oracle.stage[-1])
    incident = [i for i in held[:-1] if final_names.intersection(oracle.stage[i])]
    rest = tuple(i for i in held if i not in incident)
    minimal, sufficient = [], []
    for n in range(len(incident) + 1):
        for selected in combinations(incident, n):
            if oracle.possible(rest + selected):
                continue
            sufficient.append(selected)
            if not any(set(s) <= set(selected) for s in minimal):
                minimal.append(selected)
    return {"question": "Vary earlier laws incident on a birth-193 name, retaining every other law including 193.",
            "eligible_global_rows": incident, "eligible_births": incidence(incident)["births_one_based"],
            "subsets_tested": 2**len(incident), "sufficient_subsets": len(sufficient),
            "minimal_birth_sets": [incidence(s)["births_one_based"] for s in minimal],
            "sufficient_birth_sets": [incidence(s)["births_one_based"] for s in sufficient]}


def wrong_branch(oracle, held):
    """An old state with 37=0 and an after-193 state with 37=1 at the same inputs."""
    before = tuple(held[:-1])
    if not oracle.possible(before, held):
        raise AssertionError("there is no eliminated alternative on a surviving word")
    example = oracle.certificate(before, held)
    # These are the sources of the three equal values ruled out by the last
    # knot. Each reported bit is checked by testing both pins in the old copy.
    relevant = (3, 7, 23, 28, 31, 37, 43, 51, 64, 69)
    forced = {}
    for name in relevant:
        values = [bit for bit in (0, 1) if oracle.possible(before, held, pins=((name, bit),))]
        if len(values) != 1:
            raise AssertionError(f"distinction {name} is not forced on the eliminated alternative")
        forced[name] = values[0]
    if set(x for x, bit in forced.items() if bit) != {43, 51, 64}:
        raise AssertionError("the three realized forcing pairs differ from the incidence analysis")
    return {"left_prefix": 192, "left_output": 0, "right_prefix": 193, "right_output": 1,
            "test": "Both copies agree on the fixed input names. Complementation gives the other sign.",
            "left_values_on_every_such_pair": forced, "example_pair_hex": example,
            "forcing_births": {"43": [74], "51_either": [108, 159], "64": [121]}}


def locally_eliminated():
    """Verify the equivalent five-variable statement without using the prefix."""
    # If p=q=v, NAE(p,q,51) forces 51=1-v. The other earlier law
    # NAE(r,s,64) does the same for 64 when r=s=v. NAE(43,51,64)
    # then requires 43=v. With a free inner name all unequal words extend.
    excluded = []
    for p, q, r, s, x in product((0, 1), repeat=5):
        ok = any(len({p, q, w}) == 2 and len({r, s, z}) == 2 and len({x, w, z}) == 2
                 for w, z in product((0, 1), repeat=2))
        expected = not (p == q == r == s != x)
        if expected != ok:
            raise AssertionError("three-law projection differs from the stated implication")
        if not ok:
            excluded.append([p, q, r, s, x])
    return {"ports": ["p", "q", 23, 28, 43], "alternatives_for_p_q": [[3, 7], [7, 69]],
            "earlier_laws": ["NAE(p,q,51)", "NAE(23,28,64)"], "last_law": [43, 51, 64],
            "quantified": [51, 64], "excluded_words": excluded}


def run():
    started = perf_counter()
    source = json.loads(SOURCE.read_text())
    digest = sha256(json.dumps(source["births"], separators=(",", ":")).encode()).hexdigest()
    if digest != EXPECTED or digest != source["births_sha256"] or source["start"] != "grown":
        raise ValueError("the source is not the registered grown history")
    stage = [tuple(k) for k in source["base"] + source["births"][:193]]
    if len(source["base"]) != NBASE or stage[-1] != (43, 51, 64) or len(set(stage)) != len(stage):
        raise ValueError("unexpected saved prefix")
    held = tuple(range(len(stage)))
    summary = {"case": "h0078", "source": str(SOURCE.relative_to(ROOT)), "source_births_sha256": digest,
               "prefix_sha256": sha256(json.dumps(stage, separators=(",", ":")).encode()).hexdigest(),
               "holding_birth": 193, "knot": stage[-1], "output": OUTPUT, "start_laws": NBASE,
               "total_laws": len(stage), "tests": {}, "three_law_projection": locally_eliminated(),
               "deletion_semantics": "Keep the same distinction identities and every other selected law. "
                                     "Read the remaining static constraint system with all other names quantified.",
               "mechanism": "On an old output v opposed to the surviving output on the same fixed inputs, "
                            "31 and 37 both equal v; 23 and 28 both equal v; 3, 7 and 69 equal v. "
                            "Birth 74 forces 43 to 1-v, birth 121 forces 64 to 1-v, and either birth "
                            "108 or 159 forces 51 to 1-v. Birth 193 excludes their common value."}
    records = {"indexing": "Global rows 0..32 are zero-based starting-law indices. Row 33 is birth 1. "
                          "A state is hex, bit x is the value of name x. Each pair has 37=0 then 37=1.",
               "roster": [{"global_row": i, "kind": "start" if i < NBASE else "birth",
                           "number": i if i < NBASE else i - NBASE + 1, "knot": knot}
                          for i, knot in enumerate(stage)], "tests": {}}
    essentials = {}
    for label, shared in (("five_inputs", (4, 8, 13, 14, 16)), ("all_starting_names", tuple(range(27)))):
        with TwoStates(stage, shared) as oracle:
            if not oracle.possible(held, outputs=(0, 0)):
                raise AssertionError("the holding full stage has no allowed state with zero output")
            state = oracle.certificate(held, opposite=False)[0]
            if oracle.possible(held):
                raise AssertionError("the recorded stage does not determine 37")
            required, single_examples = single_deletions(oracle, held)
            essentials[label] = set(required)
            before = held[:-1]
            assert oracle.possible(before)
            before_pair = oracle.certificate(before)
            core_summary, core_examples = {}, {}
            for order, reverse in (("ascending", False), ("descending", True)):
                core, proofs = shrink(oracle, held, reverse)
                assert set(required) <= set(core)
                core_summary[order] = {"size": len(core), **incidence(core)}
                core_examples[order] = {"global_rows": core, "opposite_pairs_after_each_core_row_removal": proofs}
            essential_only_varies = oracle.possible(required)
            essential_only_pair = oracle.certificate(required) if essential_only_varies else None
            if not essential_only_varies:
                raise AssertionError("the indispensable-set sufficiency verdict changed")
            summary["tests"][label] = {
                "equal_input_names": shared, "full_endpoint_determines": True, "before_193_determines": False,
                "single_law_removals_checked": len(held), "indispensable_laws": len(required), **incidence(required),
                "indispensable_set_alone_sufficient": not essential_only_varies,
                "unique_inclusion_minimal_core": not essential_only_varies,
                "uniqueness_test": "Universal single-deletion necessities are the intersection of all "
                                   "sufficient subsets; this finite family has a unique minimal member iff that intersection suffices.",
                "irredundant_cores": core_summary, "immediate_predecessor_census": local_census(oracle, held),
                "eliminated_alternative": wrong_branch(oracle, held),
            }
            records["tests"][label] = {"open_zero_output_state_hex": state, "before_193_opposite_pair": before_pair,
                                       "full_stage_single_removal_opposite_pairs": single_examples,
                                       "full_stage_single_removals_still_determining": sorted(set(held)-set(required)),
                                       "indispensable_rows_only_opposite_pair": essential_only_pair,
                                       "inclusion_minimal_cores": core_examples}
    summary["five_only_indispensable_rows"] = incidence(sorted(essentials["five_inputs"] - essentials["all_starting_names"]))
    summary["all_27_only_indispensable_rows"] = incidence(sorted(essentials["all_starting_names"] - essentials["five_inputs"]))
    summary["global_minimum_cardinality"] = "not established"
    summary["seconds"] = round(perf_counter() - started, 6)
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, payload in (("cores_certificates.json", records), ("cores.json", summary)):
        target = OUT / filename
        tmp = target.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, indent=2) + "\n")
        tmp.replace(target)
    return summary


if __name__ == "__main__":
    summary = run()
    for key, record in summary["tests"].items():
        print(key, "indispensable", record["indispensable_laws"],
              "irredundant sizes", [r["size"] for r in record["irredundant_cores"].values()])
