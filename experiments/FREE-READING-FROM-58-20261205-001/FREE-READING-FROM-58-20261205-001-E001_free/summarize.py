"""Count the physical units and the signed readings separately on the stopped streams."""
from collections import Counter
import gzip
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "artifacts" / HERE.parent.name / HERE.name


def read(path):
    data = gzip.open(path).read() if path.suffix == ".gz" else path.read_bytes()
    return json.loads(data)


def summarize():
    histories, candidates = [], []
    totals = Counter()
    winner = None
    for index in range(8):
        folder = OUT / "streams" / f"stream-{index}"
        stop = read(folder / "stop.json")
        tape = read(folder / "physical.json")
        study = read(folder / "readings.json.gz")
        seed, end = 202612052387000 + index, stop["end"]
        assert tape["seed"] == stop["seed"] == seed and index == stop["stream"] == tape["group"]
        assert study["start"] == stop["start"] == 58 and study["end"] == end == tape["terminal_absolute_birth"]
        assert len(tape["births"]) == end - 58 == len(study["retained_steps"]) == len(study["prefixes"])
        assert study["decision"] == tape["decision"] == stop["winner"]
        count = Counter(study["tally"])
        dispositions = Counter(row[5] for row in tape["raw"])
        assert set(dispositions) <= {"accepted", "rejected", "repeat"} and dispositions["accepted"] == end - 58
        count.update(new_offers=len(tape["raw"]), accepted=end-58, rejected=dispositions["rejected"],
                     repeated_offers=dispositions["repeat"], streams=1)
        introduced = {v for law in tape["births"] for v in law if v >= 45}
        count.update(new_distinctions=len(introduced))
        loss_births = set()
        for actual, prefix, steps in zip(tape["accepted_events"], study["prefixes"], study["retained_steps"], strict=True):
            assert actual["birth"] == prefix["birth"] == steps["birth"]
            assert actual["knot"] == prefix["knot"] == steps["knot"]
            assert actual["held_pair"] == prefix["payer"] == steps["payer"]
            assert len(prefix["panels"]) == len(prefix["eligible_holders"]) * 3
        assert len(study["losses"]) == count["exact"]
        for loss in study["losses"]:
            signs = {}
            for word, detail in loss["signed"].items():
                siblings = detail["intact_siblings"]
                signs[word] = {"intact_siblings": {k:v for k,v in siblings.items() if k not in ("rows","originals") and isinstance(v,(bool,int,str))},
                               "returning_counts": {k:len(v) for k,v in detail["original_restorations"].items()},
                               "immediate_fixed_originals": detail["restored_works_intact"]["counts"]}
            candidates.append({"stream": index, **{k:loss[k] for k in
                               ("birth","holder","holder_birth","slot","axes","words","knot","payer","gates","primary")},
                               "signed": signs})
            loss_births.add(loss["birth"])
        count.update(births_with_exact_loss=len(loss_births))
        histories.append({"stream":index,"seed":seed,"end":end,"stop":stop["stop"],"counts":dict(count),
                          "source_closures":study["source_word_first_closed"],"first_unpaid":{k:v["birth"] for k,v in study["first_failures"].items() if v},
                          "winner":stop["winner"]})
        totals.update(count)
        if stop["winner"]:
            winner = {"stream":index, **stop["winner"]}
            break
        assert end == 105
    return {"shared_originals":27,"shared_lower_knots":34,"shared_upper_births":58,"shared_upper_offers":184,
            "streams_reached":len(histories),"winner":winner,"counts":dict(totals),"streams":histories,"candidates":candidates}


if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2))
