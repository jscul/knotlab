"""Authenticate the actual birth-80 root and its three newest paid histories."""

from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
from time import perf_counter


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
L = "GROWN-RECURSION-20261205-001L"
L_SEAL = "be77c53e887ec501e3e1d933c138d3fc07120c51"
L_DATA = f"artifacts/{L}/{L}-E001_free_marks"
L_BRANCH = f"{L_DATA}/suffixes/rep-1-group-4"
AGE = 80
INITIAL_MARK = {"phase": "use", "birth": AGE, "knot": (33, 40, 48), "payer": (33, 48),
                "holder": 48, "holder_birth": 69, "slot": 1, "axes": (39, 48, 9, 19), "words": ("0011", "1100")}

sys.path.append(str(ROOT / "research" / L / "independent"))
from origin402 import ORIGINALS, bind_event, build_origin, change, erase, matched_source, models
from payment381 import audit_layout
from receiving402 import Reader
from relations370 import Project, blocked, digest, git_bytes, held, literal_state, mask, obeys, require, word
from replay402 import check_issued_root, local_trace
from replay385 import equal
from retained_originals import gate


def sealed(commit, path):
    raw = git_bytes(commit, path)
    data = json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)
    return data, {"commit": commit, "path": path, "sha256": sha256(raw).hexdigest()}


