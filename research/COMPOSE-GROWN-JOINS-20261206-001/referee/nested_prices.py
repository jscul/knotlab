"""Replay the producer's stated nested compensating payments on the three fixed top cases."""

import gzip
from hashlib import sha256
import json
from pathlib import Path

from paid_checks import equal_public_words
from replay import base_input, laws, replay


HERE = Path(__file__).resolve().parent
ARTIFACT = (HERE.parents[2] / "artifacts/COMPOSE-GROWN-JOINS-20261206-001B"
            / "COMPOSE-GROWN-JOINS-20261206-001B-E001_composed_join/composition.json.gz")
CASES = {"overlap_six":"top_six", "overlap_seven":"top_seven", "prepaid_next_size":"top_ten"}


def initial_payment(anchor, first):
    return ((anchor, first, True), ((anchor[0], first), first + 1, True))


def mapped(events, pivot):
    move = lambda v: v + 2 if v >= pivot else v
    return tuple((tuple(sorted(map(move, pair))), move(third), fresh) for pair, third, fresh in events)


def replay_price(steps, axes, key, source, recorded, base):
    kind, rank = key.split("_")
    index = int(rank) if kind == "lower" else int(rank)-1
    if kind == "lower":
        original_prefix = base[:index]+base[index+1:]
        remainder = steps
        donor = tuple(source["restoring_payer"])
        offered, = set(base[index])-set(donor)
        physical_omission = original_prefix+laws(steps[:-1])
    else:
        original_prefix = base+laws(steps[:index])
        remainder = steps[index+1:]
        donor, offered, fresh = steps[index]
        assert not fresh
        physical_omission = base+laws(steps[:index]+steps[index+1:-1])
    private = max(set().union(*original_prefix))+1
    anchor = tuple(source["preparation"]["anchor"])
    future = mapped(remainder, private)
    # All measured names in these three top cases are original.
    assert all(v < private for v in axes)
    intact = base+laws(steps[:-1])
    receipt = {}
    for earlier, old_pair in [("true", donor), ("neutral", (private,private+1))]:
        prefix_events = initial_payment(anchor, private)+((old_pair,offered,False),)+future[:-1]
        replay(original_prefix, prefix_events)
        prefix = original_prefix+laws(prefix_events)
        entry = recorded[key+"_"+earlier]
        next_anchor = tuple(entry["preparation"]["anchor"])
        next_private = max(set().union(*prefix))+1
        outer_true = initial_payment(next_anchor,next_private)+(future[-1],)
        outer_fresh = initial_payment(next_anchor,next_private)+(((next_private,next_private+1),future[-1][1],False),)
        checked = [replay(prefix,arm) for arm in [outer_true,outer_fresh]]
        real, neutral = (prefix+laws(arm) for arm in [outer_true,outer_fresh])
        for label, formed in [("true",real),("neutral",neutral)]:
            assert set(formed)=={tuple(k) for k in entry["arms"][label]["stage"]}
        literal = intact if earlier=="true" else physical_omission
        tables = equal_public_words(real,neutral,literal+laws(steps[-1:]),literal,axes,axes)
        receipt[earlier] = {"earlier_anchor":anchor,"top_anchor":next_anchor,"restoring_payer":donor,
                            "top_true_and_neutral":checked,"direct_projection":tables}
    return receipt


def run():
    raw = ARTIFACT.read_bytes()
    official = json.loads(gzip.decompress(raw))
    base = base_input()
    results = {}
    for name, filename in CASES.items():
        reference = json.loads((HERE/(filename+".json")).read_text())
        official_case = official[name]["witness"]
        steps = tuple((tuple(s["held_pair"]),s["third"],s["fresh"]) for s in official_case["events"])
        reference_steps = reference.get("all_nine_offers") or reference["all_ten_offers"]
        assert all((list(pair),third,stat)==tuple(row) for (pair,third,stat),row in zip(steps,reference_steps,strict=True))
        axes = tuple(reference["six_or_seven_measured_names"])
        early = official_case["matched_histories"]["earlier_matched"]
        outer = official_case["nested_top"]
        assert len(early)==6 and len(outer)==12
        results[name] = {key:replay_price(steps,axes,key,entry,outer,base) for key,entry in early.items()}
    return {"source_sha256":sha256(raw).hexdigest(),"source":str(ARTIFACT.relative_to(HERE.parents[2])),
            "top_histories":results,"nested_true_and_fresh_terminals_checked":72}


if __name__=="__main__":
    print(json.dumps(run(),separators=(",",":")))
