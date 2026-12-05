"""Independent whole-gate and full-state audit of the fixed fresh-pair comparison."""

from itertools import product

from further_reading import (AGE, Q, R, R_EXCLUDED, Project, blocked, digest, mask, names, native_pairs,
                             obeys, require, taken_step, word)


PRIVATE = (40, 41)
FORKS = ("true", "null")


def mapped(axis):
    return tuple(v + 2 if v >= PRIVATE[0] else v for v in axis)


def stretch(raw):
    below = (1 << PRIVATE[0]) - 1
    return (raw & below) | ((raw & ~below) << 2)


def lift(raw, a):
    p = 1 - (raw >> a & 1)
    q = 1 - (raw >> 32 & 1)
    return stretch(raw) | (p << PRIVATE[0]) | (q << PRIVATE[1])


def project(private):
    below = (1 << PRIVATE[0]) - 1
    return (private & below) | ((private >> (PRIVATE[1] + 1)) << PRIVATE[0])


def real_inventory(private, ordinary):
    code = mapped(tuple(sorted(names(ordinary))))
    reverse = dict(zip(code, sorted(names(ordinary)), strict=True))
    real = {tuple(reverse[v] for v in pair) for pair in native_pairs(private) if not set(pair) & set(PRIVATE)}
    return real == native_pairs(ordinary)


def verify_projection(paid, raw, plan, label):
    exotic = tuple(law for law in paid if set(law) & set(PRIVATE))
    expected = plan["sponsors"] + ((plan["null_knot"],) if label == "null" else ())
    sovereign = tuple(law for law in paid if not set(law) & set(PRIVATE))
    require(exotic == expected and sovereign == tuple(mapped(k) for k in raw) and real_inventory(paid, raw),
            "A private fork changes a real law or real paying-pair inventory")
    a, b = plan["anchors"]
    tested = 0
    for bits in product((0, 1), repeat=3):
        w = sum(t << name for t, name in zip(bits, (a, b, 32), strict=True))
        model = lift(w, a)
        require(project(model) == w and obeys(model, tuple(map(mask, expected))), "A legal physical word lacks its complete private extension")
        tested += 1
    return tested


def first_template(parent):
    """Choose the lexicographic original held pair using only the fixed stage-50 fork gates."""
    base, births = parent["base"], parent["prefix"]
    source = base + births[:-1]
    actual = births[-1]
    excluded = set(Q) | set(R) | set(base[parent["lower_index"]]) | set(actual)
    for age in (parent["J"], parent["M"], parent["K"]):
        excluded.update(births[age - 1])
    require(names(source) == set(range(PRIVATE[0])) and actual == (7, 19, 32), "The fixed parent fork needs a different pair, emission or private number")
    eligible = sorted(p for p in native_pairs(source) if max(p) < 27 and not set(p) & excluded)
    attempts = []
    for a, b in eligible:
        p, q = PRIVATE
        supports, funders = ((a, b, p), (a, p, q)), ((a, b), (a, p))
        null = (32, p, q)
        current = source
        attempt = {"anchors": (a, b), "sponsors": supports, "null_knot": null, "steps": {}, "forks": {}}
        attempts.append(attempt)
        for i, (law, payer) in enumerate(zip(supports, funders, strict=True), 1):
            checked = taken_step(current, law, payer)
            attempt["steps"][str(i)] = checked
            if not checked["passes"]:
                break
            current += (law,)
        if len(current) != len(source) + 2:
            continue
        for label, knot, pair in (("true", actual, (7, 19)), ("null", null, (p, q))):
            attempt["forks"][label] = taken_step(current, knot, pair)
        if all(row["passes"] for row in attempt["forks"].values()):
            roots = {"true": current + (actual,), "null": current + (null,)}
            rows = {label: verify_projection(roots[label], source + ((actual,) if label == "true" else ()), attempt, label) for label in FORKS}
            return {"eligible_original_pairs": eligible, "attempts": attempts, "selected": attempt, "root_rosters": roots,
                    "fixed_stage50_sha256": digest(source), "universal_lift_truth_rows": rows}
    return {"eligible_original_pairs": eligible, "attempts": attempts, "selected": None, "root_rosters": None}


