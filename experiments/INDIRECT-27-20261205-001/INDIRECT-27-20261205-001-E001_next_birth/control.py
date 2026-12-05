"""A funded conditional surrogate for distinction 5 in the fixed joining law."""

from collections import Counter
from functools import cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, product
import json
from pathlib import Path
from time import perf_counter


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
PREVIOUS = "IMMEDIATE-JOINT-23-20261204-001"
GATE_FILE = ROOT / "experiments" / PREVIOUS / (PREVIOUS + "-E001_one_birth") / "offers/word_gate.py"
SOURCE = "REPEAT-FREE-USE-20261204-001"
B23 = ROOT / "artifacts" / SOURCE / (SOURCE + "-E001_independent_history") / "growth/history.json"
B23_SHA = "d31d7caa8bd595c99853b52a4e17e0719c725b74fc3dc6ad301e94206d45451c"
B24_SHA = "10e7cb0552b514273e7d202e505dda43c92c80ec104bfd718b23bf53791dc0e6"
REAL = tuple(range(31))
ORIGINAL_MASK = (1 << 27) - 1
J = (5, 27, 30)
Q = 31
H = 32
J_PRIVATE = (27, 30, Q)
ARM_ORDER = ("real_off_private_off", "real_off_private_on", "real_on_private_off", "real_on_private_on")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


@cache
def gate_class():
    spec = spec_from_file_location("_indirect_27_unpinned_gate", GATE_FILE)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.WordGate


def word(state, names):
    return "".join(str((state >> name) & 1) for name in names)


def fits(state, law):
    return len({(state >> name) & 1 for name in law}) == 2


def pair_table(states):
    return sorted({word(state, (27, 30)) for state in states})


def signed(original):
    if isinstance(original, int):
        u = original
    else:
        u, v = original
        require(v == (u ^ ORIGINAL_MASK), "the two starting inputs must be complementary")
    require(0 <= u < (u ^ ORIGINAL_MASK) < 1 << 27, "expected the numerically smaller original input first")
    return u, u ^ ORIGINAL_MASK


def private_laws(orientation):
    a, b = orientation
    return (tuple(sorted((a, b, Q))), tuple(sorted((a, Q, H))), (27, Q, H), J_PRIVATE)


def payment(stage, law, pair):
    pair = tuple(sorted(pair))
    require(set(pair) < set(law), "offered pair lies outside the law")
    third, = set(law) - set(pair)
    next_name = max(map(max, stage)) + 1
    rows = [{"index": i, "law": list(t)} for i, t in enumerate(stage) if set(pair) <= set(t)]
    names = set().union(*stage)
    reason = None
    if law in stage:
        reason = "already_written"
    elif not rows:
        reason = "unheld_pair"
    elif third not in names and third != next_name:
        reason = "third_not_next_fresh"
    return {"passes": reason is None, "reason": reason, "held_pair": list(pair), "third": third,
            "fresh": third not in names, "next_name": next_name, "donors": rows}


