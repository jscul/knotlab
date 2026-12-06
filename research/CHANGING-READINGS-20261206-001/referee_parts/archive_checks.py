"""Check the two published archive bindings directly on the sealed old paths."""

import gzip
import hashlib
import itertools
import json
from pathlib import Path
import subprocess

from pysat.solvers import Cadical195


ROOT = Path(__file__).resolve().parents[3]
TICKET = "CHANGING-READINGS-20261206-001C"
ARCHIVE = ROOT / "artifacts" / TICKET / f"{TICKET}-E001_join_frequency" / "archive"
FAMILIES = ((4, 32), (6, 24))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value, separators=(",", ":")).encode())


def git_blob(reference):
    raw = subprocess.check_output(
        ["git", "show", f"{reference['seal']}:{reference['path']}"], cwd=ROOT,
    )
    require(sha(raw) == reference["sha256"], "Sealed source bytes changed")
    return raw


def reconstruct(ledger, read_key):
    """Keep accepted prefixes on every actual path, including inherited writes."""
    paths, ready, terminals, matches = {"root": ()}, {}, {}, []
    for row in ledger:
        kind = row["kind"]
        if kind == "resample":
            for choice in row["children"]:
                paths[choice["child"]] = ready[choice["parent"]]
            for parent in row["parent_masses"]:
                del ready[parent["path"]]
        elif kind == "stratify":
            inherited = paths.pop(row["path"])
            for child in row["children"]:
                paths[child["path"]] = inherited
        elif kind == "raw" and (event := row["accepted_event"]) is not None:
            path = row["path"]
            prior = paths[path]
            require(event["birth"] == len(prior) + 1, "Accepted clock skips a birth")
            require(row["raw"][:5] == [event[field] for field in
                    ("raw_draw", "birth", "held_pair", "third", "knot")], "Accepted row differs from physical draw")
            paths[path] = prior + (event,)
            if digest(paths[path]) == read_key:
                matches.append((row, paths[path]))
        elif kind in ("first_hit", "stop"):
            path = row["path"]
            accepted = paths.pop(path)
            if kind == "first_hit" and row["ready_for_next"]:
                ready[path] = accepted
            else:
                terminals[path] = (accepted, row["mass"])
    require(not paths and not ready, "An archived branch has no terminal")
    return matches, terminals


def query(laws, fixed, axes):
    """Return every feasible word with a separately checked state witness."""
    clauses = [tuple(sign * (name + 1) for name in knot)
               for knot in laws for sign in (1, -1)]
    pins = [name + 1 if bit else -name - 1 for name, bit in fixed.items()]
    models = {}
    with Cadical195(bootstrap_with=clauses) as board:
        for bits in itertools.product((0, 1), repeat=len(axes)):
            units = pins + [name + 1 if bit else -name - 1 for name, bit in zip(axes, bits, strict=True)]
            if not board.solve(assumptions=units):
                continue
            model = {lit for lit in board.get_model() if lit > 0}
            require(all((lit in model) if lit > 0 else (-lit not in model) for lit in units),
                    "SAT witness violates its pins")
            require(all(0 < sum(name + 1 in model for name in knot) < 3 for knot in laws),
                    "SAT witness violates a retained knot")
            models["".join(map(str, bits))] = hex(sum(1 << (lit - 1) for lit in model))
    return models


