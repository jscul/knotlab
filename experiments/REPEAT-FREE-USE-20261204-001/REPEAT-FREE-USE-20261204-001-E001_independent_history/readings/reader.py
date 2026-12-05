"""Read one accepted growth prefix at a time for B352."""
from collections import Counter, defaultdict
from hashlib import sha256
import importlib.util
from itertools import combinations, product
import json
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195, Minisat22

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUTPUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / HERE.name


def prior_module(name, ticket, family, relative):
    path = ROOT / "experiments" / ticket / f"{ticket}-E001_{family}" / relative
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SAT = prior_module("repeat_sat", "LOWER-AND-REPEAT-20261204-001", "two_tests", "replication/prospective.py")
PINS = prior_module("repeat_pins", "USE-CONDITIONAL-30-20261204-001", "birth_348", "all_supports.py")
JOINT = prior_module("repeat_joint", "USE-CONDITIONAL-30-20261204-001", "birth_348", "reading/tuple_projector.py")
N = SAT.N_ORIGINAL
FULL = SAT.ORIGINAL_MASK
PAIR_WORDS = tuple(product((0, 1), repeat=2))
REPRESENTATIVE_LIMIT = 1024
ANCHOR_LIMIT = 8
MINIMUM_LIMIT = 8
READING_LIMIT = 32
MAX_BIRTHS = 600
law_digest = JOINT.law_digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def store(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()
    if path.exists():
        require(path.read_bytes() == encoded, f"Previous artifact differs: {path}")
    else:
        with path.open("xb") as handle:
            handle.write(encoded)
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256(encoded).hexdigest()}


def pins(support, word):
    return [SAT.literal(name, word >> name & 1) for name in support]


def query(solver, fixed, names, bits):
    return solver.solve(assumptions=[
        *fixed, *(SAT.literal(name, bit) for name, bit in zip(names, bits, strict=True))
    ])


def complement(mask):
    return ((mask & 1) << 1) | (mask >> 1)


def support_clause(mask):
    return [name + 1 for name in PINS.names(mask)]


def lex_mask(solver, size):
    """Admit smaller names first at the current minimum size."""
    assumptions, chosen = [], []
    for name in range(1, N + 1):
        if solver.solve(assumptions=[*assumptions, name]):
            chosen.append(name)
            assumptions.append(name)
            if len(chosen) == size:
                break
        else:
            assumptions.append(-name)
    require(len(chosen) == size, "Incorrect minimum cardinality")
    return sum(1 << (name - 1) for name in chosen)


def minima(source, anchor, holder, sign, differences, exhaustive):
    """The two greedy minima and first eight cardinality-lexical minima."""
    wrong = SAT.literal(holder, 1 - sign)
    constraints = PINS.inclusion_minimal(differences)
    known = set(constraints)
    require(0 not in known, "Anchor has its wrong sign")

    def counterexample(mask):
        if exhaustive or not source.solve(assumptions=[*pins(PINS.names(mask), anchor), wrong]):
            return 0
        original = SAT.packed(source, N)
        delta = original ^ anchor
        require(delta and not (delta & mask), "Incorrect wrong-sign model")
        if delta not in known:
            known.add(delta)
            constraints.append(delta)
        return delta

    greedy = []
    for order in (range(N), reversed(range(N))):
        mask = FULL
        for name in order:
            freed = mask ^ (1 << name)
            if all(freed & delta for delta in constraints) and not counterexample(freed):
                mask = freed
        require(mask, "Complementary signs require a nonempty support")
        greedy.append(mask)

    shortest = []
    for size in range(1, N + 1):
        bound = CardEnc.atmost(lits=list(range(1, N + 1)), bound=size, encoding=EncType.seqcounter)
        with Minisat22(bootstrap_with=[
            *bound.clauses, *(support_clause(delta) for delta in constraints),
            *([-v for v in support_clause(mask)] for mask in shortest)
        ]) as solver:
            while len(shortest) < MINIMUM_LIMIT and solver.solve():
                mask = lex_mask(solver, size)
                delta = counterexample(mask)
                if delta:
                    solver.add_clause(support_clause(delta))
                else:
                    shortest.append(mask)
                    solver.add_clause([-v for v in support_clause(mask)])
        if len(shortest) == MINIMUM_LIMIT:
            break
    return list(dict.fromkeys([*greedy, *shortest]))