class Control:
    def __init__(self, stage24):
        self.base = tuple(tuple(knot) for knot in stage24)
        require(len(self.base) == len(set(self.base)) == 56 and digest(self.base) == B24_SHA
                and set().union(*self.base) == set(REAL) and J not in self.base, "unexpected physical stage")
        self.joined = self.base + (J,)
        self.held = {p for law in self.base for p in combinations(law, 2)}
        self.anchor_pairs = sorted(p for p in self.held if p[1] <= 26 and 5 not in p)
        self._readers = {}
        self._proofs = {}
        self._sources = {}

    def _gate(self, stage, law):
        key = (stage, law)
        if key not in self._proofs:
            if stage not in self._readers:
                self._readers[stage] = gate_class()(stage)
            reader = self._readers[stage]
            proof = reader.check(law)
            checked = reader.verify(law, proof)
            require(checked["passes"] == proof["passes"], "whole-stage certificate failed replay")
            self._proofs[key] = proof
        return self._proofs[key]

    def _append(self, label, stage, law, pair):
        funds = payment(stage, law, pair)
        row = {"step": label, "before_sha256": digest(stage), "law": list(law), "funding": funds}
        if not funds["passes"]:
            return {**row, "passes": False, "first_failure": {"kind": "funding", "reason": funds["reason"]}}
        proof = self._gate(stage, law)
        fault = None
        if not proof["passes"]:
            fault = {"kind": "unpinned_whole_stage", "missing_triple": proof["missing_triple"],
                     "missing_word": proof["missing_word"]}
        return {**row, "after_sha256": digest(stage + (law,)), "passes": proof["passes"],
                "first_failure": fault, "proof": proof}

    def _anchors(self, u, excluded):
        opposite = 1 - (u >> 5 & 1)
        for a, b in self.anchor_pairs:
            if a not in excluded and b not in excluded and (u >> a & 1) == (u >> b & 1) == opposite:
                yield a, b

    def _source(self, orientation):
        if orientation in self._sources:
            return self._sources[orientation]
        a, b = orientation
        laws = private_laws(orientation)
        pairs = ((a, b), (a, Q), (Q, H), (27, Q))
        current = {"real_off": self.base, "real_on": self.joined}
        rows = []
        for label, law, pair in zip(("read_5", "introduce_h", "attach_27", "private_join"), laws, pairs, strict=True):
            for arm in ("real_off", "real_on"):
                stage = current[arm]
                row = self._append(label, stage, law, pair)
                rows.append({**row, "context": arm})
                if not row["passes"]:
                    result = {"passes": False, "first_failure": rows[-1], "checks": rows}
                    self._sources[orientation] = result
                    return result
                current[arm] += (law,)
        branches = {name + "_private_" + switch: (stage[:-1] if switch == "off" else stage)
                    for name, stage in current.items() for switch in ("off", "on")}
        require(all([t for t in stage if Q in t and H in t] == list(laws[1:3])
                    for stage in branches.values()), "the wholly private pair was not reused in two written knots")
        result = {"passes": True, "checks": rows, "first_failure": None, "branches": branches}
        self._sources[orientation] = result
        return result

    @staticmethod
    def _failure(row):
        result = {k: row[k] for k in ("context", "step", "law", "before_sha256", "first_failure")}
        if "proof" in row:
            proof = row["proof"]
            result["preceding_state"] = proof["preceding_sat"]["state"]
            result["negative_proof_sha256"] = digest(proof["certificate"])
        return result

    @staticmethod
    def _trace(row):
        result = {key: value for key, value in row.items() if key != "proof"}
        if "proof" in row:
            result["gate_key"] = row["before_sha256"] + "/" + "-".join(map(str, row["law"]))
        return result

    def receipts(self):
        """Full proofs for every reached gate, shared across offers, choices of anchors and signed inputs."""
        return {digest(stage) + "/" + "-".join(map(str, law)): proof
                for (stage, law), proof in self._proofs.items()}

    def _public(self, row):
        law = tuple(row["knot"])
        require(law == tuple(sorted(set(law))) and len(law) == 3 and law[-1] == 30
                and 27 not in law and law not in self.joined, "wrong current real offer")
        aliases = list(row["aliases"])
        expected = [p for p in combinations(law, 2) if p in self.held]
        require(expected and [tuple(r["held_pair"]) for r in aliases] == expected,
                "current real paying pairs differ from the published history")
        for alias in aliases:
            p = tuple(alias["held_pair"])
            require(alias["third"] == next(x for x in law if x not in p), "wrong remaining public distinction")
            if "donors" in alias:
                expected_donors = [{"origin": "start" if i < 32 else "birth", "index": i if i < 32 else i - 31,
                                    "knot": list(t)} for i, t in enumerate(self.joined) if set(p) <= set(t)]
                require(alias["donors"] == expected_donors, "published real donors differ from the preceding roster")
        require(expected == [p for p in combinations(law, 2) if payment(self.joined, law, p)["passes"]],
                "the actual deletion removed a real paying pair")
        return law, expected

    @staticmethod
    def _real_states(u, roster):
        possible = (u | (tail << 27) for tail in range(16))
        return tuple(state for state in possible if all(fits(state, knot) for knot in roster))

    def _bare(self, u, law):
        states = {}
        for x in signed(u):
            plain = self._real_states(x, self.base)
            joined = tuple(s for s in plain if fits(s, J))
            p = x >> 5 & 1
            p2 = str(p) * 2
            require(pair_table(plain) == ["00", "01", "10", "11"]
                    and pair_table(joined) == [w for w in ("00", "01", "10", "11") if w != p2],
                    "input lies outside the registered four-to-three cohort")
            by_phase = {"before": {"real_off": plain, "real_on": joined}}
            if law is not None:
                open_post = tuple(s for s in plain if fits(s, law))
                intact_post = tuple(s for s in joined if fits(s, law))
                require(pair_table(intact_post) == [str(1 - p) + str(p)]
                        and pair_table(open_post) == ["0" + str(p), "1" + str(p)],
                        "the nominated original input has no registered indirect resolution")
                by_phase["after"] = {"real_off": open_post, "real_on": intact_post}
            states[x] = by_phase
        return states

    def _full_states(self, orientation, bare, law):
        a, b = orientation
        sponsors = private_laws(orientation)
        result = {}
        for u, by_phase in bare.items():
            p = u >> 5 & 1
            require((u >> a & 1) == (u >> b & 1) == 1 - p, "the chosen anchors do not supply the signed reading")
            detail = {}
            for phase, contexts in by_phase.items():
                # Four grown real names are free at a fixed complete original. Enumerating all 16 also checks excluded states.
                real_domain = set(contexts["real_off"])
                joined_domain = set(contexts["real_on"])
                released = sorted(real_domain - joined_domain)
                trials = {}
                for arm in ARM_ORDER:
                    real_join, private_join = arm.startswith("real_on"), arm.endswith("private_on")
                    real_laws = self.joined if real_join else self.base
                    private_roster = real_laws + (sponsors if private_join else sponsors[:-1])
                    if phase == "after":
                        private_roster += (law,)
                    witnesses = {}
                    for tail in range(16):
                        state = u | (tail << 27)
                        extensions = []
                        for q, h in product(range(2), repeat=2):
                            full = state | q << Q | h << H
                            if all(fits(full, t) for t in private_roster):
                                require(q == p, "a private extension changed the target value")
                                extensions.append(full)
                        expected = state in (joined_domain if real_join or private_join else real_domain)
                        require(bool(extensions) == expected, "complete-state projection differs from the matched raw arm")
                        if extensions:
                            chosen = state | p << Q | (1 - p) << H
                            require(chosen in extensions and chosen & ((1 << 31) - 1) == state,
                                    "the common constructive private extension changed a real value")
                            witnesses[hex(state)] = [hex(v) for v in extensions]
                    trials[arm] = {"exact_real_states": sorted(witnesses), "private_extensions": witnesses,
                                   "pair_words": pair_table(tuple(int(k, 16) for k in witnesses))}
                if phase == "after":
                    require(released and all(word(s, J) == str(p) * 3 for s in released), "wrong restored real states")
                    require(trials["real_off_private_on"]["exact_real_states"] == trials["real_on_private_on"]["exact_real_states"],
                            "omitting the real J released a state in the privately joined arm")
                detail[phase] = {"raw_J_off": [hex(s) for s in sorted(real_domain)],
                                 "raw_J_on": [hex(s) for s in sorted(joined_domain)],
                                 "removed_by_J": [hex(s) for s in released], "arms": trials}
            result[hex(u)] = {"bit5": p, "anchor_values": [1 - p, 1 - p], "phases": detail}
        return result

    def check(self, row, pair):
        law, aliases = self._public(row)
        u, comp = signed(pair)
        bare = self._bare(u, law)
        anchors = tuple(self._anchors(u, set(law)))
        attempts = []
        baseline = {"rank": row["rank"], "knot": list(law), "signed_originals": [u, comp],
                    "anchor_pairs_eligible": len(anchors), "anchor_orientations_eligible": 2 * len(anchors)}
        # The affirmative real endpoint was already scored by the actual reader. A released state supplies an equal word
        # on J in the real-off branch, so dropping J also preserves faithfulness of the bare endpoint.
        bare_gates = {label: self._append("real_L", context, law, aliases[0])
                      for label, context in (("real_off", self.base), ("real_on", self.joined))}
        require(all(item["passes"] for item in bare_gates.values()), "bare physical gate or its single-law deletion disagrees")
        baseline["bare_gate_trace"] = {label: self._trace(r) for label, r in bare_gates.items()}
        for anchor in anchors:
            for orient in (anchor, anchor[::-1]):
                source = self._source(orient)
                summary = {"anchor_pair": list(anchor), "orientation": list(orient), "source_passes": source["passes"],
                           "control_prefix_trace": [self._trace(r) for r in source["checks"]]}
                attempts.append(summary)
                if not source["passes"]:
                    summary["first_failure"] = self._failure(source["first_failure"])
                    continue
                branches = source["branches"]
                payments = {p: {k: payment(branches[k], law, p) for k in ARM_ORDER} for p in aliases}
                common = [p for p in aliases if all(x["passes"] for x in payments[p].values())]
                summary["common_real_pairs"] = [list(p) for p in common]
                summary["public_payments"] = [{"pair": list(p), "contexts": payments[p]} for p in aliases]
                if not common:
                    summary["first_failure"] = {"kind": "no_common_real_payer"}
                    continue
                payer = common[0]
                post = {}
                for arm in ARM_ORDER:
                    issued = self._append("append_same_L", branches[arm], law, payer)
                    post[arm] = issued
                    if not issued["passes"]:
                        summary["first_failure"] = self._failure({**issued, "context": arm})
                        break
                summary["final_gate_trace"] = {arm: self._trace(r) for arm, r in post.items()}
                if len(post) < len(ARM_ORDER) or not all(r["passes"] for r in post.values()):
                    continue
                # All other common payers append the same literal triple to each roster and have the same whole gate.
                summary["first_failure"] = None
                selection = {"q": Q, "h": H, "anchor_pair": list(anchor), "orientation": list(orient),
                             "source_laws": private_laws(orient), "private_pair_reused": [Q, H],
                             "source_prefix_checks": source["checks"], "public_bare_gates": bare_gates,
                             "selected_public_pair": list(payer), "all_common_public_pairs": common,
                             "payments": [{"pair": list(p), "private_contexts": payments[p]} for p in aliases],
                             "append_same_L": post, "signed_state_tables": self._full_states(orient, bare, law),
                             "real_J_omission_release_with_private_join": 0}
                return {**baseline, "passes": True, "status": "matched", "attempts": attempts, "selection": selection}
        status = "no_eligible_original_anchor_pair" if not anchors else "registered_controls_exhausted"
        return {**baseline, "passes": False, "status": status, "attempts": attempts, "selection": None}


