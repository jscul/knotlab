"""Independent finite replay for the continuation from the birth of distinction 126."""

from collections import Counter, defaultdict
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical195, Glucose3


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREDECESSOR = ROOT / "research/PROSPECTIVE-HOLDER-20261204-001/independent"
sys.path.insert(0, str(PREDECESSOR))
from engine import CONTINUATION_SEED, INPUTS, atomic_record, exact, offer_support, projected_holder, signed_twins
from run import FIRST_USE, FIRST_USE_SHA, SELECTED_SHA, continuation
sys.path.pop(0)


HOLDER = 126
INTRODUCTION = 275
HORIZON = 600
INTRODUCING_KNOT = (3, 27, HOLDER)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_hashed(path, checksum):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == checksum, f"Archived receipt changed: {path}")
    return json.loads(raw)


def read_hashed_gzip(path, checksum):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == checksum, f"Compressed replay receipt changed: {path}")
    return json.loads(gzip.decompress(raw))


def anchor():
    selected, base, _, parent, births, receipt = continuation()
    require(parent["use"] == len(births) == INTRODUCTION and births[-1] == INTRODUCING_KNOT
            and parent["determined_at"] == INTRODUCTION - 1 and selected["holder"] == 27,
            "The predecessor is not the sealed birth which used 27 and introduced 126")
    return base, births, receipt


def initial_domain(base, fixed):
    roster = base + fixed
    original_27 = projected_holder(roster[:-1], 27)
    holder_126 = projected_holder(roster, HOLDER)
    require(all(m in (1, 2) for m in original_27.values()), "The previous holder is not determined before the anchor")
    expected = {}
    for word, mask in original_27.items():
        name_3 = (word >> 3) & 1
        sign_27 = mask - 1
        expected[word] = 1 << (1 - name_3) if name_3 == sign_27 else 3
    require(holder_126 == expected and Counter(holder_126.values()) == {1: 250, 2: 250, 3: 326},
            "The existing full-input word identities or their anchor values differ")
    return holder_126


def boundary(base, fixed, suffix):
    """A terminal pair rules out the event or bisection brackets its earliest birth."""
    held = base + fixed
    terminal = held + suffix
    witness = exact.reading_disagreement(terminal, INPUTS, HOLDER)
    if witness is not None:
        signed_twins(witness, terminal, HOLDER)
        return {"determined_at": None, "post_determination_use": None, "terminal_counterexample_hex": witness,
                "terminal_original_input": int(witness[0], 16) & ((1 << len(INPUTS)) - 1)}
    lo, hi = 1, len(suffix)
    require(bool(suffix) and exact.reading_disagreement(held, INPUTS, HOLDER) is not None,
            "The alleged later determination already held at the sealed introduction")
    while lo < hi:
        mid = (lo + hi) // 2
        if exact.reading_disagreement(held + suffix[:mid], INPUTS, HOLDER) is None:
            hi = mid
        else:
            lo = mid + 1
    time = INTRODUCTION + lo
    before = held + suffix[:lo - 1]
    knot = suffix[lo - 1]
    witness = exact.reading_disagreement(before, INPUTS, HOLDER)
    require(witness is not None and exact.reading_disagreement(before + (knot,), INPUTS, HOLDER) is None,
            "The earliest determination does not reproduce at its adjacent single prefixes")
    signed_twins(witness, before, HOLDER)
    require(set(knot) <= set(exact.names(before)), "A fresh-third birth preserves all older assignments and cannot fix holder 126")
    use_at = next((i for i in range(lo, len(suffix)) if HOLDER in suffix[i]), None)
    return {"determined_at": time, "determining_knot": knot, "determining_held_pairs": offer_support(before, knot),
            "before_counterexample_hex": witness, "before_counterexample_original_input": int(witness[0], 16) & ((1 << len(INPUTS)) - 1),
            "post_determination_use": None if use_at is None else INTRODUCTION + 1 + use_at,
            "using_knot": None if use_at is None else suffix[use_at]}


