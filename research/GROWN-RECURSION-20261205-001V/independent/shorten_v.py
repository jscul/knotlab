"""Audit the conditional two-state shortening and exact one-past projections."""

from itertools import combinations, product
import os
import resource
from time import perf_counter

from replay_v import A, ROSTER_BIRTH, checked_append, equal, holder, layout_names, newest_fork, pins, require, sat, save, source


RULE = (40, 28)
LIMIT = 20
LONG = 21
WORDS = tuple(map("".join, product("01", repeat=3)))


def state_relation(a, b):
    return {(left, right) for left, right in product("01", repeat=2) if not (a == left == right or b == left == right)}


def compose(x, y):
    return {(left, right) for left, through in x for mid, right in y if mid == through}


def gap_type(n):
    return n if n < 2 else 2 + n % 2


def patterns(length):
    return {tuple(gap_type(j - i) for i, j in zip((0, *observed), (*observed, length)))
            for k in range(3) for observed in combinations(range(1, length), k)}


def short_stretch(n):
    return min(n, 8 + n % 2)


def checked_abstract():
    identity = {("0", "0"), ("1", "1")}
    relations = 0
    for a, y, z in product("01", repeat=3):
        for phase in (0, 1):
            steps = (state_relation(a, y), state_relation(a, z))[::(1 if phase == 0 else -1)]
            product2 = compose(*steps)
            require(identity <= product2 and compose(product2, product2) == product2,
                    "A two-step relation over fixed complete old bits is not reflexive and idempotent")
            trajectory = [identity]
            for count in range(1, 51):
                trajectory.append(compose(trajectory[-1], steps[(count - 1) % 2]))
                require(trajectory[count] == trajectory[gap_type(count)], "The four ordinary gap types disagree on a complete old assignment")
                relations += 1
    for length in range(61):
        equal(sorted(patterns(length)), sorted(patterns(short_stretch(length))),
              "all positional order, parity and adjacency types for up to two interior names")
    ordinary = state_relation("0", "0")
    three = compose(compose(ordinary, ordinary), ordinary)
    require(("0", "0") not in ordinary and ("0", "0") in three,
            "The planted control failed to distinguish singleton from longer odd gaps")
    return {"fixed_old_assignments_times_phase": 16, "ordinary_relation_checks": relations,
            "both_directions_of_observation_type_through": 60, "private_free_bound": 17, "uniform_private_bound": LIMIT,
            "negative_control_for_an_odd_length_only_bound": {"fixed_partners": (0, 0, 0), "endpoints": "00", "length_1_allowed": False, "length_3_allowed": True},
            "argument": "Two opposed pairs persist. A two-step product contains identity. For two bits each reflexive relation is transitive."
                        " Its square is itself. Cap a stretch at even eight or odd nine while preserving the types of up to three gaps."
                        " A non-minimal even padding fits into any gap of length at least two without altering its type."
                        " A single historic private fork and a final half-step leave two ordinary stretches and two literal steps."}


def fold(n, observations, exceptional):
    points = sorted({0, n, *observations, *exceptional, *(i - 1 for i in exceptional)})
    mapped = {0: 0}
    for left, right in zip(points, points[1:]):
        mapped[right] = mapped[left] + gap_type(right - left)
    return mapped


def place_in(length, desired, taps):
    points = sorted({0, *taps, length})
    gaps = [gap_type(b - a) for a, b in zip(points, points[1:])]
    extra = desired - sum(gaps)
    require(extra >= 0 and extra % 2 == 0, "No parity-preserving placement at the purported shorter length")
    if extra:
        i = next(i for i, g in enumerate(gaps) if g >= 2)
        gaps[i] += extra
    out = {0: 0}
    seen = 0
    for point, gap in zip(points[1:], gaps, strict=True):
        seen += gap
        out[point] = seen
        require(seen % 2 == point % 2, "Padding a shortened ordinary stretch changes a marked phase")
    return out


def tail(start, n, omit=(), final_half=False):
    s = start
    for j in range(1, n + 1):
        u, v = holder(j - 1), holder(j)
        s += ((A, u, v),)
        if j not in omit and not (final_half and j == n):
            s += ((RULE[(j - 1) % 2], u, v),)
    return s


def full_projection(stage, axes):
    with sat(stage) as board:
        return tuple(w for w in WORDS if board.solve(assumptions=pins(axes, w)))


def exact_match(long, short, xyz, xyz_short):
    written_here = tuple(sorted(xyz)) in long
    require(written_here == (tuple(sorted(xyz_short)) in short), "The shorter projection changes written-versus-unwritten status")
    required = tuple(w for w in WORDS if not written_here or len(set(w)) == 2)
    equal((full_projection(long, xyz), full_projection(short, xyz_short)), (required, required), "the exact physical or private projection on the long and short stages")
    return {"long_axes": xyz, "short_axes": xyz_short, "both_words": required, "written": written_here}


