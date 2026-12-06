"""Exact native and signed spot checks built from archived physical prefixes."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
import sys
from time import perf_counter

from pysat.solvers import Glucose4

from ledger import ORIGINALS, ROOT, digest, packed, require, stage_of


J = ROOT / "research/GROWN-RECURSION-20261205-001J/independent"
ARCHIVED_FIXTURE = ROOT / "research/FREE-TWO-GENERATION-20261205-001/independent"
sys.path.insert(0, str(J))
sys.path.insert(0, str(ARCHIVED_FIXTURE))
import inputs400  # Loads the previously verified independent solver paths.
from chronology370 import whole_gate
from source381 import first_M
from study400 import ReceivingReplay, SourceReplay
sys.path.remove(str(ARCHIVED_FIXTURE))


FLIP = str.maketrans("01", "10")
WORDS = tuple(f"{i:04b}" for i in range(16))
INPUT = tuple(range(ORIGINALS))


def clauses(stage, extra=()):
    return [clause for law in stage for clause in ([v + 1 for v in law], [-v - 1 for v in law])] + list(extra)


def pins(axes, w):
    return [(v + 1) if b == "1" else -(v + 1) for v, b in zip(axes, w, strict=True)]


def covers(stage, axes, assignments=WORDS):
    with Glucose4(bootstrap_with=clauses(stage)) as exact:
        return {w for w in assignments if exact.solve(assumptions=pins(axes, w))}


def omitted(stage, at):
    return stage[:at] + stage[at + 1:]


def model(exact, variables):
    positive = {lit - 1 for lit in exact.get_model() if lit > 0}
    return tuple(v in positive for v in variables)


def original_support(stage, axes, w):
    keep = set()
    with Glucose4(bootstrap_with=clauses(stage)) as exact:
        while exact.solve(assumptions=pins(axes, w)):
            mask = sum(1 << i for i, value in enumerate(model(exact, INPUT)) if value)
            require(mask not in keep, "A projected input enumeration repeated a blocked original word")
            keep.add(mask)
            exact.add_clause([-(v + 1) if mask >> v & 1 else v + 1 for v in INPUT])
    return keep


def all_starting_knots_needed(base):
    width = stage_of(base).width
    selectors = [width + i + 1 for i in range(len(base))]
    guarded = [[-s, *clause] for s, law in zip(selectors, base, strict=True) for clause in clauses((law,))]
    with Glucose4(bootstrap_with=guarded) as exact:
        return all(exact.solve(assumptions=[-selector if selector == s else selector for selector in selectors]
                               + pins(law, "000")) for s, law in zip(selectors, base, strict=True))


def sibling_receipt(basis, stage, axes, words, slot):
    def at(mask):
        return [v + 1 if mask >> v & 1 else -v - 1 for v in INPUT]

    rows = {}
    with Glucose4(bootstrap_with=clauses(stage)) as current:
        for w in words:
            before = original_support(basis, axes, w)
            opposite = w[:slot] + w[slot].translate(FLIP) + w[slot + 1:]
            after = {mask for mask in before if current.solve(assumptions=pins(axes, opposite) + at(mask))}
            require(before and before == after, "A passing word has an original input with no same-input sibling")
            rows[w] = {"same_original_siblings": len(after), "original_ids_sha256": digest(sorted(after))}
    return rows


def fan_counterexample(laws):
    by_pair = defaultdict(set)
    for law in laws:
        for pair in combinations(law, 2):
            by_pair[pair].update(set(law) - set(pair))
    for pair, points in by_pair.items():
        for followers in combinations(sorted(points), 2):
            outsiders = by_pair.get(followers, set()) - set(pair)
            if outsiders:
                other = min(outsiders)
                axes = tuple(sorted((*pair, other)))
                proposed = "".join("1" if name == other else "0" for name in axes)
                if proposed[0] == "1":
                    proposed = proposed.translate(FLIP)
                return axes, proposed
    return None


def confirm_fan(laws, witness):
    axes, w = witness
    require(len(set(w)) == 2 and not covers(laws, axes, (w,)), "The independently derived mixed-word obstruction is not real")


def mark_axes(phase, mark):
    return (tuple(mark["Q"]), tuple(sorted(mark["Q_words"]))) if phase == "initial" else (
        tuple(mark["axes"]), tuple(sorted(mark["words"])))


def canonical_from_excluded(excluded):
    # Independent bit flips send the smaller missing word to 0000. Its
    # complement becomes 1111 under every permutation of the four names.
    require(len(excluded) == 2 and excluded[0].translate(FLIP) == excluded[1], "Noncanonical relation nominated as complementary")
    old = sorted(set(WORDS) - set(excluded))
    return min(tuple(sorted("".join(str(int(w[i]) ^ int(mask[j])) for j, i in enumerate(order)) for w in old))
               for mask in WORDS for order in permutations(range(4)))


def align(axes, signed, predecessor_axes, predecessor_signs):
    fixed = dict(zip(axes, signed, strict=True))
    fits = [sign for sign in predecessor_signs if all(v not in fixed or fixed[v] == val
                                                     for v, val in zip(predecessor_axes, sign, strict=True))]
    require(len(fits) == 1, "Signed upper and prior exclusions lack unique retained-coordinate alignment")
    return fits[0]


def exclusive_restore(stage, axes, w, low_axes, low_w):
    forbidden = [[-p for p in pins(low_axes, low_w)]]
    with Glucose4(bootstrap_with=clauses(stage)) as exact, Glucose4(bootstrap_with=clauses(stage, forbidden)) as no:
        return exact.solve(assumptions=pins(axes, w)) and not no.solve(assumptions=pins(axes, w))


def prior_holder_mates(base, after, marks, axes, signs):
    """For U2 check both older measured grown holders under their own omitted writes."""
    results = {}
    with Glucose4(bootstrap_with=clauses(after)) as current:
        for prior in marks[1:3]:
            label, holder = prior["birth"], prior["holder"]
            require(holder in axes, "An eligible U2 retires a prior grown holder")
            pos = axes.index(holder)
            branch = omitted(after, len(base) + label - 1)
            rows = {}
            for sign in signs:
                returning = original_support(branch, axes, sign)
                reversed_old = sign[:pos] + sign[pos].translate(FLIP) + sign[pos + 1:]
                count = sum(current.solve(assumptions=pins(axes, reversed_old)
                                          + [v + 1 if u >> v & 1 else -v - 1 for v in INPUT]) for u in returning)
                require(count > 0, "A U2 older omission lacks a same-original mate reversing only its read grown distinction")
                rows[sign] = {"returning_originals": len(returning), "mates_keeping_the_new_holder": count}
            results[label] = rows
    return results


def bare_routes(stage, base, marks, phase, axes, signs):
    m, r, u = (marks + (None, None, None))[:3]
    lower, founder = m["D_index"], len(base) + m["J"] - 1
    q_axes, q_signs = mark_axes("initial", m)
    if phase == "initial":
        return {name: sorted(covers(omitted(stage, k), axes, signs))
                for name, k in (("starting", lower), ("introducing", founder))}
    chain = [("M", len(base) + m["birth"] - 1, q_axes, q_signs)]
    if phase in ("use", "passing"):
        r_axes, r_signs = mark_axes("higher", r)
        chain.append(("R", len(base) + r["birth"] - 1, r_axes, r_signs))
    if phase == "passing":
        u_axes, u_signs = mark_axes("use", u)
        chain.append(("U", len(base) + u["birth"] - 1, u_axes, u_signs))
    results = {}
    for w in signs:
        last_axes, last_sign = axes, w
        row = {}
        for label, i, prior_axes, prior_signs in reversed(chain):
            older = align(last_axes, last_sign, prior_axes, prior_signs)
            if label != "M":
                row[label] = exclusive_restore(omitted(stage, i), axes, w, prior_axes, older)
            last_axes, last_sign = prior_axes, older
        for label, i in (("starting", lower), ("introducing", founder)):
            row[label] = exclusive_restore(omitted(stage, i), axes, w, q_axes, last_sign)
        results[w] = row
    return results


def rung_origins(receiving, M, R, U, prefix):
    checker = ROOT / "research/GROWN-RECURSION-20261205-001M/independent"
    sys.path.insert(0, str(checker))
    try:
        from layers404 import Rung, prepare
    finally:
        sys.path.remove(str(checker))
    q, qwords = mark_axes("initial", M)
    r, rwords = mark_axes("higher", R)
    u, uwords = mark_axes("use", U)
    label = U["birth"]
    bare, true, null = f"bare_{label}", f"fresh_true_{label}", f"fresh_null_{label}"
    history = (
        {"axes": q, "words": qwords, "birth": M["birth"], "required_return": ("omit_D", "omit_J")},
        {"axes": r, "words": rwords, "birth": R["birth"], "holder": R["holder"], "required_return": ("bare_R", "fresh_null"),
         "mapping": {w: align(r, w, q, qwords) for w in rwords}},
        {"axes": u, "words": uwords, "birth": label, "holder": U["holder"], "required_return": (bare, null),
         "mapping": {w: align(u, w, r, rwords) for w in uwords}},
    )
    arms, proof = prepare(prefix, U, receiving.cuts, history)
    require(arms and set(arms) == {bare, true, null}, "The actual U did not independently admit its registered matched forks")
    layouts = {k: v.arm for k, v in receiving.arms.items()} | arms
    cuts = receiving.cuts | {bare: (len(prefix) - 1,), true: (), null: (len(prefix) - 1,)}
    return Rung({"stage": prefix, "ancestry": history, "cuts": cuts, "arms": layouts, "mark": U}), proof


class StageAudit:
    """Check every marked finite relation and optionally exact physical/source histories."""

    def __init__(self, *, full_family=False, refusal_sites=1, higher_sites=0, paid_quota=None):
        self.full_family = full_family
        self.refusal_sites = refusal_sites
        self.higher_sites = higher_sites
        self.paid_quota = paid_quota if paid_quota is not None else {"use": 1, "passing": 1}
        self.raw_counts = Counter()
        self.gates = {}
        self.refusals = {}
        self.hits = []
        self.route_replays = {}
        self.base_gate = None

    def gate(self, stage):
        key = digest(stage)
        if key not in self.gates:
            self.gates[key] = whole_gate(stage)
        return self.gates[key]

    def raw(self, before, strand, entry, accepted):
        if not self.full_family:
            return
        phase = entry["phase"]
        _, _, _, third, after_law, disposition, reason = entry["raw"]
        law = tuple(after_law)
        if accepted:
            self.raw_counts["accepted"] += 1
            now_width = stage_of(before).width
            if third < now_width:
                require(covers(before, law, ("000",)) == {"000"}, "An accepted old knot was already an implied law before its recorded birth")
                self.raw_counts["old_equal_predecessors"] += 1
            else:
                require(law[-1] == now_width, "A fresh accepted knot skipped the next original label")
            require(fan_counterexample(strand.laws) is None, "An accepted write contains a three-knot mixed-word obstruction")
        elif disposition == "rejected":
            self.raw_counts[f"rejected_{reason}"] += 1
            after = before + (law,)
            if reason == "three_held_laws":
                missing = fan_counterexample(after)
                require(missing, "A three-written-law refusal lacks its claimed obstruction")
                if not self.refusals.get("fan_example"):
                    confirm_fan(after, missing)
                    self.refusals["fan_example"] = {"stage_sha256": digest(before), "offer": law, "missing": missing}
                self.raw_counts["independent_fan_refusals"] += 1
            elif self.raw_counts[f"sampled_gate_refusals_{phase}"] < self.refusal_sites:
                counterexample = self.gate(after)
                require(not counterexample["passes"], "An independently sampled whole-stage refusal was legal")
                self.raw_counts[f"sampled_gate_refusals_{phase}"] += 1
                self.refusals[f"{phase}/{self.raw_counts[f'sampled_gate_refusals_{phase}']}"] = {
                    "prefix_sha256": digest(before), "offer": law, "counterexample": counterexample}

    def first(self, base, history, payers, *, exhausted=False):
        chosen, _, selective = first_M(base, history, payers, reached_cap=len(history))
        if exhausted:
            require(chosen is None, "An earlier accepted M was missed by the production reader")
        selected = None if chosen is None else {"birth": chosen["birth"], "axes": chosen["axes"], "words": chosen["forbidden"],
                                                "D_index": chosen["lower_index"], "J": chosen["prior_introduction"]["birth"]}
        return selected, selective["counts"]

    def full_routes(self, base, strand, phase, event):
        """Re-run inherited independent actual-only readers up to this positive path."""
        history = strand.laws[len(base):]
        m = strand.markers[0]["birth"]
        cursor = SourceReplay(base, history[:m], strand.payers[:m], complete_controls=True)
        selected = cursor.M
        require(selected["birth"] == m and cursor.M["D_index"] == strand.markers[0]["D_index"]
                and cursor.M["J"] == strand.markers[0]["J"], "Independent paid M selected a different birth, starting knot or introduction")
        if phase == "initial":
            return {"first_M": cursor.M_proof["counts"], "M_sha256": digest(cursor.M)}
        r = strand.markers[1]["birth"]
        for b in range(m, r):
            law, payer = history[b], strand.payers[b]
            third, = set(law) - set(payer)
            hit, _ = cursor.advance(law, payer, third)
            require(bool(hit) == (b + 1 == r), "Independent formation found a different first R")
        chosen = cursor.mark
        require(mark_axes("higher", chosen) == mark_axes("higher", strand.markers[1]), "Independent first R selected a different signed relation")
        if phase == "higher":
            return {"first_M": cursor.M_proof["counts"], "R_birth": r, "R_receiving_layouts": len(cursor.source["arms"]),
                    "prior_R_draws": r - m, "R_sha256": digest(chosen)}
        receiving = ReceivingReplay(cursor.source)
        u = strand.markers[2]["birth"]
        for b in range(r, u):
            law, payer = history[b], strand.payers[b]
            third, = set(law) - set(payer)
            hit, _ = receiving.advance(law, payer, third)
            require(bool(hit) == (b + 1 == u), "Independent receiving found a different first passing-up")
        require(mark_axes("use", receiving.mark) == mark_axes("use", strand.markers[2]), "Independent passing-up selected a different signed relation")
        verified = {"first_M": cursor.M_proof["counts"], "R_birth": r, "U_birth": receiving.age,
                    "before_U_draws": receiving.age - r, "U_matched_layouts": len(receiving.arms), "U_sha256": digest(receiving.mark)}
        if phase == "use":
            return verified
        snapshot = event["certificate"]
        rung, fork = rung_origins(receiving, *strand.markers[:3], base + history[:u])
        for e in snapshot["events"][u:]:
            proof = rung.advance(e)
            require(bool(proof["issue"]) == (e["birth"] == strand.birth), "Independent paid U2 chronology found a different first second transfer")
        require(rung.selected and mark_axes("passing", rung.selected) == mark_axes("passing", strand.markers[-1]),
                "Independent second passing-up selected a different signed relation")
        return verified | {"U2_birth": rung.age, "U2_exact_matched_layouts": len(rung.arms), "U2_anchors": fork["anchors"],
                           "U2_selected_sha256": digest(rung.selected), "U2_accepted_replay": rung.age - u}

    def mark(self, base, strand, entry):
        began = perf_counter()
        phase, mark = entry["phase"], entry["mark"]
        axes, excluded = mark_axes(phase, mark)
        require(len(axes) == len(set(axes)) == 4 and len(excluded) == 2 and excluded[0].translate(FLIP) == excluded[1],
                "A mark changed its four measured names or complementary signs")
        after, before = strand.laws, strand.laws[:-1]
        first, second = covers(before, axes), covers(after, axes)
        require(first == set(WORDS) and second == first - set(excluded)
                and all(len({w[:i] + w[i + 1:] for w in second}) == 8 for i in range(4)),
                "A credited passing-up lacks its exact canonical 16-to-14 signed relation")
        offer = strand.last["accepted_event"]
        if phase == "initial":
            g, introduced = mark["g"], mark["J"]
            require(set(axes) <= set(INPUT) and g >= ORIGINALS and g in offer["knot"] and 0 < introduced < strand.birth
                    and g == stage_of(after[:len(base) + introduced - 1]).width
                    and g in after[len(base) + introduced - 1], "An initial mark did not use an earlier genuinely grown upper name")
        else:
            holder, born, slot = mark["holder"], mark["holder_birth"], mark["slot"]
            prior_phase = {"higher": "initial", "use": "higher", "passing": "use"}[phase]
            original_axes, _ = mark_axes(prior_phase, strand.markers[-2])
            require(0 <= slot < 4 and axes == original_axes[:slot] + (holder,) + original_axes[slot + 1:]
                    and holder == axes[slot] and original_axes[slot] in INPUT and holder not in original_axes
                    and strand.markers[-2]["birth"] < born < strand.birth and holder in offer["knot"]
                    and holder == stage_of(after[:len(base) + born - 1]).width and holder in after[len(base) + born - 1],
                    "A receiving mark misidentifies its replaced original, fresh holder, or direct paid use")
        proof = {"phase": phase, "path": entry["path"], "birth": strand.birth, "paid_knot": offer["knot"],
                 "axes": axes, "excluded": excluded, "stage_sha256": digest(after)}
        returns = bare_routes(after, base, strand.markers, phase, axes, excluded)
        if phase == "initial":
            require(all(tuple(ws) == excluded for ws in returns.values()), "Initial mark lacks both literal signed restorations")
        else:
            require(all(all(cases.values()) for cases in returns.values()), "Passing mark lacks sought earlier signs or has a literal bypass")
        proof["literal_signed_cuts"] = returns
        if phase in ("use", "passing"):
            proof["siblings"] = sibling_receipt(before, after, axes, excluded, mark["slot"])
            shape = canonical_from_excluded(excluded)
            require(all(canonical_from_excluded(mark_axes(ph, r)[1]) == shape
                        for ph, r in zip(("initial", "higher", "use"), strand.markers[:-1], strict=False)),
                    "Canonical signature changes under permitted relabellings")
            grade = entry["novelty"]
            require(grade["relation_status"] == "equivalent_to_prior" and grade["status"] != "distinct_relation",
                    "A shape-equivalent signed quartet was graded a distinct prior relation")
            proof["same_relational_type_as_all_marked_predecessors"] = True
        if phase == "passing":
            proof["prior_holder_mates"] = prior_holder_mates(base, after, strand.markers, axes, excluded)
        if phase in ("use", "passing"):
            cert = entry["certificate"]
            require(cert["age"] == strand.birth and cert["raw_draws"] == strand.raw and packed(cert["stage"]) == packed(after)
                    and len(cert["marks"]) == len(strand.markers) and packed([m["decision"] for m in cert["marks"]]) == packed(strand.markers)
                    and tuple(tuple(r["held_pair"]) for r in cert["events"]) == strand.payers,
                    "The full scientific snapshot belongs to another physical branch")
        key = phase, proof["stage_sha256"]
        confirm_paid = self.paid_quota.get(phase, 0) > 0
        confirm_early = phase not in ("use", "passing") and self.full_family and self.higher_sites > 0
        if key in self.route_replays or confirm_paid or confirm_early:
            if key not in self.route_replays:
                self.route_replays[key] = self.full_routes(base, strand, phase, entry)
                if confirm_paid:
                    self.paid_quota[phase] -= 1
                else:
                    self.higher_sites -= 1
            proof["reader_replay"] = self.route_replays[key]
        proof["check_seconds"] = perf_counter() - began
        self.hits.append(proof)

    def complete(self, base, leaves):
        if base:
            require(all_starting_knots_needed(base), "A nominated starting knot is redundant in the literal lower roster")
            self.raw_counts["starting_law_omissions_checked"] = len(base)
        if self.full_family and base:
            self.base_gate = self.gate(base)
            require(self.base_gate["passes"], "The independently tested lower stage fails the native gate")
            for outcome, _, s in leaves:
                require(self.gate(s.laws)["passes"], "An independently tested terminal physical prefix fails the native gate")
                if s.phase == "initial" and outcome != "first_hit" and s.birth and self.higher_sites:
                    key = "no_M", digest(s.laws)
                    if key not in self.route_replays:
                        _, coverage = self.first(base, s.laws[len(base):], s.payers, exhausted=True)
                        self.route_replays[key] = coverage
                    self.higher_sites -= 1

    def summary(self):
        return {"all_accepted_prefixes_follow_from_endpoint_gates_and_old_equal_evidence": self.full_family,
                "full_endpoint_gate_count": sum(g["passes"] for g in self.gates.values()),
                "native_counts": dict(self.raw_counts), "refusal_checks": self.refusals, "signed_marks": self.hits,
                "earlier_selection_replays": [{"phase": k[0], "stage_sha256": k[1], "result": v} for k, v in self.route_replays.items()]}