def verify_timing(result, suffix_length, declared_determination, declared_use):
    actual = result["determined_at"], result["post_determination_use"]
    require(actual == (declared_determination, declared_use), "Independent replay found different event positions")
    observed_through = INTRODUCTION + suffix_length
    require(0 < suffix_length <= HORIZON and (observed_through == declared_use if declared_use else suffix_length == HORIZON),
            "The recorded continuation did not stop at its first subsequent use or the full 600-birth cap")
    if declared_determination is not None:
        require(INTRODUCTION < declared_determination <= observed_through,
                "The determination falls outside the common observation window")
    if declared_use is not None:
        require(declared_determination is not None and declared_determination < declared_use,
                "The first later use must fall strictly after the determining birth")


def domain_transition(before, after):
    require(after.keys() <= before.keys() and all(not signs & ~before[word] for word, signs in after.items()),
            "An added birth created an older original input or restored an excluded holder value")
    counts = Counter((start, after.get(word, 0)) for word, start in before.items())
    categories = {"before_words": len(before), "after_words": len(after),
                  "open_stays_open": counts[3, 3], "open_resolved_to_0": counts[3, 1], "open_resolved_to_1": counts[3, 2],
                  "open_input_lost": counts[3, 0], "initially_zero_kept": counts[1, 1], "initially_one_kept": counts[2, 2],
                  "initially_zero_lost": counts[1, 0], "initially_one_lost": counts[2, 0]}
    return {"categories": categories, "mask_transition": [[start, end, n] for (start, end), n in sorted(counts.items())]}


def age_domains(base, fixed, suffix, result):
    initial = initial_domain(base, fixed)
    complete = fixed + suffix
    event = result["determined_at"]
    use = result["post_determination_use"]
    checkpoint = event or len(complete)

    def read_stage(time):
        return projected_holder(base + complete[:time], HOLDER)

    focus = read_stage(checkpoint)
    previous = None if event is None else read_stage(event - 1)
    preuse = None if use is None else (focus if use - 1 == event else read_stage(use - 1))
    afteruse = None if use is None else read_stage(use)
    for earlier, later in zip((initial, previous, focus, preuse), (focus, focus, preuse, afteruse), strict=True):
        if earlier is not None and later is not None:
            domain_transition(earlier, later)
    terminal = None if use is not None or checkpoint == len(complete) else read_stage(len(complete))
    if terminal is not None:
        domain_transition(focus, terminal)
    rows = [[word, mask, focus.get(word, 0), None if previous is None else previous.get(word, 0),
             None if preuse is None else preuse.get(word, 0), None if afteruse is None else afteruse.get(word, 0),
             None if terminal is None else terminal.get(word, 0)] for word, mask in sorted(initial.items())]
    return {"initial_and_checkpoint": domain_transition(initial, focus),
            "checkpoint_birth": checkpoint, "pre_determination_to_determination": None if previous is None else domain_transition(previous, focus),
            "across_use": None if preuse is None else domain_transition(preuse, afteruse),
            "columns": ("raw_original_input", "at_275", "at_determination_or_cap", "just_before_determination",
                        "before_first_subsequent_use", "after_first_subsequent_use", "cap_if_determined_without_use"),
            "rows": rows, "independent_rows_sha256": exact.stamp(rows)}


