"""Read the stopping use on all original inputs and compare its four exposed source inputs."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
OUT = ROOT / "artifacts" / FAMILY.parent.name / FAMILY.name
LIB = "USE-CONDITIONAL-30-20261204-001"
sys.path.insert(0, str(ROOT / "experiments" / LIB / (LIB + "-E001_birth_348")))
from all_supports import FULL, projected_table, save
from pysat.solvers import Cadical195

NAMES = (157, 75, 156)
TARGET = 446


def read_checked(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected input at {path}")
    return json.loads(data)


def table_by_input(stage):
    tables = {}
    for packed in projected_table(stage, [*range(27), *NAMES]):
        original = packed & FULL
        y, a, b = (packed >> i & 1 for i in (27, 28, 29))
        tables[original] = tables.get(original, 0) | (1 << (4*y + 2*a + b))
    return tables


def triples(mask):
    return [format(code, "03b") for code in range(8) if mask >> code & 1]


def signs(mask, position):
    return {row[position] for row in triples(mask)}


def remaining_given_source(t, local):
    """A word on partners is admitted unless both entries are the fixed source sign."""
    return {pair for pair in local if pair != (t, t)}


def check_partner_criterion():
    # Allow any dependence between the two partners before the use.
    types = {}
    for t in (0, 1):
        observed = Counter()
        pairs = list(product((0, 1), repeat=2))
        for mask in range(16):
            before = {pair for i,pair in enumerate(pairs) if mask >> i & 1}
            after = remaining_given_source(t, before)
            if before == after:
                observed["no joint loss"] += 1
            elif not after:
                observed["original erased"] += 1
            else:
                count = 0
                for i in (0, 1):
                    new_fix = len({p[i] for p in before}) == 2 and len({p[i] for p in after}) == 1
                    conditional = all(p[1-i] == t for p in before if p[i] == t)
                    has_opposite = any(p[i] != t for p in before)
                    assert new_fix == (conditional and has_opposite)
                    count += int(new_fix)
                observed[f"newly fixed partners: {count}"] += 1
        types[str(t)] = dict(observed)
    return types


def four_tables(stage, originals):
    law = (21,30,157)
    assert stage.count(law) == 1
    omit = stage.index(law)
    cases = {}
    for use in (False, True):
        for source in (False, True):
            roster = [k for i,k in enumerate(stage) if (use or i != len(stage)-1) and (source or i != omit)]
            assert (21,157,172) in roster
            clauses = []
            for k in roster:
                positive = [n + 1 for n in k]
                clauses.extend((positive, [-p for p in positive]))
            result = {}
            with Cadical195(bootstrap_with=clauses) as sat:
                for w in originals:
                    pins = [(i+1) if (w >> i) & 1 else -(i+1) for i in range(27)]
                    realized = []
                    for v in product((0, 1), repeat=3):
                        row = [n+1 if b else -(n+1) for n,b in zip(NAMES, v)]
                        if sat.solve(assumptions=pins+row):
                            realized.append("".join(map(str,v)))
                    result[format(w,"#09x")] = realized
            cases[f"{'446' if use else '445'}_{'with' if source else 'without'}_397"] = result
    return cases


def main():
    scan = json.loads((OUT/"replay/scan.json").read_bytes())
    assert scan["absolute_stop_birth"] == TARGET
    archive = ROOT/"artifacts"/"FOLLOW-HOLDER-30-20261204-001"/"FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use"/"stream"/"terminal.json"
    history = read_checked(archive, "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350")
    source_file = ROOT/"artifacts"/"FIRST-USE-157-20261204-001"/"FIRST-USE-157-20261204-001-E001_first_later_use"/"replay"/"source.json"
    source = read_checked(source_file, "ab624929ae9cb4f222bebb31f2bc41a17d6c109a56e0670302fccffb00763b7d")
    cohort = {v["original"]: v["sign_157"] for v in source["selected"]}
    stage = [tuple(k) for k in history["base"] + history["births"][:TARGET]]
    assert tuple(sorted(NAMES)) == stage[-1]
    before, after = table_by_input(stage[:-1]), table_by_input(stage)
    assert after.keys() <= before.keys()
    classified = Counter()
    marginals = {name: Counter() for name in NAMES}
    exposed = []
    detail = {}
    for w, prior in sorted(before.items()):
        post = after.get(w, 0)
        assert post == prior & ~(1 | (1 << 7))
        if post == prior:
            classified["unchanged"] += 1
        elif not post:
            classified["erased"] += 1
        else:
            classified["survived_with_loss"] += 1
        for i,name in enumerate(NAMES):
            marginals[name][len(signs(prior,i)),len(signs(post,i))] += 1
        if w in cohort:
            t = cohort[w]
            assert post and signs(prior,0) == signs(post,0) == {str(t)}
            if prior != post:
                exposed.append(w)
            detail[format(w,"#09x")] = {"t":t,"before":triples(prior),"after":triples(post)}
    assert len(detail) == len(cohort) == 12
    for w in exposed:
        assert w ^ FULL in exposed
    cases = four_tables(stage, exposed)
    for w in exposed:
        hx = format(w,"#09x")
        assert cases["445_with_397"][hx] == detail[hx]["before"]
        assert cases["446_with_397"][hx] == detail[hx]["after"]
    record = {
        "role": "Descriptive comparison at the stopping birth only. The primary denominator is the twelve frozen inputs.",
        "target":TARGET, "triple_order":NAMES,
        "all_feasible_originals":{"before":len(before),"after":len(after),**dict(classified)},
        "all_original_and_triple_rows":{"before":sum(m.bit_count() for m in before.values()),
                                        "after":sum(m.bit_count() for m in after.values())},
        "all_origin_changes_in_number_of_signs":{
            n:[[a,b,c] for (a,b),c in sorted(counter.items())] for n,counter in marginals.items()},
        "twelve_inputs":detail, "four_tables_only_on_actual_lost_equal_inputs":cases,
        "partner_criterion_all_16_prior_tables_per_sign":check_partner_criterion(),
        "all_original_rows_before_and_after_3bit_masks":[[w,m,after.get(w,0)] for w,m in sorted(before.items())],
    }
    save(OUT/"context.json",record)
    print(json.dumps({k:record[k] for k in ("all_feasible_originals","all_original_and_triple_rows",
                     "all_origin_changes_in_number_of_signs","four_tables_only_on_actual_lost_equal_inputs")}, indent=2))


if __name__ == "__main__":
    main()
