"""Paid switches for the two source omissions, with the same later knot in each arm."""

from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = ROOT / "research/TWO-HIDDEN-LOWER-20261205-001"
SOURCE = PREVIOUS / "control_replay.py"
RECEIPT = PREVIOUS / "control_replay.json"
CHECKSUM = "9cc0cfd596a842a72de26144606b2815bd951f8d370c2fa44ffb8bc17f0d703f"
SOURCE_SHA = "252e7ebd62c8c19c26172757f2f8d79eabb5c8e790b19e30a7cc0be02772b6a6"
SUPPLEMENT_SEAL = "93a122c2fbaa8d63f953d72d97df6e5c686fb7e0"
Q = (5, 10, 15, 19)
FORBIDDEN = ("0111", "1000")
D, M = (6, 15, 19), (15, 19, 27)
REAL_NAMES, OBSERVED = tuple(range(31)), (27, 28, 29, 30)
WORDS = tuple("".join(bits) for bits in product("01", repeat=4))
PAID = {"actual": "paid_actual", "omit_M": "paid_omit_M", "omit_starting": "paid_omit_starting"}
TARGETS = {Q[:i] + (h,) + Q[i + 1:] for i in range(4) for h in OBSERVED}


def require(ok, message):
    if not ok:
        raise ValueError(message)


require(sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_SHA, "fixed control replay implementation changed")
_spec = spec_from_file_location("_b368_sealed_private_source", SOURCE)
source = module_from_spec(_spec)
_spec.loader.exec_module(source)
old = source.producer()


def knot(*names):
    return tuple(sorted(names))


def table(stage, axes, words=WORDS, exclude=()):
    """Literal projected SAT witnesses. Clauses in exclude affect only the stated observations."""
    results = {}
    with Minisat22(bootstrap_with=list(old.formula(stage)) + list(exclude)) as solver:
        for w in words:
            if solver.solve(assumptions=old.pins(axes, w)):
                state = sum(1 << (lit - 1) for lit in solver.get_model() if lit > 0)
                require(old.word(state, axes) == w and all(old.fits(state, k) for k in stage)
                        and all(any(bool(state >> (abs(lit) - 1) & 1) == (lit > 0) for lit in clause)
                                for clause in exclude), "invalid literal table witness")
                results[w] = hex(state)
            else:
                results[w] = None
    return results


def filter_q():
    return tuple(tuple(-lit for lit in old.pins(Q, w)) for w in FORBIDDEN)


def possible(words):
    return [w for w, state in words.items() if state is not None]


def layout(t, c, h, fresh):
    r, p, q = fresh
    return ((knot(t, c, r), knot(c, r, p), knot(r, p, q), knot(p, q, h)), knot(t, h, q),
            (knot(t, c), knot(c, r), knot(r, p), knot(p, q)), knot(h, q))


def build_arms(reduced, D_, M_, t, c, h, fresh, paid_gate):
    """All three paths begin on one supplied D-omitted history; each append must pass before continuing."""
    sponsors, substitute, pairs, substitute_pair = layout(t, c, h, fresh)
    physical_pair = tuple(v for v in M_ if v != h)
    repayment = paid_gate.check(reduced, D_, physical_pair, "reinsert_D_after_26")
    require(repayment["passes"], "the preregistered late payment of D failed")
    stages, receipts = {}, {"D_repayment": repayment, "sponsors": {}, "switches": {}}
    for use_d, flag in ((True, "D_repaid"), (False, "D_omitted")):
        stage = reduced + (D_,) if use_d else reduced
        steps = []
        for name, law, pair in zip(("introduce_r", "introduce_p", "introduce_q", "attach_27"), sponsors, pairs, strict=True):
            event = paid_gate.check(stage, law, pair, name)
            require(event["passes"], f"{flag} fixed sponsor {name} failed")
            stage += (law,)
            steps.append(event)
        receipts["sponsors"][flag] = steps
        require([k for k in stage if set(fresh[1:]) <= set(k)] == list(sponsors[2:]),
                "the entirely private pair was not reused exactly on its registered two laws")
        forks = [("actual" if use_d else "omit_starting", M_, physical_pair)]
        if use_d:
            forks.append(("omit_M", substitute, substitute_pair))
        for raw, final, payer in forks:
            name = PAID[raw]
            event = paid_gate.check(stage, final, payer, name)
            require(event["passes"], f"{name} fixed source switch failed")
            stages[name] = stage + (final,)
            receipts["switches"][name] = event
    return stages, receipts


