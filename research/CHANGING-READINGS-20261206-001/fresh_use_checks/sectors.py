"""Count exact complete original inputs by finite visible input patterns."""

from collections import Counter
from itertools import product
from pathlib import Path
import sys

from paid import Q, OLD_LOSS, ORIGINALS, require
from physical import FLIP, relation, word


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/CHANGING-READINGS-20261206-001K/independent"))
from cohorts import enumerate_lower


class Inputs:
    def __init__(self, base, lower_indices):
        self.laws = {"intact": base}
        self.laws.update({f"lower_{i}": base[:i]+base[i+1:] for i in lower_indices})
        self.states = {role: enumerate_lower(stage) for role, stage in self.laws.items()}

    def projected(self, observed):
        mask = sum(1 << v for v in observed)
        reports = {}
        for role, states in self.states.items():
            counts, representatives = Counter(), {}
            for s in states:
                reduced = s & mask
                counts[reduced] += 1
                if reduced not in representatives or s < representatives[reduced]:
                    representatives[reduced] = s
            reports[role] = counts, representatives
        reports["source"] = reports["intact"]
        return reports


def compiled(laws):
    return tuple(sum(1 << v for v in law) for law in laws)


def satisfies(state, masks):
    return all(0 < (mask & state) < mask for mask in masks)


def full_example(original, visible, upper_bits):
    return {"complete_original_hex": hex(original), "full_real_assignment_hex": hex(original | (visible & upper_bits))}


def append_witness(row, key, original, visible, upper_bits, **detail):
    row.setdefault(key, full_example(original, visible, upper_bits) | detail)


def bits_on(names):
    return sum(1 << v for v in names)


def variants(first, states, axes, flips):
    """Vary exactly the nominated measured values, at the same original input."""
    changed = bits_on(flips)
    compare = bits_on(axes)
    return next((s for s in states if (first ^ s) & compare == changed), None)


