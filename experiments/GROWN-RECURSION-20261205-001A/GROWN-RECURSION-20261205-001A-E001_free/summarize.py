"""Summarize the decision clock, separating raw offers, writes and projected readings."""
from collections import Counter
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "artifacts" / HERE.parent.name / HERE.name


def read(path):
    data = path.read_bytes()
    return json.loads(gzip.decompress(data) if path.suffix == ".gz" else data)


def summarize():
    all_counts, all_signed = Counter(), Counter()
    histories, candidates = [], []
    winner = None
    for stream in range(8):
        folder = OUT / "streams" / f"stream-{stream}"
        tape, study, stop = (read(folder / path) for path in ("physical.json", "readings.json.gz", "stop.json"))
        end = stop["end"]
        assert stop["seed"] == tape["seed"] == 202612053391000 + stream
        assert stop["stream"] == tape["group"] == stream
        assert (study["start"], stop["start"], tape["birth_offset"]) == (99,99,99)
        assert study["end"] == tape["terminal_absolute_birth"] == end
        assert study["decision"] == stop["winner"] == tape["decision"]
        assert len(tape["births"]) == len(study["prefixes"]) == end - 99
        counts = Counter(study["tally"])
        raw = Counter(row[5] for row in tape["raw"])
        assert set(raw) <= {"accepted","rejected","repeat"} and raw["accepted"] == end-99
        names = {v for k in tape["births"] for v in k if v >= 60}
        counts.update(new_offers=len(tape["raw"]), accepted=raw["accepted"], rejected=raw["rejected"],
                      repeated_offers=raw["repeat"], streams=1, new_distinctions=len(names))
        direct = 0
        for event, prefix, paid in zip(tape["accepted_events"], study["prefixes"], study["retained_steps"], strict=True):
            assert event["birth"] == prefix["birth"] == paid["birth"]
            assert event["knot"] == prefix["knot"] == paid["knot"]
            assert event["held_pair"] == prefix["payer"] == paid["payer"] and len(paid["arms"]) == 17
            assert len(prefix["panels"]) == len(prefix["eligible_holders"])
            direct += len(prefix["panels"])
        assert direct == counts["panels"] and len(study["losses"]) == counts["exact"]
        births_with_loss = {loss["birth"] for loss in study["losses"]}
        counts.update(births_with_exact_loss=len(births_with_loss))
        for loss in study["losses"]:
            keep = ("birth","knot","payer","holder","holder_birth","slot","axes","words","gates","primary")
            candidates.append({"stream":stream,**{k:loss[k] for k in keep}})
        all_counts.update(counts)
        all_signed.update(study["signed_tally"])
        histories.append({"stream":stream,"seed":stop["seed"],"end":end,"stop":stop["stop"],"counts":dict(counts),
                          "first_unpaid":{k:v["birth"] for k,v in study["first_failures"].items() if v},
                          "held_source_first_closed":study["source_word_with_grown_first_closed"],
                          "source_first_closed":study.get("source_word_first_closed",{}), "winner":stop["winner"]})
        if stop["winner"]:
            winner={"stream":stream,**stop["winner"]}
            break
        assert end == 146
    return {"shared_originals":27, "shared_lower_knots":34, "recorded_upper_births":97,
            "inherited_raw_offers":340, "selected_legal_births":[65,99], "streams_reached":len(histories),
            "counts":dict(all_counts),"signed_counts":dict(all_signed),"streams":histories,
            "winner":winner,"candidates":candidates}


if __name__=="__main__":
    print(json.dumps(summarize(),indent=2))