def calibrate():
    """Only the archived cohort exemplar and the four surrogate writes, before any proposed birth 26."""
    blob = B23.read_bytes()
    require(sha256(blob).hexdigest() == B23_SHA, "wrong historical base")
    record = json.loads(blob)
    stage = tuple(map(tuple, record["base"] + record["births"])) + ((5, 22, 28),)
    x = 0xcff8
    ctrl = Control(stage)
    started = perf_counter()
    bare = ctrl._bare(x, None)
    counts = Counter()
    first = None
    for pair in ctrl._anchors(x, set()):
        for orientation in (pair, pair[::-1]):
            result = ctrl._source(orientation)
            if result["passes"]:
                counts["pass"] += 1
                if first is None:
                    state = ctrl._full_states(orientation, bare, None)
                    require(len(state) == 2, "calibration must contain both signs")
                    first = orientation
            else:
                counts[result["first_failure"]["step"]] += 1
    require(first == (19, 0) and counts["pass"] == 27 and sum(counts.values()) == 46,
            "the archived precursor calibration has changed")
    return {"archived_input": hex(x), "first_success_orientation": first, "pre_L_counts": dict(counts),
            "pre_L_prefixes_scored": len(ctrl._proofs), "real_birth26_offers_scored": 0,
            "seconds": round(perf_counter() - started, 4)}


if __name__ == "__main__":
    print(json.dumps(calibrate()), flush=True)