def first_sign_losses(anchor_stage, suffix, initial, terminal):
    """Independently locate the first absent prefix for every sign lost by the cap."""
    terminal_birth = INTRODUCTION + len(suffix)
    first_guard = max(exact.names(anchor_stage + suffix)) + 2
    guards = tuple(range(first_guard, first_guard + len(suffix)))
    cnf = list(exact.nae(anchor_stage))
    for i, (guard, law) in enumerate(zip(guards, suffix, strict=True)):
        cnf.extend((-guard, *clause) for clause in exact.nae((law,)))
        if i:
            cnf.append((-guard, guards[i - 1]))

    lost, initial_models = [], 0
    with Glucose3(bootstrap_with=cnf) as solver:
        for word, allowed in sorted(initial.items()):
            original = exact.pins(INPUTS, exact.as_word(word, INPUTS))
            ending = terminal.get(word, 0)
            for bit in (0, 1):
                bitmask = 1 << bit
                if not allowed & bitmask:
                    continue
                initial_models += 1
                if ending & bitmask:
                    continue
                fixed = original + exact.pins((HOLDER,), str(bit))

                def feasible(time):
                    enabled = () if time == INTRODUCTION else (guards[time - INTRODUCTION - 1],)
                    return solver.solve(assumptions=fixed + enabled)

                lower, upper = INTRODUCTION + 1, terminal_birth
                while lower < upper:
                    mid = (lower + upper) // 2
                    if feasible(mid):
                        lower = mid + 1
                    else:
                        upper = mid
                require(feasible(lower - 1) and not feasible(lower), "An individual lost sign does not bracket its reported first absent prefix")
                loss_stage = anchor_stage + suffix[:lower - INTRODUCTION - 1]
                losing_knot = suffix[lower - INTRODUCTION - 1]
                require(set(losing_knot) <= set(exact.names(loss_stage)), "A birth on one fresh third cannot remove a complete older word and sign")
                lost.append([word, bit, lower])
    sign_times = {(word, sign): birth for word, sign, birth in lost}
    intervals = []
    for word, allowed in sorted(initial.items()):
        if allowed == 3 and (word, 0) in sign_times and (word, 1) in sign_times:
            a, b = (sign_times[word, i] for i in (0, 1))
            if a != b:
                intervals.append([word, 1 if a < b else 0, min(a, b), max(a, b)])
    return {"initial_word_signs": initial_models, "lost_word_signs": len(lost), "lost_sign_rows": lost,
            "lost_sign_rows_sha256": exact.stamp(lost), "resolved_before_later_extinction": intervals,
            "resolved_before_later_extinction_columns": ("raw_input", "retained_sign", "first_unique_birth", "first_infeasible_birth")}


def solo_flip(stage, projected):
    """Changing 126 alone is possible iff the partners in each incident triple differ."""
    opposite_partners = [tuple(x for x in law if x != HOLDER) for law in stage if HOLDER in law]
    clauses = list(exact.nae(stage))
    for a, b in opposite_partners:
        clauses.extend(((a + 1, b + 1), (-a - 1, -b - 1)))
    clauses.append((-HOLDER - 1,))
    open_inputs = [word for word, mask in projected.items() if mask == 3]
    solo, sample = [], None
    width = max(exact.names(stage)) + 1
    with Glucose3(bootstrap_with=clauses) as solver:
        for word in sorted(open_inputs):
            pins = exact.pins(INPUTS, exact.as_word(word, INPUTS))
            if not solver.solve(assumptions=pins):
                continue
            current = exact.model(solver, width)
            flip = current | (1 << HOLDER)
            require(signed_twins((current, flip), stage, HOLDER) == 1 << HOLDER and not current & (1 << HOLDER),
                    "An alleged hold-fixed solo pair differs outside 126 or repeats its sign")
            solo.append(word)
            if sample is None:
                sample = [hex(current), hex(flip)]
    return {"inside_126_incident_triples": len(opposite_partners), "terminal_open_inputs": len(open_inputs),
            "solo_flip_possible_inputs": len(solo), "open_inputs_requiring_another_change": len(open_inputs) - len(solo),
            "original_words_with_solo_flip": solo, "sample_opposite_states_hex": sample}


