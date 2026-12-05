"""Independent paired-source test on a positive and earlier direct loss in one sealed predecessor."""

from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import gzip
import json
from pathlib import Path
import subprocess

from pysat.solvers import Cadical195


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = "DIRECT-DEEP-REUSE-20261205-001"
ARCHIVE = Path("artifacts") / PREVIOUS / (PREVIOUS + "-E001_direct")
SOURCE_SEAL = "ffce4f21f5d5a473a8d9edc598561c3afd1c6fc2"
HISTORY_SEAL = "fc18fbfec51c7dc89f395eb28b792bc6d3f6120f"
ORIGINALS = tuple(range(27))
MASK = (1 << 27) - 1
WORDS = tuple(map("".join, product("01", repeat=4)))


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def archived(seal, stem, gz=False):
    file = ARCHIVE / stem / ("group-6.json.gz" if gz else "group-6.json")
    data = subprocess.check_output(["git", "show", f"{seal}:{file}"], cwd=ROOT)
    return json.loads(gzip.decompress(data) if gz else data), {"path": str(file), "Git": seal, "sha256": sha256(data).hexdigest()}


def word(u, axes):
    return "".join(str(u >> i & 1) for i in axes)


def pins(vs, bits):
    return tuple(v + 1 if bit == "1" else -(v + 1) for v, bit in zip(vs, bits, strict=True))


def formula(roster):
    return [tuple(s * (v + 1) for v in k) for k in roster for s in (1, -1)]


def state_sat(query, restrictions, roster):
    if not query.solve(assumptions=restrictions):
        return None
    s = sum(1 << (n - 1) for n in query.get_model() if n > 0)
    need(all(0 < word(s, k).count("1") < 3 for k in roster) and
         all((s >> (abs(n) - 1) & 1) == (n > 0) for n in restrictions), "invalid decoded model")
    return s


def cells(roster, axes, filters=(), words=WORDS):
    found = {}
    with Cadical195(bootstrap_with=formula(roster) + list(filters)) as solver:
        for w in words:
            s = state_sat(solver, pins(axes, w), roster)
            if s is not None:
                need(all(any((s >> (abs(n) - 1) & 1) == (n > 0) for n in clause) for clause in filters),
                     "extra source clauses failed")
                found[w] = s
    return found


def canonical(available):
    return 0 < len(available) < 16 and all(len({w[:i] + w[i + 1:] for w in available}) == 8 for i in range(4))


def old_clock(base, accepted, stop):
    width = 1 + max(max(k) for k in base)
    for k in accepted[:stop]:
        need(max(k) <= width, "history skipped a real birth")
        width += int(width == max(k))
    return width


def choose(base, outcome_stream, formation):
    """No downstream target, target birth, target readings or target payer is an argument."""
    src = formation["source"]
    q, f = tuple(src["quartet"]), tuple(src["old_excluded"])
    m = src["source_birth"]
    d = src["starting_index"]
    j = formation["source_decision"]["founder"]["founder_birth"]
    stream = iter(outcome_stream)
    prior = tuple(next(stream) for _ in range(m - 1))
    mk = next(stream)
    before = base + prior
    true = before + (mk,)
    initial = {"before": sorted(cells(before, q)), "intact": sorted(cells(true, q)),
               "omit_D": sorted(cells(true[:d] + true[d+1:], q)),
               "omit_J": sorted(cells(base + prior[:j-1] + prior[j:] + (mk,), q))}
    need(len(initial["before"]) == 16 and set(WORDS) - set(initial["intact"]) == set(f)
         and canonical(initial["intact"]) and all(set(f) <= set(initial[t]) for t in ("omit_D", "omit_J")),
         "original source M/D/J loss differs")
    absent, trace = before, []
    width = old_clock(base, prior + (mk,), m)
    for age, k in enumerate(stream, m + 1):
        previous = list(cells(absent, q, words=f))
        next_roster = absent + (k,)
        available = cells(next_roster, q, words=f)
        after = list(available)
        fresh = max(k) == width
        need(set(previous) == set(f) and len(after) in (0, 2), "a source was skipped or one complement vanished early")
        if fresh:
            need(set(f) <= set(available), "a truly fresh physical name eliminated an old Q word")
        trace.append({"birth": age, "knot": k, "fresh": fresh, "lost_signs_still_feasible_before": previous,
                      "lost_signs_still_feasible_after": after})
        if not after:
            four = {"both_present": true + tuple(step["knot"] for step in trace),
                    "only_M": true + tuple(step["knot"] for step in trace[:-1]),
                    "only_K": next_roster, "neither": absent}
            formation_masks = {name: sorted(cells(roster, q)) for name, roster in four.items()}
            need(all(not (set(formation_masks[n]) & set(f)) for n in ("both_present", "only_M", "only_K"))
                 and set(f) <= set(formation_masks["neither"]), "first K did not give a four-way repeat")
            return {"M": m, "K": age, "J": j, "D_index": d, "Q": q, "forbidden": f, "M_source_masks": initial,
                    "source_only_trace": trace, "four_Q_masks_at_K": formation_masks}
        width += fresh
        absent = next_roster
    raise ValueError("archived history failed to produce the registered second source")


