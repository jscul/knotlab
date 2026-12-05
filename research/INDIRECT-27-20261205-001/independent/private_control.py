"""Exact funding, legal prefixes and complete-state replay for a fixed private arm."""

from itertools import combinations, product
import sys

from physical import B, GROWN, H, J, ORIGINALS, ORIGINAL_MASK, Project, ROOT, held, mask, obeys, require, word

sys.path.insert(0, str(ROOT/"research/REPAIR-QUARTET-24-20261205-001/independent"))
from finite import gate as whole_stage
sys.path.pop(0)


Q, HELPER = 31, 32
GROWN_WORDS = tuple("".join(bits) for bits in product("01", repeat=len(GROWN)))
PHYSICAL = (1 << 31) - 1


def anchor_menu(stage, offer, start):
    barred = {5, *offer}
    eligible_original = [v for v in ORIGINALS if v not in barred and (start >> v & 1) != (start >> 5 & 1)]
    return [pair for pair in combinations(eligible_original, 2) if any(set(pair) <= set(knot) for knot in stage)]


def recipe(anchors):
    a, b = anchors
    pair = tuple(sorted(anchors))
    return [(tuple(sorted((a, b, Q))), pair, True),
            ((a, Q, HELPER), (a, Q), True),
            (tuple(sorted((Q, HELPER, H))), (Q, HELPER), False),
            (tuple(sorted((Q, H, B))), (H, Q), False)]


def funding(prior, offer, pair, fresh):
    distinctions = {v for knot in prior for v in knot}
    added = sorted(set(offer) - distinctions)
    expected = [max(distinctions) + 1] if fresh else []
    donors = [{"position": i, "knot": knot} for i, knot in enumerate(prior) if set(pair) <= set(knot)]
    return {"offer": offer, "paid_pair": pair, "donors": donors, "introduced": added,
            "passes": bool(donors) and offer not in prior and set(pair) < set(offer) and added == expected}


def append_check(prior, law, pair, fresh, context, step):
    debit = funding(prior, law, pair, fresh)
    result = {"step": step, "context": context, "law": law, "funding": debit, "passes": debit["passes"]}
    if debit["passes"]:
        gate = whole_stage(prior + (law,))
        result.update(exact_gate=gate, passes=gate["passes"])
    return result


class IndependentControls:
    def __init__(self, parent):
        self.parent = parent
        self.raw = {"real_off": parent, "real_on": parent + (J,)}
        self.source_checks = {}

    def source(self, orientation):
        if orientation in self.source_checks:
            return self.source_checks[orientation]
        current = dict(self.raw)
        checks = []
        template = recipe(orientation)
        for step, (law, pair, fresh) in zip(("read_5", "introduce_h", "attach_27", "private_join"), template, strict=True):
            for arm, stage in current.items():
                verdict = append_check(stage, law, pair, fresh, arm, step)
                checks.append(verdict)
                if not verdict["passes"]:
                    result = {"passes": False, "checks": checks, "first_failure": verdict}
                    self.source_checks[orientation] = result
                    return result
                current[arm] = stage + (law,)
        branches = {f"{arm}_private_{flag}": prior if flag == "on" else prior[:-1]
                    for arm, prior in current.items() for flag in ("off", "on")}
        for stage in branches.values():
            require([k for k in stage if {Q, HELPER} <= set(k)] == [template[1][0], template[2][0]],
                    "The wholly private paying pair did not recur before the final join")
        result = {"passes": True, "checks": checks, "first_failure": None, "branches": branches}
        self.source_checks[orientation] = result
        return result

    def check(self, proposal, starts):
        small, opposite = starts
        offer = proposal["knot"]
        eligible = anchor_menu(self.parent, offer, small)
        pairs = [r["pair"] for r in proposal["intact_aliases"]]
        bare = {arm: append_check(stage, offer, pairs[0], False, arm, "real_L") for arm, stage in self.raw.items()}
        require(all(row["passes"] for row in bare.values()), "An actual resolution fails its exact intact or cut gate")
        tested = []
        for pair in eligible:
            for orientation in (pair, pair[::-1]):
                source = self.source(orientation)
                row = {"anchor": pair, "orientation": orientation, "source": {k: v for k, v in source.items() if k != "branches"}}
                tested.append(row)
                if not source["passes"]:
                    row["first_failure"] = source["first_failure"]
                    continue
                branches = source["branches"]
                payment = {p: {arm: funding(stage, offer, p, False) for arm, stage in branches.items()} for p in pairs}
                common = [p for p, info in payment.items() if all(x["passes"] for x in info.values())]
                row["common_pairs"] = common
                if not common:
                    row["first_failure"] = {"kind": "no_common_real_payer"}
                    continue
                carry = {}
                row["after_L"] = carry
                for arm, prior in branches.items():
                    appended = append_check(prior, offer, common[0], False, arm, "append_same_L")
                    carry[arm] = appended
                    if not appended["passes"]:
                        row["first_failure"] = appended
                        break
                if "first_failure" in row:
                    continue
                return {"passes": True, "starts": starts, "eligible_anchors": eligible, "bare": bare, "attempts": tested,
                        "selected_anchor": pair, "selected_orientation": orientation, "selected_payer": common[0],
                        "signed_full_state_tables": match_full_states(self.parent, offer, orientation, (small, opposite))}
        return {"passes": False, "starts": starts, "eligible_anchors": eligible, "bare": bare, "attempts": tested}


