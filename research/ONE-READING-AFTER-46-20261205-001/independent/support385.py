"""Exact starting compatibility of the three retained positions."""

from itertools import product

from origin385 import MARK, OLD_GROUP, OLD_SCIENCE, archived_path, save
from fixed383 import GROUP as PARENT_GROUP, PARENT_SEAL, ancestral_path
from paired_reader import cut_rosters
from relations370 import Project, digest, held, literal_state, read_at, require, word
from repeat_as_intermediate import R, SIGNS
from source_parent import parent as archived_99


def literal_origin():
    lower = read_at(PARENT_SEAL, ancestral_path("donors", PARENT_GROUP))
    initial = read_at(PARENT_SEAL, ancestral_path("formation", PARENT_GROUP))
    repeated = read_at(OLD_SCIENCE, archived_path("K", OLD_GROUP))
    base = tuple(map(tuple, lower["base"]))
    births = tuple(map(tuple, initial["births"] + repeated["births"]))
    source = {"birth": 24, "law": births[23], "axes": (3, 4, 18, 25), "forbidden": ("0110", "1001"),
              "lower_index": 13, "lower_law": base[13], "prior_introduction": {"birth": 20, "holder": 28, "erased": births[19]}}
    k = {"birth": MARK, "knot": births[-1]}
    require(MARK == len(births) == repeated["terminal_absolute_birth"] and digest(base + births) == repeated["stage_sha256"],
            "The original compatibility check uses a different sealed physical prefix")
    return base, births, source, k


def source_support(base, births, source, repeated, r, r_signs):
    """Explore each cut with either source sign independently pinned."""
    stage = base + births
    age = len(births)
    children = cut_rosters(base, births, age, source, repeated)
    children["omit_immediate"] = (stage[:-1], (stage[-1],))
    filters = {"immediate_under_R": ("omit_immediate", r, r_signs), "D_under_Q": ("omit_D", source["axes"], source["forbidden"]),
               "J_under_Q": ("omit_J", source["axes"], source["forbidden"])}
    alphabet = tuple("".join(a) for a in product("01", repeat=3))
    out = {}
    for slot, name in enumerate(r):
        if name >= 27:
            continue
        keep = r[:slot] + r[slot + 1:]
        by_role, combined = {}, {}
        for label, (kind, axes, signs) in filters.items():
            literal, gone = children[kind]
            query_count, signed_data = len(alphabet) * len(signs), {}
            with Project(literal) as a:
                for s in signs:
                    found = {}
                    for w in alphabet:
                        x = a.obtain(keep, w, held(axes, s))
                        if x is not None:
                            require(word(x, axes) == s and len(gone) == 1, "The signed retained projection shifts a source or literal cut")
                            found[w] = literal_state(x, literal, keep, w, gone[0])
                    signed_data[s] = found
            possible = sorted(set().union(*(p.keys() for p in signed_data.values())))
            require(all(signed_data.values()), "The inherited fixed K must leave both relevant signs available")
            combined[label] = set(possible)
            by_role[label] = {"source_axes": axes, "counterfactual_omitted_literal": gone[0],
                              "num_signed_exact_queries": query_count,
                              "retained_words_and_witnesses_by_pinned_source_word": signed_data,
                              "union_over_both_source_signs": possible}
        k, d, j = (combined[name] for name in filters)
        out[slot] = {"removed_original": name, "ordered_retained_names": keep, "roles": by_role,
                     "K_and_D": sorted(k & d), "K_and_J": sorted(k & j), "all_three": sorted(k & d & j)}
    return {"fixed_born_count": age, "prefix_sha256": digest(stage), "R_axes": r, "by_slot": out,
            "no_candidate_with_any_common_retained_word": all(not row["all_three"] for row in out.values()),
            "append_only_argument": "Each literal cut in a later prefix is its cut at this fixed stage with further laws appended. Its projection on the old retained identities can only shrink. A single returning target word fixes the same retained three bits in every cut. The absence of any common retained word therefore rules out the signed primary conjunction here, even when allowed restorations use different complete original inputs in different cuts."}


if __name__ == "__main__":
    own = source_support(*literal_origin(), R, SIGNS)
    old = archived_99()
    old_r, old_s = (0, 1, 45, 10), ("0111", "1000")
    previous = source_support(old["base"], old["births"], old["source"], old["repeat"], old_r, old_s)
    require(own["no_candidate_with_any_common_retained_word"] and not previous["no_candidate_with_any_common_retained_word"],
            "The fixed retained support and earlier positive control have a different overlap")
    print(save("retained_support_referee.json", {"fixed_46": own, "archived_99_control": previous,
                                                "no_fresh_proposals": True}))
    for label, rows in (("fixed_46", own["by_slot"]), ("archived_99", previous["by_slot"])):
        print(label, {i: {k: p[k] for k in ("ordered_retained_names", "K_and_D", "K_and_J", "all_three")} for i, p in rows.items()})