def lift(real, companion, h, fresh):
    r, p, q = fresh
    bits = (1 - (real >> companion & 1), real >> h & 1, 1 - (real >> h & 1))
    return real | sum(value << name for value, name in zip(bits, (r, p, q), strict=True))


class Control:
    def __init__(self, base, births):
        self.base, self.births = tuple(map(tuple, base)), tuple(map(tuple, births))
        require(sha256(RECEIPT.read_bytes()).hexdigest() == CHECKSUM, "supplemental real source changed")
        sealed, actual = json.loads(RECEIPT.read_bytes()), self.base + self.births
        require(len(self.base) == 32 and len(self.births) == 27 and self.base[29] == D and self.births[-1] == M
                and old.digest(actual) == "027a9a8e71d44a57c0e26f7c084f1b28bf2164a411db77eaaa9d8511f858b410"
                and sealed["selection"]["retained_partner"] == 15 and sealed["selection"]["companion"] == 7,
                "wrong chronological source")
        self.raw = {"actual": actual, "omit_M": actual[:-1], "omit_starting": actual[:29] + actual[30:]}
        reduced = self.raw["omit_starting"][:-1]
        previous = sealed["physical_chronology"]["omit_starting"]
        changes = previous["different_historical_payments"]
        require(previous["chronological_with_available_payers"] and previous["retained_gates_pass"]
                and old.digest(reduced) == previous["pre_sponsor_stage_sha256"] and changes ==
                [{"birth": 3, "knot": [8, 15, 19], "previous_payer": [15, 19], "alternative_payers": [[8, 15]]}],
                "earlier real prefixes do not support the common D-omitted payment history")
        self.gates = source.Gates()
        self.paid, prior = build_arms(reduced, D, M, 15, 7, 27, (31, 32, 33), self.gates)
        for name, matched in PAID.items():
            real = {law for law in self.paid[matched] if max(law) < 31}
            require(real == set(self.raw[name]), "incorrect retained real knots in the matched arm")
        expected = {k: ([w for w in WORDS if w not in FORBIDDEN] if k == "actual" else list(WORDS)) for k in self.raw}
        old_tables = {name: table(roster, Q) for name, roster in (self.raw | self.paid).items()}
        require(all(possible(old_tables[k]) == possible(old_tables[v]) == expected[k] for k, v in PAID.items()),
                "the fixed parent fails its exact before-use quartet controls")
        self.fixed = {
            "earlier_source": str(RECEIPT.relative_to(ROOT)), "source_sha256": CHECKSUM, "source_seal": SUPPLEMENT_SEAL,
            "reduced_chronology": previous, "common_starting_donor_deleted_index": 29,
            "paid_steps": prior, "initial_old_quartet_tables": old_tables,
            "private_names": [31, 32, 33], "retained_partner": 15, "original_companion": 7,
            "private_pair": [32, 33], "pre_use_real_projection_matches": PAID,
            "local_complete_extension_table": old.local_projection(),
            "all_real_states_lift": "For both choices of 33, set 31=1-real_7 and 32=1-33 before the fork. "
                                    "Use 33=1-real_27 after the substitute. Only real knots restrict old states.",
        }
        self._gate_keys = tuple(self.gates.proofs)

    def baseline(self):
        return self.fixed

    def receipts(self):
        return {"baseline": self.fixed, "fixed_source_gate_keys": self._gate_keys, "gate_proofs": self.gates.proofs}

    def check(self, row, finalist):
        law, axes = tuple(row["knot"]), tuple(finalist["axes"])
        words = finalist["word"], finalist["complement"]
        require(law == knot(*law) and len(set(law)) == len(law) == 3 and set(law) <= set(REAL_NAMES)
                and max(law) in OBSERVED and law not in self.raw["actual"] and axes in TARGETS
                and words[0] in WORDS and words[0].translate(old.FLIP) == words[1] and words[0] < words[1],
                "unexpected candidate, axes or complementary pair")
        require(row["rank"] == finalist.get("arm_rank", row["rank"])
                and tuple(finalist.get("knot", law)) == law, "finalist/nominee identity mismatch")
        stages = self.raw | self.paid
        payments = {name: [old.payment(stage, law, p) for p in combinations(law, 2)]
                    for name, stage in stages.items()}
        available = {name: {tuple(s["held_pair"]) for s in candidate_payments if s["passes"]}
                     for name, candidate_payments in payments.items()}
        require(sorted(available["actual"]) == [tuple(a["held_pair"]) for a in row["aliases"]] and row["aliases"],
                "wrong actual paying aliases")
        common = sorted(set.intersection(*(available[name] for name in ("actual", *self.paid))))
        result = {"rank": row["rank"], "knot": law, "axes": axes, "word": words[0], "complement": words[1],
                  "common_payers": common, "payer_by_arm": payments}
        if not common:
            return {**result, "passes": False, "status": "no_common_payment", "chosen_payer": None}
        payer = common[0]
        events = {name: self.gates.check(stages[name], law, payer, "nominated_next_use")
                  for name in ("actual", *self.paid)}
        result.update(chosen_payer=payer, next_gate_by_arm=events)
        require(events["actual"]["passes"], "strict finalist supplied on a rejected actual offer")
        if not all(event["passes"] for event in events.values()):
            return {**result, "passes": False, "status": "paid_whole_stage_refused"}
        panels = {phase: {name: table(stage + suffix, axes) for name, stage in stages.items()}
                  for phase, suffix in (("before", ()), ("after", (law,)))}
        positive_lifts = {}
        for phase, suffix in (("before", ()), ("after", (law,))):
            panel = panels[phase]
            positive_lifts[phase] = {}
            for raw, paid in PAID.items():
                require(possible(panel[raw]) == possible(panel[paid]), "real and private 16-word tables differ")
                lifted = {}
                for w in possible(panel[raw]):
                    real = int(panel[raw][w], 16)
                    extended = lift(real, 7, 27, (31, 32, 33))
                    require(extended & ((1 << 31) - 1) == real and
                            all(old.fits(extended, k) for k in stages[paid] + suffix),
                            "a complete raw table witness lost its matched private extension")
                    lifted[w] = hex(extended)
                positive_lifts[phase][paid] = lifted
        require(all(panels["before"]["actual"][w] and panels["after"]["actual"][w] is None for w in words),
                "both signs are not newly lost on the stated actual reading")
        after = {k: s + (law,) for k, s in stages.items()}
        blocked = {k: table(after[k], axes, words, exclude=filter_q())
                   for k in ("omit_M", "omit_starting", PAID["omit_M"], PAID["omit_starting"])}
        require(all(all(v is None for v in tab.values()) for tab in blocked.values()), "Q-only bypass in a strict finalist")
        restore = {}
        supplied = {(item["cut"], item["reading_word"]): item["actual_state_hex"]
                    for item in finalist.get("actual_witnesses", ())}
        if supplied:
            require(set(supplied) == set(product(("omit_M", "omit_starting"), words)),
                    "incomplete or different physical restore witnesses")
        for name, erased in (("omit_M", M), ("omit_starting", D)):
            restore[name] = {}
            matched = PAID[name]
            for w in words:
                require(panels["after"][name][w] is not None, "missing required restoration")
                real = int(supplied.get((name, w), panels["after"][name][w]), 16)
                require(0 <= real < 1 << 31 and old.word(real, axes) == w and old.word(real, Q) in FORBIDDEN
                        and all(old.fits(real, k) for k in after[name]) and not old.fits(real, erased),
                        "invalid complete real restoration")
                fixed, closed = [], []
                for signs in range(8):
                    extended = real | signs << 31
                    if all(old.fits(extended, k) for k in after[matched]):
                        fixed.append(hex(extended))
                    if all(old.fits(extended, k) for k in after[PAID["actual"]]):
                        closed.append(hex(extended))
                explicit = lift(real, 7, 27, (31, 32, 33))
                require(hex(explicit) in fixed and not closed, "the paid switch failed on a fixed real restoration")
                restore[name][w] = {"real": hex(real), "old_quartet": old.word(real, Q), "omitted_knot": erased,
                                    "erased_knot_values": old.word(real, erased), "constructive_extension": hex(explicit),
                                    "all_private_extensions_off": fixed, "all_private_extensions_on": closed}
        return {**result, "passes": True, "status": "both_paid_switches_match", "tables": panels,
                "all_positive_table_witness_lifts": positive_lifts,
                "Q_only_after_in_every_cut": blocked, "fixed_real_switches": restore,
                "universal_real_state_comparison": {
                    "before_and_after": "N concerns only the 31 real names, hence the baseline explicit extension still applies.",
                    "each_cut": "Any restoration must violate its erased law, because the intact post table excludes its word. "
                                "The matched off arm extends every such raw state; the common on arm contains that erased law.",
                }}


