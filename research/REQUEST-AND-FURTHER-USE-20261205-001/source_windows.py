"""Measure which of the four earlier omissions still allow a forbidden R word on the saved suffixes."""
from contextlib import ExitStack
from itertools import combinations
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STUDY = HERE.name
FAMILY = ROOT / "experiments" / STUDY / (STUDY + "-E001_two_tests")
sys.path.insert(0, str(FAMILY))
import further

SEALED = "1bf063ebf602413cba3251bb4f72175bc6d577b6"
CUTS = ("omit_51", "MK", "D", "J")


def source_words(stage, donor):
    stages = further.split(stage, donor)
    result = {}
    for name in CUTS:
        roster = stages[name]
        with ExitStack() as stack:
            query = further.read.Projection(stack, roster, further.mask_of(stage))
            result[name] = [query.read(further.R, w) is not None for w in further.R_LOST]
    return result


def run():
    origin = further.branches.origin()
    start = source_words(origin["stage"], origin["donor"])
    assert all(v == [True, True] for v in start.values())
    summary = []
    early_offers = None
    for i in range(8):
        physical = further.OUT / "physical" / f"group-{i}.json"
        data = further.OUT / "readings" / f"group-{i}.json.gz"
        further.check_seal(SEALED, (physical,data))
        tape, read = further.archived(physical), further.archived(data)
        pre, stage = start, origin["stage"]
        tested, direct = 0, 0
        first = dict.fromkeys(CUTS)
        for event, ledger in zip(tape["accepted_events"], read["prefix"], strict=True):
            age = event["absolute_birth"]
            law = tuple(event["knot"])
            stage += (law,)
            if i == 2 and age == 71:
                width = further.mask_of(stage).bit_length()
                existing = {pair for written in stage for pair in combinations(written, 2)}
                offers = {(pair, tuple(sorted((*pair, third)))) for pair in existing for third in range(width)
                          if third not in pair and (46 in pair or third == 46)}
                offers = {(pair, knot) for pair, knot in offers if knot not in stage}
                early_offers = {"birth": age, "width": width, "held_pairs": len(existing),
                                "distinct_old_knots_with_46": len({knot for _,knot in offers}),
                                "payer_labeled_old_offers_with_46": len(offers)}
            now = source_words(stage, origin["donor"])
            for name in CUTS:
                assert now[name][0] == now[name][1] and (not now[name][0] or pre[name][0])
                if now[name][0] != pre[name][0]:
                    assert first[name] is None
                    first[name] = {"birth":age, "law":law}
            if all(v[0] for v in now.values()):
                tested += 1
                direct += ledger["counts"]["direct"]
            pre = now
        summary.append({"group":i,"first_loss_of_R_in_each_cut":first, "births_with_all_four_cuts_open_after":tested,
                        "direct_panels_with_all_four_cuts_open_after":direct})
    return {"seal":SEALED, "initial":start, "groups":summary, "unscored_offers_at_71":early_offers,
            "births_with_all_four_open":sum(v["births_with_all_four_cuts_open_after"] for v in summary),
            "direct_panels_with_all_four_open":sum(v["direct_panels_with_all_four_cuts_open_after"] for v in summary)}


if __name__ == "__main__":
    out = run()
    path = HERE / "source_windows.json"
    if path.exists():
        assert json.loads(path.read_text()) == json.loads(json.dumps(out))
    else:
        with path.open("x") as f:
            json.dump(out, f, indent=2)
            f.write("\n")
    print(out["births_with_all_four_open"], out["direct_panels_with_all_four_open"])
    for row in out["groups"]:
        print(row["group"], [(name, (v or {}).get("birth")) for name,v in row["first_loss_of_R_in_each_cut"].items()])
