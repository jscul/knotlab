"""Exact signed readings, source-only returns and actual-payer replay."""

from itertools import product
from pathlib import Path
import sys

from pysat.solvers import Cadical195

from deep_menu import FLIP, ORIGINALS, require


ROOT = Path(__file__).resolve().parents[3]
PREVIOUS = ROOT / "experiments/COMPOSE-GROWN-JOINS-20261206-001B/COMPOSE-GROWN-JOINS-20261206-001B-E001_composed_join"
sys.path.insert(0, str(PREVIOUS))
from top_physical import matched_lower, replay_matched, run, stage_of


ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1


def clauses(stage):
    return [[sign * (n + 1) for n in law] for law in stage for sign in (1, -1)]


def lit(name, bit):
    return (name + 1) if bit else -name - 1


def units(axes, word):
    return tuple(lit(name, int(b)) for name, b in zip(axes, word, strict=True))


def complete(model):
    return hex(sum(1 << (value - 1) for value in model if value > 0))


class Solver:
    def __init__(self, stage, extra=()):
        self.native = Cadical195(bootstrap_with=clauses(stage) + list(extra))

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.native.delete()

    def model(self, fixed):
        return complete(self.native.get_model()) if self.native.solve(assumptions=list(fixed)) else None

    def table(self, axes):
        # Complementing every physical name preserves all unpinned native laws.
        half = tuple(f"{j:0{len(axes)}b}" for j in range(1 << (len(axes) - 1)))
        live = tuple(w for w in half if self.model(units(axes, w)) is not None)
        return live + tuple(w.translate(FLIP) for w in reversed(live))

    def supporting_originals(self, fixed):
        """Project by blocking only complete original assignments."""
        while (state := self.model(fixed)) is not None:
            original = int(state, 16) & ORIGINAL_MASK
            yield original, state
            self.native.add_clause([lit(n, not original & 1 << n) for n in ORIGINALS])


def paired_complete_originals(stages_and_units):
    """Separate every grown name; use the one identical complete original input in all copies."""
    bootstrap = []
    offset = 0
    for stage, fixed in stages_and_units:
        def move(atom):
            magnitude = abs(atom)
            mapped = magnitude + offset if magnitude > len(ORIGINALS) else magnitude
            return mapped if atom > 0 else -mapped

        copy = clauses(stage) + [[a] for a in fixed]
        bootstrap.extend([move(a) for a in clause] for clause in copy)
        offset += max(max(n for law in stage for n in law) + 1, max(map(abs, fixed), default=0)) - len(ORIGINALS)
    with Cadical195(bootstrap_with=bootstrap) as board:
        if board.solve():
            return int(complete(board.get_model()), 16) & ORIGINAL_MASK
    return None


def original_units(state):
    return tuple(lit(n, state & 1 << n) for n in ORIGINALS)


def four_to_three(before, after, outputs, third, sign, public):
    shared = tuple(lit(n, b) for n, b in sorted(public.items()) if n != third)
    shared += (lit(third, sign),)
    values = tuple("".join(map(str, pair)) for pair in product((0, 1), repeat=2))
    original = paired_complete_originals((before, shared + units(outputs, v)) for v in values)
    if original is None:
        return {"passes": False, "fixed_public": public}
    fixed = shared + original_units(original)
    with Solver(before) as pre, Solver(after) as post:
        before_states = {v: pre.model(fixed + units(outputs, v)) for v in values}
        after_states = {v: post.model(fixed + units(outputs, v)) for v in values}
    expected = {v for v in values if v != str(sign) * 2}
    return {"passes": all(before_states.values()) and {v for v, state in after_states.items() if state} == expected,
            "complete_original": hex(original), "before": before_states, "after": after_states}


def parent_aligned_word(axes, output, missing, sign):
    return next(w for w in missing if int(w[axes.index(output)]) == 1 - sign)


def source_restriction(axes, excluded):
    return tuple([-v for v in units(axes, word)] for word in excluded)


def restoration(stage, *, before, before_wanted, after_wanted, after_unanchored, crossed, original_mode, reimpose, leaf_reimpose):
    with Solver(stage) as erased:
        raw = erased.model(after_unanchored)
        anchored = erased.model(after_wanted)
        if original_mode == "same_original":
            same = paired_complete_originals(((before, before_wanted), (stage, after_wanted + crossed)))
            crossed_witness = None if same is None else erased.model(after_wanted + crossed + original_units(same))
            elsewhere = paired_complete_originals(((before, before_wanted), (stage, after_unanchored + crossed)))
            flexible_witness = None if elsewhere is None else erased.model(after_unanchored + crossed + original_units(elsewhere))
        else:
            crossed_witness = erased.model(after_wanted + crossed)
            flexible_witness = erased.model(after_unanchored + crossed)
            same = None
    with Solver(stage, reimpose) as repaired:
        bypass = repaired.model(after_unanchored)
        anchored_bypass = repaired.model(after_wanted)
    leaf_bypass = None
    if leaf_reimpose:
        with Solver(stage, leaf_reimpose) as repaired:
            leaf_bypass = repaired.model(after_unanchored)
    return {"unrestricted_return": raw, "anchored_return": anchored, "fixed_third_crossed": crossed_witness,
            "free_third_crossed": flexible_witness, "same_original": None if same is None else hex(same),
            "source_only_bypass": bypass, "source_only_anchored_bypass": anchored_bypass,
            "source_only_exclusive": bool(raw) and bypass is None,
            "leaf_only_exclusive": None if not leaf_reimpose else bool(raw) and leaf_bypass is None,
            "leaf_only_bypass": leaf_bypass}