class OfferReplay:
    """Keep the established names, written triples and pairs of the exact recorded stage."""

    def __init__(self, stage):
        self.stage = []
        self.written = set()
        self.follow = defaultdict(set)
        self.centres = defaultdict(set)
        self.names = set()
        for knot in stage:
            self.accept(knot)

    def accept(self, knot):
        self.stage.append(knot)
        self.written.add(knot)
        self.names.update(knot)
        for remaining in knot:
            pair = tuple(x for x in knot if x != remaining)
            self.follow[pair].add(remaining)
            self.centres[remaining].add(pair)

    def structural_refusal(self, knot):
        # At x=y=0 the first two laws force u=v=1. The third then forces w=0.
        # The missing class on (x,y,w) is mixed, whether or not that triple is written.
        def obstruction(centre, left, right, last):
            x, y = centre
            xyu = tuple(sorted((x, y, left)))
            xyv = tuple(sorted((x, y, right)))
            uvw = tuple(sorted((left, right, last)))
            require(len({x, y, left, right, last}) == 5 and all(k == knot or k in self.written for k in (xyu, xyv, uvw)),
                    "A local gate contradiction uses an unavailable law or identifies two distinct roles")
            triple = tuple(sorted((x, y, last)))
            return {"triple": triple, "missing_word": "".join("1" if q == last else "0" for q in triple),
                    "laws": (xyu, xyv, uvw)}

        for fresh_or_third in knot:
            pair = tuple(x for x in knot if x != fresh_or_third)
            for follower in sorted(self.follow.get(pair, ())):
                edge = tuple(sorted((follower, fresh_or_third)))
                for last in sorted(self.follow.get(edge, ())):
                    if last not in pair:
                        return obstruction(pair, follower, fresh_or_third, last)
            left, right = pair
            for centre in sorted(self.centres.get(left, set()) & self.centres.get(right, set())):
                if fresh_or_third not in centre:
                    return obstruction(centre, left, right, fresh_or_third)
        return None


