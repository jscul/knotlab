"""Necessary original-layer tests for eight explicitly typed contributing parts."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import permutations
import json
from pathlib import Path

from pysat.solvers import Cadical195

from supply import load_j, lower_roster, pair_donors, require


def flags(values):
    result = {}
    for v, b in values:
        require(isinstance(v, int) and v >= 0 and b in (0, 1), "Invalid original pin")
        if v in result and result[v] != b:
            return None
        result[v] = b
    return tuple(sorted(result.items()))


def sign_pin(v, b):
    return v + 1 if b else -(v + 1)


class Section:
    """One exact NAE solver makes each literal single-row omission by assumption."""

    def __init__(self, base):
        self.base = base
        self.width = 1 + max(max(k) for k in base)
        self.names = {v for k in base for v in k}
        self.guards = tuple(self.width + i + 1 for i in range(len(base)))
        encoded = []
        for g, k in zip(self.guards, base, strict=True):
            encoded.extend([[-g, *(sign_pin(v, b) for v in k)] for b in (0, 1)])
        self.board = Cadical195(bootstrap_with=encoded)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.board.delete()

    def witness(self, values, omitted=None):
        require(omitted is None or 0 <= omitted < len(self.base), "Missing original row index")
        if values is None:
            return None
        require(all(v in self.names for v, _ in values), "A lower cofactor tried to hold a grown or absent name")
        active = self.guards if omitted is None else tuple(-g if i == omitted else g for i, g in enumerate(self.guards))
        if not self.board.solve(assumptions=[*active, *(sign_pin(v, b) for v, b in values)]):
            return None
        model = sum(1 << (p - 1) for p in self.board.get_model() if 0 < p <= self.width)
        require(all(model >> v & 1 == b for v, b in values), "Cofactor witness changes a pinned original")
        require(all(i == omitted or len({model >> v & 1 for v in knot}) == 2 for i, knot in enumerate(self.base)),
                "Cofactor witness violates a retained old knot")
        return hex(model)

    def releasing_rows(self, gamma):
        """Any truly new lower restoration must violate the omitted row."""
        result = {}
        for i, knot in enumerate(self.base):
            for bit in (0, 1):
                state = self.witness(flags((*gamma, *((v, bit) for v in knot))), omitted=i)
                if state is not None:
                    result.setdefault(i, {})[bit] = state
        return result


def maximum_matching(graph):
    """Match explicit part roles to different lower rows, allowing role aliases."""
    owner = {}

    def move(role, seen):
        for cut in sorted(graph[role]):
            if cut not in seen:
                seen.add(cut)
                if cut not in owner or move(owner[cut], seen):
                    owner[cut] = role
                    return True
        return False

    for role in sorted(graph):
        move(role, set())
    return {role: i for i, role in sorted(owner.items())}


def local_role(board, donors, row):
    m, h, t = row["measured"], row["hidden"], row["same_value"]
    public = tuple(map(tuple, row["public_pins"]))
    additional = tuple(map(tuple, row.get("local_original_pins", ())))
    require(len(set(n for n, _ in public)) == len(public) and {m, h}.isdisjoint(n for n, _ in public),
            "The two old payer names must be private in their elementary part")
    require(m != h and t in (0, 1) and h not in dict(additional), "Ill-typed paid part or pinned hidden partner")
    payer = tuple(sorted((m, h)))
    local = flags((*public, *additional, (m, t)))
    if payer not in donors or board.witness(local) is None:
        return {"status": "unpaid_or_empty_local_word", "payer": payer, "local": local}
    same = board.witness(flags((*local, (h, t))))
    reversed_word = flags((*local, (h, 1 - t)))
    opposite = board.witness(reversed_word)
    if same is None:
        return {"status": "local_required_hidden_sign_impossible", "payer": payer, "local": local, "opposite_state": opposite}
    if opposite is not None:
        return {"status": "local_hidden_not_forced", "payer": payer, "local": local, "opposite_state": opposite, "same_state": same}
    return {"status": "locally_forced", "payer": payer, "local": local, "force_state": same,
            "opposite_locally_unavailable": reversed_word, "payer_donor_indices": donors[payer]}


def local_catalogue(board, public_pins, force_value, *, only_touching_role=False, donors=None):
    """For a declared local setting, return all typed held pairs and locally releasing cuts."""
    donors = pair_donors(board.base) if donors is None else donors
    private = set(board.names) - {v for v, _ in public_pins}
    rows = []
    for payer in donors:
        if not set(payer) <= private:
            continue
        for m, h in permutations(payer):
            role = {"public_pins": public_pins, "measured": m, "hidden": h, "same_value": force_value}
            source = local_role(board, donors, role)
            if source["status"] != "locally_forced":
                continue
            cuts = {}
            for i, knot in enumerate(board.base):
                if only_touching_role and not set(knot) & {m, h}:
                    continue
                state = board.witness(source["opposite_locally_unavailable"], omitted=i)
                if state is not None:
                    cuts[i] = state
            if cuts:
                rows.append(role | {"support_source": source, "locally_releasing_rows": cuts})
    return rows


def first_actual_cut_return(board, values, cut, known_equal_bits):
    if values is None:
        return None
    for b in known_equal_bits:
        fixed = flags((*values, *((v, b) for v in board.base[cut])))
        model = board.witness(fixed, omitted=cut)
        if model is not None:
            return model
    return None


def typed_parents(board, parents, additional_original_pins=()):
    """Test one declared pairing. This performs no upper offer search or scoring."""
    require(len(parents) == 2 and all(len(p["parts"]) == 4 for p in parents), "Eight source parts are required")
    words = [flags(p["measured_originals"]) for p in parents]
    require(all(w is not None and len(w) == len(p["measured_originals"]) and len(w) in (5, 6, 7)
                for w, p in zip(words, parents, strict=True)), "Each nominated word must retain five to seven distinct originals")
    measured = [set(dict(w)) for w in words]
    public = [set(p["public_names"]) for p in parents]
    require(all(q <= m for q, m in zip(public, measured, strict=True)), "Every declared public comparison name must be measured")
    shared = measured[0] & measured[1]
    if len(shared) != 1 or public[0] & public[1] != shared:
        return {"status": "wrong_measured_overlap", "all_measured_overlap": sorted(shared), "public_overlap": sorted(public[0] & public[1])}
    gamma = flags((*words[0], *words[1], *map(tuple, additional_original_pins)))
    if gamma is None:
        return {"status": "incompatible_original_signs", "public_overlap": sorted(shared)}
    have = board.witness(gamma)
    if have is None:
        return {"status": "no_common_intact_original", "common_pins": gamma}
    part_rows = {}
    for j, parent in enumerate(parents):
        for i, row in enumerate(parent["parts"]):
            name = f"{j + 1}.{i + 1}"
            m, h, t = row["measured"], row["hidden"], row["same_value"]
            own_word = dict(words[j])
            local = (*map(tuple, row["public_pins"]), *map(tuple, row.get("local_original_pins", ())), (m, t))
            retained = row.get("retains_measured_original", True)
            needed = local if retained else tuple((v, b) for v, b in local if v != m)
            require((m in own_word if retained else m not in own_word) and all(v in public[j] for v, _ in row["public_pins"])
                    and all(own_word.get(v) == b for v, b in needed),
                    f"The retained word does not realize role {name}'s own measured signs")
            part_rows[name] = row
    hidden_counts = Counter(row["hidden"] for row in part_rows.values())
    report = {"common_pins": gamma, "intact_presence_state": have,
              "hidden_names_shared_between_roles": {i: n for i, n in sorted(hidden_counts.items()) if n > 1},
              "hidden_names_among_global_measured_names": sorted(set(hidden_counts) & set(dict(gamma)))}
    raw_cuts = board.releasing_rows(gamma)
    report["releasing_rows_before_typing"] = raw_cuts
    if len(raw_cuts) < 8:
        return report | {"status": "fewer_than_eight_original_rows_can_release", "cut_rank_upper_bound": len(raw_cuts)}
    donors = pair_donors(board.base)
    role_report = {}
    graph = {}
    for role, row in part_rows.items():
        own = local_role(board, donors, row)
        graph[role] = {}
        h = row["hidden"]
        t = row["same_value"]
        needs_flip = row.get("require_hidden_flip_in_cut", True)
        flip = ((h, 1-t),) if needs_flip else ()
        release_pins = flags((*gamma, *flip, *map(tuple, row.get("required_crossed_original_pins", ()))))
        original_bits = dict(gamma)
        direct = [i for i, knot in enumerate(board.base)
                  if h in knot and all(original_bits.get(v) == 1-t for v in knot if v != h)]
        if own["status"] == "locally_forced" or (not row.get("require_local_lower_force", True) and own["status"] == "local_hidden_not_forced"):
            choices = set(row.get("eligible_cut_indices", raw_cuts)) & raw_cuts.keys()
            # A retained direct knot would still force this hidden letter.
            if needs_flip:
                for necessary_cut in direct:
                    choices.intersection_update({necessary_cut})
            for cut in sorted(choices):
                state = first_actual_cut_return(board, release_pins, cut, raw_cuts[cut])
                if state is not None:
                    lost_values = {int(state, 16) >> v & 1 for v in board.base[cut]}
                    require(len(lost_values) == 1, "A lower return fails to violate its own omitted row")
                    graph[role][cut] = state
        role_report[role] = own | {"direct_forcing_lower_indices": direct, "omission_requires_hidden_flip": needs_flip,
                                   "role_measured_original_remains_held": row.get("retains_measured_original", True),
                                   "releasing_lower_indices_under_joint_pins": graph[role]}
    selected = maximum_matching(graph)
    return report | {"status": "survives_necessary_screen" if len(selected) == 8 else "no_eight_distinct_releasing_rows",
                     "matching_size": len(selected), "one_maximum_matching": selected, "role_evidence": role_report}


def screen_declared_menu(board, left, right, additional_original_pins=()):
    """Join two supplied signed parent lists on the sole permitted shared public name."""
    counts = Counter()
    eligible = defaultdict(list)
    right_sets = []
    for index, row in enumerate(right):
        measured = dict(row["measured_originals"])
        right_sets.append(set(measured))
        for v in sorted(set(row["public_names"])):
            eligible[(v, measured[v])].append(index)
    survivors = []
    for i, first in enumerate(left):
        measured = dict(first["measured_originals"])
        matching = {j for v in set(first["public_names"]) for j in eligible[(v, measured[v])]}
        for j in sorted(matching):
            if len(measured.keys() & right_sets[j]) != 1:
                counts["more_than_one_original_overlap"] += 1
                continue
            report = typed_parents(board, [first, right[j]], additional_original_pins)
            counts[report["status"]] += 1
            if report["status"] == "survives_necessary_screen":
                survivors.append({"left_index": i, "right_index": j, "result": report})
    return {"parent_rows": [len(left), len(right)], "ordered_input_pairs": len(left) * len(right),
            "pairs_with_a_compatible_shared_public_assignment": sum(counts.values()), "screen_counts": dict(counts),
            "surviving_role_pairs": survivors, "scope": "only provided lists and fixed original values"}


def fixture():
    # Deliberately simple NAE data for the cofactor identity, with duplicate support for (0,1).
    base = lower_roster(((0, 1, 2), (0, 1, 3), (2, 4, 6), (3, 5, 7)))
    with Section(base) as board:
        rows = local_catalogue(board, ((0, 0), (1, 0)), 1)
        expected = next(r for r in rows if (r["measured"], r["hidden"]) == (4, 2))
        require(set(expected["locally_releasing_rows"]) == {0}, "The first part needs the wrong lower knot")
        gamma = ((0, 0), (1, 0), (4, 1), (5, 1))
        require(board.witness(gamma) is not None and set(board.releasing_rows(gamma)) == {0, 1, 2, 3}, "Fixed cofactor fixture changed")
        require(board.witness(flags((*gamma, (2, 0))), omitted=0) is not None and
                board.witness(flags((*gamma, (2, 0))), omitted=1) is None, "The crossed omission released the wrong part")
    require(maximum_matching({0: {1, 2}, 1: {1}}) == {0: 2, 1: 1} and
            len(maximum_matching({0: {1}, 1: {1}})) == 1, "Matching misses reassignment or distinctness")

    # Two overlapping public pairs, eight native payer identities and eight direct original causes.
    parents = []
    original_laws = []
    for side in range(2):
        public = ((0, 0), (side + 1, 0))
        measured = [(side * 4 + i + 3, 1) for i in range(4)]
        parts = []
        for i, (v, t) in enumerate(measured):
            hidden = 11 + side * 4 + i
            private_spare = 19 + side * 4 + i
            parts.append({"measured": v, "hidden": hidden, "same_value": t, "public_pins": public})
            original_laws.extend(((0, side + 1, hidden), (v, hidden, private_spare)))
        parents.append({"measured_originals": (*public, *measured), "public_names": (0, side + 1), "parts": parts})
    with Section(lower_roster(original_laws)) as board:
        good = typed_parents(board, parents)
        require(good["status"] == "survives_necessary_screen" and good["matching_size"] == 8,
                "The complete typed test missed its eight-role fixture")
        menu = screen_declared_menu(board, parents, parents)
        require(menu["screen_counts"] == {"more_than_one_original_overlap": 2, "survives_necessary_screen": 2},
                "The common original index skips a compatible pairing or double counts it")
        dropped = {**parents[0], "measured_originals": tuple((v, b) for v, b in parents[0]["measured_originals"] if v != 4) + ((20, 0),),
                   "parts": [dict(p, retains_measured_original=False) if p["measured"] == 4 else p for p in parents[0]["parts"]]}
        replaced = typed_parents(board, [dropped, parents[1]])
        require(replaced["status"] == "survives_necessary_screen" and 4 not in dict(replaced["common_pins"]),
                "A source analogue constrained a replaced original in the higher cut")
    parents[0]["parts"][1]["hidden"] = 11
    original_laws.append((4, 11, 20))
    with Section(lower_roster(original_laws)) as board:
        bad = typed_parents(board, parents)
        require(bad["status"] == "no_eight_distinct_releasing_rows" and bad["matching_size"] == 7
                and len(bad["releasing_rows_before_typing"]) >= 8, "The same cut counted twice after changing one role")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    register = parser.add_mutually_exclusive_group(required=True)
    register.add_argument("--self-test", action="store_true")
    register.add_argument("--released-pair", type=Path, help="One frozen signed pair of four-part parent declarations on J")
    register.add_argument("--released-menu", type=Path, help="Frozen prospective left/right lists of four-part parent declarations on J")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.self_test:
        fixture()
    else:
        decl = args.released_pair or args.released_menu
        declaration = json.loads(decl.read_bytes())
        base, digest = load_j()
        fixed = declaration.get("additional_original_pins", ())
        with Section(base) as check:
            if args.released_pair:
                out = typed_parents(check, declaration["parents"], fixed)
            else:
                out = screen_declared_menu(check, declaration["left"], declaration["right"], fixed)
        out.update(J_lower_roster_sha256=digest, upper_science_cases_evaluated=0, new_draws=0)
        if args.output:
            with args.output.open("x") as sink:
                json.dump(out, sink, indent=2)
                sink.write("\n")
        else:
            print(json.dumps(out, indent=2))
