"""Independently replay the fixed held-pair continuations and read both signs."""

import argparse
from collections import Counter, defaultdict
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
import os
from pathlib import Path
from random import Random
import re
import subprocess
import sys
from time import perf_counter

from pysat.solvers import Glucose4, Minisat22


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TICKET = HERE.parent.name
FAMILY = f"{TICKET}/{TICKET}-E001_two_draws"
CONTRACT = f"experiments/{FAMILY}/contract.json"
PREREGISTRATION = f"research/{TICKET}/preregistration.md"
PARENT_TICKET = "REPEAT-FREE-USE-20261204-001"
PARENT_PATH = f"artifacts/{PARENT_TICKET}/{PARENT_TICKET}-E001_independent_history/growth/history.json"
PARENT_REVISION = "d638ecfaf119e9dbc84173e0681dc61e01ac4481"
START_SEED = 202612050363000
SEEDS = tuple(range(START_SEED, START_SEED + 100))
Q = (3, 22, 28, 24)
HOLDERS = (27, 29, 30)
READINGS = tuple(Q[:i] + (holder,) + Q[i + 1 :] for holder in HOLDERS for i in range(4))
ALL4 = tuple("".join(bits) for bits in product("01", repeat=4))
F = ("0001", "1110")
LOWER = (3, 14, 22)
COMPLEMENT = str.maketrans("01", "10")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical_json(obj):
    return json.dumps(obj, separators=(",", ":")).encode()


def git_blob(revision, path):
    require(re.fullmatch(r"[0-9a-f]{40}", revision), "Use a full Git seal")
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)


def git_record(revision, path, digest=None):
    blob = git_blob(revision, path)
    require(digest is None or sha256(blob).hexdigest() == digest, f"Sealed file digest differs: {path}")
    return json.loads(gzip.decompress(blob) if path.endswith(".gz") else blob)


def verify_design(design, code):
    contract = git_record(design, CONTRACT)
    require(contract["status"] == "Frozen" and contract["upper_seeds"] == list(SEEDS)
            and contract["births_per_seed"] == 2 and contract["existing_third_probability"] == 0.9,
            "The sealed target seeds, number of births or held-pair weighting differs")
    for path in (CONTRACT, PREREGISTRATION):
        require(git_blob(design, path) == git_blob(code, path), f"The code seal changes the registered design: {path}")
    prior = subprocess.check_output(["git", "rev-parse", "--verify", contract["input_revision"]], cwd=ROOT).decode().strip()
    for path, digest in contract["input_sha256"].items():
        require(sha256(git_blob(prior, path)).hexdigest() == digest, f"A registered input 'hash' differs: {path}")
    return {"design": design, "code": code, "input_revision": prior,
            "input_digest_count": len(contract["input_sha256"])}


def source():
    history = git_record(PARENT_REVISION, PARENT_PATH)
    base, births = (tuple(map(tuple, history[key])) for key in ("base", "births"))
    stage = base + births
    require(len(base) == 32 and len(births) == 23 and base[13] == LOWER
            and births[-1] == (5, 24, 30) and names(stage) == tuple(range(31))
            and sha256(canonical_json(stage)).hexdigest() == history["stage_sha256"],
            "The sealed B352 stage is not the registered parent")
    return base, births, history


def names(roster):
    return tuple(sorted({v for knot in roster for v in knot}))


def literals(reading, word):
    return [(v + 1) * (1 if bit == "1" else -1) for v, bit in zip(reading, word, strict=True)]


def read(model, reading):
    return "".join(str((model >> v) & 1) for v in reading)


def mixed(model, knot):
    return len(set(read(model, knot))) == 2


def formula(roster):
    return [literals(knot, bits) for knot in roster for bits in ("000", "111")]


def state(solver):
    return sum(1 << (v - 1) for v in solver.get_model() if v > 0)


