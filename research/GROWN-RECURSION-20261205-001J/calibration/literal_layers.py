"""Historical sensitivity to admitting a reading before the first redundant write."""

import gzip
import json
import subprocess
from collections import Counter
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
UNSELECTED = "FROM-UNSELECTED-LAYERS-20261205-001"
SEAL = "70351455420c28a06ea1e0289e7e5de5a7c7c54c"
P = Path("artifacts") / UNSELECTED / (UNSELECTED + "-E001_free")
SPEC = spec_from_file_location("fixture_literal_sat", ROOT / "research" / "FREE-FROM-BIRTH-24-20261205-001" / "near58/replay.py")
sat = module_from_spec(SPEC)
SPEC.loader.exec_module(sat)


def archived(path):
    raw = subprocess.check_output(["git","show",f"{SEAL}:{path}"],cwd=ROOT)
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def table(solver, target):
    return [w for w in sat.WORDS if solver.solve(assumptions=sat.pins(target,w))]


def tally(group):
    f = f"group-{group}.json"
    origin = archived(P / "sources" / (f+".gz"))
    marked = origin["M"]
    physical = archived(P / ("intermediate" if origin["K"] else "repeat") / f)
    base = tuple(map(tuple,archived(P / "donors" / f)["base"]))
    births = tuple(map(tuple,physical["births"]))
    m = marked["birth"]
    q, bad = tuple(marked["Q"]), tuple(marked["Q_words"])
    cuts = {"D": (marked["D_index"],), "J": (len(base)+marked["J"]-1,)}
    counts, winners = Counter(), []
    born = {i:0 for i in range(27)}
    assert len(births) >= m+64
    for age, law in enumerate(births[:m+64],1):
        newly_reused = [h for h in law if h in born and born[h]>m]
        for h in law:
            born.setdefault(h,age)
        if age<=m or not newly_reused:
            continue
        counts["uses"] += 1
        before = base+births[:age-1]
        after = before+(law,)
        with ExitStack() as stack:
            board = lambda laws,extra=(): stack.enter_context(sat.model(laws,extra))
            pre, post = board(before), board(after)
            raw = {k:sat.without(after,deleted) for k,deleted in cuts.items()}
            open_cuts = {k:board(laws) for k,laws in raw.items()}
            blocked = {k:board(laws,sat.ban(q,bad)) for k,laws in raw.items()}
            for h in sorted(newly_reused):
                for slot in range(4):
                    axes = q[:slot]+(h,)+q[slot+1:]
                    counts["panels"] += 1
                    old, new = table(pre,axes), table(post,axes)
                    if len(old)!=16 or len(new)!=14:
                        continue
                    words = sorted(set(old)-set(new))
                    assert words[1] == words[0].translate(sat.FULL_FLIP)
                    counts["exact_losses"] += 1
                    if not all(open_cuts[k].solve(assumptions=sat.pins(axes,w))
                               and not blocked[k].solve(assumptions=sat.pins(axes,w)) for k in raw for w in words):
                        continue
                    counts["exclusive_both_cuts"] += 1
                    same = sat.cohort(before,after,axes,words,slot)
                    if any(z["lost"] for z in same.values()):
                        continue
                    counts["all_originals"] += 1
                    history = origin["ancestral_chronology"]
                    failure = history["first_failure"]["omit_J"]
                    assert failure["birth"] < age
                    winners.append({"birth":age,"law":law,"axes":axes,"words":words,
                                    "originals":[len(same[w]["before"]) for w in words],
                                    "earlier_J_payment_stop":failure["birth"],
                                    "J_stop_real_payer":failure["proof"]["real_payer"],
                                    "J_stop_alternative_pairs":failure["proof"]["common_public_pairs"]})
    return {"group":group,"M":m,"terminal_age_measured":m+64,"counts":dict(counts),"signed_cases":winners}


def main():
    layers = [tally(i) for i in range(8)]
    totals = sum((Counter(z["counts"]) for z in layers),Counter())
    assert totals == dict(uses=230,panels=1132,exact_losses=38,exclusive_both_cuts=10,all_originals=8)
    assert [[k["birth"] for k in z["signed_cases"]] for z in layers] == [[],[],[],[],[61,62,67,69],[],[],[54,55,61,66]]
    print(json.dumps({"seal":SEAL,"total":totals,"layers":layers},indent=2))


if __name__ == "__main__":
    main()
