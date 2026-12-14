"""Regrow the recorded samples using the referee's completion law.

The record's random-number indices depend on its presentation of the names,
even when two layouts describe the same allowed states. Reproduce its block
and part ordering with projections of the referee's relation. The source
results are read only after a sample has been produced.
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_SELF, getrusage
from statistics import mean
from struct import pack
from time import perf_counter

from factor_audit import audit_block
from law import Part, raw_step, seed_part


CHECKPOINTS = (250, 500, 1000, 2000, 3000, 5000, 7000, 10000)
RECORD = Path(__file__).resolve().parent.parent / "results"


def origin(group):
    first = group[0]
    return (first - 9) // 6 + 1 if first > 8 else 0


def same_origin_masks(groups):
    masks = {}
    for i, group in enumerate(groups):
        owner = origin(group)
        masks[owner] = masks.get(owner, 0) | (1 << i)
    full = (1 << len(groups)) - 1
    return [mask for mask in masks.values() if mask != full]


def projections(block, mask):
    left, right = [], []
    for i, group in enumerate(block.groups):
        (left if mask & (1 << i) else right).append(group)
    return block.project(tuple(left)), block.project(tuple(right))


def product(block, mask):
    left, right = projections(block, mask)
    if left.word_count * right.word_count == block.word_count:
        return left, right
    return None


def masks_through_first(n, sizes):
    for size in sizes:
        for subset in combinations(range(1, n), size - 1):
            yield 1 | sum(1 << i for i in subset)


def record_products(block):
    """Order the record's Cartesian factors, with the same candidate order."""
    n = len(block.groups)
    if n <= 1:
        return [block]
    candidates = [1 << i for i in range(n)] + same_origin_masks(block.groups)
    if n <= 8:
        candidates.extend(masks_through_first(n, range(2, n)))
    # A cut works precisely when it leaves every finest factor on one side.
    # Obtain those factors from the independently implemented relation.
    factor_groups = [factor.groups for factor in block.factor()]
    if len(factor_groups) > 1:
        bits = {group: 1 << i for i, group in enumerate(block.groups)}
        factors = [sum(bits[group] for group in groups) for groups in factor_groups]
        for mask in candidates:
            if all((mask & factor) in (0, factor) for factor in factors):
                left, right = projections(block, mask)
                return record_products(right) + record_products(left)
    if n >= 3 and all(len(group) == 1 for group in block.groups):
        block = block.compress_mixed()
    return [block]


def parity_population(block, parity):
    if parity not in block.parities:
        return 0
    if len(block.parities) == 1:
        return block.word_count
    return block.restrict_parity(parity).word_count


def parity_product(block, mask, parity, *, need_two_words):
    left, right = projections(block, mask)
    if need_two_words and min(left.word_count, right.word_count) < 2:
        return None
    compatible = sum(
        parity_population(left, p) * parity_population(right, parity ^ p)
        for p in (0, 1)
    )
    if compatible == block.word_count:
        return left, right
    return None


def flip_components(block):
    """Find the two-change components in record variable order."""
    n = len(block.groups)
    components = [1 << i for i in range(n)]
    for i, j in combinations(range(n), 2):
        first, second = components[i], components[j]
        if first != second and block.can_flip((1 << i) | (1 << j)):
            joined = first | second
            for k in range(n):
                if joined & (1 << k):
                    components[k] = joined
    return list(dict.fromkeys(components))


def record_fixed(block, parity):
    if len(block.groups) == 1:
        return [Part((block,), parity)]
    n = len(block.groups)
    candidates = same_origin_masks(block.groups)
    if n <= 8:
        candidates.extend(masks_through_first(n, range(2, n - 1)))
    for mask in candidates:
        split = parity_product(block, mask, parity, need_two_words=True)
        if split is not None:
            break
    else:
        split = None
        if n > 8:
            components = flip_components(block)
            if len(components) > 1:
                split = parity_product(block, components[0], parity, need_two_words=False)
                if split is None:
                    raise ValueError("first two-change component failed the record's parity cut")
    if split is None:
        return [Part((block,), parity)]
    left, right = split
    return record_parts(record_products(left) + record_products(right), parity)


def record_parts(blocks, parity):
    fixed, open_blocks = [], []
    for block in reversed(blocks):
        if not block.word_count:
            raise ValueError("the sampled pair had no missing successor word")
        if not block.groups:
            continue
        if len(block.parities) == 1:
            p, = block.parities
            fixed.extend(record_fixed(block, p))
            parity ^= p
        else:
            open_blocks.append(block)
    if len(open_blocks) > 1:
        split_any = False
        remaining = []
        for block in open_blocks:
            if len(block.groups) == 1:
                remaining.append(block)
                continue
            mask = sum(1 << i for i in range(len(block.groups))
                       if not block.can_flip(1 << i))
            if not mask:
                remaining.append(block)
                continue
            split = product(block, mask)
            if split is None:
                raise ValueError("the record's nonchanging variables did not give a product")
            split_any = True
            for side in split:
                remaining.extend(record_products(side))
        if split_any:
            fixed.extend(record_parts(remaining, parity))
        else:
            fixed.append(Part(open_blocks, parity))
    elif open_blocks:
        block, = open_blocks
        for side in record_products(block.restrict_parity(parity)):
            p, = side.parities
            fixed.extend(record_fixed(side, p))
    elif parity:
        raise ValueError("fixed parities did not exhaust the total parity")
    return fixed