def synthetic():
    """Small disjoint fixture with both genuine switches, all real states, and a forbidden-Q bypass."""
    reduced = ((0, 1, 5), (0, 3, 6), (4, 7, 8), (2, 9, 10))
    d, m, n = (0, 1, 2), (0, 1, 4), (7, 8, 9)
    t, c, h, fresh = 0, 3, 4, (11, 12, 13)
    gates = source.Gates()
    paid, prior = build_arms(reduced, d, m, t, c, h, fresh, gates)
    raw = {"actual": reduced + (d, m), "omit_M": reduced + (d,), "omit_starting": reduced + (m,)}
    seen = Counter()
    for name, context in ({"actual": raw["actual"]} | paid).items():
        require(gates.check(context, n, (7, 8), name)["passes"], "synthetic later-knot gate failed")
    for real in range(1 << 11):
        full = lift(real, c, h, fresh)
        for suffix in ((), (n,)):
            for name, matched in PAID.items():
                present = all(old.fits(real, k) for k in raw[name] + suffix)
                cohort = [real | b << 11 for b in range(8)
                          if all(old.fits(real | b << 11, k) for k in paid[matched] + suffix)]
                require(present == (full in cohort) == bool(cohort), "synthetic projection disagrees")
                if suffix and present and name != "actual" and not all(old.fits(real, k) for k in raw["actual"]):
                    erased = m if name == "omit_M" else d
                    seen[(name, old.word(real, erased))] += 1
    require(len(seen) == 4 and all(seen[n, "000"] == seen[n, "111"] > 0 for n in ("omit_M", "omit_starting")),
            "both signs did not expose both synthetic source switches")
    # On the observed word 0111, bit 3 of old Q is hidden behind replacement 4.
    # It distinguishes a genuine forbidden-Q-only release from a release with an additional allowed old word.
    fake_q, target = (0, 1, 2, 3), (0, 1, 2, 4)
    condition = tuple(tuple(-lit for lit in old.pins(fake_q, v)) for v in FORBIDDEN)
    identical = [4, -5], [-4, 5]
    for w in FORBIDDEN:
        require(table((), target, (w,), identical)[w] is not None
                and table((), target, (w,), [*identical, *condition])[w] is None
                and table((), target, (w,), condition)[w] is not None, "synthetic strict/bypass classification failed")
    return {"real_states": 1 << 11, "signs_on_actual_cut_restorations": {k: {s: seen[k, s] for s in ("000", "111")}
            for k in ("omit_M", "omit_starting")}, "paid_initial_gates": sum(map(len, prior["sponsors"].values())) + 4,
            "later_gates": 4, "forbidden_only_and_bypass_control": True}