def follow_forks(parent, plan, suffix, drawn):
    require(plan["selected"] is not None and len(suffix) == len(drawn), "The suffix needs a prior sealed, lawful matched fork")
    raw = parent["base"] + parent["prefix"][:-1]
    actual = parent["prefix"][-1]
    current = dict(plan["root_rosters"])
    first_failures, all_steps = {}, []
    for age, (law, pair) in enumerate(zip(suffix, drawn, strict=True), AGE + 1):
        report = {"birth": age, "real_knot": law, "real_drawn_pair": pair, "comparison_steps": {}}
        stage_offset = age - AGE
        for label in FORKS:
            if label in first_failures:
                continue
            before = current[label]
            equality = raw + ((actual,) if label == "true" else ()) + suffix[:stage_offset - 1]
            require(real_inventory(before, equality), "A fixed private extension changed a real paying-pair choice")
            offered, funding = mapped(law), mapped(pair)
            check = taken_step(before, offered, funding)
            report["comparison_steps"][label] = check
            if check["passes"]:
                current[label] += (offered,)
                verify_projection(current[label], equality + (law,), plan["selected"], label)
            else:
                first_failures[label] = {"birth": age, "real_knot": law, "real_drawn_pair": pair,
                                         "private_gate_or_payer": check, "all_private_aliases": sorted(p for p in native_pairs(before) if set(p) < set(offered))}
        report["both_lawful_at_N"] = not first_failures
        all_steps.append(report)
    return {"steps": all_steps, "first_failures": first_failures,
            "lawful_through_each": {label: (first_failures[label]["birth"] - 1 if label in first_failures else AGE + len(suffix)) for label in FORKS}}


def same_values_under_fork(parent, plan, suffix, measured, signed_cut):
    """At a reached candidate, compare all signed raw/paid tables and fixed-state lifts."""
    a, _ = plan["selected"]["anchors"]
    raw50 = parent["base"] + parent["prefix"][:-1]
    actual51 = parent["prefix"][-1]
    blocked_R = blocked(R, R_EXCLUDED)
    panels = {}
    for age_label, n in (("before", len(suffix) - 1), ("after", len(suffix))):
        clock = tuple(suffix[:n])
        off = raw50 + clock
        on = raw50 + (actual51,) + clock
        panels[age_label] = {}
        for label, physical in (("true", on), ("null", off)):
            fitted = plan["root_rosters"][label] + tuple(mapped(k) for k in clock)
            verify_projection(fitted, physical, plan["selected"], label)
            values = {"target": measured, "source_R": R}
            for topic, axes in values.items():
                with Project(physical) as raw, Project(fitted) as other, Project(physical, blocked_R) as excl, Project(fitted, blocked(mapped(R), R_EXCLUDED)) as private_excl:
                    table, paid_table = raw.table(axes), other.table(mapped(axes))
                    strict, paid_strict = excl.table(axes), private_excl.table(mapped(axes))
                require(list(table) == list(paid_table) and list(strict) == list(paid_strict), "The fresh fork changes the projected target or R-filtered source table")
                for value, u in table.items():
                    state = lift(u, a)
                    require(project(state) == u and word(state, mapped(axes)) == value and obeys(state, tuple(map(mask, fitted))),
                            "A full raw state lacks the fixed paid lift")
                panels[age_label][f"{label}_{topic}"] = {"words": list(table), "with_R_reimposed": list(strict)}
    null = plan["root_rosters"]["null"] + tuple(mapped(k) for k in suffix)
    switches = {}
    for value, model in signed_cut["modes"]["raw"]["witnesses"].items():
        physical = int(model["complete_state_hex"], 16)
        alternatives = [stretch(physical) | (x << PRIVATE[0]) | (y << PRIVATE[1]) for x, y in product((0, 1), repeat=2)]
        private = [v for v in alternatives if obeys(v, tuple(map(mask, null)))]
        require(lift(physical, a) in private and all(project(v) == physical and word(v, mapped(measured)) == value
                and not obeys(v, (mask(mapped(actual51)),)) and word(v, mapped(R)) in R_EXCLUDED for v in private),
                "A complete current restoration survives the 51 or R reinstatement switch")
        switches[value] = {"real_51_omission": hex(physical), "all_private_extensions": list(map(hex, private)),
                           "extensions_with_51_reimposed": [], "extensions_with_R_reimposed": []}
    return {"complete_source_and_target_tables": panels, "both_signs_exact_full_state_switch": switches}
