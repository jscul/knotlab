"""Replay source-only feasibility for the alternating transfer, using sealed H and I."""
from argparse import ArgumentParser
from contextlib import ExitStack
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
import gzip
import json
import sys

from pysat.solvers import Glucose4


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
H = "GROWN-RECURSION-20261205-001H"
I = "GROWN-RECURSION-20261205-001I"
H_SEAL = "f0071418c3e33f82a9d45f0a1c82bacf726de8a1"
I_SEAL = "f65c305929f2dd6817129c06769202d6f6cff8ac"
AXES = (45, 48, 44, 46)
RETAIN = (45, 44, 46)
ANCESTORS = {"omit_64": "W", "omit_second": "T", "omit_mark": "S",
             "bare_K": "R", "omit_D": "Q", "omit_J": "Q"}
MASK = (1 << 27) - 1


def archive(seal, ticket, suffix, filename):
    path = Path("artifacts") / ticket / (ticket + suffix) / filename
    content = check_output(["git", "show", f"{seal}:{path}"], cwd=ROOT)
    return json.loads(gzip.decompress(content)), [str(path), seal, sha256(content).hexdigest()]


def pins(names, values):
    return [(x + 1) * (1 if int(v) else -1) for x, v in zip(names, values, strict=True)]


def sites(laws):
    return {p for k in laws for p in combinations(k, 2)}


def board(laws):
    positive = [tuple(v+1 for v in k) for k in laws]
    return Glucose4(bootstrap_with=positive + [tuple(-v for v in k) for k in positive])


def state_ok(state, laws):
    return all(len({state >> v & 1 for v in law}) == 2 for law in laws)


def bits(state, names):
    return "".join(str(state >> v & 1) for v in names)


def common_gate(query, laws, u, a, y=None):
    """Only old two-name pins forcing u=1 can lose a mixed word with v=1.

    Faithfulness of the sealed old roster makes these either pins containing u
    or two zeros from a written knot on u. Complementation covers v=0.
    """
    boundaries = {tuple(sorted(((u, 1), (p, value)))) for p in {n for k in laws for n in k}
                  if p != u for value in (0, 1)}
    for law in laws:
        if u in law:
            boundaries.add(tuple((x, 0) for x in law if x != u))
    written = [{u, a}] if y is None else [{u, a}, {u, y}]
    for boundary in sorted(boundaries):
        names, values = zip(*boundary, strict=True)
        pin = pins(names, values)
        assert not query.solve(assumptions=pin + pins([u], [0]))
        if set(names) in written and values == (1, 1):
            continue
        tests = pin + pins([a], [0])
        if y is not None:
            tests += pins([y], [0])
        if not query.solve(assumptions=tests):
            return {"old_names": names, "old_values": values, "missing_fresh_value": 1}
    return None


def unaligned(query, base, names, required):
    return any(query.solve(assumptions=base + pins([v], [1-int(b)]))
               for v, b in zip(names, required, strict=True))


def original_ids(laws, fixed):
    """Exact original identities. A blocking clause forgets all grown variables."""
    result = set()
    with board(laws) as solver:
        while solver.solve(assumptions=fixed):
            literals = solver.get_model()[:27]
            result.add(sum((x > 0) << i for i, x in enumerate(literals)))
            solver.add_clause([-x for x in literals])
    return result


def signed_word(age, config, t):
    if age == "omit_66":
        return AXES, str(t)*4
    sign = "0100" if t == 0 else "1011"
    label = ANCESTORS[age]
    return config[label], config["alignment"][sign][label]


def mapping(layout, x):
    return x + sum(width for lower, width in layout["shifts"] if x >= lower)


def source_systems(origin, intro, end):
    stage = [tuple(k) for k in origin["stage"]] + [intro, end]
    raw = {"physical": stage, "omit_66": stage[:-1]}
    raw.update({label: [k for i, k in enumerate(stage) if i not in origin["cuts"][label]]
                for label in ANCESTORS})
    paid = {}
    for label, layout in origin["layouts"].items():
        mp = [mapping(layout, n) for n in range(49)]
        laws = list(map(tuple, layout["roster"])) + [tuple(mp[v] for v in law) for law in (intro, end)]
        paid[label] = mp, laws
    return raw, paid


def screening(raw, paid, config):
    stage = raw["physical"]
    signed_ok, faithful, outcomes = [], [], []
    with ExitStack() as stack:
        raw_q = {role: stack.enter_context(board(laws)) for role, laws in raw.items()}
        paid_q = {role: stack.enter_context(board(laws)) for role, (_, laws) in paid.items()}
        held = set(sites(raw["omit_66"]))
        for mp, laws in paid.values():
            available = sites(laws)
            held = {pair for pair in held if tuple(mp[v] for v in pair) in available}
        for u in AXES:
            retained = tuple(x for x in AXES if x != u)
            for a in sorted(x if z == u else z for x, z in held if u in (x, z)):
                for y in sorted(set(range(49)) - {u, a}):
                    valid = True
                    for t in (0, 1):
                        fixed = pins(retained + (u, a), (t, t, t, 1-t, t))
                        bypass = fixed + pins((y,), (t,))
                        physical = raw_q["physical"]
                        if not physical.solve(assumptions=fixed) or physical.solve(assumptions=bypass):
                            valid = False
                            break
                        for role, query in raw_q.items():
                            if role == "physical":
                                continue
                            names, required = signed_word(role, config, t)
                            if unaligned(query, bypass, names, required):
                                valid = False
                                break
                        if not valid:
                            break
                    if not valid:
                        continue
                    triple = [u, a, y]
                    signed_ok.append(triple)
                    for role, (mp, laws) in paid.items():
                        uu, aa, yy = (mp[v] for v in triple)
                        query = paid_q[role]
                        first = common_gate(query, laws, uu, aa)
                        second = common_gate(query, laws, uu, aa, yy)
                        if first or second:
                            outcomes.append({"choice": triple, "role": role,
                                             "introduction": first, "complete": second})
                            break
                    else:
                        faithful.append(triple)
    return {"signed_choices": signed_ok, "faithful_on_20": faithful, "first_refusal": outcomes}


