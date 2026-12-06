"""Literal omissions, complete original assignments, and exact paid matches."""

from contextlib import ExitStack
from copy import deepcopy

from readings import FULL, WORDS, clauses, complement, pins, solver, table, turn, word_set


ORIGINALS = tuple(range(27))
ORIGINAL_MASK = (1 << len(ORIGINALS)) - 1


def value(state, axes):
    return "".join(str((state >> i) & 1) for i in axes)


def original_units(state):
    return pins(ORIGINALS, value(state, ORIGINALS))


def model(board, units):
    if not board.solve(assumptions=units):
        return None
    return sum(1 << (lit - 1) for lit in board.get_model() if lit > 0)


def encoded(state):
    return None if state is None else hex(state)


def original_models(stage, units):
    """One complete witness per original assignment, with other names existential."""
    with ExitStack() as stack:
        board = solver(stack, stage)
        result = {}
        while (state := model(board, units)) is not None:
            original = state & ORIGINAL_MASK
            if original in result:
                raise ValueError("The literal original-input enumeration did not advance")
            result[original] = state
            board.add_clause(tuple(-unit for unit in original_units(original)))
    return result


def paid_step(arms, book, age, stage, knot, payer):
    """Pass exactly one declared held pair into each separately owned comparison."""
    width = 1 + max(map(max, stage))
    branches, trace = deepcopy(arms), {}
    for role, branch in branches.items():
        row = branch.retain(book, age, knot, payer, width, require_drawn=True)
        trace[role] = row if row is not None else {"passes": False, "first_failure": branch.first_failure}
    return branches, {"passes": all(row["passes"] for row in trace.values()), "arms": trace}


def erased(stage, indices):
    return tuple(knot for i, knot in enumerate(stage) if i not in indices)


def restore(stage, board, axes, word, older_axes, forbidden, post, moving, slot):
    request = pins(axes, word)
    models = original_models(stage, request)
    encountered = tuple(pattern for pattern in WORDS if model(board, request + pins(older_axes, pattern)) is not None)
    through = tuple(pattern for pattern in encountered if pattern in forbidden)
    bypass = tuple(pattern for pattern in encountered if pattern not in forbidden)
    repaired = {"returning_originals": len(models), "old_relation_words": encountered,
                "forbidden_source_words_seen": through, "old_allowed_words_seen": bypass,
                "returns": bool(models), "source_table_only": bool(models) and not bypass,
                "first_restoration": encoded(next(iter(models.values()), None))}
    if bypass:
        repaired["reimposition_bypass"] = encoded(model(board, request + pins(older_axes, bypass[0])))
    if through:
        repaired["forbidden_source_example"] = encoded(model(board, request + pins(older_axes, through[0])))
    if moving is not None:
        matched = {}
        for u in sorted(models):
            fixed = original_units(u)
            for bit in "01":
                restored = model(board, fixed + request + pins((moving,), bit))
                if restored is None:
                    continue
                if moving in axes:
                    counterpart = pins(axes, turn(word, axes.index(moving)))
                else:
                    counterpart = pins(axes, turn(word, slot)) + pins((moving,), complement(bit))
                actual = model(post, fixed + counterpart)
                if actual is not None:
                    matched[u] = (restored, actual)
                    break
        repaired["fixed_original_mates"] = len(matched)
        if matched:
            u, (omitted, actual) = next(iter(matched.items()))
            repaired["fixed_original_example"] = {"original": hex(u), "omitted": hex(omitted), "intact": hex(actual),
                                                   "moving_distinction": moving, "retired_mate_double_flip": moving not in axes}
    return repaired, models


def absence_age(stage, base_length, axes, word):
    """Find when a pre-existing absence first occurs after all four names exist."""
    known, first = set(), None
    for position, law in enumerate(stage, 1):
        known.update(law)
        if position >= base_length and set(axes) <= known:
            first = position
            break
    if first is None:
        raise ValueError("An inherited reading names an unborn distinction")
    with ExitStack() as stack:
        if model(solver(stack, stage[:first]), pins(axes, word)) is None:
            return {"birth": first - base_length, "absent_at_first_eligible_prefix": True}
    low, high = first, len(stage)
    while high - low > 1:
        mid = (low + high) // 2
        with ExitStack() as stack:
            still_open = model(solver(stack, stage[:mid]), pins(axes, word)) is not None
        if still_open:
            low = mid
        else:
            high = mid
    return {"birth": high - base_length, "absent_at_first_eligible_prefix": False}


