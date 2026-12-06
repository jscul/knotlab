"""Look for the registered four-write sufficient witness on the first fixed donor."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
from subprocess import check_output
import sys

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/GROWN-RECURSION-20261205-001R/independent"))
from grown_controls import native_gate


SEAL = "0f709a270c4041c04c4294622c688d5f18342c05"
FAMILY = "WEIGHTED-PASSING-20261205-001A"
PATH = f"artifacts/{FAMILY}/{FAMILY}-E001_sampling/families/defensive/root-0.json.gz"
LIMIT = 1024
ALL_PAIR = ("00", "01", "10", "11")
SIGNS = ("0011", "1100")


def knot(*names):
    return tuple(sorted(names))


@cache
def held(stage):
    book = defaultdict(list)
    for index, law in enumerate(stage):
        for pair in combinations(law, 2):
            book[pair].append(index)
    return book


def alphabet(stage):
    return set(int(v) for law in stage for v in law)


@cache
def check_gate(stage):
    return native_gate(stage)["passes"]


def read(stage, axes, fixed=()):
    clauses = [tuple((v + 1) * sign for v in law) for law in stage for sign in (-1, 1)]
    units = [(v + 1) * (1 if s == "1" else -1) for v, s in fixed]
    out = {}
    with Minisat22(bootstrap_with=clauses) as board:
        for values in product("01", repeat=len(axes)):
            pins = [(v + 1) * (1 if s == "1" else -1) for v, s in zip(axes, values, strict=True)]
            if board.solve(assumptions=units + pins):
                state = sum(1 << (v - 1) for v in board.get_model() if v > 0)
                out["".join(values)] = hex(state)
    return out


def paid(stage, steps):
    rows = []
    for payer, third, is_fresh in steps:
        names = alphabet(stage)
        law = knot(*payer, third)
        if len(set(law)) != 3 or law in stage:
            raise ValueError("Duplicate or repeated-name knot")
        if (third not in names) != is_fresh or payer not in held(stage):
            return None
        donors = held(stage)[payer]
        stage += (law,)
        if not check_gate(stage):
            return None
        rows.append({"payer": payer, "third": third, "fresh": is_fresh, "knot": law, "donors": donors})
    return stage, rows


def spellings(base):
    pairs = held(base)
    choices = []
    for pair, donors in pairs.items():
        for c, p in permutations(pair):
            for da, db in permutations(donors, 2):
                h, = set(base[da]) - set(pair)
                j, = set(base[db]) - set(pair)
                choices.append((c, p, h, j, da, db))
    for c, p, h, j, da, db in sorted(choices):
        used = {c, p, h, j}
        partners = {x: sorted(y for y in range(27) if y not in used and knot(x, y) in pairs
                              and set(pairs[knot(x, y)]) - {da} and set(pairs[knot(x, y)]) - {db})
                    for x in (h, j, c)}
        for u, v, z in product(partners[h], partners[j], partners[c]):
            if len({u, v, z}) == 3:
                yield (c, p, h, j, u, v, z), da, db


def rule_for(role):
    c, _, h, j, u, v, z = role
    return ((knot(c, z), 27, True), (knot(u, h), 27, False),
            (knot(v, j), 28, True), (knot(27, c), 28, False))


def stage_for(base, steps):
    return base + tuple(knot(*payer, third) for payer, third, _ in steps)


def signed_checks(base, role, steps, removed):
    c, p, _, _, u, v, _ = role
    axes = (c, p, u, v)
    before = stage_for(base, steps[:-1])
    after = stage_for(base, steps)
    pre_table, post_table = read(before, axes), read(after, axes)
    lost = tuple(w for w in pre_table if w not in post_table)
    if len(pre_table) != 16 or lost != (SIGNS if removed is None else ()):
        return None, "full_signed_table"
    sides = (stage_for(base, steps[:2]), stage_for(base, steps[2:3]))
    signed = []
    for sign in SIGNS:
        t = sign[0]
        flip = str(1 - int(t))
        common = tuple(zip((c, p), sign[:2], strict=True))
        pin_word = tuple(zip(axes, sign, strict=True))
        products = [read(roster, (u, v), common) for roster in (before, after)]
        outputs = [read(roster, (27, 28), common) for roster in (before, after)]
        if removed is None and (tuple(outputs[0]) != ALL_PAIR or tuple(products[0]) != ALL_PAIR
                or set(outputs[1]) != set(ALL_PAIR) - {t * 2} or set(products[1]) != set(ALL_PAIR) - {flip * 2}):
            return None, "same_background_binding"
        branch = [read(side, (output,), common + ((r, flip),))
                  for side, r, output in zip(sides, (u, v), (27, 28), strict=True)]
        if any(set(row) != ({"0", "1"} if side == removed else {t}) for side, row in enumerate(branch)):
            return None, "local_or_cross_release"
        restored = read(after, (27, 28), pin_word)
        if set(restored) != (set() if removed is None else ({flip + t}, {t + flip})[removed]):
            return None, "full_attributed_release"
        signed.append({"word": sign, "local_outputs": branch, "same_background_observed": products,
                       "same_background_operands": outputs, "after_close_with_word": restored,
                       "preclose_word_witness": pre_table[sign]})
    return {"before_words": list(pre_table), "after_words": list(post_table), "signs": signed}, None


def matched(prefixes, anchors, real):
    for pair in sorted(anchors):
        x, _ = pair
        p = max(alphabet(prefixes[0])) + 1
        q = p + 1
        extra = ((pair, p, True), (knot(x, p), q, True))
        tested = []
        for stage in prefixes:
            true = paid(stage, extra + (real,))
            neutral = paid(stage, extra + ((knot(p, q), real[1], False),))
            if true is None or neutral is None:
                break
            # For each public completion choose P=1-x and Q=1-real_third.
            # These extend both sponsors and the neutral knot for every public state.
            tested.append({"true": true[1], "neutral": neutral[1]})
        if len(tested) == len(prefixes):
            return {"common_anchor": pair, "arms": tested}
    return None


def candidate(base, role, da, db):
    steps = rule_for(role)
    bases = (base, base[:da] + base[da + 1:], base[:db] + base[db + 1:])
    if not all(check_gate(origin) for origin in bases):
        return None, "invalid_lower_cut"
    rows, prefixes = [], []
    for origin, removed in zip(bases, (None, 0, 1), strict=True):
        signed, why = signed_checks(origin, role, steps, removed)
        if why:
            return None, why
        for subset in (steps, steps[:2], steps[2:3]):
            if paid(origin, subset) is None:
                return None, "full_or_isolated_replay"
        prefix = stage_for(origin, steps[:-1])
        prefixes.append(prefix)
        rows.append(signed)
    c, p, h, j, u, v, _ = role
    blocked = {c, p, u, v, h, j, 27, 28}
    common = set.intersection(*(set(held(origin)) for origin in prefixes))
    anchors = [pair for pair in common if max(pair) < 27 and blocked.isdisjoint(pair)]
    match = matched(prefixes, anchors, steps[-1])
    if match is None:
        return None, "no_common_match"
    physical = paid(base, steps)[1]
    weight = Fraction(1)
    payouts = []
    prefix = base
    for row in physical:
        m, n = len(held(prefix)), len(alphabet(prefix))
        mass = Fraction(1, 10 * m) if row["fresh"] else Fraction(9, 10 * m * n)
        payouts.append({"held_pairs": m, "width": n, "mass": str(mass)})
        weight *= mass
        prefix += (row["knot"],)
    return {"roles_c_p_h_j_u_v_z": role, "two_lower_indices": (da, db), "two_lower_knots": (base[da], base[db]),
            "four_steps": physical, "paid_common_match": match, "signed_cases": rows,
            "four_raw_masses": payouts, "native_probability_of_prescribed_first_four_raw": str(weight),
            "equal_256_donor_unconditional_lower_bound": str(weight / 256)}, None


def run():
    blob = check_output(["git", "show", SEAL + ":" + PATH], cwd=ROOT)
    item = json.loads(gzip.decompress(blob))
    base = tuple(tuple(k) for k in item["real_start"])
    reasons = Counter()
    out = {"seal": SEAL, "path": PATH, "gzip_sha256": sha256(blob).hexdigest(),
           "conditional_lower": base, "limit": LIMIT}
    for index, (role, da, db) in enumerate(spellings(base), 1):
        if index > LIMIT:
            break
        result, why = candidate(base, role, da, db)
        if result:
            return out | {"checked": index, "earlier_rejections": reasons, "witness": result}
        reasons[why] += 1
    return out | {"checked": sum(reasons.values()), "rejections": reasons, "witness": None}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