def anchors_and_local(raw, config, source, candidates):
    sys.path.insert(0, str(ROOT / "research" / I / "independent"))
    from source398 import matched_N, origin as load_origin
    earlier = load_origin()
    latest, receipt = matched_N(tuple(raw["omit_66"]), tuple(raw["physical"][-1]), (47, 48),
                                earlier["source"], earlier["repeated"], AXES)
    assert latest is not None
    verified = {}
    for role, arm in latest.items():
        branches = []
        with board(arm.paid) as query:
            for u, a, y in candidates:
                uu, aa, yy = arm.names((u, a, y))
                assert tuple(sorted((uu, aa))) in sites(arm.paid)
                assert common_gate(query, arm.paid, uu, aa) is None
                assert common_gate(query, arm.paid, uu, aa, yy) is None
                branches.append([u, a, y])
        verified[role] = branches
    fibers = {}
    for t in (0, 1):
        sign = str(t)*4
        physical = raw["physical"]
        at66 = source["signed"][sign]
        base = pins(RETAIN, [t]*3)
        cases = {}
        for aval in (0, 1):
            rows = original_ids(physical, base + pins((48, 1), (1-t, aval)))
            assert rows
            cases[str(aval)] = sorted(hex(i) for i in rows)
        # Literal states for the original sibling and each appropriate retained/dropped mate.
        mates = {}
        for role, op in (("omit_second",46), ("omit_mark",45), ("bare_K",44), ("omit_64",47)):
            entries = at66["fixed_mates"][role]["rows"]
            selected = {}
            for u_hex, pair in entries.items():
                candidate = pair["post_both_reversed" if role == "omit_64" else "same_h"]
                if candidate is None:
                    continue
                restored, intact = int(pair["restored"], 16), int(candidate, 16)
                assert state_ok(restored, raw[role]) and state_ok(intact, physical)
                assert (restored & MASK) == (intact & MASK) == int(u_hex, 16)
                assert bits(restored, AXES) == sign and ((restored ^ intact) >> op) & 1
                if role == "omit_64":
                    assert bits(intact, RETAIN) == str(t)*3 and (intact >> 48 & 1) == 1-t
                else:
                    assert bits(intact, tuple(n for n in AXES if n != op)) == str(t)*3
                selected[u_hex] = [hex(restored), hex(intact)]
            assert selected
            mates[role] = {"count": len(selected), "one_full_pair": next(iter(selected.items()))}
        old_rows = {}
        for role, laws in raw.items():
            if role == "physical":
                continue
            names, required = signed_word(role, config, t)
            ordinary = base + pins((48,), (t,))
            inputs = original_ids(laws, ordinary)
            assert inputs
            with board(laws) as query:
                assert not unaligned(query, ordinary, names, required)
                # On an unlicensed row with u0=1-t, the odd close or introduction must force.
                for _, a, y in candidates:
                    assert not unaligned(query, base + pins((48,a,y), (1-t,t,t)), names, required)
            old_rows[role] = {"count": len(inputs), "one_input": hex(min(inputs))}
        # Every old state that reaches 0000/1111 in the 66 omission has the intact mate.
        with board(raw["omit_66"]) as before:
            assert not before.solve(assumptions=base + pins((48,47), (t,1-t)))
        assert {tuple(k) for k in physical if 48 in k} == {(1,47,48),(44,47,48)}
        fibers[sign] = {"intact_by_name_1": cases, "aligned_root_restorations": old_rows,
                        "older_mates": mates}
    return {"anchor_attempts": [r["anchors"] for r in receipt["attempts"]],
            "selected": receipt["first_success"]["anchors"], "all_three_on_first_step": verified,
            "signed_base_fibers": fibers}


def main():
    h, ref_h = archive(H_SEAL, H, "-E001_free_after_all_grown", "history.json.gz")
    c, ref_i = archive(I_SEAL, I, "-E001_next_grown", "census.json.gz")
    out = {"sources": [ref_h, ref_i], "first_window": []}
    for donor in c["all_donors"]:
        for witness in donor["witnesses"]:
            intro = tuple(donor["introduction"]["offer"]["knot"])
            end = tuple(witness["offer"]["knot"])
            raw, paid = source_systems(h["origin"], intro, end)
            digest = sha256(json.dumps(raw["physical"], separators=(",",":")).encode()).hexdigest()
            assert digest == witness["offer"]["stage_sha256"] and len(paid) == 20
            result = screening(raw, paid, h["origin"]["configuration"])
            out["first_window"].append({"intro":intro, "end":end, "stage_sha256":digest, **result})
            if len(out["first_window"]) == 1:
                out["canonical"] = anchors_and_local(raw, h["origin"]["configuration"],
                                                     witness["signed_readings"][0], result["faithful_on_20"])
    assert len(out["first_window"]) == 6
    result = json.dumps(out, indent=2) + "\n"
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "source_checks.json"
    if args.write:
        path.write_text(result)
    else:
        assert path.read_text() == result
    print(sha256(result.encode()).hexdigest(), path.name)


if __name__ == "__main__":
    main()