def record_step(part, x, y, fresh):
    blocks, parity = raw_step(part, x, y, fresh)
    for old_block in part.blocks:
        paid_group = next((group for group in old_block.groups if x in group and y in group), None)
        if paid_group is not None:
            # The record appends the two-paid group's remainder after the
            # untouched variables of that block.
            other = tuple(group for group in old_block.groups if group != paid_group)
            remainder = tuple((name,) for name in paid_group if name not in (x, y))
            blocks = blocks[:-1] + (blocks[-1].reordered(other + remainder + (fresh,)),)
            break
    old = {id(block) for block in part.blocks}
    ordered = []
    for block in blocks:
        if id(block) in old:
            ordered.append(block)
        else:
            ordered.extend(record_products(block))
    return record_parts(ordered, parity)


def block_width(block):
    return sum(map(len, block.groups))


def part_kind(part, *, exact_products=False):
    signature = []
    for block in part.blocks:
        factors = block.factor() if exact_products else (block,)
        for factor in factors:
            if factor is not block and all(len(group) == 1 for group in factor.groups):
                factor = factor.compress_mixed()
            group_sizes = tuple(sorted(len(group) for group in factor.groups if len(group) > 1))
            signature.append((block_width(factor), len(factor.groups), factor.word_count,
                              tuple(sorted(factor.parities)), group_sizes))
    return len(part.names), part.parity, tuple(sorted(signature))


def one_birth_shape(groups, words):
    """Check the actual word relation expected from paying two in one plain group."""
    n = len(groups)
    sixes = [i for i, group in enumerate(groups) if len(group) == 6]
    if len(sixes) != 1 or n not in (3, 4, 5):
        return None
    six = sixes[0]
    if any(len(group) != 1 for i, group in enumerate(groups) if i != six):
        return None
    six_bit = 1 << six
    other = ((1 << n) - 1) ^ six_bit
    expect = {word for word in range(1 << n)
              if not word & six_bit or word & other not in (0, other)}
    if words == expect:
        return groups[six], tuple(sorted(group[0] for i, group in enumerate(groups) if i != six))
    return None


def remembered_relation(part, x, y):
    if len(part.blocks) > 1:
        for block in part.blocks:
            if len(block.groups) == 1:
                group, = block.groups
                if 4 <= len(group) <= 6 and x in group and y in group:
                    return tuple(sorted(name for name in group if name not in (x, y)))
    return None


