"""Copy one intact, already selected source reading with only its support shared."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from pysat.solvers import Minisat22


ROOT = Path(__file__).resolve().parents[4]
PREDECESSOR = (ROOT / "experiments/LOWER-446-20261204-001"
               / "LOWER-446-20261204-001-E001_starting_knots/control/cores.py")
spec = spec_from_file_location("lower_446_core_tools", PREDECESSOR)
previous = module_from_spec(spec)
spec.loader.exec_module(previous)


def word_hex(word, original_count):
    return f"0x{word:0{(original_count + 3) // 4}x}"


def sign_checks(laws, holder, given, original_map, anchors):
    """Read raw states and decode the original word through the copy's name map."""
    tables = previous.sign_tables(laws, holder, given)
    for row, (anchor, _) in zip(tables, anchors, strict=True):
        decoded = {}
        for sign, raw in row["states_by_sign_hex"].items():
            state = int(raw, 16)
            word = anchor
            for original, name in enumerate(original_map):
                if name is not None:
                    bit = state >> name & 1
                    word = (word & ~(1 << original)) | (bit << original)
            decoded[sign] = word_hex(word, len(original_map))
        row["original_words_by_sign_hex"] = decoded
    return tables


def thin(source, order, holder, support, anchors, original_count):
    """Try each deletion once, saving a wrong-sign witness for each retained knot."""
    width = max(original_count, max(map(max, source)) + 1)
    flags = [width + 1 + i for i in range(len(source))]
    formula = [(-flag, *clause) for flag, law in zip(flags, source, strict=True) for clause in previous.clauses([law])]
    wrong = [{**previous.bits(word, support), holder: 1 - sign} for word, sign in anchors]
    active = set(range(len(source)))
    attempts = sorted(active, reverse=order == "descending")
    kept = {}
    with Minisat22(bootstrap_with=formula) as solver:
        for index in attempts:
            active.remove(index)
            remaining = sorted(active)
            switches = [flags[i] for i in remaining]
            for bin_index, fixed in enumerate(wrong):
                if solver.solve(assumptions=switches + previous.pins(fixed)):
                    state = previous.raw_model(solver, [source[i] for i in remaining], fixed, width)
                    previous.require(not previous.allowed(state, source[index]), "an omission witness satisfies its omitted knot")
                    kept[index] = {"bin_index": bin_index, "wrong_sign": fixed[holder], "source_state_hex": hex(state),
                                   "original_word_hex": word_hex(state & ((1 << original_count) - 1), original_count)}
                    active.add(index)
                    break
    previous.require(active == kept.keys(), "a retained source knot lacks an omission witness")
    return sorted(active), attempts, kept


def build_orders(base, source, holder, support, anchors, first_fresh, originals):
    origin = len(source) - 1
    given = [previous.bits(word, support) for word, _ in anchors]
    expected = [1 << sign for _, sign in anchors]
    seen = {}
    results = []
    for order in previous.ORDERS:
        if order == "full":
            indices, attempts, kept = list(range(len(source))), [], {}
        else:
            indices, attempts, kept = thin(source, order, holder, support, anchors, len(originals))
        previous.require(origin in indices, "the selected source birth was lost during thinning")
        names = {name for index in indices for name in source[index]}
        hidden = sorted(names - set(support))
        rename = {name: first_fresh + i for i, name in enumerate(hidden)}
        q = rename[holder]
        copied = [tuple(sorted(rename.get(name, name) for name in source[index])) for index in indices]
        copied_set = set(copied)
        shared = sorted({name for law in copied for name in law if name < first_fresh})
        previous.require(set(shared) <= set(support), "a copied knot shares a raw name outside the authorized support")
        hits = [i for i, law in enumerate(base) if tuple(sorted(law)) in copied_set]
        repeated, connected = previous.private_pairs(copied, indices, set(rename.values()), q)
        original_map = [rename.get(name, name) if name in names or name in support else None for name in originals]
        copied_anchors = [{name: word >> old & 1 for old, name in enumerate(original_map) if name is not None}
                          for word, _ in anchors]
        standalone = sign_checks(copied, q, given, original_map, anchors)
        anchored_after = sign_checks(copied, q, copied_anchors, original_map, anchors)
        anchored_before = sign_checks(copied[:-1], q, copied_anchors, original_map, anchors)
        previous.require([row["holder_mask"] for row in standalone] == expected
                         and [row["holder_mask"] for row in anchored_after] == expected,
                         "a private copy lost the standalone signed reading")
        previous.require([row["holder_mask"] for row in anchored_before] == [3, 3],
                         "a private anchor was fixed before the copied source birth")
        duplicate = seen.setdefault(tuple(indices), order)
        results.append({
            "order": order, "duplicate_of": duplicate if duplicate != order else None,
            "source_indices": indices, "attempted_source_indices": attempts, "minimality_witnesses": kept,
            "first_fresh": first_fresh, "fresh_name_map": rename, "q": q, "private_laws": copied,
            "private_source_birth": copied[-1], "shared_names": shared,
            "unrepresented_originals": [i for i, name in enumerate(original_map) if name is None],
            "literal_lower_hits": hits, "duplicate_private_laws": len(copied_set) != len(copied),
            "wholly_shared_source_indices": [i for i in indices if set(source[i]) <= set(support)],
            "repeated_fresh_pairs": repeated, "q_component_repeated_pairs": connected,
            "standalone_holder_masks": expected, "standalone_checks": standalone,
            "before_private_source_birth_on_copied_anchors": anchored_before,
            "at_private_source_birth_on_copied_anchors": anchored_after,
            "structural_eligible": not hits and len(copied_set) == len(copied) and bool(connected),
        })
    return results