@lru_cache(maxsize=128)
def originals(stage, axes, sign):
    result = set()
    with Cadical195(bootstrap_with=formula(stage)) as solver:
        given = pins(axes, sign)
        while (s := state_sat(solver, given, stage)) is not None:
            u = s & MASK
            need(u not in result, "blocking clause repeated an original")
            result.add(u)
            solver.add_clause([-lit for lit in pins(ORIGINALS, word(u, ORIGINALS))])
    return result


def endpoint(base, births, cut, age, entry, actual_offer):
    q, f = tuple(cut["Q"]), set(cut["forbidden"])
    target, signs = tuple(entry["axes"]), (entry["word"], entry["complement"])
    h = entry["holder"]
    slot = target.index(h)
    need(tuple(entry["knot"]) == tuple(actual_offer["knot"]) == births[age - 1]
         and tuple(entry["offer"]["held_pair"]) == tuple(actual_offer["held_pair"]), "physical offer identity differs")
    full = base + tuple(births[:age])
    m, k, j = (len(base) + cut[label] - 1 for label in ("M", "K", "J"))
    d = cut["D_index"]
    mask = [tuple(-lit for lit in pins(q, w)) for w in f]
    arms = {"both_present": (), "only_M": (k,), "only_K": (m,), "neither": (m,k), "omit_D": (d,), "omit_J": (j,)}
    result, supports = {}, {}
    for name, omitted in arms.items():
        post = tuple(law for i, law in enumerate(full) if i not in omitted)
        pre = post[:-1]
        panels, restores = {}, {}
        for clock, stage in (("before", pre), ("after", post)):
            panels[clock] = {"Q": sorted(cells(stage, q)), "target": sorted(cells(stage, target)),
                             "target_with_Q_reimposed": sorted(cells(stage, target, mask))}
        cache = cells(post, target)
        for w in signs:
            u = cache.get(w)
            if u is not None:
                restores[w] = {"full": hex(u), "original": hex(u & MASK), "Q_word": word(u,q),
                               "violates_which_removed_knots": [full[i] for i in omitted if len(set(word(u,full[i]))) == 1]}
        original_rows = {}
        domain = {}
        for w in signs:
            sibling = w[:slot] + ("1" if w[slot] == "0" else "0") + w[slot+1:]
            prior = originals(pre, target, w)
            same = originals(post, target, w)
            opposite = originals(post, target, sibling)
            need(same <= prior, "one retained physical addition created a projected input")
            domain[w] = prior, same
            original_rows[w] = {"before_supporting": len(prior), "after_same": len(same),
                                "before_also_after_sibling": len(prior & opposite),
                                "completely_erased": len(prior - (same | opposite)),
                                "after_same_Q_words": dict(Counter(word(x,q) for x in same))}
        need(all({MASK ^ x for x in domain[signs[0]][i]} == domain[signs[1]][i] for i in (0,1)),
             "complementary complete original inputs differ")
        supports[name] = domain
        result[name] = {"tables": panels, "newly_restored_signs": sorted(restores),
                        "reimposed_left": sorted(set(signs) & set(panels["after"]["target_with_Q_reimposed"])),
                        "sign_witness": restores, "original_inputs": original_rows}
    for name in ("neither", "omit_D", "omit_J"):
        for w in signs:
            result[name]["original_inputs"][w]["returned_on_intact_before_originals"] = len(
                supports["both_present"][w][0] & supports[name][w][1])
    actual = result["both_present"]
    loss = set(actual["tables"]["before"]["target"]) - set(actual["tables"]["after"]["target"])
    causal = {
        "direct": h in births[age - 1], "before16_after14": len(actual["tables"]["before"]["target"]) == 16
        and len(actual["tables"]["after"]["target"]) == 14 and loss == set(signs) and canonical(actual["tables"]["after"]["target"]),
        "intact_same_input_all_on_both_signs": all(v["before_supporting"] > 0 and v["before_supporting"] ==
                v["before_also_after_sibling"] for v in actual["original_inputs"].values()),
        "both_single_source_cuts_fail_to_restore": all(not result[n]["newly_restored_signs"] for n in ("only_M","only_K")),
        **{n + "_restores_both_exclusively": set(result[n]["newly_restored_signs"]) == set(signs)
           and not result[n]["reimposed_left"] for n in ("neither","omit_D","omit_J")}}
    return {"age": age, "offered": births[age - 1], "drawn_payer": actual_offer["held_pair"], "h": h,
            "target": target, "signs": signs, "holder_in_drawn_payer": h in actual_offer["held_pair"],
            "gate": causal, "raw_logical_passes": all(causal.values()), "arms": result}