def whole_gate(roster):
    """Cover all required triple words by models, querying any uncovered word exactly."""
    bound = names(roster)
    known = set(roster)
    columns = dict.fromkeys(bound, 0)
    witnesses = []
    with Minisat22(bootstrap_with=formula(roster)) as solver:
        for triple in combinations(bound, 3):
            a, b, c = triple
            for bits in (("001", "010", "011") if triple in known else ("000", "001", "010", "011")):
                ab = columns[a] ^ columns[b]
                ac = columns[a] ^ columns[c]
                if ((ab if bits[1] == "1" else ~ab) & (ac if bits[2] == "1" else ~ac)
                        & ((1 << len(witnesses)) - 1)):
                    continue
                if not solver.solve(assumptions=literals(triple, bits)):
                    return {"missing_triple": triple, "missing_word": bits}
                model = state(solver)
                require(read(model, triple) == bits and all(mixed(model, knot) for knot in roster),
                        "A cover model does not certify the queried roster and word")
                flag = 1 << len(witnesses)
                for v in bound:
                    if model >> v & 1:
                        columns[v] |= flag
                witnesses.append(hex(model))
    return {"cover_count": len(witnesses), "cover_digest": sha256(canonical_json(witnesses)).hexdigest()}


@cache
def new_gate(roster, proposal):
    return whole_gate(roster + (proposal,))


def three_rule_refusal(roster):
    """Identify the registered shortcut by its three distinct written laws."""
    followers = defaultdict(set)
    for knot in roster:
        for pair in combinations(knot, 2):
            followers[pair].add(next(v for v in knot if v not in pair))
    return any(followers.get(pair, set()).difference(old)
               for old, third in followers.items() for pair in combinations(sorted(third), 2))


def replay_draws(initial, seed, count, origin):
    rng = Random(seed)
    roster = initial
    width = max(names(initial)) + 1
    accepted = []
    offers = []
    receipts = []
    while len(accepted) < count:
        pairs = sorted({pair for knot in roster for pair in combinations(knot, 2)})
        pair = rng.choice(pairs)
        third = rng.randrange(width) if rng.random() < 0.9 else width
        trial = tuple(sorted((*pair, third)))
        offer = [len(offers) + 1, origin + len(accepted) + 1, list(pair), third, list(trial)]
        if third in pair or trial in roster:
            offers.append(offer + ["repeat", None])
            continue
        verdict = new_gate(roster, trial)
        fast_refusal = three_rule_refusal(roster + (trial,))
        if "missing_word" in verdict:
            reason = "three_held_laws" if fast_refusal else "word_scan"
            offers.append(offer + ["rejected", reason])
        else:
            require(not fast_refusal, "The inherited three-law shortcut disagrees with the exact full gate")
            offers.append(offer + ["accepted", "fresh" if third == width else "word_scan"])
            accepted.append(trial)
            roster += (trial,)
            if third == width:
                width += 1
        receipts.append({"raw_draw": offer[0], **verdict})
    return tuple(accepted), offers, receipts, sha256(canonical_json(rng.getstate())).hexdigest()


class Projection:
    def __init__(self, roster, extra=()):
        self.roster = roster
        self.extra = tuple(extra)
        self.solver = Glucose4(bootstrap_with=formula(roster) + list(extra))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def witness(self, reading, bits, other=()):
        fixed = literals(reading, bits) + list(other)
        if not self.solver.solve(assumptions=fixed):
            return None
        model = state(self.solver)
        def holds(lit):
            return bool((model >> (abs(lit) - 1)) & 1) == (lit > 0)
        require(all(holds(lit) for lit in fixed) and all(mixed(model, law) for law in self.roster)
                and all(any(holds(lit) for lit in clause) for clause in self.extra),
                "A complete state disagrees with its fixed values or relevant roster")
        return model

    def table(self, reading, words=None, other=()):
        if words is None:
            words = ("".join(bits) for bits in product("01", repeat=len(reading)))
        rows = {}
        for bits in words:
            model = self.witness(reading, bits, other)
            if model is not None:
                rows[bits] = model
        return rows


def check_knot(words):
    return bool(words) and len(words) < 16 and all(
        len({word[:i] + word[i + 1 :] for word in words}) == 8 for i in range(4)
    )


@cache
def canonical_cli(allowed, slot=3):
    roles = ("a", "b", "c", "d")
    cnf = "; ".join(" ".join(role if sign == "0" else "-" + role for role, sign in zip(roles, word, strict=True))
                    for word in ALL4 if word not in allowed)
    response = subprocess.run(
        [sys.executable, "-B", "-m", "knotlab", "check", "--cnf", cnf, "--loops",
         *(v for i, v in enumerate(roles) if i != slot), "--contact", roles[slot], "--erasure", "forgetting", "--json"],
        check=True, capture_output=True, cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "tools")},
    )
    result = json.loads(response.stdout)
    order = result["variables"]
    measured = sorted("".join(word[order.index(role)] for role in roles) for word in result["allowed"])
    require(result["is_knot"] and measured == list(allowed), "The canonical checker gives a different allowed relation")
    return True