def table_screen(base, proposal):
    """Ask the two designated words first, then read every word of the full measured relation."""
    axes, wanted, events = proposal["axes"], proposal["wanted"], proposal["events"]
    before, after = stage_of(base, events[:-1]), stage_of(base, events)
    with Solver(before) as old, Solver(after) as new:
        designated = {w: (old.model(units(axes, w)), new.model(units(axes, w))) for w in wanted}
        if not all(prior and not later for prior, later in designated.values()):
            return {"passes": False, "stage": "designated_pair_not_newly_lost", "designated_words": designated}
        pre, post = old.table(axes), new.table(axes)
    missing, lost = set(pre) - set(post), set(wanted)
    proper = {n: 1 << (len(axes) - 1) for n in axes}
    missing_proper = {n: proper[n] - len({w[:i] + w[i + 1:] for w in post}) for i, n in enumerate(axes)}
    new_pair = missing == lost
    full = len(pre) == 1 << len(axes)
    eligible = bool(post) and not any(missing_proper.values())
    return {"passes": eligible, "stage": None if eligible else "projection", "before": pre, "after": post,
            "new_lost_words": sorted(missing), "proper_missing_counts": missing_proper,
            "exactly_designated_new_pair": new_pair, "full_before": full, "designated_words": designated}


def signed_controls(base, parents, proposal, *, count_siblings=False):
    events, axes, wanted = proposal["events"], proposal["axes"], proposal["wanted"]
    outputs, third, maps = proposal["output_names"], proposal["third_participant"], proposal["parent_maps"]
    before, after = stage_of(base, events[:-1]), stage_of(base, events)
    separate = stage_of(base, (e for e in events if type(e["role"]) is tuple))
    result, arms = [], {}
    for sign, word in zip((1, 0), wanted, strict=True):
        word_fixed = units(axes, word)
        anchored = word_fixed + (lit(third, sign),)
        opposing = tuple(lit(o, sign) for o in outputs)
        with Solver(separate) as joined:
            originals = tuple(lit(n, int(b)) for n, b in zip(axes, word, strict=True) if n in ORIGINALS)
            outside_anchored = originals + ((lit(third, sign),) if third in ORIGINALS and third not in axes else ())
            silent = tuple(joined.model(outside_anchored + (lit(output, 1 - sign),)) for output in outputs)
        with Solver(before) as old:
            prefix_witness = old.model(anchored + opposing)
        row = {"sign": sign, "word": word, "top_input_before": prefix_witness, "parent_not_forced_witnesses": silent, "cuts": {}}
        if not prefix_witness or any(silent):
            result.append(row)
            continue
        for side, (info, parent) in enumerate(zip(maps, parents, strict=True)):
            aligned = parent_aligned_word(info["axes"], outputs[side], parent.lost, sign)
            source = source_restriction(info["axes"], parent.lost)
            crossed = (lit(outputs[side], 1 - sign), lit(outputs[1 - side], sign))
            for age in (info["mark"], *info["earlier_marks"]):
                name = f"omit_birth_{age}"
                stage = stage_of(base, events, omitted=age)
                arms[name] = (None, age)
                row["cuts"][name] = restoration(stage, before=before, before_wanted=anchored + opposing, after_wanted=anchored,
                                                  after_unanchored=word_fixed, crossed=crossed, original_mode="same_original",
                                                  reimpose=source, leaf_reimpose=()) | {"side": side, "old_return": aligned}
            for cause in parent.causes:
                index = cause.index
                name = f"omit_lower_{index}"
                arms[name] = (index, None)
                stage = stage_of(base, events, lower=index)
                leaf_axes = tuple(info["name_map"][n] for n in cause.leaf_axes)
                leaf = source_restriction(leaf_axes, cause.leaf_lost) if leaf_axes else ()
                compare = restoration(stage, before=before, before_wanted=anchored + opposing, after_wanted=anchored,
                                      after_unanchored=word_fixed, crossed=crossed, original_mode="distinct_original_allowed",
                                      reimpose=source, leaf_reimpose=leaf)
                operand = info["name_map"][cause.operand] if cause.operand is not None else None
                compare.update(side=side, old_return=aligned, lower_knot=cause.knot, leaf_axes=leaf_axes, leaf_losses=cause.leaf_lost,
                               leaf_output=None if cause.leaf_output is None else info["name_map"][cause.leaf_output],
                               operand=operand, hidden_original=cause.hidden_original)
                row["cuts"][name] = compare
        public = {n: int(b) for n, b in zip(axes, word, strict=True) if any(n in p.public for p in parents)}
        row["other_fixed_original_four_to_three"] = four_to_three(before, after, outputs, third, sign, public)
        if count_siblings:
            sibling = None if third not in axes or third in ORIGINALS else word[:axes.index(third)] + str(1 - sign) + word[axes.index(third) + 1:]
            with Solver(before) as old, Solver(after) as new:
                cohort = tuple(old.supporting_originals(word_fixed))
                retained = tuple((hex(n), mate) for n, _ in cohort if sibling and (mate := new.model(units(axes, sibling) + original_units(n))))
            row["measured_same_original_sibling"] = {"sibling": sibling, "before_original_count": len(cohort),
                                                       "sibling_original_count": len(retained), "first": retained[:1]}
        result.append(row)
    both = len(result) == 2 and all(r["top_input_before"] and not any(r["parent_not_forced_witnesses"]) for r in result)
    strict = both and all(c["fixed_third_crossed"] and c["source_only_exclusive"] for r in result for c in r["cuts"].values())
    flexible = both and all(c["free_third_crossed"] and c["source_only_exclusive"] for r in result for c in r["cuts"].values())
    return {"passes": strict, "fixed_third": strict, "flexible_third": flexible, "before_both_hold": both,
            "signs": result, "interventions": arms}


