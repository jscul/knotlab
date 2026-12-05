"""Validate the fixed stopping rank and all reached sealed evidence."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
import os
from subprocess import run
import sys

from history import restore_actual_genealogy
from physical import HERE, J, ORDER, ORIGINAL_MASK, PREVIOUS, ROOT, archive, build_menu, digest, mask, obeys, read_at, require, word
from prefix_replay import FAMILY, RESULT, git_bytes
from private_control import Q, HELPER, funding, recipe


RESULT_SHA = "947a6de43d1b79f50b6d34006b7493853dddc33a0200cc30e45f14dee9a3fd25"
VALIDATOR = spec_from_file_location("birth25_issued_validator_for_26", PREVIOUS/"issued.py")
prior_checker = module_from_spec(VALIDATOR)
VALIDATOR.loader.exec_module(prior_checker)


def loader(seal):
    digests = {}

    def get(reference):
        path = reference["path"]
        if not path.startswith("artifacts/"):
            path = f"artifacts/{FAMILY}/{path}"
        body = git_bytes(seal, path)
        hashed = sha256(body).hexdigest()
        require(hashed == reference["sha256"], f"Issued response bytes differ at {path}")
        digests[path] = hashed
        return read_at(seal, path)

    return get, digests


def aliases(source):
    return [{"held_pair": list(r["pair"]), "third": r["third"],
             "donors": [{"origin": d["origin"], "index": d["index"], "knot": list(d["law"])} for d in r["donors"]]} for r in source]


def check_physical(physical, actual, parent, offer):
    source = {r["original"]: r for r in physical["rows"]}
    require(physical["counts"] == actual["counts"] and len(source) == 302, "The physical outcome census differs")
    for u, independent in actual["input_rows"].items():
        primary = source[int(u)]
        require(all(primary[k] == y for k, y in independent.items())
                and primary["bit5"] == (int(u) >> 5) & 1, "One of the 302 exact signed input tables differs")
    positives = {int(r["starting_input_hex"], 16): r for r in actual["resolved_inputs"]}
    require(physical["candidate_pair_count"] == len(physical["candidates"]) == len(positives) // 2, "The positive pair count differs")
    verified = set()
    witness_count = 0
    for item in physical["candidates"]:
        pair = item["original_inputs"]
        require(pair[0] < pair[1] and pair[0] ^ ORIGINAL_MASK == pair[1], "The physical pair does not complement")
        for row in item["bins"]:
            u = row["original"]
            require(u not in verified and u in pair and u in positives, "A positive original pair is duplicated, changed or absent")
            verified.add(u)
            statuses = actual["input_rows"][str(u)]
            for phase, stage, cases in (("before_witnesses", parent + (J,), "before_words"),
                                       ("after_witnesses", parent + (J, offer), "after_words"),
                                       ("omitted_J_witnesses", parent + (offer,), "omitted_J_words")):
                models = row[phase]
                require(sorted(models) == statuses[cases], "A primary positive omits a possible exact completion")
                for value, model in models.items():
                    state = int(model, 16)
                    require(state & ORIGINAL_MASK == u and obeys(state, tuple(map(mask, stage)))
                            and word(state, ORDER) == value, "An issued raw completion changes its original inputs or violates a law")
                    witness_count += 1
            pre, survivor, release = (int(row[k], 16) for k in ("lost_before_state_hex", "surviving_state_hex", "restored_state_hex"))
            require(all(v & ORIGINAL_MASK == u for v in (pre, survivor, release)) and pre ^ survivor == (1 << 27) | (1 << 30)
                    and survivor ^ release == 1 << 27 and not obeys(pre, (mask(offer),)) and not obeys(release, (mask(J),)),
                    "The literal paired witnesses violate the claimed order or lose the preserved original input")
    require(verified == set(positives), "The checked physical positives do not exhaust the signed population")
    return witness_count


def verify_growth_gate(trace, issued, parent, law, funding_choice, store):
    expected = funding(parent, law, funding_choice, len(set(law) - {v for k in parent for v in k}) == 1)
    require(expected["passes"] and issued["passes"] and trace["passes"] and tuple(issued["law"]) == law
            and issued["before_sha256"] == digest(parent) and issued["after_sha256"] == digest(parent + (law,))
            and list(expected["paid_pair"]) == issued["funding"]["held_pair"]
            and [{"index": r["position"], "law": list(r["knot"])} for r in expected["donors"]] == issued["funding"]["donors"],
            "A paid source prefix has wrong payment, lineage or gate")
    key = digest(parent) + "/" + "-".join(map(str, law))
    proof = store[key]
    require(proof["passes"] and ("proof" not in issued or issued["proof"] == proof)
            and ("gate_key" not in issued or issued["gate_key"] == key), "The gate proof has a different receipt or checked prefix")
    return prior_checker.full_gate_cover(parent, law, proof["certificate"])


def verify_paid(raw, independent, stage, offer, proof_bank):
    winner = raw["selection"]
    require(raw["passes"] and raw["signed_originals"] == independent["starts"]
            and winner["anchor_pair"] == independent["selected_anchor"]
            and winner["orientation"] == independent["selected_orientation"]
            and winner["selected_public_pair"] == independent["selected_payer"]
            and len(raw["attempts"]) == len(independent["attempts"]) == 1,
            "A different input pair, anchor orientation or paying alias was selected")
    priors = {"real_off": stage, "real_on": stage + (J,)}
    actual_attempt = independent["attempts"][0]
    require(len(winner["source_prefix_checks"]) == len(actual_attempt["source"]["checks"]) == 8
            and winner["private_pair_reused"] == [Q, HELPER], "A fresh sponsor or the repeated pair differs")
    signed_laws = recipe(tuple(winner["orientation"]))
    models = 0
    for owned, record in zip(actual_attempt["source"]["checks"], winner["source_prefix_checks"], strict=True):
        context = record["context"]
        index = ("read_5", "introduce_h", "attach_27", "private_join").index(record["step"])
        law, pair, _ = signed_laws[index]
        require(owned["context"] == context and owned["step"] == record["step"], "A source gate was processed in another order")
        models += verify_growth_gate(owned, record, priors[context], law, pair, proof_bank)
        priors[context] += (law,)
    branch = {}
    for label in ("real_off", "real_on"):
        branch[f"{label}_private_off"] = priors[label][:-1]
        branch[f"{label}_private_on"] = priors[label]
    for context, raw_stage in (("real_off", stage), ("real_on", stage + (J,))):
        proof = raw["bare_gate_trace"][context]
        models += verify_growth_gate(independent["bare"][context], proof, raw_stage, offer, tuple(winner["selected_public_pair"]), proof_bank)
    for arm, trial in winner["append_same_L"].items():
        models += verify_growth_gate(actual_attempt["after_L"][arm], trial, branch[arm], offer, tuple(winner["selected_public_pair"]), proof_bank)
    require(len(proof_bank) == 14 and winner["real_J_omission_release_with_private_join"] == 0,
            "An unreported gate or private-on release appears")
    aliases = {"real_off_private_off": "cut_off", "real_off_private_on": "cut_on",
               "real_on_private_off": "intact_off", "real_on_private_on": "intact_on"}
    witnessed = 0
    for name, main in winner["signed_state_tables"].items():
        u = int(name, 16)
        for temporal, phase in main["phases"].items():
            extends = (offer,) if temporal == "after" else ()
            for arm, row in phase["arms"].items():
                ours = independent["signed_full_state_tables"][name][f"{temporal}_{aliases[arm]}"]
                got = {q["raw_hex"] for q in ours["complete_state_witnesses"].values()}
                require(set(row["exact_real_states"]) == got == set(row["private_extensions"]), "A paid arm reports a different full raw state set")
                for raw_state, settings in row["private_extensions"].items():
                    state = int(raw_state, 16)
                    formula = tuple(map(mask, branch[arm] + extends))
                    private = [hex(state | (a << Q) | (b << HELPER)) for a, b in product((0, 1), repeat=2)
                               if obeys(state | (a << Q) | (b << HELPER), formula)]
                    require(state & ORIGINAL_MASK == u and set(private) == set(settings),
                            "A private holder setting was fixed or omitted instead of existentially checked")
                    witnessed += len(settings)
                require({word(int(q, 16), ORDER) for q in got} == set(row["pair_words"]), "Projected paid pair words do not match full real states")
            require(set(phase["arms"]["real_off_private_on"]["exact_real_states"]) ==
                    set(phase["arms"]["real_on_private_on"]["exact_real_states"]), "The two private-on arms disagree on real-J removal")
    return {"paid_gate_covers": 14, "paid_gate_model_occurrences": models, "literal_paid_extensions": witnessed}


def project_knot(table):
    allowed = list(table["before_after_and_single_omissions"]["intact"])
    all_words = ["".join(bits) for bits in product("01", repeat=4)]
    names = ("v0", "v1", "v2", "v3")
    formula = "; ".join(" ".join(n if b == "0" else "-" + n for n, b in zip(names, word_bits, strict=True))
                        for word_bits in all_words if word_bits not in allowed)
    response = run([sys.executable, "-B", "-m", "knotlab", "check", "--cnf", formula, "--loops", *names[:3],
                    "--contact", names[3], "--erasure", "forgetting", "--json"],
                   cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT/"tools")}, capture_output=True, check=True)
    result = json.loads(response.stdout)
    native_order = result["variables"]
    native = sorted("".join(w[native_order.index(n)] for n in names) for w in result["allowed"])
    require(result["is_knot"] and native == allowed and len(allowed) == 14
            and all(len(table["before_after_and_single_omissions"][k]) == 16 for k in ("before_both", "omit_J", "omit_L")),
            "The unconditioned direct and old-reading omission checks differ")
    require(table["intact_five_name_words"] == table["literal_J_L_five_name_words"],
            "The written parent adds a five-name exclusion beyond the two final knots")
    return {"new_axes": table["axes"], "allowed": allowed, "omitted_words": [w for w in all_words if w not in allowed],
            "every_proper_projection_free": True, "before_and_each_single_omission": 16,
            "five_name_complete_projection_count": len(table["intact_five_name_words"])}


def reconcile():
    independent = json.loads((HERE/"replay.json").read_text())
    read, bindings = loader(independent["science"])
    primary = read({"path": RESULT, "sha256": RESULT_SHA})
    base, births, parent, _ = archive()
    source = read(primary["source"])
    reconstructed = build_menu(base, births)
    serialized = [{"rank": row["rank"], "knot": list(row["knot"]), "aliases": aliases(row["intact_aliases"])} for row in reconstructed]
    require(primary["first_rank"] == 1 and primary["last_rank"] == primary["offered"] == independent["counts"]["ranks"] == 4
            and primary["recorded_births"] == source["births"] + [primary["witness"]["knot"]]
            and len(primary["recorded_births"]) == 26 and primary["menu_size"] == len(reconstructed) == 200
            and source["base"] == [list(v) for v in base] and source["births"] == [list(v) for v in births + (J,)]
            and source["inputs"] == independent["registered_starting_inputs"] and source["inputs_sha256"] == digest(source["inputs"])
            and source["stage25_sha256"] == digest(parent + (J,)) and source["stage24_sha256"] == digest(parent)
            and source["menu"] == serialized and source["paying_aliases"] == 237, "The stopped physical prefix, registered cohort or menu differs")
    joining = source["joining_gate"]
    require(joining["passes"] and joining["base_sha256"] == digest(parent) and joining["knot"] == list(J),
            "The inherited proof does not certify the actual joining knot")
    joining_model_count = prior_checker.full_gate_cover(parent, J, joining["certificate"])
    issued_gates = []
    winners = []
    for row, own in zip(primary["trials"], independent["audited_cases"], strict=True):
        encoded = read(row["gate"])
        require(row["rank"] == own["rank"] == encoded["rank"] and row["knot"] == own["knot"] == encoded["knot"]
                and row["legal"] == own["gate"]["passes"] and encoded["aliases"] == aliases(own["intact_aliases"]),
                "An issued actual position, native funding path or gate differs")
        issued_gates.append(encoded)
        if row["legal"]:
            exact = read(row["physical"])
            actual = own["physical"]
            witnesses = check_physical(exact, actual, parent, tuple(own["knot"]))
            require(exact["actual_offer_words"] == {"before": [f"{i:03b}" for i in range(8)],
                                                    "after": [f"{i:03b}" for i in range(1, 7)]},
                    "The unpinned ternary reading is misreported")
            cut = read(row["true_omission"])
            require(cut["gate"]["passes"] and cut["knot"] == own["knot"] and cut["funding"] == exact["funding"]
                    and cut["funding"]["actual"]["aliases"] == aliases(own["intact_aliases"])
                    and cut["funding"]["omit_J"]["aliases"] == aliases(own["cut_aliases"]),
                    "The bare true omission keeps a different literal offer or funding")
            winners.append((own, row, exact, cut, witnesses))
    gates = prior_checker.actual_gate_receipts(parent + (J,), {"rows": issued_gates}, independent["audited_cases"])
    require(len(winners) == 1 and primary["counts"]["lawful"] == 1 and primary["counts"]["signed_inputs_read"] == 302,
            "Unexpected earlier lawful finalist")
    owned, trial, actual_scores, cut, model_count = winners[0]
    proof_bank = read(primary["control_gates"])
    require(proof_bank[digest(parent) + "/0-10-30"] == cut["gate"], "The true-omission physical proof changed")
    selected = primary["witness"]
    screened, = trial["controls"]
    independent_winner = independent["winner"]
    require(selected["rank"] == independent_winner["rank"] == owned["rank"] == 4 and screened["status"] == "matched"
            and screened["inputs"] == independent_winner["starting_inputs"] == selected["candidate"]["original_inputs"]
            and selected["candidate"] == actual_scores["candidates"][0] and screened["path"] == selected["paid"]["path"]
            and screened["sha256"] == selected["paid"]["sha256"], "An earlier stopping choice or controlled input was skipped")
    private = read(selected["paid"])
    confirmed = verify_paid(private, independent_winner["paid"], parent, tuple(owned["knot"]), proof_bank)
    history = restore_actual_genealogy(base, births, tuple(owned["knot"]), tuple(selected["payer"]))
    canonical = project_knot(independent["winner_only_static_unconditioned_reading"])
    genealogy = [{"birth": r["birth"], "law": r["law"], "payer": r["funding"]["paid_pair"], "donors": r["funding"]["donors"]}
                 for r in history["actual_births"] if r["birth"] >= 24]
    reproduced = {"registered_science_seal": independent["science"], "issued_artifact_digests": bindings,
                  "physical_gate_receipts": gates, "full_intact_and_cut_outcomes_read": 302,
                  "signed_complete_actual_witnesses_checked": model_count, "private_reconciliation": confirmed,
                  "inherited_joining_gate_model_occurrences": joining_model_count,
                  "full_actual_prefix_reverified": len(history["actual_births"]), "inherited_history_raw": history["older_raw_draw_counts"],
                  "actual_payment_keys_24_through_26": genealogy, "exact_chronology": history,
                  "retrospective_literal_knotlab": canonical}
    (HERE/"sealed_reconciliation.json").write_text(json.dumps(reproduced, indent=2) + "\n")
    return reproduced


if __name__ == "__main__":
    report = reconcile()
    print(json.dumps({k: v for k, v in report.items() if k not in ("issued_artifact_digests", "exact_chronology")}, indent=2))
