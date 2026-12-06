"""Read all registered output panels of the existing five-birth K source."""

from collections import Counter, defaultdict
from itertools import combinations, product

from grade import bits, complement, satisfying
from pay import Move, replay
from population import preserved_k_shape, require
from sectors import literals


K_AXIS = (11, 21, 28, 30)
K_LOWER = (5, 1)
K_JOIN = (27, 29)
K_ORIGINAL = (0, 1, 10, 11, 21)


def populations(frame, moves):
    """Quantify the five touched originals and four grown names exactly."""
    first = tuple(m.knot for m in moves[:-1])
    final = moves[-1].knot
    packed = {}
    grown_words = tuple(sum(v << n for n, v in zip(range(27, 31), values, strict=True)) for values in product((0, 1), repeat=4))
    for omitted in (None, *K_LOWER):
        book = frame.book(omitted)
        cohorts = {}
        for word in product((0, 1), repeat=len(K_ORIGINAL)):
            old = book.describe(book.mask(literals(K_ORIGINAL, word)))
            if not old["count"]:
                continue
            given = int(old["witness"], 16)
            before = tuple(given | ext for ext in grown_words if satisfying(given | ext, first))
            after = tuple(s for s in before if satisfying(s, (final,)))
            cohorts[word] = {"complete_originals": old, "before": before, "after": after}
        packed[omitted] = cohorts
    return packed


def profile(axes, output, populations, held_neighbors):
    context = axes[:-1]
    after_by_word = defaultdict(list)
    old_by_word = defaultdict(list)
    exact_originals = defaultdict(dict)
    for setting, model in populations[None].items():
        prior = defaultdict(set)
        later = defaultdict(set)
        for s in model["before"]:
            word = bits(s, axes)
            old_by_word[word].append(s)
            prior[word[:-1]].add(word[-1])
        for s in model["after"]:
            word = bits(s, axes)
            after_by_word[word].append(s)
            later[word[:-1]].add(word[-1])
        for word, shown in later.items():
            if len(prior[word]) == 2 and len(shown) == 1:
                survived, = shown
                exact_originals[word][setting] = model["complete_originals"] | {"held": survived}
    after = sorted(after_by_word)
    before = sorted(old_by_word)
    losses = sorted(set(before)-set(after))
    survivor_choices = []
    all_contexts = sorted({w[:-1] for w in losses})
    for word in all_contexts:
        options = [x for x in "01" if word+x in after_by_word]
        if len(options) != 1 or not all(word+x in old_by_word for x in "01"):
            continue
        survives, = options
        absent = complement(survives)
        relatives = {n for n in held_neighbors if any(bits(s, (n,)) == survives for s in after_by_word[word+survives])}
        cut_returns = {}
        for omitted in K_LOWER:
            outcomes = [s for model in populations[omitted].values() for s in model["after"] if bits(s, axes) == word+absent]
            cut_returns[omitted] = None if not outcomes else hex(min(outcomes))
        backgrounds = exact_originals[word]
        survivor_choices.append({"public_word": word, "surviving_output": survives, "lost_output": absent,
                                 "fixed_complete_originals": sum(v["count"] for v in backgrounds.values()),
                                 "one_fixed_complete_original": next((v["witness"] for _, v in sorted(backgrounds.items())), None),
                                 "same_sign_held_neighbors": sorted(relatives), "literal_lower_return_witnesses": cut_returns,
                                 "actual_survivor": hex(min(after_by_word[word+survives]))})
    sizes = tuple(len({w[:i]+w[i+1:] for w in after}) for i in range(len(axes)))
    return {"axes": axes, "output": output, "context": context, "before": before, "after": after, "new_losses": losses,
            "proper_projection_counts": sizes, "full_proper_projections": all(s == 1 << len(context) for s in sizes),
            "conditionally_held": survivor_choices}


def read_known(frame, events):
    gen = tuple(Move(tuple(e["held_pair"]), e["third"], i < 5) for i, e in enumerate(events, 1))
    packet = preserved_k_shape(events)
    stages = {"intact" if cut is None else f"lower_{cut}": replay(frame.roster(cut), gen)[1] for cut in (None, *K_LOWER)}
    require(all(s["passes"] for s in stages.values()), "A previously certified K literal lower comparison fails to replay")
    form = populations(frame, gen)
    neighbors = {o["output"]: o["held_neighbors_in_the_existing_source"] for o in packet["existing_output_incidence"]}
    standard = [profile(tuple(v for v in K_AXIS if v != o)+(o,), o, form, neighbors[o]) for o in (28, 30)]
    rows, counts = [], Counter()
    names = packet["declared_source_names"]
    for size in (5, 6, 7):
        for output in sorted(neighbors):
            for other in combinations(tuple(v for v in names if v != output), size-1):
                axes = other + (output,)
                counts[(size, output, "declared")] += 1
                if set(K_AXIS) <= set(axes):
                    counts[(size, output, "contains_old_proper_restriction")] += 1
                    rows.append({"axes": axes, "output": output, "status": "contains_strictly_smaller_restricted_old_Q"})
                    continue
                row = profile(axes, output, form, neighbors[output])
                counts[(size, output, "proper_panels")] += row["full_proper_projections"]
                counts[(size, output, "with_a_held_context")] += bool(row["conditionally_held"])
                counts[(size, output, "some_same_sign_neighbor")] += any(c["same_sign_held_neighbors"] for c in row["conditionally_held"])
                reason = "own_closing_operand_pinned_by_its_measured_word" if output in K_JOIN else "one_incidence_prevents_same_sign_payer"
                rows.append(row | {"primary_obstruction": reason})
    require(len(rows) == packet["total_width_5_to_7_axes_choices"], "Missing an allowed known-source panel")
    require(all(not ctx["same_sign_held_neighbors"] for row in rows if row["output"] in (28, 30) for ctx in row.get("conditionally_held", [])),
            "A one-incidence output has a same-sign payer in an actual held context")
    return {"structural_shape": packet, "literal_replays": stages, "width_four_calibration": standard, "panels": rows,
            "counts": [{"width": w, "output": o, "label": label, "count": value} for (w, o, label), value in sorted(counts.items())],
            "primary_qualifying_outputs": (), "unopened_after_positive": 0}
