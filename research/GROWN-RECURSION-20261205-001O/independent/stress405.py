"""Compare literal rung 21 with independently shortened physical and paid contexts."""

from itertools import product
from time import perf_counter

from source405 import TICKET, archived_source, save
from origin387 import origin
from panel405 import axes_for, include_local, step_certificate
from payment381 import audit_layout, old
from relations370 import Project, digest, read_at, require
from replay385 import equal
from retained_originals import Comparison, gate


SEAL = "2866783e754a9d3479d8fdef21d1304b3ed261f1"
FILE = f"research/{TICKET}/finite/twenty.json.gz"
RULE = (4, 44)
HOLDER = 48
BOUND = 20
END = 21
WORDS = tuple("".join(x) for x in product("01", repeat=3))


def shortest(steps):
    return steps if steps <= 1 else 2 + steps % 2


def structure(base, n, omissions=()):
    stage = base
    for i in range(1, n + 1):
        u, v = HOLDER + i - 1, HOLDER + i
        y = RULE[(i - 1) % 2]
        stage += ((1, u, v),)
        if i not in omissions:
            stage += ((y, u, v),)
    return stage


def restricted_map(n, observed, exceptions=()):
    path = sorted({0, n, *observed, *exceptions, *(x - 1 for x in exceptions)})
    moves, cursor = {0: 0}, 0
    for first, next0 in zip(path, path[1:]):
        cursor += shortest(next0 - first)
        moves[next0] = cursor
    return moves


def discrete_map_to_eight(observed):
    points = sorted({0, BOUND, *observed})
    gaps = [shortest(b - a) for a, b in zip(points, points[1:])]
    extra = 8 - sum(gaps)
    require(extra >= 0 and extra % 2 == 0, "A representative shrinks away part of a two-holder projection")
    if extra:
        gap = next(i for i, n in enumerate(gaps) if n >= 2)
        gaps[gap] += extra
    out, point = {0: 0, END: 9}, 0
    for i, v in enumerate(points[1:]):
        point += gaps[i]
        out[v] = point
        require(point % 2 == v % 2, "Padding an ordinary stretch changes the parity of an observed holder")
    require(point == 8, "Private fork comparison is on the wrong shape of closed prefix")
    return out


def direct_projection(laws_a, laws_b, axes_a, axes_b):
    with Project(laws_a) as a, Project(laws_b) as b:
        words_a = list(a.table(axes_a, WORDS, complement=False))
        words_b = list(b.table(axes_b, WORDS, complement=False))
    written = tuple(sorted(axes_a)) in laws_a
    require(written == (tuple(sorted(axes_b)) in laws_b), "One-past reduction changes written-versus-unwritten classification")
    expected = [w for w in WORDS if not written or len(set(w)) == 2]
    equal((words_a, words_b), (expected, expected), "direct source and shortened whole-stage projections")
    return {"actual_axes": axes_a, "short_axes": axes_b, "both_words": expected, "written": written}


def end20(root):
    ref = read_at(SEAL, FILE)
    saved, summary = ref["end_origin"], ref["summary"]
    real = tuple(map(tuple, saved["stage"]))
    require(real == structure(root["stage"], BOUND) and digest(real) == summary["ending_stage_sha256"]
            and len(saved["layouts"]) == 83, "The one-past stress starts on a different exact twenty-rung state")
    base = root["stage"]
    cases = {}
    for role, layout in saved["layouts"].items():
        shifted = layout["shifts"]
        require(len(shifted) <= 1, "The archived roster has an unregistered repeated private shift")
        pivot, offset = shifted[0] if shifted else (HOLDER + BOUND + 1, 0)
        restored = tuple(k for pos, k in enumerate(real) if pos not in saved["cuts"][role])
        paid = tuple(map(tuple, layout["roster"]))
        v = old.Arm(restored, paid, pivot, offset, tuple(map(tuple, layout["private_bits"])))
        audit_layout(v)
        require(gate(v.paid)["passes"], "A saved ending comparison is not itself whole-stage lawful")
        cases[role] = Comparison(v)
    equal(root["stage"], base, "the original prefix preceding the 20 specified closures")
    return real, cases