class Reader:
    """Synchronously process each accepted birth before opening another draw."""

    def __init__(self, base):
        self.base, initial_width = JOINT.roster(base)
        require(initial_width == N, "Expected the declared 27 original names")
        self.births = []
        self.width = N
        self.laws = set(self.base)
        self.held = {pair for knot in self.base for pair in combinations(knot, 2)}
        self.before = Cadical195(bootstrap_with=SAT.clauses(self.base))
        self.after = Cadical195(bootstrap_with=SAT.clauses(self.base))
        self.switches = list(range(N + MAX_BIRTHS + 1, N + MAX_BIRTHS + 1 + len(self.base)))
        bound = CardEnc.atmost(lits=self.switches, bound=1, encoding=EncType.seqcounter)
        lower = ([switch, *clause] for switch, knot in zip(self.switches, self.base, strict=True)
                 for clause in SAT.clauses((knot,)))
        self.cut = Cadical195(bootstrap_with=[*lower, *bound.clauses])
        self.domain = None
        self.exhaustive = False
        self.sources, self.prefixes, self.uses = [], [], []
        self.live = defaultdict(list)
        self.counts = Counter()
        self.nearest_incomplete = None
        self.nearest_qualified = None
        self.stop_result = None

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        for solver in (self.before, self.after, self.cut):
            solver.delete()

    def representatives(self):
        if self.exhaustive:
            self.domain = [word for word in self.domain if self.after.solve(assumptions=SAT.pins(word))]
        else:
            found = SAT.original_representatives(self.after, REPRESENTATIVE_LIMIT + 1)
            self.exhaustive = len(found) <= REPRESENTATIVE_LIMIT
            self.domain = found[:REPRESENTATIVE_LIMIT]
        require(self.domain, "A growth prefix lost every original input")
        return self.domain

    def source_states(self, holder, anchors, signs, support):
        """Save both signs before, the licensed signs after, and each full state."""
        row = {}
        support_mask = sum(1 << name for name in support)
        for phase, solver, laws in (
            ("before", self.before, self.base + tuple(self.births[:-1])),
            ("after", self.after, self.base + tuple(self.births)),
        ):
            signed = []
            for word, licensed in zip(anchors, signs, strict=True):
                by_scope = {}
                for label, mask, fixed in (
                    ("complete", FULL, SAT.pins(word)), ("pinned", support_mask, pins(support, word))
                ):
                    states = [None, None]
                    for bit in (0, 1):
                        if query(solver, fixed, (holder,), (bit,)):
                            state = SAT.packed(solver, self.width)
                            require(state & mask == word & mask and state >> holder & 1 == bit
                                    and all(SAT.allows(state, law) for law in laws), "Invalid source state")
                            states[bit] = hex(state)
                    expected = [True, True] if phase == "before" else [licensed == 0, licensed == 1]
                    require([x is not None for x in states] == expected, "Signed source tables disagree")
                    by_scope[label] = states
                signed.append(by_scope)
            row[phase] = signed
        return row

    def source_cut(self, holder, anchor, sign, support):
        if not query(self.cut, pins(support, anchor), (holder,), (1 - sign,)):
            return None
        state = SAT.packed(self.cut, self.width)
        violated = [i for i, law in enumerate(self.base) if not SAT.allows(state, law)]
        require(len(violated) == 1 and all(SAT.allows(state, law) for law in self.births)
                and state >> holder & 1 == 1 - sign
                and JOINT.word_at(state, support) == JOINT.word_at(anchor, support), "Invalid source cut state")
        return {"deleted_start_index": violated[0], "state_hex": hex(state)}

    def register_holder(self, age, knot, holder, new, signed):
        candidates = {}
        for order, (anchor, sign) in enumerate(new[:ANCHOR_LIMIT], 1):
            wrong_mask = 1 << (1 - sign)
            differences = []
            for word, mask in signed.items():
                if mask & wrong_mask:
                    differences.append(word ^ anchor)
                if complement(mask) & wrong_mask:
                    differences.append((FULL ^ word) ^ anchor)
            for mask in minima(self.after, anchor, holder, sign, differences, self.exhaustive):
                key = (mask, anchor & mask, sign)
                if key in candidates:
                    continue
                support = PINS.names(mask)
                witness = self.source_cut(holder, anchor, sign, support)
                candidates[key] = {
                    "source_birth": age, "holder": holder, "source_knot": knot,
                    "anchors": [anchor, FULL ^ anchor], "licensed_signs": [sign, 1 - sign],
                    "source_anchor_order": order, "support": support, "support_mask": mask,
                    "source_singleton_witness": witness,
                }
        ordered = sorted(candidates.values(), key=lambda item: (
            item["source_singleton_witness"] is None, item["source_anchor_order"],
            len(item["support"]), item["support"],
        ))
        rows = ordered[:READING_LIMIT]
        self.counts["source_events"] += 1
        self.counts["determined_complementary_pairs"] += len(new)
        self.counts["source_pin_candidates"] += len(ordered)
        self.counts["source_pin_candidates_truncated"] += len(ordered) - len(rows)
        self.counts["registered_supports"] += len(rows)
        self.counts["registered_supports_with_source_singletons"] += sum(
            row["source_singleton_witness"] is not None for row in rows
        )
        for rank, row in enumerate(rows, 1):
            row["source_rank"] = rank
            row["source_state_width"] = self.width
            row["source_states"] = self.source_states(holder, row["anchors"], row["licensed_signs"], row["support"])
        self.live[holder].extend(rows)
        self.sources.append({
            "source_birth": age, "holder": holder, "source_knot": knot,
            "determined_representatives_and_signs": new,
            "support_candidate_count": len(candidates), "registered": rows,
        })

    def register(self, age, knot):
        holders = [name for name in knot if name >= N]
        if not holders:
            return {"source_eligible_holders": [], "census": "no_grown_incident_holder"}
        words = self.representatives()
        signed = {holder: {} for holder in holders}
        transitions = {holder: [] for holder in holders}
        for word in words:
            fixed = SAT.pins(word)
            require(self.after.solve(assumptions=fixed), "Census returned an impossible original input")
            one_state = set(self.after.get_model())
            for holder in holders:
                sign = int(holder + 1 in one_state)
                if query(self.after, fixed, (holder,), (1 - sign,)):
                    signed[holder][word] = 3
                    continue
                signed[holder][word] = 1 << sign
                if query(self.before, fixed, (holder,), (1 - sign,)):
                    opposite = SAT.pins(FULL ^ word)
                    require(query(self.before, opposite, (holder,), (0,))
                            and query(self.before, opposite, (holder,), (1,))
                            and query(self.after, opposite, (holder,), (1 - sign,))
                            and not query(self.after, opposite, (holder,), (sign,)),
                            "Complementary inputs disagree at the source")
                    transitions[holder].append((word, sign))
        for holder in holders:
            if transitions[holder]:
                self.register_holder(age, knot, holder, transitions[holder], signed[holder])
        return {
            "source_eligible_holders": holders, "census": "exhaustive" if self.exhaustive else "capped",
            "feasible_representatives_examined": len(words),
            "new_pairs_by_holder": {str(holder): len(transitions[holder]) for holder in holders},
        }

    def port_projection(self, row, ports, solver):
        result = []
        for anchor, sign in zip(row["anchors"], row["licensed_signs"], strict=True):
            fixed = [*pins(row["support"], anchor), SAT.literal(row["holder"], sign)]
            result.append(["".join(map(str, values)) for values in PAIR_WORDS if query(solver, fixed, ports, values)])
        require(result[0] == sorted(word.translate(str.maketrans("01", "10")) for word in result[1]),
                "Complementary partner projections disagree")
        return result

    def actual_panel(self, row, age, knot, ports, offer, pre):
        support, holder = row["support"], row["holder"]
        reference = self.base + tuple(self.births[:row["source_birth"]])
        actual = self.base + tuple(self.births)
        post = self.port_projection(row, ports, self.after)
        signs = row["licensed_signs"]
        require(all(after == [pair for pair in before if pair != str(sign) * 2]
                    for before, after, sign in zip(pre, post, signs, strict=True)), "Intact use does not bind")
        results, witnesses = [], []
        for index, switch in enumerate(self.switches):
            answers = []
            for bin_index, (anchor, sign) in enumerate(zip(row["anchors"], signs, strict=True)):
                yes = query(self.cut, [switch, *pins(support, anchor)], ports, (sign, sign))
                answers.append(yes)
                if not yes:
                    continue
                state = SAT.packed(self.cut, self.width)
                ref_hex = row["source_states"]["after"][bin_index]["complete"][sign]
                ref_state = int(ref_hex, 16)
                violated = [i for i, law in enumerate(self.base) if not SAT.allows(state, law)]
                actual_word = JOINT.word_at(state, (holder, *ports))
                require(violated == [index] and all(SAT.allows(state, law) for law in self.births)
                        and actual_word == str(1 - sign) + str(sign) * 2
                        and JOINT.word_at(state, support) == JOINT.word_at(anchor, support)
                        == JOINT.word_at(ref_state, support), "Invalid single-deletion witness")
                require(not self.after.solve(assumptions=SAT.pins(state & FULL)),
                        "Released original input is feasible with its violated starting knot")
                witnesses.append({
                    "deleted_start_indices": [index], "deleted_knot": self.base[index],
                    "bin_index": bin_index, "anchor": anchor, "reference_holder": sign,
                    "reference_state_hex": ref_hex, "actual_state_hex": hex(state),
                    "actual_original_word_hex": hex(state & FULL), "reference_original_word_hex": hex(ref_state & FULL),
                    "actual_holder": 1 - sign, "actual_join_word": actual_word,
                    "equal_word": str(sign) * 3, "support_word": JOINT.word_at(anchor, support),
                    "violated_start_indices": violated, "actual_full_original_word_feasible_intact": False,
                })
            require(answers[0] == answers[1], "Complementary deletion decisions disagree")
            results.append(answers)
        cuts = [i for i, answers in enumerate(results) if answers[0]]
        summary = {
            "use": age, "join": knot, "ports": ports, "sponsor_pair": offer["held_pair"] if offer else None,
            "before_partner_pairs": pre, "after_partner_pairs": post,
            "before_signed_words": [[str(sign) + bits for bits in words] for sign, words in zip(signs, pre, strict=True)],
            "after_signed_words": [[str(sign) + bits for bits in words] for sign, words in zip(signs, post, strict=True)],
            "signed_equal_allowed_by_zero_based_start_index": results, "qualifying_raw_cut_indices": cuts,
        }
        self.cross_panel(row, reference, ports, results, witnesses)
        if not cuts:
            return summary, None
        require(row["source_singleton_witness"] is not None, "A later release contradicts its source screen")
        literal = JOINT.analyze(reference, actual[:-1], actual, support, row["anchors"], holder=holder, ports=ports)
        require(literal["binding"] and literal["raw_8_to_6"] and literal["canonical_knot"]["is_knot"],
                "Literal before/after tables disagree with intact qualification")
        record = {
            "base": self.base, "births": list(self.births), "use": age, "pre_use": age - 1,
            "source_birth": row["source_birth"], "rank": row["source_rank"], "holder": holder,
            "ports": ports, "triple_order": (holder, *ports), "support": support,
            "anchors": row["anchors"], "licensed_signs": signs, "sponsor_pair": summary["sponsor_pair"],
            "use_offer": offer, "source_reading": dict(row), "selected_baseline": summary,
            "qualifying_raw_cut_indices": cuts, "signed_equal_allowed_by_zero_based_start_index": results,
            "actual_witnesses": witnesses, "literal_baseline": literal,
            "complete_stage_sha256": law_digest(actual), "source_stage_sha256": law_digest(reference),
        }
        return summary, record

    def cross_panel(self, row, reference, ports, expected, witnesses):
        """Use another backend and a literal reference sharing only the frozen pins."""
        shared, ref_width = set(row["support"]), row["source_state_width"]
        actual_names = tuple(range(1, self.width + 1))
        ref_names = tuple(v + 1 if v in shared else self.width + v + 1 for v in range(ref_width))
        selectors = list(range(self.width + ref_width + 1, self.width + ref_width + 1 + len(self.base)))
        guarded = ([switch, *clause] for switch, law in zip(selectors, self.base, strict=True)
                   for clause in JOINT.clauses((law,), actual_names))
        formula = [*guarded, *JOINT.clauses(self.births, actual_names), *JOINT.clauses(reference, ref_names)]
        indexed = {(w["deleted_start_indices"][0], w["bin_index"]): w for w in witnesses}
        with Minisat22(bootstrap_with=formula) as solver:
            for index, answers in enumerate(expected):
                deleted = [sel if index == i else -sel for i, sel in enumerate(selectors)]
                for bin_index, (anchor, sign) in enumerate(zip(row["anchors"], row["licensed_signs"], strict=True)):
                    same = [
                        *deleted, *pins(row["support"], anchor),
                        ref_names[row["holder"]] if sign else -ref_names[row["holder"]],
                        *(SAT.literal(name, sign) for name in ports),
                    ]
                    require(solver.solve(assumptions=same) == answers[bin_index],
                            "Literal single-deletion comparison disagrees with the factored test")
                    if answers[bin_index]:
                        witness = indexed[index, bin_index]
                        state = int(witness["actual_state_hex"], 16)
                        ref_state = int(witness["reference_state_hex"], 16)
                        complete = [
                            *same, *(SAT.literal(v, state >> v & 1) for v in range(self.width)),
                            *(lit if ref_state >> v & 1 else -lit for v, lit in enumerate(ref_names)),
                        ]
                        require(solver.solve(assumptions=complete), "Literal release state could not be reproduced")

    def observe(self, knot, offer=None, *, on_positive=None):
        """Pass each positive to on_positive. A truthy result halts at this birth."""
        require(not self.stop_result and len(self.births) < MAX_BIRTHS, "Reader has already stopped")
        knot = JOINT.knot(knot)
        age = len(self.births) + 1
        all_old = max(knot) < self.width
        pending = sorted((row for name in knot for row in self.live[name]),
                         key=lambda r: (r["source_birth"], r["holder"], r["source_rank"]))
        require(knot not in self.laws and max(knot) <= self.width
                and any(pair in self.held for pair in combinations(knot, 2)),
                "Accepted knot is repeated, skipped a name, or has no held pair")
        if offer is not None:
            drawn = tuple(offer["held_pair"])
            require(offer["birth"] == age and tuple(offer["knot"]) == knot and drawn in self.held
                    and tuple(sorted((*drawn, offer["third"]))) == knot and offer["verdict"] == "accepted",
                    "Accepted row does not replay its held-pair offer")
        for clause in SAT.clauses((knot,)):
            self.after.add_clause(clause)
            self.cut.add_clause(clause)
        self.births.append(knot)
        self.laws.add(knot)
        self.width = max(self.width, max(knot) + 1)
        self.held.update(combinations(knot, 2))
        census = self.register(age, knot) if all_old else {
            "source_eligible_holders": [], "census": "fresh_name_preserves_existing_signed_inputs"
        }
        self.prefixes.append({"birth": age, "knot": knot, **census})
        self.counts["births_read"] += 1
        self.counts["all_old_births"] += int(all_old)
        raw_positives = []
        for index, row in enumerate(pending):
            row.setdefault("first_later_incidence", {"birth": age, "knot": knot, "all_old": all_old})
            if not all_old:
                self.counts["fresh_partner_incidence_checks"] += 1
                row["fresh_partner_incidences"] = row.get("fresh_partner_incidences", 0) + 1
                continue
            self.counts["all_old_incidence_checks"] += 1
            row.setdefault("first_all_old_incidence", {"birth": age, "knot": knot})
            ports = tuple(name for name in knot if name != row["holder"])
            pre = self.port_projection(row, ports, self.before)
            score = len(pre[0])
            keys = ("source_birth", "source_rank", "holder", "support", "anchors", "licensed_signs")
            where = {key: row[key] for key in keys}
            if score < 4:
                row["incomplete_all_old_incidences"] = row.get("incomplete_all_old_incidences", 0) + 1
                middle = {**where, "use": age, "actual_knot": knot, "before_partner_pairs": pre,
                          "present_pairs_per_bin": score}
                best = row.get("closest_incomplete")
                if best is None or best["present_pairs_per_bin"] < score:
                    row["closest_incomplete"] = middle
                if self.nearest_incomplete is None or self.nearest_incomplete["present_pairs_per_bin"] < score:
                    self.nearest_incomplete = middle
                continue
            self.counts["eligible_uses"] += 1
            panel, record = self.actual_panel(row, age, knot, ports, offer, pre)
            self.uses.append({**where, **panel})
            row["first_eligible_use"] = panel
            self.live[row["holder"]].remove(row)
            if self.nearest_qualified is None or len(panel["qualifying_raw_cut_indices"]) > len(
                self.nearest_qualified["qualifying_raw_cut_indices"]
            ):
                self.nearest_qualified = {**where, **panel}
            if record is None:
                self.counts["intact_use_no_actual_release"] += 1
                continue
            self.counts["raw_positive_uses"] += 1
            self.counts["released_singletons"] += len(record["qualifying_raw_cut_indices"])
            record["raw_positive_rank"] = self.counts["raw_positive_uses"]
            raw_positives.append(record)
            self.stop_result = on_positive(record) if on_positive else None
            if self.stop_result:
                self.counts["remaining_prior_sources_at_stop_birth"] = len(pending) - index - 1
                break
        for clause in SAT.clauses((knot,)):
            self.before.add_clause(clause)
        return raw_positives

    def summary(self):
        """Exact denominators and the nearest stages evaluated in this run."""
        outcomes = Counter()
        for source in self.sources:
            for row in source["registered"]:
                if "first_eligible_use" in row:
                    positive = bool(row["first_eligible_use"]["qualifying_raw_cut_indices"])
                    reason = "raw_positive" if positive else "no_cut_release"
                elif "first_all_old_incidence" in row:
                    reason = "all_old_incidence_missing_partner_pairs"
                elif "first_later_incidence" in row:
                    reason = "only_fresh_partner_incidences"
                else:
                    reason = "no_later_incidence"
                outcomes[reason] += 1
        count_keys = (
            "births_read", "all_old_births", "source_events", "determined_complementary_pairs",
            "source_pin_candidates", "source_pin_candidates_truncated", "registered_supports",
            "registered_supports_with_source_singletons", "fresh_partner_incidence_checks",
            "all_old_incidence_checks", "eligible_uses", "intact_use_no_actual_release", "raw_positive_uses",
            "released_singletons", "remaining_prior_sources_at_stop_birth",
        )
        return {
            "counts": {key: self.counts[key] for key in count_keys},
            "source_censuses": dict(Counter(row["census"] for row in self.prefixes)),
            "registered_support_outcomes": dict(sorted(outcomes.items())),
            "first_source": {key: self.sources[0][key] for key in ("source_birth", "holder", "source_knot")}
            if self.sources else None,
            "nearest_all_old_incomplete": self.nearest_incomplete,
            "nearest_intact_qualified": self.nearest_qualified,
            "stage_sha256": law_digest(self.base + tuple(self.births)),
            "matched_stop": self.stop_result if self.stop_result else None,
        }