def paid_replay(base, parents, proposal, signed):
    """Each alternative uses the very same physical paid spelling to its first failure."""
    events, axes = proposal["events"], proposal["axes"]
    forbidden = set(axes) | {proposal["third_participant"]}
    for parent in parents:
        forbidden.update(parent.original_roles)
    arms = {"intact": run(base, events)}
    for role, (low, cut) in signed["interventions"].items():
        lower = base if low is None else base[:low] + base[low + 1:]
        arms[role] = run(lower, events, omit=cut)
    if not all(a["passes"] for a in arms.values()):
        return {"passes": False, "stage": "literal_payment_or_native_words", "literal_arms": arms}
    matched_ancestry = {}
    for role, (low, cut) in signed["interventions"].items():
        if low is not None:
            matched = matched_lower(base, low, events, forbidden, axes)
        else:
            matched = replay_matched(stage_of(base, events[:cut - 1]), events[cut - 1], events[cut:], forbidden, matched_axes=axes)
        matched_ancestry[role] = matched
    matched_top = {}
    for role, raw in arms.items():
        matched_top[role] = replay_matched(raw["stage"][:-1], events[-1], (), forbidden, matched_axes=axes)
    passes = all(x["passes"] for group in (matched_ancestry, matched_top) for x in group.values())
    return {"passes": passes, "stage": None if passes else "private_fork_or_retained_payer", "literal_arms": arms,
            "matched_ancestry": matched_ancestry, "matched_top": matched_top}


def certify_parent(base, parent):
    before = stage_of(base, parent.events[:-1])
    after = stage_of(base, parent.events)
    axes = parent.axes
    proposal = {"events": parent.events, "axes": axes, "wanted": parent.lost, "third_participant": parent.output}
    table = table_screen(base, proposal)
    if not table["passes"]:
        return {"passes": False, "stage": "source_projection", "table": table}
    chosen = {}
    for word in parent.lost:
        at = axes.index(parent.output)
        mate = word[:at] + word[at].translate(FLIP) + word[at + 1:]
        shared = paired_complete_originals(((before, units(axes, word)), (after, units(axes, mate))))
        if shared is None:
            return {"passes": False, "stage": "source_fixed_original_sibling", "word": word}
        with Solver(before) as old, Solver(after) as new:
            chosen[word] = {"original": hex(shared), "before": old.model(units(axes, word) + original_units(shared)),
                            "after": new.model(units(axes, mate) + original_units(shared))}
    interventions = {f"omit_birth_{age}": (None, age) for age in parent.earlier_marks}
    interventions.update((f"omit_lower_{c.index}", (c.index, None)) for c in parent.causes)
    literal = {}
    for role, (low, age) in interventions.items():
        stage = stage_of(base, parent.events, lower=low, omitted=age)
        with Solver(stage) as cut:
            signed = []
            for w in parent.lost:
                wanted = units(axes, w)
                shared = None if age is None else paired_complete_originals(((before, wanted), (stage, wanted)))
                witness = cut.model(wanted) if age is None else None if shared is None else cut.model(wanted + original_units(shared))
                signed.append({"word": w, "witness": witness, "common_original": None if shared is None else hex(shared)})
        literal[role] = signed
        if not all(row["witness"] for row in signed):
            return {"passes": False, "stage": "source_literal_restore", "failed_role": role, "literal": literal}
    paid = paid_replay(base, (parent,), proposal, {"interventions": interventions})
    return {"passes": paid["passes"], "stage": None if paid["passes"] else "source_chronology", "exact_table": table,
            "signed_fixed_original": chosen, "literal": literal, "paid": paid}
