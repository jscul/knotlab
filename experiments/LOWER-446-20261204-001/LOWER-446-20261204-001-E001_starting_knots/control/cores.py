"""Build the registered private copies of the intact reading at birth 397."""

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

from pysat.solvers import Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / "control/cores"
HISTORY = (Path("artifacts/FOLLOW-HOLDER-30-20261204-001")
           / "FOLLOW-HOLDER-30-20261204-001-E001_determination_and_use/stream/terminal.json")
HISTORY_SHA = "a40ff425e2c507d37a7b5bfea353cb7c00bc054c8492dadf72de9c8056ccf350"
ANCHORS = ((0x003E73F, 1), (0x7FC18C0, 0))
ORIGINALS = range(27)
HOLDER = 157
SOURCE_AGE = 397
SOURCE_BIRTH = (21, 30, HOLDER)
ORDERS = ("descending", "ascending", "full")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def clauses(laws):
    return [tuple(sign * (name + 1) for name in law) for law in laws for sign in (1, -1)]


def pins(values):
    return [(2 * bit - 1) * (name + 1) for name, bit in sorted(values.items())]


def bits(word, names):
    return {name: word >> name & 1 for name in names}


def allowed(state, law):
    return 0 < sum(state >> name & 1 for name in law) < 3


def raw_model(solver, laws, values, width):
    state = sum(1 << (item - 1) for item in solver.get_model() if 0 < item <= width)
    require(bits(state, values) == values and all(allowed(state, law) for law in laws),
            "a saved state fails literal replay")
    return state


def sign_tables(laws, holder, given):
    width = max({holder, *(name for law in laws for name in law),
                 *(name for values in given for name in values)}) + 1
    result = []
    with Minisat22(bootstrap_with=clauses(laws)) as solver:
        for values in given:
            require(holder not in values, "the holder is already pinned")
            models = {}
            for sign in (0, 1):
                fixed = {**values, holder: sign}
                if solver.solve(assumptions=pins(fixed)):
                    models[sign] = hex(raw_model(solver, laws, fixed, width))
            result.append({"pins": sorted(values.items()), "holder_mask": sum(1 << t for t in models),
                           "states_by_sign_hex": models})
    return result


def thin(source, order, support, anchors):
    """Try each law once and preserve any wrong-sign state blocking its removal."""
    width = max(map(max, source)) + 1
    flags = [width + 1 + i for i in range(len(source))]
    formula = [(-flag, *clause) for flag, law in zip(flags, source, strict=True) for clause in clauses([law])]
    wrong = [{**bits(word, support), HOLDER: 1 - sign} for word, sign in anchors]
    active = set(range(len(source)))
    attempts = sorted(active, reverse=order == "descending")
    kept = {}
    with Minisat22(bootstrap_with=formula) as solver:
        for index in attempts:
            active.remove(index)
            remaining = sorted(active)
            switches = [flags[i] for i in remaining]
            for b, fixed in enumerate(wrong):
                if solver.solve(assumptions=switches + pins(fixed)):
                    state = raw_model(solver, [source[i] for i in remaining], fixed, width)
                    require(not allowed(state, source[index]), "a kept-law witness satisfies the law it needs removed")
                    kept[index] = {"bin_index": b, "wrong_sign": fixed[HOLDER], "source_state_hex": hex(state)}
                    active.add(index)
                    break
    require(active == kept.keys(), "a retained source law lacks an omission witness")
    return sorted(active), attempts, kept


def private_pairs(private, indices, fresh, q):
    neighbors = defaultdict(set)
    uses = defaultdict(list)
    for law, index in zip(private, indices, strict=True):
        for a, b in combinations(sorted(set(law) & fresh), 2):
            neighbors[a].add(b)
            neighbors[b].add(a)
            uses[a, b].append(index)
    component, pending = {q}, [q]
    while pending:
        new = neighbors[pending.pop()] - component
        component.update(new)
        pending.extend(new)
    repeated = [{"fresh_pair": [a, b], "source_indices": seen}
                for (a, b), seen in sorted(uses.items()) if len(seen) >= 2]
    connected = [row for row in repeated if row["fresh_pair"][0] in component]
    return repeated, connected


