"""Verify the six formerly capped cases from the original eight-name records."""

import json
from time import perf_counter
from support_check import Case, HERE, history, issuer, load_rows
from replay_tapes import SEED, read_menus


def read(tape, closure, observed, drop):
    issued_inside = {closure}
    dead = set()
    retained = [SEED]
    for t, (x, y, names) in enumerate(tape[1:], 1):
        parents = {issuer(x), issuer(y)}
        if t in drop or parents & dead:
            dead.add(t)
            continue
        retained.append((x, y, *names))
        if parents <= issued_inside:
            issued_inside.add(t)
    menus = read_menus(retained)
    inside_names = [n for n in menus if issuer(n) in issued_inside]
    mask = sum(1 << n for n in inside_names)
    mixed = next(((n, (other & -other).bit_length() - 1) for n in inside_names
                  if (other := menus[n] & ~mask)), None)
    return {"narrow": bool(mask) and mixed is None, "mixed_pair": mixed,
            "unpaid": len(inside_names), "kept_inside": sorted((issued_inside - {closure}) & observed),
            "last_birth_present": len(tape) - 1 not in dead}


def main():
    start = perf_counter()
    by_seed, _ = load_rows()
    certified = json.loads((HERE / "support_censored.json").read_text())["results"]
    out = []
    for row in certified:
        seed, stop, closure = (row[k] for k in ("seed", "t", "closure"))
        source, = (r for r in by_seed[seed] if r["closure"] == closure)
        assert source["needed"] is None and source["t"] == stop
        tape, saved = history(seed, stop)
        owned = {closure}
        terminal_ancestry = {stop}
        for t, (x, y, _) in enumerate(tape[1:], 1):
            if {issuer(x), issuer(y)} <= owned:
                owned.add(t)
        for t in range(stop, 0, -1):
            if t in terminal_ancestry:
                terminal_ancestry.update(issuer(n) for n in tape[t][:2])
        inside = owned - {closure}
        assert len(inside) == row["inside"]
        keep = set(row["kept"])
        positive = read(tape, closure, inside, inside - keep)
        assert positive["narrow"] and positive["last_birth_present"] and set(positive["kept_inside"]) == keep
        exclusions = {t: read(tape, closure, inside, {t}) for t in sorted(keep)}
        assert all(result["mixed_pair"] for result in exclusions.values())
        required = inside & terminal_ancestry
        case = Case(source, tape, saved)
        counts = {}
        for smaller in case.candidates(required, len(keep) - 1):
            replay = read(tape, closure, inside, inside - smaller)
            assert replay["last_birth_present"] and replay["mixed_pair"]
            size = len(smaller)
            counts[size] = counts.get(size, 0) + 1
        out.append({"seed": seed, "t": stop, "closure": closure, "inside": len(inside),
                    "required_by_last_input_names": sorted(required),
                    "all_smaller_closed_sets_with_last_birth_by_size": counts,
                    "minimum": len(keep), "positive": positive, "omit_one_with_users": exclusions})
    print(json.dumps({"results": out, "seconds": perf_counter()-start}, indent=1))


if __name__ == "__main__":
    main()