def after_source_forks(base, rung):
    whole = structure(base, rung)
    before = whole[:-1]
    new = HOLDER + rung
    selected, track = include_local(before, whole, whole[-1], (new - 1, new), axes_for(new), rung)
    require(selected and track["first_success"]["anchors"] == (0, 10) and track["first_success"]["rank"] == 2,
            "The compressed representative chooses a different first private fork")
    first = track["attempts"][0]
    require(first["anchors"] == (0, 2) and not first["written"][0]["passes"], "A shorter private state changes the first anchor's gate")
    return selected, track


def compare_while_growing(root, outcome):
    long_after = structure(root["stage"], END)
    actual = []
    for name, exception, bits in (
        ("physical_written_close", (), (("old", 4), ("u", 20), ("u", 21))),
        ("physical_unwritten_three_holders", (), (("u", 7), ("u", 20), ("u", 21))),
        ("earlier_omission_and_final_intro", (10, END), (("old", 12), ("u", 10), ("u", 21))),
        ("earlier_omitted_close_own_names", (10,), (("old", 44), ("u", 9), ("u", 10))),
    ):
        observed = [value for k, value in bits if k == "u"]
        mapping = restricted_map(END, observed, exception)
        shorten = structure(root["stage"], mapping[END], tuple(mapping[x] for x in exception))
        source = long_after if not exception else structure(root["stage"], END, exception)
        x = tuple(v if k == "old" else HOLDER + v for k, v in bits)
        y = tuple(v if k == "old" else HOLDER + mapping[v] for k, v in bits)
        require(gate(source)["passes"] and gate(shorten)["passes"], "Directly chosen physical or omitted comparison fails a whole stage")
        actual.append({"case": name, "long_rungs": END, "short_rungs": mapping[END], "map": mapping,
                       "comparison": direct_projection(source, shorten, x, y)})
    short, confirmed = after_source_forks(root["stage"], 9)
    private_check = {"long_anchors": outcome["new_local_comparison"]["first_success"]["anchors"],
                     "short_anchors": confirmed["first_success"]["anchors"], "sample_words": []}
    last_long = outcome["close"][0]
    last_short = 66 + 18
    require(private_check["long_anchors"] == private_check["short_anchors"] == (0, 10), "The two stages selected different private anchor pairs")
    # Each half-last stem has a fixed terminal index. The eight ordinary steps
    # realize the chosen two-interior-holder types of the long stem.
    arms21 = outcome["stress_paid_arms"]
    for role in ("fresh_true", "fresh_null"):
        a = arms21[f"{role}_{last_long}"].arm
        b = short[f"{role}_{last_short}"].arm
        ap, aq = tuple(t[0] for t in a.private_bits)
        bp, bq = tuple(t[0] for t in b.private_bits)
        require(gate(a.paid)["passes"] and gate(b.paid)["passes"], "The compared current local private gate fails")
        pairs = [((ap, aq, 4), (bp, bq, 4)), ((0, 10, ap), (0, 10, bp))]
        for taps in ((7, END), (20, END), (5, 12)):
            old_observed = [j for j in taps if j < END]
            positions = discrete_map_to_eight(old_observed)
            at = (ap, *(a.names((HOLDER + j,))[0] for j in taps))
            bt = (bp, *(b.names((HOLDER + positions[j],))[0] for j in taps))
            pairs.append((at, bt))
        for first, second in pairs:
            test = direct_projection(a.paid, b.paid, first, second)
            private_check["sample_words"].append({"role": role, **test})
    return {"physical_and_early_cut_words": actual, "latest_private_fork": private_check}


if __name__ == "__main__":
    tick = perf_counter()
    root = archived_source()
    past, arms = end20(root)
    completed, after = step_certificate(root, arms, past, *RULE, END)
    require(after is not None and completed["qualifies"] and completed["signed"]["older_58_sensitivity"],
            "A one-past physical, signed or chronological comparison fails the proposed uniform rule")
    completed["stress_paid_arms"] = after
    probe = compare_while_growing(root, completed)
    del completed["stress_paid_arms"]
    proof = {"archived_20_rung_source": SEAL, "synthetic_next_rung": END, "terminal_paid_histories": len(after), "full_rung": completed,
             "typed_shortening_stress": probe, "new_draws": 0, "seconds": round(perf_counter() - tick, 3)}
    print(save("separate_rung21_stress405.json.gz", proof, zipped=True))
    print(proof["seconds"], completed["close"], len(after), len(probe["physical_and_early_cut_words"]), len(probe["latest_private_fork"]["sample_words"]))
