"""Compare a real upper birth to a separately paid replacement of one of its two visible ports."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
PRIOR = "INDIRECT-27-20261205-001"
PRIOR_PATH = ROOT / "experiments" / PRIOR / (PRIOR + "-E001_next_birth") / "control.py"
STAGE26_SHA = "1b3003b78b1039d49dc1bf1f6366903b5b19fec084b8c2610caceca69328160b"
J, L = (5, 27, 30), (0, 10, 30)
R, P, Q = 31, 32, 33
REAL_MASK = (1 << 31) - 1
FLIP = str.maketrans("01", "10")


def load(label, path):
    spec = spec_from_file_location(label, path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


old = load("_two_hidden_prior_control", PRIOR_PATH)
require, digest, fits, word, payment = old.require, old.digest, old.fits, old.word, old.payment


def laws_for(t, c):
    return (tuple(sorted((t, c, R))), (c, R, P), (R, P, Q), (27, P, Q), (t, 27, Q))


def formula(stage):
    for law in stage:
        literals = [v + 1 for v in law]
        yield literals
        yield [-lit for lit in literals]


def pins(axes, signs):
    return [v + 1 if b == "1" else -(v + 1) for v, b in zip(axes, signs, strict=True)]


def full_state(real, r, p, q):
    return real | r << R | p << P | q << Q


def projection(rows):
    return [hex(v) for v in rows]


def old_witness(real, t, c, M):
    """Fix all 31 real values and enumerate every assignment to the three private names."""
    corners = laws_for(t, c)
    ts, hs = (real >> t) & 1, (real >> 27) & 1
    before, matched, replaced = [], [], []
    for r, p, q in product((0, 1), repeat=3):
        augmented = full_state(real, r, p, q)
        require(augmented & REAL_MASK == real, "changed a fixed real coordinate")
        if all(fits(augmented, knot) for knot in corners[:-1]):
            before.append(augmented)
            if fits(augmented, M):
                matched.append(augmented)
            if fits(augmented, corners[-1]):
                replaced.append(augmented)
    explicit = full_state(real, 1 - (real >> c & 1), hs, 1 - hs)
    require(explicit in before and explicit in replaced and ((explicit in matched) == fits(real, M)),
            "failed the fixed-state constructive lift")
    for q in (0, 1):
        require(full_state(real, 1 - (real >> c & 1), 1 - q, q) in before,
                "the conditional source restricted the pre-fork private port")
    return {"fixed_real": hex(real), "actual_27": hs, "retained_visible": ts, "explicit_extension": hex(explicit),
            "before": projection(before), "actual_M": projection(matched), "substitute": projection(replaced),
            "q_before": sorted({v >> Q & 1 for v in before}), "q_after_substitute": sorted({v >> Q & 1 for v in replaced})}


@cache
def local_projection():
    """Truth table on all possible t,c,27 values; the other observed and hidden real names are arbitrary."""
    result = []
    for t, c, h in product((0, 1), repeat=3):
        allowed = [(r, p, q) for r, p, q in product((0, 1), repeat=3)
                   if len({t, c, r}) == len({c, r, p}) == len({r, p, q}) == len({p, q, h}) == 2]
        after = [(r, p, q) for r, p, q in allowed if len({t, h, q}) == 2]
        for q in (0, 1):
            require((1 - c, 1 - q, q) in allowed, "a free choice of the private port failed")
        explicit = (1 - c, h, 1 - h)
        require(explicit in allowed and explicit in after, "a real input row lost its extension")
        if t == h:
            require({q for _, _, q in allowed} == {0, 1} and {q for _, _, q in after} == {1 - t},
                    "the substitute does not remove its equal private sign")
        result.append({"real_t_c_27": [t, c, h], "private_before": allowed, "private_after": after,
                       "independent_q_lifts": [(1 - c, 1 - q, q) for q in (0, 1)], "one_extension": explicit})
    return result


def primary_states(stage, row, finalist):
    """Bind each released word and state to the literal retained history and its omitted law."""
    M = tuple(row["knot"])
    axes = tuple(row["visible"])
    require(len(M) == 3 and len(set(M)) == 3 and M[-1] == 27 and M[0] < M[1] < 27 and M not in stage,
            "unexpected real birth")
    require(axes == tuple(sorted({0, 5, 10, M[0], M[1]})) == tuple(finalist["visible"])
            and M == tuple(finalist["knot"]) and row["rank"] == finalist["rank"], "inconsistent finalist")
    signs = (finalist["word"], finalist["complement"])
    require(all(len(w) == len(axes) and set(w) <= {"0", "1"} for w in signs)
            and signs[1] == signs[0].translate(FLIP), "expected both signs of the same outer word")
    eb, low = finalist["earlier_birth"], finalist["starting_index"]
    require(eb in (25, 26) and 0 <= low < 32, "unregistered physical omission")
    cuts = {"omit_M": (stage, M), "omit_earlier": (stage[:31 + eb] + stage[32 + eb:] + (M,), stage[31 + eb]),
            "omit_starting": (stage[:low] + stage[low + 1:] + (M,), stage[low])}
    states = {}
    with Minisat22(bootstrap_with=formula(stage + (M,))) as solver:
        for w in signs:
            require(not solver.solve(assumptions=pins(axes, w)), "signed word survives the true intact M")
    for label, (roster, removed) in cuts.items():
        witnesses = finalist["witnesses"][label]
        fixed = tuple(int(witnesses[w]["actual_state_hex"], 16) for w in signs)
        for real, w in zip(fixed, signs, strict=True):
            require(0 <= real <= REAL_MASK and word(real, axes) == w and all(fits(real, knot) for knot in roster)
                    and not fits(real, removed), "stored real release fails its literal retained roster")
        states[label] = fixed
    return M, axes, signs, states


class Control:
    def __init__(self, base, births):
        self.base, self.births = tuple(map(tuple, base)), tuple(map(tuple, births))
        self.stage = self.base + self.births
        require(len(self.base) == 32 and self.births[-2:] == (J, L) and len(self.births) == 26
                and digest(self.stage) == STAGE26_SHA and set().union(*self.stage) == set(range(31)),
                "incorrect real parent")
        self.pairs = {p for law in self.stage for p in combinations(law, 2)}
        self._readers, self._proofs, self._sponsors = {}, {}, {}
        history = load("_two_hidden_cut_chronology", FAMILY / "control_history.py")
        self.history = history.HistoryChecks(self.base, self.births)

    def _gate(self, stage, law):
        key = digest(stage) + "/" + "-".join(map(str, law))
        if key not in self._proofs:
            if stage not in self._readers:
                self._readers[stage] = old.gate_class()(stage)
            reader = self._readers[stage]
            proof = reader.check(law)
            require(reader.verify(law, proof)["passes"] == proof["passes"], "invalid reached gate certificate")
            self._proofs[key] = proof
        return key, self._proofs[key]

    def _paid(self, label, stage, law, payer):
        funds = payment(stage, law, payer)
        record = {"step": label, "law": list(law), "before_sha256": digest(stage), "payment": funds}
        if not funds["passes"]:
            return {**record, "passes": False, "failure": {"kind": "funding", "reason": funds["reason"]}}
        key, verdict = self._gate(stage, law)
        fail = None if verdict["passes"] else {"kind": "whole_stage", "missing_triple": verdict["missing_triple"],
                                               "missing_word": verdict["missing_word"]}
        return {**record, "passes": verdict["passes"], "gate_key": key, "after_sha256": digest(stage + (law,)),
                "failure": fail}

    def _prepare(self, t, c):
        key = (t, c)
        if key not in self._sponsors:
            stage = self.stage
            laws = laws_for(t, c)
            checks = []
            for label, law, pair in zip(("introduce_r", "introduce_p", "introduce_q", "attach_27"), laws[:-1],
                                        ((t, c), (c, R), (R, P), (P, Q)), strict=True):
                event = self._paid(label, stage, law, pair)
                checks.append(event)
                if not event["passes"]:
                    break
                stage += (law,)
            if checks[-1]["passes"]:
                require([k for k in stage if P in k and Q in k] == list(laws[2:4])
                        and checks[-1]["payment"]["held_pair"] == [P, Q],
                        "the claimed private pair did not actually pay its next use")
            self._sponsors[key] = (checks, stage)
        return self._sponsors[key]

    def _histories(self, M, earlier, initial, states, payer):
        return {"intact": self.history.check("intact", None, M, None, payer),
                "omit_earlier": self.history.check("birth", earlier, M, states["omit_earlier"], payer),
                "omit_starting": self.history.check("start", initial, M, states["omit_starting"], payer)}

    def _cut_private(self, index, fixed, M, t, c, records, real_pair):
        """A surviving violation of the erased row supplies its missing monochromatic projection."""
        removed = self.stage[index]
        cut = self.stage[:index] + self.stage[index + 1:]
        require(set(range(27)) | set().union(*cut) == set(range(31)), "cut removed a grown real name")
        l1, l2, l3, l4, surrogate = laws_for(t, c)
        full = cut + (l1, l2, l3, l4)
        all_steps = (("introduce_r", cut, l1, (t, c)), ("introduce_p", cut + (l1,), l2, (c, R)),
                     ("introduce_q", cut + (l1, l2), l3, (R, P)), ("attach_27", cut + (l1, l2, l3), l4, (P, Q)),
                     ("actual_M", full, M, real_pair), ("private_M", full, surrogate, (Q, 27)))
        trace = []
        for (label, stage, law, pair), intact in zip(all_steps, records, strict=True):
            require(intact["passes"] and intact["step"] == label, "cut gate requires a matching certified intact trial")
            funds = self._cut_payment(stage, law, pair)
            alternatives = [list(p) for p in combinations(law, 2) if self._cut_payment(stage, law, p)["passes"]]
            lifted = [full_state(real, 1 - (real >> c & 1), real >> 27 & 1, 1 - (real >> 27 & 1)) for real in fixed]
            require(all(all(fits(state, knot) for knot in stage + (law,)) and not fits(state, removed) for state in lifted),
                    "restoring state and its new labels fail the single-erasure argument")
            # A signed witness may be any representative. Complement its complete state to certify both equal words.
            names = sorted(set(range(27)) | set().union(*(stage + (law,))))
            mask = sum(1 << v for v in names)
            states = [lifted[0] & mask, (lifted[0] & mask) ^ mask]
            require({word(state, removed) for state in states} == {"000", "111"}, "missing signed erased-word evidence")
            trace.append({"step": label, "law": list(law), "before_sha256": digest(stage),
                          "after_sha256": digest(stage + (law,)), "specified_payment": funds,
                          "all_available_pairs": alternatives, "funded_on_some_pair": bool(alternatives),
                          "unpinned_gate": True, "inherited_intact_gate_key": intact["gate_key"],
                          "erased_knot": removed, "both_equal_states": projection(states), "names": names})
        return {"semantic_cut": True, "diagnostic_only": True, "four_sponsors_and_each_separate_final": trace,
                "all_specified_payments": all(row["specified_payment"]["passes"] for row in trace),
                "all_have_some_payer": all(row["funded_on_some_pair"] for row in trace),
                "gate_reason": "All previously required words survive a single-law omission. Only the omitted written triple now needs equal words; the two literal states supply both."}

    @staticmethod
    def _cut_payment(stage, law, pair):
        funds = payment(stage, law, pair)
        # Erasing a donor law can leave a named original entirely free; it stays an old third in the static history.
        if funds["fresh"] and funds["third"] < 27:
            funds["fresh"] = False
            if funds["reason"] == "third_not_next_fresh":
                funds.update(passes=True, reason=None)
        return funds

    def check(self, row, finalist):
        M, axes, signs, states = primary_states(self.stage, row, finalist)
        earlier, initial = finalist["earlier_birth"], finalist["starting_index"]
        aliases = [tuple(a["held_pair"]) for a in row["aliases"]]
        require(aliases == [p for p in combinations(M, 2) if p in self.pairs] and aliases, "wrong real paying roster")
        payer = aliases[0]
        chronology = self._histories(M, earlier, initial, states, payer)
        attempts = []
        trial = {"rank": row["rank"], "knot": list(M), "visible": axes, "signs": signs, "earlier_birth": earlier,
                 "starting_index": initial, "chronology": chronology, "attempts": attempts}
        for t in M[:2]:
            for c in range(27):
                if c in axes or tuple(sorted((t, c))) not in self.pairs:
                    continue
                sponsors, stage = self._prepare(t, c)
                attempt = {"retained_partner": t, "original_companion": c, "steps": list(sponsors)}
                attempts.append(attempt)
                if not sponsors[-1]["passes"]:
                    attempt["status"] = "sponsor_failed"
                    continue
                counterpart = laws_for(t, c)[-1]
                matched = self._paid("actual_M", stage, M, payer)
                replaced = self._paid("private_M", stage, counterpart, (Q, 27))
                attempt["steps"].extend((matched, replaced))
                require(matched["before_sha256"] == replaced["before_sha256"], "the fork prefixes differ")
                if not (matched["passes"] and replaced["passes"]):
                    attempt["status"] = ("both_forks_failed" if not matched["passes"] and not replaced["passes"]
                                         else "matched_actual_gate_failed" if not matched["passes"]
                                         else "close_private_gate_failed")
                    continue
                attempt["status"] = "passed"
                signed_states = {}
                for label, real in states.items():
                    signed_states[label] = {w: old_witness(s, t, c, M) for w, s in zip(signs, real, strict=True)}
                    for sample in signed_states[label].values():
                        if label == "omit_M":
                            require(not sample["actual_M"] and sample["q_before"] == [0, 1]
                                    and sample["q_after_substitute"] == [1 - sample["retained_visible"]],
                                    "the fixed old input failed the matched versus substituted sign check")
                        else:
                            require(sample["actual_M"] and sample["substitute"], "a recovered physical state lost its lift")
                cut = {"omit_earlier": self._cut_private(31 + earlier, states["omit_earlier"], M, t, c, attempt["steps"], payer),
                       "omit_starting": self._cut_private(initial, states["omit_starting"], M, t, c, attempt["steps"], payer)}
                selection = {"retained_partner": t, "replaced_partner": next(v for v in M[:2] if v != t),
                             "original_companion": c, "fresh_r": R, "fresh_p": P, "fresh_q": Q, "actual_M": M,
                             "private_M": counterpart, "genuinely_reused_private_pair": [P, Q],
                             "physical_final_pair": payer, "private_final_pair": [27, Q],
                             "signed_state_checks": signed_states, "whole_local_extension_table": local_projection(),
                             "universal_projection": "Every complete real state and either q extend through all four sponsors with r opposite c and p opposite q. Taking q opposite 27 extends that state after the substitute. Adding actual M to the identical four sponsors retains precisely the real states satisfying M.",
                             "inner_omissions": cut, "target_words_present_in_intact_substitution": list(signs),
                             "target_words_present_after_each_substituted_cut": {label: list(signs) for label in cut},
                             "new_target_words_on_substituted_cut": {label: [] for label in cut},
                             "gate_proofs": {s["gate_key"]: self._proofs[s["gate_key"]] for s in attempt["steps"]}}
                return {**trial, "passes": True, "status": "matched_and_decoupled", "selection": selection}
        return {**trial, "passes": False, "status": "no_lawful_close_control", "selection": None}

    def receipts(self):
        return {"private": self._proofs, "chronology": self.history.receipts()}


def calibrate():
    """Compare both obstructed designs and the registered repair on a separate free-port fixture."""
    toy_base = ((0, 1, 2), (0, 3, 4), (6, 7, 27), (8, 9, 30))
    t, c, b = 0, 1, 4
    actual = (t, b, 27)
    started, schemas = perf_counter(), {}
    with Minisat22(bootstrap_with=formula(toy_base)) as solver:
        for combo in product("01", repeat=4):
            require(solver.solve(assumptions=pins((t, c, b, 27), combo)), "toy real ports do not range independently")
    repaired = laws_for(t, c)
    plans = {
        "first_three_sponsor_proposal": ([(t, c, 31), (t, 31, 32), (31, 32, 27)], [(t, c), (t, 31), (31, 32)],
                                         (t, 27, 32), (27, 32), {"actual": ((31, 32, b), "001")}),
        "changed_second_sponsor": ([(t, c, 31), (c, 31, 32), (31, 32, 27)], [(t, c), (c, 31), (31, 32)],
                                   (t, 27, 32), (27, 32), {"private": ((c, 31, 27), "001")}),
        "four_sponsors": (repaired[:-1], [(t, c), (c, R), (R, P), (P, Q)], repaired[-1], (27, Q), {}),
    }
    for name, (sequence, pairs, replacement, replacement_payer, defects) in plans.items():
        stage, checks = toy_base, []
        for unsorted, fixed_pair in zip(sequence, pairs, strict=True):
            law = tuple(sorted(unsorted))
            require(payment(stage, law, fixed_pair)["passes"], "unfunded toy sponsor")
            reader = old.gate_class()(stage)
            proof = reader.check(law)
            require(reader.verify(law, proof)["passes"], "toy source sponsor failed")
            checks.append({"law": law, "pair": fixed_pair, "stage_sha256": digest(stage + (law,))})
            stage += (law,)
        data = {}
        for label, law, payer in (("actual", actual, (t, b)), ("private", replacement, replacement_payer)):
            require(payment(stage, law, payer)["passes"], "unfunded toy final")
            gate = old.gate_class()(stage)
            proof = gate.check(law)
            require(gate.verify(law, proof)["passes"] == proof["passes"], "toy final certificate failed")
            item = {"law": law, "pair": payer, "passes": proof["passes"], "after_sha256": digest(stage + (law,))}
            if not proof["passes"]:
                item["missing_triple"] = proof["missing_triple"]
                item["missing_word"] = proof["missing_word"]
                item["preceding_witness"] = proof["preceding_sat"]
            data[label] = item
            if label in defects:
                axes, target = defects[label]
                require(not proof["passes"], "the predicted three-law obstruction did not occur")
                with Minisat22(bootstrap_with=formula(stage)) as solver:
                    assumptions = pins(axes, target)
                    require(solver.solve(assumptions=assumptions), "toy defect was already missing")
                    raw = sum(1 << (v - 1) for v in solver.get_model() if v > 0)
                    require(word(raw, axes) == target and all(fits(raw, k) for k in stage) and not fits(raw, law),
                            "invalid toy pre-fork counterwitness")
                    for clause in formula((law,)):
                        solver.add_clause(clause)
                    require(not solver.solve(assumptions=assumptions), "purported obstruction has a completion")
                    item["predicted_defect"] = {"ordered_axes": axes, "word": target, "pre_real_state_hex": hex(raw),
                                                "post_unsatisfiable": True}
        schemas[name] = {"sponsors": checks, "forks": data}
    require(all(row["passes"] for row in schemas["four_sponsors"]["forks"].values()), "repaired toy fork failed")
    require(len(local_projection()) == 8, "incomplete local truth table")
    return {"fixture": toy_base, "free_port_order": [t, c, b, 27], "free_port_assignments": 16,
            "compared": schemas, "local_extension_rows": local_projection(), "prospective_offers_checked": 0,
            "seconds": round(perf_counter() - started, 5)}


if __name__ == "__main__":
    print(json.dumps(calibrate()), flush=True)