def build_orders(base, source, support, anchors, first_fresh):
    origin = len(source) - 1
    lower = {tuple(sorted(law)): index for index, law in enumerate(base)}
    given = [bits(word, support) for word, _ in anchors]
    expected = [1 << sign for _, sign in anchors]
    seen = {}
    results = []
    for order in ORDERS:
        if order == "full":
            indices, attempts, kept = list(range(len(source))), [], {}
        else:
            indices, attempts, kept = thin(source, order, support, anchors)
        require(origin in indices, "an intact reading core lost its source birth")
        hidden = sorted({name for index in indices for name in source[index]} - set(support))
        rename = {name: first_fresh + i for i, name in enumerate(hidden)}
        q = rename[HOLDER]
        private = [tuple(sorted(rename.get(name, name) for name in source[index])) for index in indices]
        shared = sorted({name for law in private for name in law if name < first_fresh})
        require(set(shared) <= set(support) and len(set(private)) == len(private), "invalid copied identities")
        literal_hits = sorted(lower[law] for law in private if law in lower)
        repeated, connected = private_pairs(private, indices, set(rename.values()), q)
        standalone = sign_tables(private, q, given)
        require([r["holder_mask"] for r in standalone] == expected, "a copy lost its standalone signed bins")
        copied_anchors = [{rename.get(name, name): word >> name & 1
                           for name in ORIGINALS if name in rename or name in support} for word, _ in anchors]
        source_before = [law for i, law in zip(indices, private, strict=True) if i != origin]
        copied_pre = sign_tables(source_before, q, copied_anchors)
        require([r["holder_mask"] for r in copied_pre] == [3, 3], "a copied anchor was already fixed before 397")
        duplicate = seen.setdefault(tuple(indices), order)
        results.append({
            "order": order, "duplicate_of": duplicate if duplicate != order else None,
            "source_indices": indices, "attempted_source_indices": attempts, "minimality_witnesses": kept,
            "first_fresh": first_fresh, "fresh_name_map": rename, "q": q, "private_laws": private,
            "private_source_birth": private[indices.index(origin)], "shared_names": shared,
            "literal_lower_hits": literal_hits,
            "wholly_shared_source_indices": [i for i in indices if set(source[i]) <= set(support)],
            "repeated_fresh_pairs": repeated, "q_component_repeated_pairs": connected,
            "standalone_holder_masks": expected, "standalone_checks": standalone,
            "before_private_source_birth_on_copied_anchors": copied_pre,
            "structural_eligible": not literal_hits and bool(connected),
        })
    return results


def build_all(base, births_through_445, support, anchors=ANCHORS):
    """Return deterministic copy candidates for the already authorized support."""
    base = [tuple(law) for law in base]
    births = [tuple(law) for law in births_through_445]
    support = tuple(sorted(support))
    anchors = tuple(anchors)
    require(len(base) == 33 and len(births) == 445 and births[SOURCE_AGE - 1] == SOURCE_BIRTH,
            "expected the original 33-knot start and registered births through 445")
    require(support and len(set(support)) == len(support) and set(support) <= set(ORIGINALS),
            "the support must contain distinct original names")
    require(anchors == ANCHORS, "the input anchors or their order differ from the registered pair")
    source = base + births[:SOURCE_AGE]
    full_pins = [bits(word, ORIGINALS) for word, _ in anchors]
    bin_pins = [bits(word, support) for word, _ in anchors]
    pre_anchor = sign_tables(source[:-1], HOLDER, full_pins)
    pre_bins = sign_tables(source[:-1], HOLDER, bin_pins)
    after_anchor = sign_tables(source, HOLDER, full_pins)
    after_bins = sign_tables(source, HOLDER, bin_pins)
    require(all(r["holder_mask"] == 3 for r in pre_anchor + pre_bins), "an original anchor or bin lacks both signs at 396")
    expected = [1 << sign for _, sign in anchors]
    require([r["holder_mask"] for r in after_anchor] == [r["holder_mask"] for r in after_bins] == expected,
            "the intact source does not determine the authorized signs")
    first_fresh = max(map(max, base + births)) + 1
    return {
        "schema_version": 1, "source_age": SOURCE_AGE, "source_count": len(source),
        "source_digest": digest(source), "raw_pre_use_digest": digest(base + births),
        "source_origin": {"birth": SOURCE_AGE, "source_index": len(source) - 1, "law": SOURCE_BIRTH},
        "support": support, "anchors": [{"word_hex": f"0x{word:07x}", "sign": t} for word, t in anchors],
        "first_fresh": first_fresh,
        "original_pre_397": {"anchors": pre_anchor, "bins": pre_bins},
        "original_at_397": {"anchors": after_anchor, "bins": after_bins},
        "orders": build_orders(base, source, support, anchors, first_fresh),
    }


def save(path, data):
    encoded = (json.dumps(data, indent=2) + "\n").encode()
    with NamedTemporaryFile(dir=path.parent, prefix=".core-") as temp:
        temp.write(encoded)
        temp.flush()
        try:
            path.hardlink_to(temp.name)
        except FileExistsError:
            require(path.read_bytes() == encoded, f"a different receipt is already saved at {path}")
    return sha256(encoded).hexdigest()


def write_reports(bundle, output_dir=OUT, *, source_receipt=None, baseline_seal=None):
    output_dir.mkdir(parents=True, exist_ok=True)
    common = {key: value for key, value in bundle.items() if key != "orders"}
    if source_receipt is not None:
        common["history"] = source_receipt
    if baseline_seal is not None:
        common["baseline_seal"] = baseline_seal
    orders = []
    for row in bundle["orders"]:
        name = f"core-397-{row['order']}.json"
        report = save(output_dir / name, {**common, **row})
        orders.append({key: row[key] for key in ("order", "duplicate_of", "structural_eligible", "q")}
                      | {"file": name, "sha256": report, "retained_law_count": len(row["source_indices"])})
    name = "roster-397.json"
    return {"file": str(output_dir / name), "sha256": save(output_dir / name, {**common, "orders": orders}),
            "orders": orders}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--support", required=True, nargs="+", type=int)
    parser.add_argument("--baseline-seal", required=True)
    args = parser.parse_args()
    data = (ROOT / HISTORY).read_bytes()
    require(sha256(data).hexdigest() == HISTORY_SHA, "the saved history differs from the registered source")
    history = json.loads(data)
    report = build_all(history["base"], history["births"][:445], args.support)
    print(json.dumps(write_reports(report, source_receipt={"file": str(HISTORY), "sha256": HISTORY_SHA},
                                   baseline_seal=args.baseline_seal)))