def static_cuts(base, births, first, second, reading, missing):
    roster23 = base + births
    rosters = {"C": roster23 + (second,), "L": base[:13] + base[14:] + births + (first, second)}
    restored = {}
    excluded = [list(-lit for lit in literals(Q, word)) for word in F]
    for tag, cut in rosters.items():
        omitted = first if tag == "C" else LOWER
        with Projection(cut) as released, Projection(cut, excluded) as reapplied:
            signed = {}
            for bits in (missing, missing.translate(COMPLEMENT)):
                released_model = released.witness(reading, bits)
                bypass = reapplied.witness(reading, bits)
                if released_model is not None:
                    require(not mixed(released_model, omitted), "The cut witness also obeys the omitted rule")
                signed[bits] = {
                    "restoration": None if released_model is None else hex(released_model),
                    "earlier_word": None if released_model is None else read(released_model, Q),
                    "bypass": None if bypass is None else hex(bypass),
                }
            restored[tag] = signed
    return restored


def observe(base, births, first, second, first_pair, second_pair):
    stage23 = base + births
    stage24 = stage23 + (first,)
    stage25 = stage24 + (second,)
    candidates = []
    readings = []
    with Projection(stage23) as original, Projection(stage24) as before, Projection(stage25) as after:
        q23 = list(original.table(Q, ALL4))
        q24 = list(before.table(Q, ALL4))
        q25 = list(after.table(Q, ALL4))
        formed = q23 == list(ALL4) and tuple(w for w in q23 if w not in q24) == F and check_knot(q24)
        qualified = False
        if formed:
            canonical_cli(tuple(q24))
        if formed:
            for index, reading in enumerate(READINGS):
                kept = index % 4
                unpinned_before = before.table(reading, ALL4)
                unpinned_after = after.table(reading, ALL4)
                readings.append({"reading": reading, "before": list(unpinned_before), "after": list(unpinned_after)})
                if len(unpinned_before) != 16 or not check_knot(unpinned_after):
                    continue
                canonical_cli(tuple(unpinned_after), kept)
                for lost in (bits for bits in ALL4[:8] if bits not in unpinned_after):
                    if qualified:
                        break
                    signs = (lost, lost.translate(COMPLEMENT))
                    siblings = {w: w[:kept] + w[kept].translate(COMPLEMENT) + w[kept + 1 :] for w in signs}
                    require(all(s in unpinned_after for s in siblings.values()), "A canonical loss omits its intact sibling")
                    cut = static_cuts(base, births, first, second, reading, lost)
                    strict = sum(all(r["restoration"] is not None and r["bypass"] is None for r in v.values())
                                 for v in cut.values())
                    candidate = {"reading_index": index, "reading": reading, "lost": signs, "siblings": siblings,
                                 "before_states": {w: hex(unpinned_before[w]) for w in signs},
                                 "after_sibling_states": {w: hex(unpinned_after[sibs]) for w, sibs in siblings.items()},
                                 "cuts": cut, "strict_cuts": strict}
                    if formed and strict == 2:
                        from paid_check import qualify
                        candidate["paid"] = qualify(base, births, first, second, first_pair, second_pair, reading, signs, kept)
                        qualified = candidate["paid"]["passes"]
                    candidates.append(candidate)
    return {"q23": q23, "q24": q24, "q25": q25, "formed": formed, "readings": readings, "candidates": candidates}