def run():
    donor, dref = archived(SOURCE_SEAL, "donors")
    formation, sref = archived(SOURCE_SEAL, "source-control", gz=True)
    history, href = archived(HISTORY_SEAL, "later")
    base = tuple(map(tuple, donor["base"]))
    births = tuple(map(tuple, history["births"]))
    cutoff = choose(base, iter(births), formation)
    need(cutoff["K"] == 22, "first source-only second exclusion differed")
    truncated = choose(base, iter(births[:cutoff["K"]]), formation)
    need(truncated == cutoff, "K choice accessed a later accepted birth")
    readings, rref = archived(HISTORY_SEAL, "later-readings", gz=True)
    contrast = next((r["birth"], row) for r in readings["readings"] if cutoff["K"] < r["birth"] < 99
                    for row in sorted(r["losses"], key=lambda x: (x["holder"], x["replaced_slot"], x["word"]))
                    if row["offer_contains_holder"] and row["exact_16_to_14"])
    positive = next(x for r in readings["readings"] if r["birth"] == 99 for x in r["losses"]
                    if x["holder"] == 45 and x["word"] == "0111" and x["axes"] == [0,1,45,10])
    outcomes = [endpoint(base, births, cutoff, age, row, history["accepted_events"][age-1])
                for age, row in (contrast, (99,positive))]
    need(outcomes[0]["age"] == 35 and not outcomes[0]["raw_logical_passes"] and outcomes[1]["raw_logical_passes"],
         "fixed signed positive/contrast classification differs")
    return {"kind": "archived pre-run calibration only", "references": [dref,sref,href,rref],
            "backend": "CaDiCaL 195, full signed original blocking", "source": cutoff,
            "contrast_order": "earliest earlier direct 16-to-14 loss after K on this same archived source, "
                              "then holder, replaced slot, smaller lost word",
            "K_recovered_from_physically_truncated_prefix": True, "outcomes": outcomes}


if __name__ == "__main__":
    data = (json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n").encode()
    dst = HERE / "logical.json"
    if dst.exists():
        need(dst.read_bytes() == data, "replay differs from signed fixtures")
    else:
        with dst.open("xb") as f:
            f.write(data)
    print(dst.name, sha256(data).hexdigest())