def read_signed(reader, stage, panel):
    """Check every lost word and separate actual source mediation from a bypass."""
    axes, slot, knot = panel["axes"], panel["slot"], panel["knot"]
    after = stage + (knot,)
    routes = reader.routes
    cut_stages = {role: erased(after, reader.cuts[role]) for role in routes}
    signed, cohorts = {}, {}
    with ExitStack() as stack:
        post = solver(stack, after)
        past = solver(stack, stage)
        if table(post, axes) != panel["after"] or table(past, axes) != panel["before"]:
            raise ValueError("A forced companion projection disagrees with the literal table")
        cut_boards = {role: solver(stack, raw) for role, raw in cut_stages.items()}
        reduced = solver(stack, ())
        holder_birth = next(law for law in stage if axes[slot] in law)
        reduced.append_formula(clauses((holder_birth, knot)))
        for bad in reader.words:
            reduced.add_clause(tuple(-unit for unit in pins(reader.axes, bad)))
        for word in panel["newly_lost"]:
            units = pins(axes, word)
            supported = original_models(stage, units)
            sibling = pins(axes, turn(word, slot))
            surviving = {u: out for u in supported if (out := model(post, original_units(u) + sibling)) is not None}
            restores, returned = {}, {}
            for role, route in routes.items():
                forbidden = tuple(reader.alignment[sign][role] for sign in reader.words)
                record, models = restore(cut_stages[role], cut_boards[role], axes, word, route["axes"], forbidden,
                                         post, route.get("holder"), slot)
                restores[role], returned[role] = record, models
            outside = model(reduced, units)
            example = next(iter(surviving), None)
            signed[word] = {"originals_before": len(supported), "originals_preserved_by_holder_flip": len(surviving),
                            "all_siblings": bool(supported) and len(supported) == len(surviving),
                            "restorations": restores, "source_intro_close_suffice": outside is None,
                            "counterexample_without_older_laws": encoded(outside),
                            "first_missing_sibling": encoded(next((u for u in supported if u not in surviving), None)),
                            "first_sibling": None if example is None else {"original": hex(example),
                                                                          "before": hex(supported[example]),
                                                                          "after": hex(surviving[example])}}
            cohorts[word] = (supported, surviving, returned)
    siblings_and_returns = all(row["all_siblings"] and all(c["returns"] for c in row["restorations"].values())
                               for row in signed.values())
    mates = all(c.get("fixed_original_mates", 1) for row in signed.values() for c in row["restorations"].values())
    inherited_pairs = [word for word in signed if word < complement(word)
                       and all(signed[sign]["all_siblings"] and
                               all(c["source_table_only"] for c in signed[sign]["restorations"].values())
                               for sign in (word, complement(word)))]
    old = {}
    for word in panel["old_absent"]:
        old[word] = {"first_absence": absence_age(stage, len(reader.base), axes, word), "before_omissions": {}}
        for role in routes:
            with ExitStack() as stack:
                state = model(solver(stack, erased(stage, reader.cuts[role])), pins(axes, word))
            old[word]["before_omissions"][role] = encoded(state)
    return {**panel, "signed": signed, "preexisting_absences": old, "literal_siblings_and_restorations": siblings_and_returns,
            "all_ancestral_fixed_mates": mates, "fully_mediated_pair_representatives": inherited_pairs,
            "sole_channel": siblings_and_returns and len(inherited_pairs) == len(signed) // 2}, cohorts


def paid_projection(reader, verify, stage, arms, panel, cohorts):
    """Check signed projections and lift all recorded complete real assignments."""
    width = 1 + max(map(max, stage))
    verify(stage, reader.cuts, arms, width)
    output = {}
    with ExitStack() as stack:
        for role, arm in arms.items():
            literal = erased(stage, reader.cuts[role])
            axes = panel["axes"]
            raw_mask = table(solver(stack, literal), axes)
            paid_mask = table(solver(stack, arm.stage), arm.names(axes))
            if raw_mask != paid_mask:
                raise ValueError("The matched arm changes its exact measured relation")
            route = reader.neutral.get(role, role)
            words = {}
            for word, (_, survivors, restored) in cohorts.items():
                accepted = restored.get(route) if route in restored else survivors if not reader.cuts[role] else {}
                words[word] = {}
                for u, physical in sorted(accepted.items()):
                    extension = arm.lift(physical)
                    if value(physical, range(width)) != value(extension, arm.names(range(width))):
                        raise ValueError("A matched extension changes a complete real assignment")
                    if any(value(extension, law) in ("000", "111") for law in arm.stage):
                        raise ValueError("The claimed private lift violates a chronological law")
                    words[word][hex(u)] = {"real": hex(physical), "paid": hex(extension)}
            output[role] = {"raw_mask": raw_mask, "paid_mask": paid_mask, "words": word_set(raw_mask), "examples": words}
    return output