def summary(inputs, source, cut_indices, intro, close, axis, lost_words):
    axis, lost_words = tuple(axis), tuple(lost_words)
    source = tuple(w.knot for w in source)
    base, new_writes = inputs.laws["intact"], (intro.knot, close.knot)
    real_before = base + source + new_writes[:1]
    real_after = real_before + new_writes[-1:]
    prev, post = tuple(relation(real_before, axis)), tuple(relation(real_after, axis))
    require(len(prev) == 16 and len(post) == 14 and tuple(sorted(set(prev)-set(post))) == lost_words,
            "The nominated actual table or signed loss does not reproduce")
    require(len(set(Q) & set(axis)) == 3 and set(axis)-set(Q) == {31}, "The nominated panel is not a single replacement")
    names = set(Q) | set(axis) | {v for law in source + new_writes for v in law} | {v for i in cut_indices for v in base[i]}
    active = tuple(sorted(ORIGINALS & names))
    projected = inputs.projected(active)
    grown = tuple(sorted(names - ORIGINALS))
    grown_bits = bits_on(grown)
    table_names = tuple(sorted(set(Q) | set(axis)))
    grown_space = tuple(sum(v << i for i, v in zip(grown, w, strict=True)) for w in product((0, 1), repeat=len(grown)))
    intact_masks = compiled(source + new_writes)
    removed_masks = compiled(source[:-1]+new_writes)
    lookup = {}
    for old in set().union(*(p[0].keys() for p in projected.values())):
        full = tuple(old | upper for upper in grown_space)
        lookup[old] = {"intact_before": tuple(s for s in full if satisfies(s, intact_masks[:-1])),
                       "intact_after": tuple(s for s in full if satisfies(s, intact_masks)),
                       "source_after": tuple(s for s in full if satisfies(s, removed_masks))}

    result = {}
    retained = tuple(v for v in (28, 30) if v in axis)
    outgoing, = set(Q)-set(axis)
    for lost in lost_words:
        sibling_names = (31, *retained)
        aligned = [w for w in OLD_LOSS if all(w[Q.index(v)] == lost[axis.index(v)] for v in set(axis) & set(Q))]
        require(len(aligned) == 1, "A new loss has no unique older signed witness")
        aligned_word, = aligned
        signed = {"aligned_Q_word": aligned_word, "intact_preclose_originals": 0, "sibling_counts": Counter(),
                  "same_U_source_cut_mates": Counter(), "cut_roles": {}, "example_states": {}, "sectors": {}}
        ip_count, ip_examples = projected["intact"]
        for old, weight in sorted(ip_count.items()):
            before, after = lookup[old]["intact_before"], lookup[old]["intact_after"]
            witnesses = tuple(s for s in before if word(s, axis) == lost)
            if not witnesses:
                continue
            signed["intact_preclose_originals"] += weight
            source_word = word(old, (11, 21))
            signed["sectors"].setdefault(source_word, Counter())["intact_preclose"] += weight
            s = witnesses[0]
            append_witness(signed["example_states"], "intact_preclose", ip_examples[old], s, grown_bits)
            for v in sibling_names:
                t = variants(s, after, axis, (v,))
                if t is not None:
                    signed["sibling_counts"][v] += weight
                    append_witness(signed["example_states"], f"intact_sibling_flip_{v}", ip_examples[old], t, grown_bits,
                                   fixed_measurements=tuple(n for n in axis if n != v), original_before=full_example(ip_examples[old], s, grown_bits))

        for role in ("source", *(f"lower_{i}" for i in cut_indices)):
            counts, examples = projected[role]
            data = {"original_count": 0, "bypass_original_count": 0, "own_input_sibling_counts": Counter(),
                    "orig_sector_11_21": Counter(), "example_states": {}, "originals_violating_omitted_lower": 0}
            for old, weight in sorted(counts.items()):
                literal = lookup[old]["source_after" if role == "source" else "intact_after"]
                returns = tuple(s for s in literal if word(s, axis) == lost)
                if not returns:
                    continue
                data["original_count"] += weight
                data["orig_sector_11_21"][word(old, (11, 21))] += weight
                if any(word(s, Q) != aligned_word for s in returns):
                    data["bypass_original_count"] += weight
                s = returns[0]
                append_witness(data["example_states"], "returned_word", examples[old], s, grown_bits, old_word=word(s, Q))
                if role != "source":
                    index = int(role.split("_")[1])
                    if not satisfies(s, compiled((base[index],))):
                        data["originals_violating_omitted_lower"] += weight
                for v in sibling_names:
                    t = variants(s, literal, axis, (v,))
                    if t is not None:
                        data["own_input_sibling_counts"][v] += weight
                        append_witness(data["example_states"], f"own_arm_sibling_flip_{v}", examples[old], t, grown_bits,
                                       together_with=full_example(examples[old], s, grown_bits))
                if role != "source":
                    continue
                mates = [(v, (v,)) for v in retained]
                if outgoing in grown:
                    mates.append((f"{outgoing}+31", (outgoing, 31)))
                realized_retained = False
                for key, changes in mates:
                    t = variants(s, lookup[old]["intact_after"], table_names, changes)
                    if t is not None:
                        signed["same_U_source_cut_mates"][key] += weight
                        realized_retained |= key in retained
                        append_witness(signed["example_states"], f"source_cut_to_intact_flip_{key}", examples[old], t, grown_bits,
                                       held_measured_names=tuple(v for v in table_names if v not in changes), reversed_names=changes,
                                       cut_return=full_example(examples[old], s, grown_bits))
                signed["same_U_source_cut_mates"]["at_least_one_retained_grown"] += weight * realized_retained
            signed["cut_roles"][role] = data
        require(signed["intact_preclose_originals"] > 0, "The actual lost word lacks a preclose original input")
        for role, data in signed["cut_roles"].items():
            require(data["original_count"] > 0 and data["bypass_original_count"] == 0, "A raw lower or source restoration violates the registered exclusive return")
            if role != "source":
                require(data["original_count"] == data["originals_violating_omitted_lower"], "The lower restoration does not need its nominated lower knot")
        result[lost] = signed
    return {"axes": axis, "before": prev, "after": post, "losses": lost_words, "outgoing": outgoing, "retained_private_grown": retained,
            "relevant_original_names": active, "completely_enumerated_originals": {role: len(pool) for role, pool in inputs.states.items()},
            "signs": result,
            "all_originals_have_intact_incoming_sibling": all(s["sibling_counts"][31] == s["intact_preclose_originals"] for s in result.values()),
            "every_sign_has_same_U_source_cut_mate_on_a_retained_grown": all(s["same_U_source_cut_mates"]["at_least_one_retained_grown"] > 0 for s in result.values())}