def replay_offers(pre_275, from_274, recorded_counts, trace=None, certify_rejections=True):
    """Consume the same RNG across 275 and match the written accepted draws."""
    tracker = OfferReplay(pre_275)
    rng = Random(CONTINUATION_SEED)
    accepted = iter(from_274)
    expected = next(accepted, None)
    cached = {}
    counts = Counter()
    evidence = []
    positions, rows = [], []
    expected_draws = recorded_counts["raw_offers"]
    if trace is not None:
        require(trace["seed"] == CONTINUATION_SEED and len(trace["raw_offers"]) == expected_draws,
                "The raw sampler trace does not have the frozen seed or number of draws")
    for raw_index in range(1, expected_draws + 1):
        require(expected is not None, "A raw offer appears past the registered last accepted birth")
        a, b = rng.choice(sorted(tracker.follow))
        width = max(tracker.names) + 1
        c = rng.randrange(width) if rng.random() < 0.9 else width
        proposal = tuple(sorted((a, b, c)))
        repeated = c in (a, b) or proposal in tracker.written
        verdict = "repeat" if repeated else ("accepted" if proposal == expected else "rejected")
        next_birth = INTRODUCTION + counts["accepted_births"]
        if trace is not None:
            recorded = trace["raw_offers"][raw_index - 1]
            require(recorded[:-1] == [raw_index, next_birth, [a, b], c, list(proposal), verdict],
                    f"The reproduced raw draw or disposition differs at offer {raw_index}")
            reason = recorded[-1]
            if not repeated:
                rows.append([next_birth, list(proposal), verdict == "accepted", reason])
                counts[verdict + "_" + reason] += 1
        if repeated:
            counts["repeat_offers"] += 1
            continue
        if proposal == expected:
            tracker.accept(proposal)
            positions.append([next_birth, raw_index])
            counts["accepted_births"] += 1
            expected = next(accepted, None)
            continue
        counts["rejected_offers"] += 1
        if not certify_rejections:
            continue
        obstruction = tracker.structural_refusal(proposal)
        witness_type = "local_3_law"
        if obstruction is None:
            previous = cached.get(proposal)
            if previous and (previous["missing_word"] not in ("000", "111") or tuple(previous["triple"]) not in tracker.written):
                obstruction, witness_type = previous, "persistent_missing_word"
            else:
                issued = exact.prior().previous_gate()(tuple(tracker.stage) + (proposal,))
                require(not issued["passes"], f"Nonduplicate raw offer {raw_index} should have been accepted: {proposal}")
                obstruction = dict(issued)
                if "missing_word" in obstruction:
                    obstruction["missing_word"] = "".join(map(str, obstruction["missing_word"]))
                    with Glucose3(bootstrap_with=list(exact.nae(tuple(tracker.stage) + (proposal,)))) as solver:
                        require(not solver.solve(assumptions=exact.pins(obstruction["triple"], obstruction["missing_word"])),
                                "The exact reported rejection is realizable in a separate SAT model")
                    require(obstruction["missing_word"] not in ("000", "111") or tuple(obstruction["triple"]) not in tracker.written,
                            "A rejection used an equal word on an already written knot")
                    cached[proposal] = obstruction
                witness_type = "exact_projection"
        counts[witness_type] += 1
        evidence.append({"raw_offer": raw_index, "accepted_before": counts["accepted_births"], "proposal": proposal,
                         "kind": witness_type, "obstruction": obstruction})
    require(expected is None and counts["accepted_births"] == len(from_274)
            and all(counts[key] == recorded_counts[key] for key in ("repeat_offers", "rejected_offers")),
            "Registered raw counters differ from the reconstructed seed stream")
    if trace is not None:
        require(trace["nonrepeat"] == rows and trace["nonrepeat_sha256"] == exact.stamp(rows)
                and trace["accepted_draw_positions"] == positions
                and all(counts[k] == n for k, n in recorded_counts.items()
                        if k.startswith(("accepted_", "rejected_")) and not k.endswith("batches")),
                "Nonrepeat offer ledger, accepted draw positions or gate-reason counts differ")
    return {"initial_seed": CONTINUATION_SEED, "raw_offers": recorded_counts["raw_offers"], "counts": dict(counts),
            "all_rejected_offers_independently_certified": certify_rejections,
            "rejection_certificate_sha256": exact.stamp(evidence), "representative_rejected_offers": evidence[:3]}