def fixture():
    from paid_check import build_arms

    base, births, history = source()
    raw = history["raw_trace"]
    expected = git_record(PARENT_REVISION, raw["file"], raw["sha256"])["rows"]
    traced, offers, receipts, rng = replay_draws(base, history["seed"], len(births), 0)
    require(traced == births and offers == expected and rng == history["checkpoint_state"]["rng_state_sha256"],
            "The independent seed, exact gate or reason does not replay B352")
    refused = history["refusals"]
    historical_refusals(base, offers, git_record(PARENT_REVISION, refused["file"], refused["sha256"])["records"])
    first = (5, 22, 28)
    known = observe(base, births, first, (3, 24, 30), (5, 22), (3, 30))
    earlier_miss = observe(base, births, first, (3, 14, 24), (5, 22), (3, 14))
    winner = [row for row in known["candidates"] if row.get("paid", {}).get("passes")]
    require(known["formed"] and len(winner) == 1 and winner[0]["reading"] == (3, 22, 28, 30)
            and winner[0]["lost"] == ("0000", "1111") and winner[0]["paid"]["selected_alias"] == (3, 30),
            "Cannot reproduce both signs and the common payer of the B360 winner")
    require(len(earlier_miss["candidates"]) == 1 and earlier_miss["candidates"][0]["strict_cuts"] == 0
            and set(r["earlier_word"] for r in earlier_miss["candidates"][0]["cuts"]["C"].values()) == {"0110", "1001"}
            and all(r["restoration"] is None for r in earlier_miss["candidates"][0]["cuts"]["L"].values()),
            "Cannot reproduce the actual bypass and missing restoration of the B360 earlier miss")
    stage = base + births
    fresh = (0, 9, 31)
    follow = (0, 9, 32)
    require("missing_word" not in new_gate(stage, fresh) and "missing_word" not in new_gate(stage + (fresh,), follow),
            "The fresh-name calibration is not lawful")
    rooms = observe(base, births, fresh, follow, (0, 9), (0, 9))
    require(rooms["q23"] == rooms["q24"] == rooms["q25"] == list(ALL4) and not rooms["formed"],
            "A fresh distinction removed a previously allowed old-name word")
    _, private, reference, _, holder, helper = build_arms(base, births, fresh)
    require(all(31 not in names(k) and 32 not in names(k) for k in private.values())
            and 31 not in names(reference) and 32 not in names(reference) and holder >= 33 and helper >= 33,
            "The paid layout aliases a possible fresh actual distinction")
    neg_ticket = "REUSE-JOINT-23-20261204-001"
    neg_archive = f"artifacts/{neg_ticket}/{neg_ticket}-E001_later_free_use/growth"
    neg_revision = "b071589c6eb1a4294ea15130a09a8a5924170bdf"
    neg = git_record(neg_revision, f"{neg_archive}/history.json")
    appendix = git_record(neg_revision, f"{neg_archive}/history_offers.json.gz")["rows"]
    extra, produced, _, _ = replay_draws(base, neg["seed"], 25, 0)
    tail = [row for row in appendix if row[1] in (24, 25)]
    require(extra[:23] == births and list(map(list, extra)) == neg["births"][:25]
            and produced == expected + tail and extra[23] == (5, 26, 31),
            "The archived non-forming chronology differs at or before the physical fresh name")
    pairs = [tuple(row[2]) for row in tail if row[5] == "accepted"]
    neg_q = observe(base, births, *extra[23:], *pairs)
    require(not neg_q["formed"] and neg_q["q24"] == list(ALL4),
            "The archived negative first birth constrains the old quartet")
    return {"raw_draws": len(offers), "exact_gate_probes": len(receipts), "accepted_births": len(traced),
            "archived_paid_winner": winner[0], "archived_near_miss": earlier_miss["candidates"][0],
            "archived_negative": {"seed": neg["seed"], "raw_draws": len(produced), "births_24_25": extra[23:],
                                  "q24": neg_q["q24"], "q25": neg_q["q25"]},
            "fresh_control": {"first": fresh, "second": follow, "old_words": rooms["q25"],
                              "private_holder": holder, "helper": helper}}


def historical_refusals(initial, rows, recorded):
    """Check the producer's literal missing words, independently of our chosen refusals."""
    misses = {r["raw_draw"]: r for r in recorded}
    require(len(misses) == len(recorded), "A refusal ledger repeats a draw")
    roster = initial
    for position, birth, pair, third, offer, verdict, reason in rows:
        if verdict == "accepted":
            roster += (tuple(offer),)
        elif verdict == "rejected":
            row = misses.pop(position)
            axes = tuple(row["missing_triple"])
            word = row["missing_word"]
            trial = roster + (tuple(offer),)
            require(row["next_birth"] == birth and row["offer"] == offer and row["gate_reason"] == reason
                    and tuple(sorted(set(axes))) == axes and set(axes) <= set(names(trial))
                    and (axes not in trial or word not in ("000", "111")),
                    "A producer refusal does not name a required word of its exact stage")
            with Projection(roster) as before, Projection(trial) as after:
                require(before.witness(axes, word) is not None and after.witness(axes, word) is None,
                        "A producer refusal records a word not lost at this attempted birth")
    require(not misses, "A producer refusal does not correspond to any raw rejected draw")


