"""Read the selected visible word and hidden options at actual birth numbers."""

from visible_states import FLIP, HIDDEN, Project, held, require


def signed_timeline(base, births, offer, axes, target, skip_birth=None, skip_lower=None):
    keep = tuple(k for i, k in enumerate(base) if i != skip_lower)
    output = []

    def read(age, added, status):
        live = {v for k in keep for v in k}
        visible_ready = set(axes) <= live
        row = {"birth_number": age, "write": added, "status": status,
               "unheld_visible": sorted(set(axes) - live), "unheld_hidden": sorted(set(HIDDEN) - live)}
        with Project(keep) as sat:
            assembly = sat.obtain(axes, target) if visible_ready else None
            row["visible_word_state_hex"] = hex(assembly) if assembly is not None else None
            pins = held(axes, target)
            smaller_visible = tuple(v for v in axes if v in live)
            smaller_word = "".join(target[axes.index(v)] for v in smaller_visible)
            smaller_observable = sat.obtain(smaller_visible, smaller_word)
            row["currently_readable_visible_names"] = smaller_visible
            row["currently_readable_visible_word_state_hex"] = hex(smaller_observable) if smaller_observable is not None else None
            by_name = {}
            for h in HIDDEN:
                active = visible_ready and h in live
                if active:
                    states = sat.table((h,), ("0", "1"), complement=False, more=pins)
                    by_name[str(h)] = {w: hex(x) for w, x in states.items()}
                else:
                    by_name[str(h)] = None
            row["single_hidden_words"] = by_name
            proper = None
            if visible_ready and set(HIDDEN) <= live:
                states = sat.table(HIDDEN, ("00", "01", "10", "11"), complement=False, more=pins)
                proper = {w: hex(x) for w, x in states.items()}
            row["joint_hidden_words"] = proper
        output.append(row)

    read(0, None, "starting_roster" if skip_lower is None else "starting_omission")
    for age, law in enumerate(births + (offer,), 1):
        skipped = age == skip_birth
        if not skipped:
            keep += (law,)
        read(age, law, "omitted_at_entry" if skipped else "retained")
    return output


def transition(rows, test):
    usable = [(row["birth_number"], test(row)) for row in rows if test(row) is not None]
    if not usable:
        return {"first_readable_birth": None, "first_absent_birth": None}
    have = [state for _, state in usable]
    require(have == sorted(have, reverse=True), "A fixed option reappears in a sequence of retained additions")
    absent = next((age for age, yes in usable if not yes), None)
    at_birth = next((r for r in rows if r["birth_number"] == absent), None)
    return {"first_readable_birth": usable[0][0], "possible_when_first_readable": have[0],
            "first_absent_birth": absent,
            "law_at_first_absence": at_birth["write"] if at_birth else None,
            "last_available_birth": max((a for a, yes in usable if yes), default=None)}


def branch_difference(actual, cut):
    def categories(row):
        visible = None if row["unheld_visible"] else row["visible_word_state_hex"] is not None
        pair = row["joint_hidden_words"]
        return {"visible": visible, "joint": None if pair is None else list(pair),
                **{f"hidden_{v}": None if w is None else list(w) for v, w in row["single_hidden_words"].items()}}

    differences = {}
    for first, other in zip(actual, cut, strict=True):
        require(first["birth_number"] == other["birth_number"], "Counterfactual chronology changed an original birth number")
        aged = first["birth_number"]
        left, right = categories(first), categories(other)
        for key in left:
            if left[key] is None or right[key] is None:
                continue
            report = differences.setdefault(key, {"first_difference": None, "at_endpoint": None})
            comparison = None if left[key] == right[key] else {"birth": aged, "actual": left[key], "cut": right[key]}
            if report["first_difference"] is None and comparison is not None:
                report["first_difference"] = comparison
            report["at_endpoint"] = comparison
    return differences


def timing(base, births, offer, axes, first_word, earlier, lower):
    designated = {"actual": (None, None), "omit_M": (27, None), "omit_25": (25, None), "omit_26": (26, None),
                  "omit_starting": (None, lower)}
    out = {}
    for case, (age, starting) in designated.items():
        signs = {}
        for target in (first_word, first_word.translate(FLIP)):
            t, c = [target[axes.index(v)] for v in offer[:2]]
            allowed_27 = set("01") if t != c else {str(1 - int(t))}
            rows = signed_timeline(base, births, offer, axes, target, age, starting)

            def h_good(entry):
                available = entry["single_hidden_words"]["27"]
                return None if available is None else bool(available.keys() & allowed_27)

            def word_good(entry):
                return None if entry["unheld_visible"] else entry["visible_word_state_hex"] is not None

            def pair_good(entry, options):
                states = entry["joint_hidden_words"]
                return None if states is None else bool(options & states.keys())

            compatible_hidden = {a + b for a in allowed_27 for b in "01"}
            signs[target] = {"M_compatible_holder_values": sorted(allowed_27), "literal_prefix_rows": rows,
                             "visible_timing": transition(rows, word_good), "M_compatible_27_timing": transition(rows, h_good),
                             "any_M_compatible_hidden_pair_timing": transition(rows, lambda r: pair_good(r, compatible_hidden)),
                             "particular_hidden_word_timing": {v: transition(rows, lambda r: pair_good(r, {v}))
                                                               for v in ("00", "01", "10", "11")}}
        out[case] = {"omitted_birth": age, "omitted_starting_index": starting, "signed_timing": signs}
    for case, result in out.items():
        if case != "actual":
            result["first_and_endpoint_differences"] = {
                target: branch_difference(out["actual"]["signed_timing"][target]["literal_prefix_rows"], data["literal_prefix_rows"])
                for target, data in result["signed_timing"].items()
            }
    return {"visible_names": axes, "hidden_names": HIDDEN, "credited_earlier_omission": earlier,
            "timelines_keep_original_birth_numbers": True, "timelines": out}
