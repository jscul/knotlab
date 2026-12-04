"""Independently check the finite observations and controls for one using birth."""

from collections import Counter
from itertools import combinations

from audit import START_NAMES, exact, earlier


def validated_releases(base, previous, join, holder, support, table, panel, claimed):
    real = base + previous
    width = max(exact.names(real + (join,))) + 1
    output = {"000": {}, "111": {}}
    if sorted(map(int, claimed)) != panel["indispensable"]:
        raise ValueError("The fixed release records omit an indispensable knot or add a false one")
    for i, orbit in claimed.items():
        index = int(i)
        if set(orbit) != set(output):
            raise ValueError("A starting deletion lacks both signs of the release")
        kept = base[:index] + base[index + 1:] + previous + (join,)
        states = {}
        for equal, record in orbit.items():
            current, intact = (int(record[k], 16) for k in ("current_hex", "intact_hex"))
            source_word = record["support_word"]
            if (current < 0 or intact < 0 or max(current, intact).bit_length() > width
                    or tuple(record["law"]) != base[index] or not exact.valid(current, kept)
                    or exact.valid(current, (base[index],)) or not exact.valid(intact, real)
                    or exact.as_word(current, support) != source_word or exact.as_word(intact, support) != source_word
                    or table.get(source_word) != int(equal[0]) or exact.as_word(intact, (holder,)) != equal[0]
                    or exact.as_word(current, (holder,)) == equal[0]
                    or exact.as_word(current, (x for x in join if x != holder)) != equal[:2]):
                raise ValueError("A real stored release fails fixed-input or retained-law semantics")
            output[equal][index] = {"state_hex": hex(current), "support_word": source_word}
            states[equal] = current, intact
        if any(a ^ b != (1 << width) - 1 for a, b in zip(states["000"], states["111"], strict=True)):
            raise ValueError("The two recorded release orientations are not logical complements")
    return output


def exact_private(base, previous, join, holder, support, table, releases, claimed):
    source = base + previous
    private = exact.raw_knots(claimed["private_laws"])
    chosen = claimed["private_source_indices"]
    if any(not 0 <= i < len(source) for i in chosen) or chosen != sorted(set(chosen)):
        raise ValueError("The private sources do not identify a unique part of the real prefix")
    selected = tuple(source[i] for i in chosen)
    renamed = {int(v): x for v, x in claimed["private_name_map"].items()}
    declared = set(exact.names(source + (join,)))
    hidden = set(exact.names(selected)) - set(support) - {holder}
    if (set(renamed) != hidden or set(renamed.values()) & declared or len(set(renamed.values())) != len(renamed)
            or private != tuple(tuple(sorted(renamed.get(x, x) for x in k)) for k in selected)
            or set(private) & set(base)):
        raise ValueError("The comparator aliases an original name or restores a starting law verbatim")
    repeated = Counter(p for k in private for p in combinations(k, 2) if set(p) <= set(renamed.values()))
    repeated_rows = [[*p, count] for p, count in sorted(repeated.items()) if count >= 2]
    if not repeated_rows or repeated_rows != claimed["privately_repeated_pairs"]:
        raise ValueError("The claimed repetition does not use two genuinely private names")
    own_rows = exact.reading_rows(private, support, holder)
    mirror = {word + str(bit) for word, bit in table.items()}
    reversed_bits = {word + str(1 - bit) for word, bit in table.items()}
    if (not mirror <= own_rows.keys() or reversed_bits & own_rows.keys()
            or (claimed["template"]["core"] == "exact_domain" and mirror != own_rows.keys())):
        raise ValueError("The private occurrence does not hold its claimed reading")
    sponsor = () if claimed["retained_sponsor"] is None else exact.raw_knots((claimed["retained_sponsor"],))
    if sponsor and (sponsor[0] not in previous or holder not in sponsor[0] or len(set(sponsor[0]) & set(join)) != 2):
        raise ValueError("A retained comparator sponsor was not an earlier law for the same join")
    retained = tuple(k for k in previous if holder not in k) + sponsor
    anchors = exact.raw_knots(claimed["paid_or_fresh_anchors"])
    added = tuple(k for k in private if k not in base + retained)
    roster = exact.raw_knots(claimed["added_comparator_laws"])
    if roster != retained + added + anchors or len(retained) != claimed["retained_previous_births"]:
        raise ValueError("The written diagnostic changed the declared real nonincident roster")
    result = exact.private_panel(base, previous, roster, join, support, holder, table, releases["000"])
    complement = exact.private_panel(base, previous, roster, join, support, holder, table, releases["111"], strict_prefix=False)
    if (result["other_words_realized"] or complement["other_words_realized"]
            or list(map(list, result["held_pairs_at_join"])) != claimed["previous_held_pairs_at_use"]
            or claimed["written_prefixes"]["prefixes_certified"] != len(roster) + 1
            or claimed["whole_releases_preserved"] != 2 * len(releases["000"])):
        raise ValueError("The whole-context domain, diagnosed join or recorded private prefixes differ")
    old = tuple(x for x in sorted(declared) if x != holder)
    for equal, rows in releases.items():
        for i, release in rows.items():
            reported = claimed["release_matches"][str(i)][equal]
            state = int(release["state_hex"], 16)
            copy = int(reported["whole_extension_hex"], 16)
            kept = base[:i] + base[i + 1:] + roster
            if (reported["whole_before"] is not True or reported["whole_after"] is not False
                    or reported["support_word"] != release["support_word"]
                    or exact.as_word(state, old) != exact.as_word(copy, old) or not exact.valid(copy, kept)
                    or exact.as_word(copy, (holder,)) != equal[0] or exact.valid(copy, (join,))):
                raise ValueError("A reported private state does not extend the necessary whole raw assignment")
    return {"independent_control": result, "private_companion_sign_matches": complement["all_real_deletions_retained_before_private_join"],
            "source_starting_laws_renamed_privately": [i for i in chosen if i < len(base)],
            "independent_copied_reading_rows": len(own_rows), "repeated_private_pairs": repeated_rows,
            "fixed_whole_states_matched": 2 * len(releases["000"])}