def check_reading(base, events, certificate):
    axes = certificate["axes"]
    joined = certificate["joined"]
    own_names = certificate["own_measured_names"]
    fixed_names = certificate["fixed_names"]
    lower_indices = certificate["selected_lower_indices"]
    births = certificate["part_births"]
    before = base + [event["knot"] for event in events[:-1]]
    closing = events[-1]["knot"]
    after = before + [closing]
    other, = set(closing) - set(joined)
    require(len(lower_indices) == len(set(lower_indices)) == 2,
            "The two deletions must omit distinct lower knots")
    require(digest(after) == certificate["stage_sha256"], "Certificate stage differs from the physical lineage")
    isolated = [[events[age - 1]["knot"] for age in side] for side in births]
    cut_stages = [after[:index] + after[index + 1:] for index in lower_indices]
    global_tables = [query(stage, {}, axes) for stage in (before, after, *cut_stages)]
    require(list(global_tables[0]) == certificate["before"] and list(global_tables[1]) == certificate["after"],
            "Disagreement on the unrestricted before or after table")
    lost = certificate["signed_lost_words"]
    require(set(global_tables[0]) - set(global_tables[1]) == set(lost)
            and all(set(table) == set(global_tables[0]) for table in global_tables[2:])
            and all(len({word[:i] + word[i + 1:] for word in global_tables[1]}) == 8 for i in range(4)),
            "The unrestricted losses, full restorations or proper projections differ")
    background, = (row for row in certificate["backgrounds"] if row.get("matched_controls"))
    signed = {}
    for word, background_word in zip(lost, (background["fixed_word"], background["complement_fixed_word"]), strict=True):
        fixed = dict(zip(fixed_names, map(int, background_word), strict=True))
        target = fixed | dict(zip(axes, map(int, word), strict=True))
        require(all(target[name] == bit for name, bit in fixed.items()), "The lost word disagrees with its interface")
        required = str(fixed[other])
        changed = str(1 - fixed[other])
        own_bits = [target[name] for name in own_names]
        private_pair = "".join(map(str, own_bits))
        def isolated_outputs(lower):
            return [query(lower + laws, fixed | {name: value}, (operand,))
                    for laws, name, value, operand in zip(isolated, own_names, own_bits, joined, strict=True)]
        intact = isolated_outputs(base)
        require(all(set(model) == {required} for model in intact), "An isolated part does not force its closing operand")
        tables = [query(stage, fixed, axes) for stage in (before, after, *cut_stages)]
        require(len(tables[0]) == 4 and set(tables[0]) - set(tables[1]) == {word}
                and all(set(table) == set(tables[0]) for table in tables[2:]),
                "The fixed-interface product or restoration differs")
        joint_before = query(before, target, joined)
        require(set(joint_before) == {required * 2} and not query(after, target, joined),
                "The old target word is not excluded solely at two agreeing operands")
        cut_checks = []
        for side, (index, cut_stage) in enumerate(zip(lower_indices, cut_stages, strict=True)):
            after_cut = isolated_outputs(base[:index] + base[index + 1:])
            joint_after_cut = query(cut_stage, target, joined)
            expected = changed + required if side == 0 else required + changed
            require(set(after_cut[side]) == {"0", "1"} and set(after_cut[1 - side]) == {required}
                    and set(joint_after_cut) == {expected}, "A lower deletion changes the wrong implication or permits a bypass")
            state = int(joint_after_cut[expected], 16)
            require(len({state >> name & 1 for name in base[index]}) == 1,
                    "A restoring assignment satisfies the deleted lower knot")
            restored_originals = {v: state >> v & 1 for v in range(27)}
            require(set(query(cut_stage, target | restored_originals, joined)) == {expected}
                    and not query(before, restored_originals, ()),
                    "The complete restoring original assignment does not belong exclusively to the deleted history")
            cut_checks.append({"omitted": base[index], "isolated_operand_models": after_cut,
                               "joint_operand_models": joint_after_cut,
                               "original_word_hex": hex(state & ((1 << 27) - 1))})
        signed[word] = {"fixed_word": background_word, "lost_private_pair": private_pair,
                        "before": list(tables[0]), "after": list(tables[1]),
                        "postcut": [list(table) for table in tables[2:]],
                        "isolated_operand_models": intact, "joint_before_models": joint_before,
                        "joint_intact_after_models": {}, "lower_cuts": cut_checks}
    return {"axes": axes, "joined": joined, "fixed_names": fixed_names, "part_births": births,
            "part_laws": isolated, "closing": closing, "global_before_after_postcut": [list(m) for m in global_tables],
            "signed": signed}


def check_family(family, age):
    scored_bytes = (ARCHIVE / f"stratified-{family:03d}.json.gz").read_bytes()
    scored = json.loads(gzip.decompress(scored_bytes))
    for references in scored["authority"].values():
        for reference in references:
            git_blob(reference)
    original = json.loads(gzip.decompress(git_blob(scored["physical"])))
    require(scored["mode"] == "archive" and original["bias"] == "stratified" and original["family"] == family,
            "The positive is not from the named prior stratified group")
    (key, row), = [(key, row) for key, row in scored["accepted_birth_reads"].items()
                   if row["read"]["status"] == "qualified" and row["birth"] == age]
    matches, terminals = reconstruct(original["ledger"], key)
    require(bool(matches), "The positive is missing from the physical archive")
    offer, accepted = matches[0]
    read = row["read"]
    base = original["real_start"]
    require(offer["accepted_event"] == read["actual_offer"] and offer["path"] == row["first_observed_path"],
            "The reported first path or actual draw differs")
    require(digest(base + [event["knot"] for event in accepted[:-1]]) == read["before_sha256"],
            "The classified before stage differs from the physical lineage")
    require(offer["proposal"]["kernel"] == "baseline"
            and offer["proposal"]["proposal_mass"] == offer["proposal"]["baseline_mass"]
            and offer["multiplier"] == [1, 1], "The legacy draw was guided or reweighted at the event")
    require(not any(old["kind"] == "first_hit" and old["path"] == offer["path"]
                    and old["raw_clock"] == offer["raw"][0] for old in original["ledger"]),
            "This event was already a legacy selection mark")
    descendants = {name: mass for name, (events, mass) in terminals.items() if events[:age] == accepted}
    scored_descendants = {row["path"]: row["terminal_mass"] for row in scored["terminal_rows"] if row["verified"]}
    require(descendants == scored_descendants, "The scorer counted a path with a different accepted prefix")
    return {"family": family, "accepted_birth": age, "scored_blob_sha256": sha(scored_bytes), "physical": scored["physical"],
            "accepted_prefix_sha256": key, "first_observed_path": offer["path"], "actual_offer": offer["accepted_event"],
            "baseline_mass_at_actual_offer": offer["proposal"]["baseline_mass"],
            "matching_physical_draws": len(matches), "family_terminal_paths": len(terminals),
            "verified_terminal_paths_and_mass": descendants, "family_verified_mass": scored["verified_mass"],
            "family_possible_mass": scored["possible_mass"],
            "check": check_reading(base, accepted, read["certificate"])}


if __name__ == "__main__":
    print(json.dumps({"cases": [check_family(*case) for case in FAMILIES], "new_growth_draws": 0}, separators=(",", ":")))
