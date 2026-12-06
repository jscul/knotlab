"""Exact relation-type and independently grounded composition checks for a weighted read."""

from functools import lru_cache
from itertools import combinations, permutations, product


QUARTET = tuple(f"{i:04b}" for i in range(16))


def allowed_after(missing):
    """Recover the complete measured quartet relation from its exact absent words."""
    absent = set(missing)
    if not absent <= set(QUARTET):
        raise ValueError("The observed loss contains a non-quartet word")
    return tuple(word for word in QUARTET if word not in absent)


@lru_cache(maxsize=4096)
def _canonical(words):
    if not words:
        return ()
    width = len(words[0])
    transforms = []
    for order in permutations(range(width)):
        positions = tuple(int("".join(word[i] for i in order), 2) for word in words)
        for mask in range(1 << width):
            transforms.append(tuple(sorted(v ^ mask for v in positions)))
    return min(transforms)


def canonical_type(words, *, arity=4):
    """Exact equivalence under bijective renaming and an independent bit flip per name."""
    rows = tuple(sorted(set(words)))
    if arity != 4 or any(len(w) != arity or set(w) - {"0", "1"} for w in rows):
        raise ValueError("This registration compares complete binary quartet relations")
    # Complementing relations gives the same orbit. The 14-word case is cheap
    # when represented by its two absent words, without changing equivalence.
    dense = len(rows) > len(QUARTET) // 2
    analysed = tuple(w for w in QUARTET if w not in rows) if dense else rows
    return {"arity": arity, "allowed_count": len(rows), "canonical_words": _canonical(analysed),
            "encoded_side": "absent" if dense else "allowed"}


def _checked_parts(axes, birth, candidates, verifier):
    if verifier is None:
        return (), tuple({"claim": x, "reason": "no_independent_origin_verifier"} for x in candidates)
    parts, unresolved = [], []
    for claim in candidates:
        facts = verifier(claim)
        if facts is None:
            unresolved.append({"claim": claim, "reason": "origin_certificate_unverified"})
            continue
        reference = facts["reference"]
        origin = facts["origin_id"]
        support = frozenset(facts["causal_growth_ids"])
        measured = frozenset(facts["measured_axes"])
        grown = frozenset(facts["grown_axes"])
        if not (reference and origin and support and measured <= set(axes) and grown and grown <= measured
                and 0 < facts["birth"] < birth and facts["independence_certificate"]):
            raise ValueError("The independent verifier returned incomplete or ill-typed prior-growth facts")
        parts.append({"reference": reference, "origin_id": origin, "causal_growth_ids": tuple(sorted(support)),
                      "measured_axes": tuple(sorted(measured)), "grown_axes": tuple(sorted(grown)),
                      "prior_birth": facts["birth"], "independence_certificate": facts["independence_certificate"]})
    return tuple(sorted(parts, key=lambda p: (p["prior_birth"], p["measured_axes"], p["origin_id"]))), tuple(unresolved)


def _projection(rows, positions):
    return {tuple(row[i] for i in positions) for row in rows}


def _joint_cuts(axes, words, chunks):
    """Find an excluded joint word with allowed margins on every partition of the parts."""
    positions = [tuple(axes.index(v) for v in part["measured_axes"]) for part in chunks]
    whole = sorted(i for part in positions for i in part)
    joined = _projection(words, whole)
    cuts = []
    for size in range(1, len(chunks)):
        for chosen in combinations(range(len(chunks)), size):
            if 0 not in chosen:  # A partition and its complement are the same test.
                continue
            remaining = tuple(i for i in range(len(chunks)) if i not in chosen)
            a = sorted(v for i in chosen for v in positions[i])
            b = sorted(v for i in remaining for v in positions[i])
            index = dict(zip(a + b, range(len(whole)), strict=True))
            attempted = {tuple((x + y)[index[i]] for i in whole) for x, y in product(_projection(words, a), _projection(words, b))}
            impossible = sorted(attempted - joined)
            if not impossible:
                return None
            cuts.append({"left_parts": chosen, "right_parts": remaining,
                         "read_names": tuple(axes[i] for i in whole), "absent_joint_word": "".join(impossible[0])})
    return cuts


def classify(axes, allowed_words, prior_readings=(), *, complete_prior_comparison=False, birth=None,
             origin_claims=(), verify_origin=None, complete_origin_review=False):
    """Compare exact tables and report a composition only from checked independent origins.

    Earlier readings are {reference, allowed_words}. The completeness flag is scoped
    to that registered comparison, normally the marked ancestral chain. A provenance
    claim has no evidentiary force by itself. A separate independent verifier may
    authenticate it and return {reference, origin_id, birth, measured_axes, grown_axes,
    causal_growth_ids, independence_certificate}. That certificate must establish the
    independently checked growth of the measured part and its causal growth support.
    The classifier checks disjoint measured names, disjoint growth support, age, and
    exact nonfactorization across every split of the certified parts. Nothing in this
    classification changes an accepted physical proposal or its sampling weight.
    """
    axes = tuple(axes)
    words = tuple(sorted(set(allowed_words)))
    if len(axes) != 4 or len(set(axes)) != 4:
        raise ValueError("Novelty is measured on four distinct recorded names")
    signature = canonical_type(words)
    comparisons, equivalent = [], []
    for prior in prior_readings:
        reference = prior["reference"]
        other = canonical_type(prior["allowed_words"])
        comparisons.append({"reference": reference, "type": other})
        if other == signature:
            equivalent.append(reference)
    if origin_claims and type(birth) is not int:
        raise ValueError("Composition evidence needs the measured real birth")
    parts, unresolved = _checked_parts(axes, birth, origin_claims, verify_origin)
    joined = None
    for n in range(2, min(len(parts), 4) + 1):
        for chosen in combinations(parts, n):
            if any(a["origin_id"] == b["origin_id"] or set(a["measured_axes"]) & set(b["measured_axes"])
                   or set(a["causal_growth_ids"]) & set(b["causal_growth_ids"]) for a, b in combinations(chosen, 2)):
                continue
            witnesses = _joint_cuts(axes, words, chosen)
            if witnesses:
                joined = {"independently_verified_parts": chosen, "failed_factorizations": witnesses}
                break
        if joined:
            break
    prior_complete = bool(comparisons and complete_prior_comparison)
    relation = "equivalent_to_prior" if equivalent else "distinct_from_prior" if prior_complete else "unclassified"
    if relation == "distinct_from_prior":
        status = "distinct_relation"
    elif joined:
        status = "binding_independently_grown_parts"
    elif relation == "equivalent_to_prior" and complete_origin_review and not unresolved:
        status = "reexpression"
    else:
        status = "unclassified"
    return {"status": status, "relation_status": relation, "encoding": "all independent bit flips and name permutations",
            "relation_type": signature, "observed_axes": axes, "comparable_earlier_types": comparisons,
            "equivalent_references": equivalent, "prior_comparison_complete": prior_complete,
            "binding": joined, "certified_part_count": len(parts), "unclassified_origin_claims": unresolved}