def calibrate():
    started = perf_counter()
    toy = synthetic()
    toy_seconds = perf_counter() - started
    started = perf_counter()
    sealed = source.read_json("start.json.gz")
    baseline = Control(sealed["base"], [*sealed["births"], M])
    # These states differ only at original name 10 and present identical values
    # to the paid source. They distinguish reinstating D from reinstating only Q.
    contrast = []
    for state in (0x65ec8ed8, 0x65ec8ad8):
        require(all(old.fits(state, k) for k in baseline.raw["omit_starting"]) and not old.fits(state, D),
                "old D versus Q counterexample was not reproduced")
        contrast.append({"real": hex(state), "Q": old.word(state, Q), "source_7_15_27": old.word(state, (7, 15, 27)),
                         "D": old.word(state, D)})
    require([row["Q"] for row in contrast] == ["0111", "0011"]
            and contrast[0]["source_7_15_27"] == contrast[1]["source_7_15_27"], "wrong old quartet contrast")
    return {"synthetic": toy, "synthetic_seconds": round(toy_seconds, 4),
            "archived_parent_only": {"gate_proofs": len(baseline.gates.proofs),
                                     "quartet_sizes": {k: len(possible(v)) for k, v in
                                                       baseline.fixed["initial_old_quartet_tables"].items()},
                                     "D_switch_excludes_an_allowed_Q_word_too": contrast},
            "archived_parent_seconds": round(perf_counter() - started, 4), "new_physical_offers_examined": 0}


if __name__ == "__main__":
    print(json.dumps(calibrate(), indent=2))