def save(name, data, runtime=None):
    file = HERE / name
    value = {"evidence": data, "runtime": runtime}
    raw = (json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")
    compressed = gzip.compress(raw, mtime=0) if file.suffix == ".gz" else raw
    if file.exists():
        prior = file.read_bytes()
        before = json.loads(gzip.decompress(prior) if file.suffix == ".gz" else prior)
        equal(before["evidence"], data, f"existing {name}")
    else:
        temp = file.with_suffix(".tmp")
        temp.write_bytes(compressed)
        temp.replace(file)
    return {"path": str(file), "sha256": sha256(file.read_bytes()).hexdigest()}


def pairs(stage):
    return {p for k in stage for p in combinations(k, 2)}


def validate_layout(real, arm, *, preserve_payers=False):
    require(arm.bare == real and gate(arm.paid)["passes"], "One local paid history changes the literal roster or fails its whole-stage gate")
    if preserve_payers:
        private = {i for i, _, _ in arm.private_bits}
        projected_pairs = {p for p in pairs(arm.paid) if not private.intersection(p)}
        expected = {arm.names(p) for p in pairs(real)}
        require(projected_pairs == expected, "The matched local preparation supplies an extra real payer")
    return audit_layout(arm)


def old_sign(axes, sign, source_axes, source_words):
    common = set(axes) & set(source_axes)
    require(common, "Signed orientation must pass through a registered predecessor with shared distinctions")
    current = dict(zip(axes, sign, strict=True))
    matched = [code for code in source_words if all(current[v] == code[source_axes.index(v)] for v in common)]
    require(len(matched) <= 1, "The two complementary predecessor signs agree on all shared distinctions")
    return matched[0] if matched else None


def evidence_at80(before, after, mark, arms, cuts, ancestry):
    s, h, slot = mark["axes"], mark["holder"], mark["slot"]
    relation = {"omit_D": ancestry["Q"], "omit_J": ancestry["Q"], "bare_R": ancestry["R"],
                "fresh_null": ancestry["R"], "omit_80": s, "fresh_null_80": s}
    with Project(before) as prior, Project(after) as intact:
        seen, kept = prior.table(s), intact.table(s)
        require(len(seen) == 16 and len(kept) == 14 and tuple(sorted(seen.keys() - kept.keys())) == mark["words"],
                "Birth 80 did not form its stated complete 16-to-14 complementary reading")
        result = {}
        for sign in mark["words"]:
            r = old_sign(s, sign, ancestry["R"], ancestry["R_words"])
            require(r is not None, "An actual lost sign at 80 does not align to the first source")
            q = ancestry["alignment"][r]["Q"]
            associated = {"omit_D": q, "omit_J": q, "bare_R": r, "fresh_null": r, "omit_80": sign, "fresh_null_80": sign}
            original = models(before, s, sign)
            sibling = change(sign, slot)
            survivor = {u: intact.obtain(s, sibling, held(ORIGINALS, word(u, ORIGINALS))) for u in original}
            require(original and all(x is not None for x in survivor.values()), "The actual draw loses an original-assignment sibling")
            receipts, returns = {}, {}
            for role, expected in associated.items():
                roster = erase(after, cuts[role])
                axes = tuple(relation[role])
                result_models = returns[role] = models(roster, s, sign)
                with Project(roster, blocked(axes, (expected,))) as excluding:
                    require(result_models and excluding.obtain(s, sign) is None,
                            "At birth 80 a designated literal comparison has no return or a wrong older sign")
                for u, state in result_models.items():
                    literal_state(state, roster, s, sign)
                    lifted = arms[role].lift(state)
                    require(word(state, ORIGINALS) == word(u, ORIGINALS)
                            and word(lifted, arms[role].names(s)) == sign and obeys(lifted, tuple(map(mask, arms[role].paid))),
                            "A complete real return does not survive its paid projection")
                receipts[role] = {"source_axes": axes, "source_sign": expected, "originals": {hex(u): hex(v) for u, v in result_models.items()}}
            require(returns["omit_80"].keys() == returns["fresh_null_80"].keys() == original.keys(),
                    "The newest immediate omission or neutral changed the original cohort")
            h0slot = s.index(ancestry["source_holder"])
            earlier = change(sign, h0slot)
            stationary_h = {hex(u): (hex(v), hex(x)) for u, v in returns["bare_R"].items()
                           if (x := intact.obtain(s, earlier, held(ORIGINALS, word(u, ORIGINALS)))) is not None}
            require(stationary_h and s[slot] == h, "The intact fixed-original mate for the older grown holder is missing")
            for u, state in survivor.items():
                lift = arms["fresh_true_80"].lift(state)
                require(word(lift, arms["fresh_true_80"].names(s)) == sibling and obeys(lift, tuple(map(mask, arms["fresh_true_80"].paid))),
                        "The newest matched true history cannot lift a requisite intact sibling")
            result[sign] = {"aligned_R": r, "aligned_Q": q, "complete_original_siblings": len(survivor),
                            "matings_when_39_reverses_with_48_held": stationary_h, "cuts": receipts}
    return result


@cache
def enroll():
    stop, stop_ref = sealed(L_SEAL, f"{L_BRANCH}/stop.json")
    tape, tape_ref = sealed(L_SEAL, f"{L_BRANCH}/physical.json.gz")
    receipt, receipt_ref = sealed(L_SEAL, f"{L_BRANCH}/readings.json.gz")
    root = build_origin(4)
    root_ref = check_issued_root(root, 4, L_SEAL)
    saved, _, source = root["stage"], root["mark"]["birth"], root["configuration"]
    require(stop["rank"] == 2 and stop["start"] == 68 and stop["end"] == AGE and stop["raw_offers"] == 49
            and len(tape["raw"]) == 49 and tape["terminal_absolute_birth"] == AGE and tape["stop"] == "observer",
            "The proposed M root skips the first verified L history or crosses its sealed stop")
    equal(tape["decision"], INITIAL_MARK, "accepted L mark and frozen physical stop")
    equal(stop["decision"], INITIAL_MARK, "independently expected L first use")
    trace = local_trace(root, tape, stop)
    reader = Reader(root)
    retained = []
    for item in tape["absolute_accepted_events"]:
        age = reader.age + 1
        law = tuple(item["knot"])
        payer = bind_event(reader.stage, law, age, item)
        step = reader.advance(law, payer, item["third"])
        require(all(arm["passes"] for arm in step["payments"].values()) and bool(reader.winner) == (age == AGE),
                "The inherited history fails its actual payer or an earlier valid source was bypassed")
        retained.append({"birth": age, "law": law, "payer": payer, "paid": {k: p["passes"] for k, p in step["payments"].items()}})
    equal((reader.winner, receipt["decision"], receipt["stage_sha256"]), (INITIAL_MARK, INITIAL_MARK, digest(reader.stage)),
          "the first exact receiving mark on the released accepted physical tape")
    stage, mark = reader.stage, reader.winner
    cut_roles = root["cuts"] | {"omit_80": (len(stage) - 1,), "fresh_true_80": (), "fresh_null_80": (len(stage) - 1,)}
    protected_roles = ("omit_M", "omit_D", "omit_J", "bare_R")
    forbidden = set(source["Q"] + source["R"]) | set(mark["axes"] + mark["knot"])
    forbidden.update(x for role in protected_roles for index in cut_roles[role] for x in stage[index])
    local, setup, tried = matched_source(stage[:-1], mark["knot"], mark["payer"], forbidden)
    local = {label: local[former] for label, former in (("omit_80", "bare_R"), ("fresh_true_80", "fresh_true"), ("fresh_null_80", "fresh_null"))}
    arms = {role: a.arm for role, a in reader.arms.items()} | local
    audits = {label: validate_layout(erase(stage, cut_roles[label]), a, preserve_payers=label in local) for label, a in arms.items()}
    cert = evidence_at80(stage[:-1], stage, mark, arms, cut_roles, source)
    source_rows = ({"axes": tuple(source["Q"]), "words": tuple(source["Q_words"]), "birth": source["M"],
                    "required_return": ("omit_D", "omit_J")},
                   {"axes": tuple(source["R"]), "words": tuple(source["R_words"]), "birth": 68,
                    "mapping": {v: k["Q"] for v, k in source["alignment"].items()}, "holder": source["source_holder"],
                    "required_return": ("bare_R", "fresh_null")},
                   {"axes": tuple(mark["axes"]), "words": tuple(mark["words"]), "birth": AGE,
                    "mapping": {v: row["aligned_R"] for v, row in cert.items()}, "holder": mark["holder"],
                    "required_return": ("omit_80", "fresh_null_80")})
    proof = {"references": (root_ref, stop_ref, tape_ref, receipt_ref), "actual_mark": mark,
             "stage_count": len(stage), "width": max(map(max, stage)) + 1, "stage_sha256": digest(stage),
             "inherited_source_clock": len(saved), "inherited_start_birthday": root["mark"]["birth"],
             "new_random_draws": 0, "source_clock_at_stop": tape["checkpoint"]["at_raw_draw"], "prior_tape_check": trace,
             "actual_payments": retained, "full_roles": audits, "frozen_ancestry": source_rows,
             "forbidden_real_anchor_roles": tuple(sorted(forbidden)), "lawful_local_choice": setup, "tried_anchors": tried,
             "signed_birth_80": cert, "parent_checkpoint_sha256": digest(tape["checkpoint"])}
    return {"stage": stage, "mark": mark, "arms": arms, "cuts": cut_roles, "ancestry": source_rows, "tape": tape, "proof": proof}


if __name__ == "__main__":
    started = perf_counter()
    result = enroll()
    print(json.dumps(save("root80.json.gz", result["proof"], {"elapsed_s": perf_counter() - started})), flush=True)
