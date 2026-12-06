"""Compare physical hidden-name hits with two exact relative relabellings."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import permutations, product
from math import comb, prod
from pathlib import Path
import gzip
import json
import time

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[2]
EARLIER = "SIXTEEN-CAUSES-20261206-001A"
GROWTH = "GROWN-LOWER-SUPPLY-20261206-001B"


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


@lru_cache(maxsize=None)
def avoidance(population, occupied, draws):
    """Chance that a uniform subset misses every occupied name."""
    assert 0 <= draws <= population and 0 <= occupied <= population
    if draws > population - occupied:
        return Fraction(0)
    return Fraction(comb(population - occupied, draws), comb(population, draws))


@dataclass(frozen=True)
class Role:
    measured: frozenset
    hidden: frozenset


def one_group(group, left, right):
    el, er = group & left.measured, group & right.measured
    shared = len(el & er)
    hl, hr = (group & left.hidden) - el, (group & right.hidden) - er
    return (avoidance(len(group) - len(el), len(hl), len(er) - shared)
            * avoidance(len(group) - len(er), len(el) - shared, len(hr)))


def clear(groups, left, right):
    return prod(one_group(g, left, right) for g in groups)


def has_exclusive_hit(left, right):
    return bool((left.hidden - left.measured) & right.measured
                or (right.hidden - right.measured) & left.measured)


def toy(groups, left, right):
    """Independently count every permitted label map of the second parent."""
    shared = left.measured & right.measured
    n = clear_count = 0
    for images in product(*(permutations(sorted(group)) for group in groups)):
        mapping = {x:y for group, image in zip(groups,images)
                   for x,y in zip(sorted(group),image)}
        if any(mapping[x] != x for x in shared):
            continue
        moved = Role(frozenset(map(mapping.get, right.measured)),
                     frozenset(map(mapping.get, right.hidden)))
        if left.measured & moved.measured != shared:
            continue
        n += 1
        clear_count += not has_exclusive_hit(left, moved)
    assert n and Fraction(clear_count, n) == clear(groups, left, right)
    return dict(label_maps=n, no_cross=clear_count, probability=str(Fraction(clear_count,n)))


def load_inputs():
    family = next((ROOT/"artifacts"/EARLIER).glob("*-E001_*"))
    enrollment, scan = (family/name for name in ["enrollment.json.gz","scan.json.gz"])
    growth = next((ROOT/"artifacts"/GROWTH).glob("*/growth-2.json"))
    lower, = [x for x in read(growth)["snapshots"] if x["target_sizes"] == ["thinned"]]
    names = lower["physical_name_for_original_index"]
    occupation = read(enrollment)
    assert lower["roster"] == occupation["base"] and set(names) == set(range(81)) - {18}
    roles = {}
    for entry in occupation["old_roles"] + occupation["new_roles"]:
        item = entry["proof"]
        key = tuple(item["physical_variant_indices"])
        measured = frozenset(names[x] for x,_ in item["signed_original_pins"])
        feeds = [feed for parent in item["parents"]
                 for join in parent["first_joins"] for feed in join["feeds"]]
        assert len(feeds) == 8 and len({f["lower_index"] for f in feeds}) == 8
        assert key not in roles
        roles[key] = Role(measured, frozenset(names[f["hidden"]] for f in feeds))
    return (names, roles, read(scan),
            {str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
             for p in (enrollment, scan, growth)})


def run():
    begin = time.monotonic()
    check_groups = [frozenset(range(4)), frozenset(range(4,8))]
    toy_left = Role(frozenset((0,1,4)),frozenset((0,2,5)))
    toy_right = Role(frozenset((0,2,6)),frozenset((2,5,7)))
    toy_checks = [toy(g,toy_left,toy_right) for g in (check_groups,[frozenset(range(8))])]
    names, roles, scan, hashes = load_inputs()
    group = [frozenset(x for x in names if x // 27 == i) for i in range(3)]
    whole = [frozenset(names)]
    # The fractional mean is evaluated over distinct probability values and their counts.
    counts = Counter()
    model = {"whole":Counter(), "group":Counter()}
    cross_by_cause = Counter()
    cross_by_block = Counter()
    grouped_axes = {}
    for row in scan["eligible_pairs"]:
        rank, block, first, second, shared_compact, projection = row[:6]
        left, right = (roles[tuple(i)] for i in (first, second))
        shared = left.measured & right.measured
        assert shared == {names[shared_compact]}
        original = scan["original_projections"][projection]
        assert left.measured | right.measured == {names[i] for i in original["axes"]}
        cross = has_exclusive_hit(left, right)
        shared_hit = bool(shared & (left.hidden | right.hidden))
        counts["physical"] += 1
        counts["exclusive_cross"] += cross
        counts["inclusive_cross"] += cross or shared_hit
        counts["shared_cross"] += shared_hit
        cross_by_cause[(original["cause"], cross)] += 1
        cross_by_block[(block, cross)] += 1
        sums = grouped_axes.setdefault(projection, [0,0,0.,0.])
        sums[0] += 1
        sums[1] += not cross
        for col, (key, groups) in enumerate([("whole",whole),("group",group)],2):
            q = clear(groups, left, right)
            model[key][q] += 1
            sums[col] += float(q)
    n = counts["physical"]
    assert n == 53529 and len(grouped_axes) == 52095
    qmean = {key:float(sum(q * m for q,m in prob.items()) / n)
             for key,prob in model.items()}
    equal_panels = dict(zip(("observed_clear","whole_clear","group_clear"),
                           (sum(values[i]/values[0] for values in grouped_axes.values())
                            / len(grouped_axes) for i in range(1,4))))
    return dict(source_sha256=hashes,counts=dict(counts), group_sizes=list(map(len,group)),
                weighting="Every enrolled physical pair gets one vote. Distinct-panel sensitivity first averages spellings within each panel.",
                exact_small_controls=toy_checks, observed_no_exclusive=n-counts["exclusive_cross"],
                observed_clear_fraction=(n-counts["exclusive_cross"])/n,
                predicted_clear_fractions=qmean, equal_weight_distinct_panels=equal_panels,
                by_type=[dict(cause=c,exclusive_hit=hit,count=k) for (c,hit),k in sorted(cross_by_cause.items())],
                by_block=[dict(block=b,exclusive_hit=hit,count=k) for (b,hit),k in sorted(cross_by_block.items())],
                elapsed_s=round(time.monotonic()-begin,3))


if __name__ == "__main__":
    result=run()
    (HOME/"result.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print({k:result[k] for k in ("counts","observed_clear_fraction","predicted_clear_fractions","elapsed_s")})