def sign_model(complete, pins, source, counterpart):
    """Check the same projection in both the raw and extended names."""
    private_bits = tuple(v for v in (Q, HELPER) if any(v in knot for knot in counterpart))
    require(all(complete >> v & 1 == b for v, b in pins.items())
            and obeys(complete & PHYSICAL, tuple(map(mask, source)))
            and obeys(complete, tuple(map(mask, counterpart))), "A private completion changes the fixed original values or printed roster")
    return {"raw_hex": hex(complete & PHYSICAL), "private_values": word(complete, private_bits), "complete_hex": hex(complete)}


def complete_profiles(stage, start):
    with Project(stage) as sat:
        return sat.table(GROWN, GROWN_WORDS, complement=False, more=held(ORIGINALS, word(start, ORIGINALS)))


def match_full_states(parent, offer, anchors, starts):
    """Compare every complete old state at two complementary original inputs."""
    schedule = [k for k, _, _ in recipe(anchors)]
    physical = {("intact", "before"): parent + (J,), ("cut", "before"): parent,
                ("intact", "after"): parent + (J, offer), ("cut", "after"): parent + (offer,)}
    result = {}
    for initial in starts:
        a, b = anchors
        x = (initial >> 5) & 1
        require(all((initial >> n) & 1 == 1 - x for n in (a, b)), "Anchor signs do not give the intended original-5 value")
        cols = {}
        for phase in ("before", "after"):
            extra = () if phase == "before" else (offer,)
            projections = {tag: complete_profiles(physical[(tag, phase)], initial) for tag in ("intact", "cut")}
            for tag in ("intact", "cut"):
                previous = parent + ((J,) if tag == "intact" else ())
                for switch in ("off", "on"):
                    source = physical[("intact" if switch == "on" else tag, phase)]
                    core = tuple(schedule if switch == "on" else schedule[:-1])
                    stage = previous + core + extra
                    reached = complete_profiles(stage, initial)
                    expected = projections["intact" if switch == "on" else tag]
                    pins = {v: (initial >> v) & 1 for v in ORIGINALS}
                    worlds = {}
                    for grown_values, private in reached.items():
                        proof = sign_model(private, pins, source, stage)
                        require((private >> Q) & 1 == x, "A verified full state does not carry the forced private sign")
                        worlds[grown_values] = proof
                    require(reached.keys() == expected.keys(), "The fresh switch changes the wrong complete old-state set")
                    for grown_values, raw in expected.items():
                        explicit = (raw & PHYSICAL) | (x << Q) | ((1 - x) << HELPER)
                        require(obeys(explicit, tuple(map(mask, stage))),
                                "The private sponsors cannot preserve a required complete old assignment")
                    cols[f"{phase}_{tag}_{switch}"] = {"actual_old_to_match": "intact" if switch == "on" else tag,
                                                      "target_old_states_preserved": len(worlds), "complete_state_witnesses": worlds}
        result[hex(initial)] = cols
    return result


def isolated_fixture():
    """Check the four paid shapes on abstract, disjoint labels only."""
    laws = ((0, 1, 2), (0, 2, 3), (2, 3, 4), (2, 4, 5))
    checks = [whole_stage(laws[:i]) for i in range(1, len(laws) + 1)]
    require(all(r["passes"] for r in checks), "The isolated private shape violates the registered gate")
    axes = (0, 1, 4, 5)
    both = {}
    for i in (3, 4):
        with Project(laws[:i]) as world:
            # In the isolated OFF shape, the fourth observed name belongs to no knot.
            if i == 3:
                full = [bits for bits in GROWN_WORDS if world.obtain(axes[:-1], bits[:-1]) is not None]
            else:
                full = list(world.table(axes))
        both[str(i)] = [bits for bits in GROWN_WORDS if bits not in full]
    require(both == {"3": [], "4": ["0011", "1100"]}, "The isolated comparison imposes another semantic relation")
    return {"checked_abstract_prefixes": checks, "raw_axes": axes, "forbidden_words_before_and_after_final": both}