class Sample:
    def __init__(self, seed, weighting, successor):
        self.rng = Random(seed)
        self.weighting = weighting
        self.successor = successor
        root = seed_part()
        self.parts = {0: root}
        self.part_of = {name: 0 for name in root.names}
        self.next_part = 1
        self.live = list(range(1, 9))
        self.position = {name: i for i, name in enumerate(self.live)}
        self.kinds = Counter()
        self.new_kind_births = []
        self.exact_kinds = Counter()
        self.exact_new_kind_births = []
        self.separation_signatures_changed = []
        self.one_birth_origins = {}
        self.paid = sha256()
        self.first_births = []

    def payment(self):
        if self.weighting == "name":
            x = self.live[self.rng.randrange(len(self.live))]
            part_id = self.part_of[x]
            part = self.parts[part_id]
            while True:
                y = part.names[self.rng.randrange(len(part.names))]
                if x != y:
                    return part_id, part, x, y
        ids = list(self.parts)
        weights = [len(self.parts[pid].names) * (len(self.parts[pid].names) - 1) // 2
                   for pid in ids]
        part_id, = self.rng.choices(ids, weights=weights)
        part = self.parts[part_id]
        x, y = self.rng.sample(part.names, 2)
        return part_id, part, x, y

    def birth(self, k):
        part_id, part, x, y = self.payment()
        first = 9 + 6 * (k - 1)
        fresh = tuple(range(first, first + 6))
        result = self.successor(part, x, y, fresh)
        biggest = max(result, key=lambda child: len(child.names))
        if sum(len(child.names) for child in result) != len(part.names) + 4:
            raise ValueError(f"birth {k} did not replace two names with six")

        old_relation = remembered_relation(part, x, y)
        if old_relation is not None:
            self.one_birth_origins[fresh] = old_relation
        self.paid.update(pack("<8Q", x, y, *fresh))
        if k <= 8:
            self.first_births.append([x, y, *fresh])

        del self.parts[part_id]
        for name in (x, y):
            del self.part_of[name]
            index = self.position.pop(name)
            last = self.live.pop()
            if last != name:
                self.live[index] = last
                self.position[last] = index
        for name in fresh:
            self.position[name] = len(self.live)
            self.live.append(name)
            self.part_of[name] = part_id
        for child in result:
            if child is biggest:
                self.parts[part_id] = child
                continue
            new_id = self.next_part
            self.next_part += 1
            self.parts[new_id] = child
            for name in child.names:
                self.part_of[name] = new_id
            key = part_kind(child)
            if key not in self.kinds:
                self.new_kind_births.append(k)
            self.kinds[key] += 1
            exact_key = part_kind(child, exact_products=True)
            if exact_key not in self.exact_kinds:
                self.exact_new_kind_births.append(k)
            self.exact_kinds[exact_key] += 1
            if exact_key != key:
                self.separation_signatures_changed.append({
                    "birth": k, "groups": child.names,
                    "record_signature": key, "exact_signature": exact_key,
                })

    def census(self):
        largest = max(self.parts.values(), key=lambda part: len(part.names))
        width = Counter()
        variable_count = Counter()
        width_by_variables = Counter()
        joint_per_part = Counter()
        stored_width = Counter()
        stored_in_largest = Counter()
        exact_in_largest = Counter()
        common_form = Counter()
        one_birth = Counter()
        usual_examples = {}
        classification_changes = Counter()
        disagreement_examples = []
        total = 0
        audited = wide = wide_products = 0
        widest = stored_widest = (0, 0)
        for part in self.parts.values():
            in_part = 0
            for block in part.blocks:
                if len(block.groups) <= 1:
                    audited += 1
                    continue
                words = frozenset(block.words)
                variables = tuple(group if len(group) > 1 else group[0] for group in block.groups)
                audit = audit_block(variables, words)
                audited += 1
                wide += len(block.groups) > 8
                wide_products += len(block.groups) > 8 and len(audit["prime_masks"]) > 1
                named_width = block_width(block)
                old_joint = audit["stored_joint"]
                if old_joint:
                    stored_width[named_width] += 1
                    stored_widest = max(stored_widest, (named_width, len(part.names)))
                    if part is largest:
                        stored_in_largest[named_width] += 1
                factors = [factor for factor in audit["factors"] if factor["joint"]]
                if len(audit["prime_masks"]) > 1:
                    classification_changes["split_stored_block"] += 1
                if old_joint and not factors:
                    classification_changes["stored_joint_exact_plain"] += 1
                elif not old_joint and factors:
                    classification_changes["stored_plain_exact_joint"] += 1
                if len(disagreement_examples) < 8 and (
                        len(audit["prime_masks"]) > 1 or old_joint != bool(factors)):
                    disagreement_examples.append({
                        "groups": block.groups, "compressed_rows": len(words),
                        "compressed_words": sorted(words), "audit": audit,
                    })
                in_part += len(factors)
                for factor in factors:
                    w, v = factor["width"], factor["variables"]
                    width[w] += 1
                    variable_count[v] += 1
                    width_by_variables[(w, v)] += 1
                    widest = max(widest, (w, len(part.names)))
                    if part is largest:
                        exact_in_largest[w] += 1
                if len(factors) == 1 and len(audit["prime_masks"]) == 1 and named_width in (8, 9, 10):
                    shape = one_birth_shape(block.groups, words)
                    if shape is not None:
                        common_form[named_width] += 1
                        fresh, remainder = shape
                        witnessed = self.one_birth_origins.get(fresh) == remainder
                        one_birth[named_width] += witnessed
                        usual_examples.setdefault(named_width, {
                            "groups": block.groups, "words": sorted(words),
                            "recorded_with_same_names_at_birth": witnessed,
                        })
            joint_per_part[in_part] += 1
            total += in_part

        return {
            "exact": {
                "joint_count": total,
                "joint_hist": dict(width),
                "variable_hist": dict(variable_count),
                "width_and_variable_hist": [[w, v, n] for (w, v), n in sorted(width_by_variables.items())],
                "joint_count_per_part_hist": dict(joint_per_part),
                "joint_per_part": total / len(self.parts),
                "joint_mean": mean(list(width.elements())) if width else 0,
                "joint_max": widest[0],
                "widest_in_part_of": widest[1],
                "largest_joint_count": exact_in_largest.total(),
                "largest_joint_max": max(exact_in_largest, default=0),
                "one_birth_form_by_width": dict(common_form),
                "same_named_relation_at_its_birth_by_width": dict(one_birth),
                "one_birth_examples": usual_examples,
            },
            "record_observables": {
                "parts": len(self.parts), "largest": len(largest.names),
                "widest_in_part_of": stored_widest[1],
                "joint_count": stored_width.total(),
                "joint_max": max(stored_width, default=0),
                "joint_mean": mean(list(stored_width.elements())) if stored_width else 0,
                "joint_hist": dict(stored_width),
                "largest_joint_count": stored_in_largest.total(),
                "largest_joint_max": max(stored_in_largest, default=0),
                "largest_joint_total": sum(stored_in_largest.elements()),
                "kinds_so_far": len(self.kinds),
            },
            "product_audit": {
                "blocks_checked": audited, "above_eight_variables": wide,
                "above_eight_variables_with_product": wide_products,
                "classification_changes": dict(classification_changes),
                "disagreement_examples": disagreement_examples,
            },
            "paid_pairs_sha256": self.paid.hexdigest(),
        }


