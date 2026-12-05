"""Check complete-state extension by quantifying the small shared interface."""

from finite import admitted, held, need, table, word


SHARED = (3, 6, 22)
Q4 = (3, 22, 28, 24)
LOST = ("0001", "1110")
RAW_23 = (5, 24, 30)
CUT_13 = (3, 14, 22)
PHASES = ("before_24", "after_24")


def remap(knot, mapping):
    return tuple(sorted(mapping[v] for v in knot))


def signed_calibration(source, q, real, private):
    pair = (28, 24)
    rows = {}
    for pattern, expected in (("010", "1"), ("101", "0")):
        restrictions = held(SHARED, pattern)
        reference = sorted(table(source, (30,), restrictions))
        phases = {}
        for phase in PHASES:
            projected = {label: sorted(table(stage, pair, restrictions))
                         for label, stage in (real[phase] | private[phase]).items()}
            possible_q = {label: sorted(table(stage, (q,), restrictions))
                          for label, stage in private[phase].items()}
            checks = {
                "private_intact_off": "B", "private_lower_off": "L",
                "private_intact_on": "A", "private_lower_on": "A",
            }
            phases[phase] = {"projected": projected, "private_holder_signs": possible_q,
                             "matched": all(projected[control] == projected[actual] and possible_q[control] == [expected]
                                            for control, actual in checks.items())}
        rows[pattern] = {"reference_signs": reference, "tables": phases,
                         "matches": reference == [expected] and all(r["matched"] for r in phases.values())}
    return {"by_shared_original_word": rows, "all_match": all(r["matches"] for r in rows.values())}


def checked_extension(raw, reference_model, source_model, rename, source, shared, h, stage):
    """Materialize all fixed raw and observer identities and the private extension."""
    need(word(raw, SHARED) == word(reference_model, SHARED) and word(raw, shared) == word(source_model, shared),
         "A proposed full-state extension changes a common name")
    observer = {v: v if v in SHARED else 60 + v for v in rename}
    standalone = sum(1 << new for old, new in rename.items() if new != old and source_model >> old & 1)
    reference = sum(1 << new for old, new in observer.items() if new != old and reference_model >> old & 1)
    complete = raw | standalone | reference | ((1 - ((raw >> 5) & 1)) << h)
    observed_source = tuple(remap(k, observer) for k in source)
    need(word(complete, tuple(range(31))) == word(raw, tuple(range(31)))
         and word(complete, tuple(observer.values())) == word(reference_model, tuple(observer))
         and word(complete, tuple(rename.values())) == word(source_model, tuple(rename))
         and all(admitted(complete, k) for k in stage + observed_source),
         "A constructive extension changes full names or violates its written laws")
    return hex(complete)


def fidelity(source, shared, rename, old_holder, h, real, private, examine_collateral):
    profiles = table(source, shared + (old_holder,))
    references = table(source, SHARED)
    licensed = signed_calibration(source, rename[old_holder], real, private)
    need(len(references) == 8, "The independent observer restricts a shared original word")
    axis = tuple(sorted({*shared, 5, 24}))

    def relative_signs(raw):
        key = word(raw, shared)
        known = {w[-1]: state for w, state in profiles.items() if w[:-1] == key}
        a, b = word(raw, (5, 24))
        return known, {v: st for v, st in known.items() if a != b or v != a}

    def counterexample(raw, actual, stage_off, stage_on):
        ref = references[word(raw, SHARED)]
        known, exact_on = relative_signs(raw)
        witness = {"raw_hex": hex(raw), "independent_reference_hex": hex(ref), "shared": word(raw, shared),
                   "quartet": word(raw, Q4), "physical_5_24": word(raw, (5, 24)),
                   "q_signs_in_source": list(known), "q_signs_with_private_final": list(exact_on),
                   "intact_actual_state": all(admitted(raw, k) for k in actual)}
        for label, available, stage in (("complete_off_hex", known, stage_off), ("complete_on_hex", exact_on, stage_on)):
            witness[label] = checked_extension(raw, ref, next(iter(available.values())), rename, source, shared, h, stage) if available else None
        return witness

    state_rows = {}
    for phase in PHASES:
        state_rows[phase] = {}
        for context, off_real in (("intact", "B"), ("lower", "L")):
            off = private[phase][f"private_{context}_off"]
            on = private[phase][f"private_{context}_on"]
            intact = real[phase]["A"]
            counts = {}
            for arm, measured in (("on", "A"), ("off", off_real)):
                data = table(real[phase][measured], axis)
                failures = []
                for interface_word, raw in data.items():
                    known, exact_on = relative_signs(raw)
                    if (arm == "off" and not known) or (arm == "on" and not exact_on):
                        failures.append({"interface": interface_word, **counterexample(raw, intact, off, on)})
                counts[arm] = {"real_roster": measured, "realizable_interface_words": len(data),
                               "rejected_interface_words": len(failures), "first_complete_counterexample": failures[0] if failures else None}
            state_rows[phase][context] = counts

    restored_rows = []
    collateral = {}
    intact = real["after_24"]["A"]
    for context, off_real, omitted in (("intact", "B", RAW_23), ("lower", "L", CUT_13)):
        raw_stage = real["after_24"][off_real]
        off = private["after_24"][f"private_{context}_off"]
        on = private["after_24"][f"private_{context}_on"]
        for value in LOST:
            data = table(raw_stage, axis, held(Q4, value))
            states = {key: counterexample(raw, intact, off, on) for key, raw in data.items()}
            need(states and all(not s["intact_actual_state"] for s in states.values()), "An actual omission lost its registered restoration")
            restored_rows.append({"context": context, "quartet": value, "source_omission": off_real,
                                  "raw_restored_interface_profiles": states, "matched_all": all(
                                      row["complete_off_hex"] is not None and row["complete_on_hex"] is None for row in states.values())})

        if examine_collateral:
            first = cut_only = None
            affected = set()
            for value in table(intact, Q4):
                fixed = held(Q4, value)
                for cells, genuinely_cut in (([fixed], False),
                                             ([fixed + held(omitted, sign) for sign in ("000", "111")], True)):
                    for literals in cells:
                        for iface, raw in table(raw_stage, axis, literals).items():
                            known, allowed = relative_signs(raw)
                            if not known or allowed:
                                continue
                            affected.add(iface)
                            if first is None:
                                first = counterexample(raw, intact, off, on)
                            if genuinely_cut and cut_only is None:
                                cut_only = counterexample(raw, intact, off, on)
            collateral[context] = {"first_rejection": first, "first_cut_only_rejection": cut_only,
                                   "rejected_interface_words": sorted(affected)}

    return {"axes_of_full_state_tests": axis, "valid_shared_words_of_auxiliary_reference": list(references),
            "isolated_source_models_by_shared_word_and_holder": {w: hex(st) for w, st in profiles.items()},
            "signed_original_calibration": licensed, "calibration_ok": licensed["all_match"],
            "extension_of_every_affected_actual_state_by_interface": state_rows, "restored_states": restored_rows,
            "registered_state_fidelity": all(row["rejected_interface_words"] == 0 for phase in state_rows.values()
                                              for context in phase.values() for row in context.values())
                                         and all(row["matched_all"] for row in restored_rows),
            "collateral_rejections_at_retained_words": collateral}