def reconstruct(design, code):
    authority = verify_design(design, code)
    base, births, history = source()
    parent = base + births
    require("missing_word" not in whole_gate(parent), "The archived parent is not whole-stage legal")
    table = []
    for seed in SEEDS:
        additions, offers, gate, rng = replay_draws(parent, seed, 2, 23)
        accepted = [row for row in offers if row[5] == "accepted"]
        evidence = observe(base, births, *additions, *(tuple(row[2]) for row in accepted))
        if evidence["q24"] == list(ALL4) and tuple(w for w in ALL4 if w not in evidence["q25"]) == F:
            evidence["late_formation"] = canonical_cli(tuple(evidence["q25"]))
        else:
            evidence["late_formation"] = False
        paid = [row for row in evidence["candidates"] if row.get("paid", {}).get("passes")]
        require(len(paid) <= 1 and len(accepted) == 2 and accepted == [row for row in offers if row[1] in (24, 25)
                                                                       and row[5] == "accepted"],
                "A seeded history misses an accepted birth or qualifies twice")
        table.append({"seed": seed, "births": additions, "raw": offers, "exact_gates": gate, "rng_sha256": rng,
                      "formed_and_used": bool(paid), **evidence})
    require([row["seed"] for row in table] == list(SEEDS), "The independent replay lost a first-failure or skipped seed")
    first_counts = Counter(tuple(word for word in ALL4 if word not in row["q24"]) for row in table)
    closest = min((len(set(losses).symmetric_difference(F)) for losses in first_counts if losses != F), default=None)
    nearest = [row["seed"] for row in table if tuple(w for w in ALL4 if w not in row["q24"]) != F
               and len(set(ALL4).difference(row["q24"]).symmetric_difference(F)) == closest]
    dispositions = Counter(r[5] for t in table for r in t["raw"])
    return {"authority": authority, "parent_sha256": history["stage_sha256"], "histories": table,
            "summary": {"seed_histories": len(table), "proposal_dispositions": dict(dispositions),
                        "first_q_lost": [{"lost": words, "count": n} for words, n in sorted(first_counts.items())],
                        "first_formed": sum(r["formed"] for r in table),
                        "late_formation": [r["seed"] for r in table if r["late_formation"]],
                        "with_new_reading_after_formation": sum(bool(r["candidates"]) for r in table),
                        "with_strict_signed_cuts": sum(any(c["strict_cuts"] == 2 for c in r["candidates"]) for r in table),
                        "formed_and_used": [r["seed"] for r in table if r["formed_and_used"]],
                        "fresh_accepted_by_birth": {i: sum(r[6] == "fresh" for t in table for r in t["raw"]
                                                             if r[1] == i and r[5] == "accepted") for i in (24, 25)},
                        "closest_first_miss_by_signed_symmetric_difference": {"difference": closest, "seeds": nearest}}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--fixture", action="store_true")
    modes.add_argument("--replay", action="store_true")
    parser.add_argument("--design")
    parser.add_argument("--code")
    args = parser.parse_args()
    start = perf_counter()
    if args.fixture:
        report = fixture()
        report["seconds"] = round(perf_counter() - start, 3)
        print(json.dumps({k: report[k] for k in ("raw_draws", "exact_gate_probes", "accepted_births", "seconds")}))
        (HERE / "fixture.json").write_bytes(canonical_json(report) + b"\n")
    else:
        require(args.design and args.code and args.design != args.code, "The fixed 100 requires both design and run-code seals")
        output = HERE / "exact_replay.json.gz"
        require(not output.exists(), "The fixed 100 replay output already exists")
        report = reconstruct(args.design, args.code)
        report["seconds"] = round(perf_counter() - start, 3)
        with output.open("xb") as evidence:
            evidence.write(gzip.compress(canonical_json(report) + b"\n", mtime=0))
        print(json.dumps({**report["summary"], "seconds": report["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
