"""Count distinct restored original inputs and locate the exact lost payment at birth 51."""

import gzip
import json

from audit374 import HERE, archive, audit, comparison_histories, exact, need, previous, read_endpoint
from issued374 import check_k, m_record, read


DONORS = "89ea3155a063b30952846670e4765a7aa3dd2ad2"
SOURCES = "beb10acf04e50b442364660be9ece2a5e0d7a828"
REPEATS = "581a98ef4b4ea8eab826f8fdfe0fd73ef6487d7b"
OUTCOME = "55734fa180593362cf7ee8ef0c31ce4f3a72f5ad"


def originals(roster, axes, word, restriction=()):
    """Block each complete original assignment after its first extension."""
    originals = tuple(range(27))
    supported = set()
    with exact.Projection(roster, restriction) as model:
        while (state := model.witness(axes, word)) is not None:
            bits = state & ((1 << 27) - 1)
            need(bits not in supported, "A complete original input reappears after it was blocked")
            supported.add(bits)
            fixed = exact.literals(originals, exact.read(bits, originals))
            model.solver.add_clause([-v for v in fixed])
    return supported


def run():
    group, age = 1, 51
    base, formed, chosen, m_refs = m_record(DONORS, SOURCES, group)
    repeat, k_ref = read(REPEATS, "repeat", group)
    later, n_ref = read(OUTCOME, "later", group)
    summary, summary_ref = read(OUTCOME, "summary", group)
    initial, j_arm, source = archive.assemble(base, formed, chosen)
    m = formed["terminal_birth"]
    k, _, _, _ = check_k(base, formed, repeat, m, source)
    j = formed["decision"]["founder"]["founder_birth"]
    d = formed["decision"]["source"]["starting_index"]
    births, draws = audit.archived_payers(later)
    births, draws = births[:age], draws[:age]
    known, = [row for row in summary["losses"] if row["birth"] == age and row["full_raw"]]
    histories, snapshots = comparison_histories(base, births, draws, m, k, initial, j_arm)
    checked = read_endpoint(base, births, m, k, j, d, source, known, histories, snapshots)
    need(checked["strict_restorations"] == ["omit_M_K", "omit_D", "omit_J"] and checked["direct"]
         and checked["same_input_every"] and checked["exact_16_to_14"] and not checked["primary"],
         "Birth 51 changes the known full logical result")
    failure = histories["omit_D"]["first_failure"]
    fail_age = failure["birth"]
    need(fail_age == 41 and failure["check"]["reason"] == "unpaid" and not failure["check"]["funding"]["all"],
         "The known omit-D boundary differs or another payer was available")
    pair = failure["actual_drawn_pair"]
    pre = base + births[:fail_age-1]
    all_old_donors = [law for law in pre if set(pair) <= set(law)]
    need(all_old_donors == [base[d]], "The omitted lower law is not the sole physical donor of the failed payer")
    q, old = source["q"], source["forbidden"]
    axes, signs = checked["axes"], checked["signs"]
    reimposed = [[-v for v in exact.literals(q, word)] for word in old]
    erased = {"omit_M_K": (births[m-1], births[k-1]), "omit_D": (base[d],), "omit_J": (births[j-1],)}
    physical = base + births
    cohorts = {}
    for label, laws in erased.items():
        raw = tuple(law for law in physical if law not in laws)
        cohorts[label] = {}
        paid = snapshots[label].get(age)
        for word in signs:
            restored = originals(raw, axes, word)
            need(not originals(raw, axes, word, reimposed), "Reimposed Q preserves original inputs under a strict restoration")
            if paid:
                need(paid.names(range(27)) == tuple(range(27)) and restored == originals(paid.paid, paid.names(axes), word),
                     "A paid branch changes the complete restored original-input set")
            cohorts[label][word] = {"original_inputs": len(restored), "inputs_sha256": previous.stamp(sorted(restored)),
                                    "paid_originals_verified": paid is not None}
    return {"refs": m_refs | {"repeat": k_ref, "later": n_ref, "summary": summary_ref}, "M": m, "K": k, "N": age,
            "physical_N": births[-1], "actual_N_pair": draws[-1], "D": base[d], "original_physical_payer_donors": all_old_donors,
            "first_D_failure": failure, "restored_original_inputs": cohorts, "endpoint": checked}


if __name__ == "__main__":
    result = run()
    with (HERE / "birth51_originals.json.gz").open("xb") as file:
        file.write(gzip.compress(previous.encode(result), mtime=0))
    print(json.dumps({k: result[k] for k in ("M", "K", "N", "physical_N", "actual_N_pair", "D", "first_D_failure", "restored_original_inputs")}, indent=2))