def endpoint_projection(stage):
    """Check the full truth tables with a freshly generated state bank and raw SAT assumptions."""
    names = exact.names(stage)
    require(names == tuple(range(len(names))), "The real history has a gap in raw distinctions")
    width = len(names)
    written = set(stage)
    ones, full = [0] * width, 0
    witnesses = set()
    queries = 0
    preferences = Random(49261)
    with Glucose3(bootstrap_with=list(exact.nae(stage))) as solver:
        def retain():
            nonlocal full
            model = exact.model(solver, width)
            if model in witnesses:
                return
            require(exact.valid(model, stage), "A terminal projection sample violates a full-stage law")
            witnesses.add(model)
            column = 1 << full.bit_count()
            full |= column | (column << 1)
            for name in names:
                ones[name] |= column if model & (1 << name) else column << 1

        for _ in range(128):
            solver.set_phases([i + 1 if preferences.getrandbits(1) else -i - 1 for i in names])
            require(solver.solve(), "The exact registered endpoint is empty")
            retain()
        for a, b, c in combinations(names, 3):
            a_zero = full ^ ones[a]
            b_zero, c_zero = full ^ ones[b], full ^ ones[c]
            if (a_zero & b_zero & ones[c] and a_zero & ones[b] & c_zero and a_zero & ones[b] & ones[c]
                    and (a_zero & b_zero & c_zero or (a, b, c) in written)):
                continue
            triple = (a, b, c)
            for word in (("001", "010", "011") if triple in written else ("000", "001", "010", "011")):
                matching = full
                for name, digit in zip(triple, word, strict=True):
                    matching &= ones[name] if digit == "1" else full ^ ones[name]
                if not matching:
                    require(solver.solve(assumptions=exact.pins(triple, word)), f"Required terminal word is absent on {triple}: {word}")
                    retain()
                    queries += 1
    return {"distinct_states_sampled_and_complemented": len(witnesses), "assumption_word_queries": queries,
            "triple_tables": width * (width - 1) * (width - 2) // 6}


def accepted_prefixes(anchor_stage, suffix):
    """Certify every accepted stage from the endpoint and the whole predecessor states."""
    terminal = endpoint_projection(anchor_stage + suffix)
    tracker = OfferReplay(anchor_stage)
    witnesses = []
    with Cadical195(bootstrap_with=list(exact.nae(anchor_stage))) as solver:
        for index, knot in enumerate(suffix, INTRODUCTION + 1):
            new = set(knot) - tracker.names
            require(knot not in tracker.written and new in (set(), {max(tracker.names) + 1})
                    and any(pair in tracker.follow for pair in combinations(knot, 2)),
                    f"Accepted birth {index} has no legal held-pair proposal")
            if not new:
                # Every missing mixed word would persist to the endpoint. A missing
                # equal word can persist legally only if its law is later written.
                require(solver.solve(assumptions=exact.pins(knot, "000")), f"Birth {index} was an already implied unlaid knot")
                state = exact.model(solver, max(tracker.names) + 1)
                require(exact.valid(state, tracker.stage) and exact.as_word(state, knot) == "000",
                        "The earlier equal-word model violates the actual prefix")
                witnesses.append([index, hex(state)])
            for clause in exact.nae((knot,)):
                solver.add_clause(clause)
            tracker.accept(knot)
    return {"additional_accepted_births_certified": len(suffix), "old_name_predecessors_checked": len(witnesses),
            "predecessor_state_witnesses_sha256": exact.stamp(witnesses), "terminal_projection": terminal}


def withdrawn_interface(stage, actual, solo, previous_275):
    """Remove the holder laws and test the exact original-input and 126 interface."""
    incident = tuple(k for k in stage if HOLDER in k)
    require(incident in ((INTRODUCING_KNOT,), (INTRODUCING_KNOT, (27, 28, HOLDER))),
            "The observed explanation requires the one or two registered holder laws")
    kept = tuple(k for k in stage if HOLDER not in k)
    prior_signs = projected_holder(previous_275, 27)
    surviving_signs = projected_holder(kept, 27)
    require(surviving_signs.keys() == actual.keys()
            and all(s in (1, 2) and s == prior_signs[word] for word, s in surviving_signs.items()),
            "Removing both 126 laws altered original-word survival or the already determined sign of 27")

    companions = tuple(x for knot in incident for x in knot if x not in (27, HOLDER))
    guards = [clause for x in companions for clause in ((x + 1, 27 + 1), (-x - 1, -27 - 1))]
    opportunities = []
    expected = {}
    with Cadical195(bootstrap_with=list(exact.nae(kept)) + guards) as solver:
        for word, mask_27 in sorted(surviving_signs.items()):
            pins = exact.pins(INPUTS, exact.as_word(word, INPUTS))
            if solver.solve(assumptions=pins):
                expected[word] = 3
                opportunities.append(word)
            else:
                expected[word] = 1 << (2 - mask_27)
    require(expected == actual and opportunities == solo["original_words_with_solo_flip"],
            "The withheld-interface prediction does not reproduce openness, solo changes or complementary forced signs")
    return {"same_original_words_with_holder_126_laws_removed": True, "feasible_original_inputs": len(expected),
            "holder_27_values_unchanged_since_274": True, "open_iff_all_listed_companions_can_be_opposite_27": companions,
            "words_matching_solo_inequalities": len(opportunities), "others_force_126_opposite_27": len(expected) - len(opportunities),
            "interface_word_and_sign_sha256": exact.stamp(sorted(expected.items()))}