def seed_check(sample):
    """The first independent birth is two mixed sixes with opposite parities."""
    first, = sample.parts.values()
    if len(first.names) != 12 or first.parity != 1 or len(first.blocks) != 2:
        raise ValueError("the first birth failed the two-mixed-sixes identity")
    if not all(len(block.groups) == 1 and len(block.groups[0]) == 6
               and set(block.words) == {0, 1} for block in first.blocks):
        raise ValueError("the first birth did not leave two plain mixed sixes")


def compare_record(data):
    file = RECORD / f"deep_{data['weighting']}_{data['seed']}_10000.json"
    if not file.is_file():
        return None
    with file.open() as handle:
        record = json.load(handle)
    changes = {}
    count = 0
    for birth, row in data["checkpoints"].items():
        if str(birth) not in record["checkpoints"]:
            continue
        source = record["checkpoints"][str(birth)]
        current = row["record_observables"]
        for key, value in current.items():
            expected = source[key]
            if key == "joint_hist":
                expected = {int(width): n for width, n in expected.items()}
            count += 1
            if expected != value:
                changes[f"{birth}.{key}"] = [expected, value]
    for key in ("separated_parts", "kinds", "top_five_share", "top_ten_share", "top", "new_kind_births"):
        actual = data[key]
        source_key = {"top_five_share": "top5_share", "top_ten_share": "top10_share"}.get(key, key)
        expected = record[source_key]
        if key == "new_kind_births":
            expected = [birth for birth in expected if birth <= data["births"]]
        elif data["births"] != 10000:
            continue
        count += 1
        if actual != expected:
            changes[key] = [expected, actual]
    return {"comparisons": count, "differences": changes}


def run(seed, births, weighting, native=False):
    if native:
        from law import step
    start = perf_counter()
    sample = Sample(seed, weighting, step if native else record_step)
    checkpoints = {}
    for birth in range(1, births + 1):
        sample.birth(birth)
        if birth == 1:
            seed_check(sample)
        if birth in CHECKPOINTS or birth == births:
            checkpoints[birth] = sample.census()
            checkpoints[birth]["elapsed_seconds"] = round(perf_counter() - start, 3)
    total = sample.kinds.total()
    top = sample.kinds.most_common(10)
    exact_top = sample.exact_kinds.most_common(10)
    result = {
        "seed": seed, "weighting": weighting, "births": births,
        "layout": "referee" if native else "record",
        "separated_parts": total, "kinds": len(sample.kinds),
        "top_five_share": sum(n for _, n in top[:5]) / max(1, total),
        "top_ten_share": sum(n for _, n in top) / max(1, total),
        "top": [[list(map(str, k)), n] for k, n in top],
        "new_kind_births": sample.new_kind_births,
        "exact_product_separation_kinds": {
            "kinds": len(sample.exact_kinds),
            "new_kind_births": sample.exact_new_kind_births,
            "top_five_share": sum(n for _, n in exact_top[:5]) / max(1, total),
            "top": [[list(map(str, key)), n] for key, n in exact_top],
            "signatures_changed": sample.separation_signatures_changed,
        },
        "first_births": sample.first_births,
        "checkpoints": checkpoints, "elapsed_seconds": round(perf_counter() - start, 3),
        "process_peak_rss_kib": getrusage(RUSAGE_SELF).ru_maxrss,
    }
    result["record_comparison"] = compare_record(result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--births", type=int, required=True)
    parser.add_argument("--weighting", choices=("name", "pair"), required=True)
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--native", action="store_true")
    args = parser.parse_args()
    results = []
    for seed in args.seeds:
        data = run(seed, args.births, args.weighting, args.native)
        results.append(data)
        with args.output.open("w") as output:
            json.dump(results, output, indent=2)
            output.write("\n")
        compared = data["record_comparison"]
        print(seed, data["elapsed_seconds"], data["process_peak_rss_kib"],
              f"{len(compared['differences'])} mismatches" if compared else "unrecorded seed",
              flush=True)