def retained_arm(start, fork_at, ending, flavor, terminal_intro=False):
    old = tail(start, fork_at, final_half=True)
    now = tail(start, fork_at)
    payer = holder(fork_at - 1), holder(fork_at)
    age = ROSTER_BIRTH + 2 * fork_at
    live, picked = newest_fork(old, now, now[-1], payer, age)
    arm = live[f"fresh_{flavor}_{age}"]
    stage = arm["roster"]
    for j in range(fork_at + 1, ending + 1):
        u, v = holder(j - 1), holder(j)
        writes = [((A, u, v), (A, u))]
        if not (terminal_intro and j == ending):
            writes.append(((RULE[(j - 1) % 2], u, v), (u, v)))
        for law, pay in writes:
            stage, checked = checked_append(stage, layout_names(law, arm["shifts"]), layout_names(pay, arm["shifts"]))
            require(checked["passes"], "A representative inherited private arm fails its exact retained payer or gate")
    return arm | {"roster": stage}, picked


def one_past_projection_tests():
    start = source()["real"]
    direct = []
    trials = (("written_even_or_odd_closing", (), False, (("old", 40), ("tail", 20), ("tail", 21))),
              ("three_separated_holders", (), False, (("tail", 4), ("tail", 19), ("tail", 21))),
              ("single_earlier_omission_and_terminal_intro", (11,), True, (("old", 36), ("tail", 10), ("tail", 21))),
              ("unwritten_earlier_removed_close", (11,), False, (("old", 40), ("tail", 10), ("tail", 11))))
    for title, omissions, half, reading in trials:
        observed = [n for k, n in reading if k == "tail"]
        exceptional = (*omissions, *((LONG,) if half else ()))
        transfer = fold(LONG, observed, exceptional)
        xyz = tuple(holder(v) if typ == "tail" else v for typ, v in reading)
        short_xyz = tuple(holder(transfer[v]) if typ == "tail" else v for typ, v in reading)
        long = tail(start, LONG, omissions, half)
        short = tail(start, transfer[LONG], tuple(transfer[i] for i in omissions), half)
        direct.append({"case": title, "short_length": transfer[LONG], "mapping": transfer, "truth_table": exact_match(long, short, xyz, short_xyz)})
    new_private = []
    for kind in ("true", "null"):
        long, root_anchor = retained_arm(start, LONG, LONG, kind)
        short, short_anchor = retained_arm(start, 9, 9, kind)
        require(root_anchor["anchors"] == short_anchor["anchors"] == (0, 9) and root_anchor["rank"] == short_anchor["rank"] == 1,
                "The actual and shortened private fork choose different first anchors")
        ap, aq = root_anchor["private_names"]
        bp, bq = short_anchor["private_names"]
        sample = [((ap, aq, 40), (bp, bq, 40)), ((ap, aq, 36), (bp, bq, 36))]
        for u, v in ((7, 21), (20, 21), (5, 12)):
            mapping = place_in(20, 8, tuple(x for x in (u, v) if x < 21)) | {21: 9}
            xyz = (ap, *layout_names((holder(u), holder(v)), long["shifts"]))
            short_xyz = (bp, *layout_names((holder(mapping[u]), holder(mapping[v])), short["shifts"]))
            sample.append((xyz, short_xyz))
        new_private += [{"role": kind, **exact_match(long["roster"], short["roster"], a, b)} for a, b in sample]
    older, earlier_pick = retained_arm(start, 10, 21, "null", terminal_intro=True)
    older_short, other_pick = retained_arm(start, 10, 19, "null", terminal_intro=True)
    ends = place_in(10, 8, (5,)) | {11: 9}
    taps = (15, 21)
    mapped = tuple(10 + ends[v - 10] for v in taps)
    a = (earlier_pick["private_names"][1], *layout_names(tuple(holder(v) for v in taps), older["shifts"]))
    b = (other_pick["private_names"][1], *layout_names(tuple(holder(v) for v in mapped), older_short["shifts"]))
    older_private = exact_match(older["roster"], older_short["roster"], a, b)
    return {"ordinary_real_samples": direct, "latest_private_samples": new_private, "earlier_private_with_terminal_intro": older_private,
            "one_past_independent_stage": (97, 98), "raw_random_draws": 0}


if __name__ == "__main__":
    t0 = perf_counter()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    os.sched_setaffinity(0, {max(os.sched_getaffinity(0))})
    answer = {"abstract_shortening": checked_abstract(), "replayed_one_past_projection_examples": one_past_projection_tests()}
    answer["seconds"] = round(perf_counter() - t0, 3)
    print(save("shorten_v.json.gz", answer))