def build_all(base, births_through_pre_use, holder, source_age, support, anchors, *, original_count=27):
    """Build copies for one authorized support and one-based source birth."""
    base = [tuple(law) for law in base]
    births = [tuple(law) for law in births_through_pre_use]
    roster = base + births
    support = tuple(sorted(support))
    anchors = tuple(tuple(pair) for pair in anchors)
    originals = range(original_count)
    previous.require(original_count > 0 and holder >= original_count and 1 <= source_age <= len(births),
                     "expected a grown holder and an available one-based source birth")
    previous.require(all(len(law) == 3 and len(set(law)) == 3 and all(isinstance(name, int) and name >= 0 for name in law)
                         for law in roster), "expected unsigned NAE knots with three distinct nonnegative names")
    previous.require(support and len(set(support)) == len(support) and set(support) <= set(originals),
                     "expected a nonempty support of distinct original names")
    previous.require(len(anchors) == 2 and {sign for _, sign in anchors} == {0, 1}
                     and all(isinstance(word, int) and 0 <= word < (1 << original_count) for word, _ in anchors),
                     "expected two complete original words with opposite holder signs")
    source = base + births[:source_age]
    full_pins = [previous.bits(word, originals) for word, _ in anchors]
    bin_pins = [previous.bits(word, support) for word, _ in anchors]
    before = {kind: sign_checks(source[:-1], holder, fixed, originals, anchors)
              for kind, fixed in (("anchors", full_pins), ("bins", bin_pins))}
    after = {kind: sign_checks(source, holder, fixed, originals, anchors)
             for kind, fixed in (("anchors", full_pins), ("bins", bin_pins))}
    previous.require(all([r["holder_mask"] for r in table] == [3, 3] for table in before.values()),
                     "a source anchor or bin already fixes the holder before the source birth")
    expected = [1 << sign for _, sign in anchors]
    previous.require(all([r["holder_mask"] for r in table] == expected for table in after.values()),
                     "the intact source does not determine the authorized signs")
    first_fresh = max(original_count, max(map(max, roster)) + 1)
    return {
        "schema_version": 1, "holder": holder, "original_count": original_count,
        "source_age": source_age, "source_count": len(source), "source_digest": previous.digest(source),
        "raw_pre_use_digest": previous.digest(roster),
        "source_origin": {"birth": source_age, "source_index": len(source) - 1, "law": source[-1]},
        "holder_present_before_source": any(holder in law for law in source[:-1]),
        "support": support,
        "anchors": [{"word_hex": word_hex(word, original_count), "sign": t} for word, t in anchors],
        "first_fresh": first_fresh, "original_before_source": before, "original_at_source": after,
        "orders": build_orders(base, source, holder, support, anchors, first_fresh, originals),
    }


def write_reports(bundle, output_dir, *, source_receipt=None, baseline_seal=None):
    """Write immutable per-order receipts and their ordered roster."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    age = bundle["source_age"]
    common = {key: value for key, value in bundle.items() if key != "orders"}
    if source_receipt is not None:
        common["history"] = source_receipt
    if baseline_seal is not None:
        common["baseline_seal"] = baseline_seal
    orders = []
    for row in bundle["orders"]:
        name = f"core-{age}-{row['order']}.json"
        report = previous.save(output_dir / name, {**common, **row})
        orders.append({key: row[key] for key in ("order", "duplicate_of", "structural_eligible", "q")}
                      | {"file": name, "sha256": report, "retained_law_count": len(row["source_indices"])})
    path = output_dir / f"roster-{age}.json"
    return {"file": str(path), "sha256": previous.save(path, {**common, "orders": orders}), "orders": orders}