def inspect_control(base, births, use, holder, order, claimed, distant_ids):
    prev = births[:use - 1]
    real = base + prev
    join = births[use - 1]
    if holder not in join or holder not in exact.names(prev) or holder in START_NAMES or order not in ("ascending", "descending"):
        raise ValueError("A control belongs to an ineligible held use")
    if (claimed["use"], claimed["output"], tuple(claimed["join"]), claimed["order"]) != (use, holder, join, order):
        raise ValueError("The recorded control is attached to a different use or support order")
    support = earlier.reading_choice(real, holder, order)
    if list(support) != claimed["support"]:
        raise ValueError("The independently pruned reading does not match the recorded support order")
    if claimed["unresolved"]:
        return {"status": "unresolved", "support": support, "reason": claimed["reason"]}
    table = exact.compatible_reading(exact.reading_rows(real, support, holder))
    panel = exact.reference_panel(base, prev, join, support, holder, table)
    their_panel = claimed["panel"]
    if (list(panel["before"]) != their_panel["before"] or list(panel["after"]) != their_panel["after"]
            or panel["indispensable"] != their_panel["needed_start"] or panel["deletions"] != len(base)):
        raise ValueError("The recorded 8-to-6 transition or actual independent lower-deletion panel differs")
    releases = validated_releases(base, prev, join, holder, support, table, panel, their_panel["deletion_witnesses"])
    same = sorted(set(panel["indispensable"]) & set(distant_ids))
    result = {"support": support, "realized_words": len(table), "observed": panel, "same_lower_indices": same}
    if (panel["before"] != exact.ALL3 or panel["after"] != exact.NAE3 or not panel["indispensable"]):
        if claimed["verified"]:
            raise ValueError("A negative observed deletion panel was reported as an accepted control")
        return result | {"status": "observed negative"}
    if claimed.get("intact_function") is not None and claimed["intact_function"].get("words") != table:
        raise ValueError("The recorded intact table differs from the exact projection")
    if claimed["private"] is None or not claimed["private"]["matched"]:
        return result | {"status": "no matched private receipt", "reported_templates": (claimed["private"] or {}).get("attempts", [])}
    if not claimed["verified"]:
        raise ValueError("A matched private control was not accepted by the producing verdict")
    private = exact_private(base, prev, join, holder, support, table, releases, claimed["private"])
    return result | {"status": "controlled overlap" if same else "controlled use without geometric overlap",
                     "canonical": exact.canonical(join, panel["after"]), "private": private}
