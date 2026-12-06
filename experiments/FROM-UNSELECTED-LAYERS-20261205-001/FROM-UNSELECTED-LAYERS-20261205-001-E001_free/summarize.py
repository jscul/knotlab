"""Count all reached prospective starts and locate the gate each observed reading reached."""
from collections import Counter
import gzip
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "artifacts" / HERE.parent.name / HERE.name


def record(kind, index, *, compressed=False):
    if compressed:
        with gzip.open(OUT/kind/f"group-{index}.json.gz", "rt") as f:
            return json.load(f)
    return json.loads((OUT/kind/f"group-{index}.json").read_bytes())


def short_attempt(group, row):
    return {"group":group, **{k:row[k] for k in ("birth","knot","payer","holder","slot","axes","words",
              "all_survive","raw_ancestral","raw_full","singles_absent","passes","first_failure")},
            "signed_originals":[[v["before_lost"],v["after_sibling_on_same_original"]] for v in row["original_supports"]],
            "cuts":{k:{"restores":v["restores"],"only_Q":v["only_Q"]} for k,v in row["cuts"].items()},
            "all_actual_payments":row["payments"]["passes"]}


def summarize():
    donors=json.loads((OUT/"donor-enrollment.json").read_bytes())["groups"]
    assert len(donors)==8
    summary={"lower_starts_registered":8,"lower_layers_enrolled":sum(d["disposition"]=="selected" for d in donors)}
    groups,attempts,post,totals=[],[],[],Counter()
    for d in donors:
        group=d["group"]
        if not (OUT/"stops"/f"group-{group}.json").exists():
            break
        stop=record("stops",group)
        counts=Counter()
        marks={k:v["birth"] for k,v in stop["marks"].items()}
        cuts={}
        if stop["stop"]!="lower_exhausted":
            src=record("sources",group,compressed=True)
            counts.update(src["counts"])
            for key in ("M","K","N"):
                assert (key in marks)==bool(src[key])
            cuts=src["first_Q_closures"]
            current=Counter()
            for phase, prerequisite in (("formation",None),("repeat","M"),("intermediate","K"),("transfer","N")):
                if prerequisite and prerequisite not in marks:
                    continue
                ledger=record(phase,group)
                assert len(ledger["new_accepted_events"]) == ledger["terminal_birth"]-ledger["phase_start_birth"]
                current[phase]=len(ledger["new_accepted_events"])
            assert sum(current.values())==stop["end"]
            counts.update({k+"_births_reached":v for k,v in current.items()})
            counts["refused_offers"]=len(ledger["refusals"])
            counts["repeated_offers"]=ledger["counts"]["repeat_offers"]
            assert counts["refused_offers"] + counts["repeated_offers"] + stop["end"] == stop["draws"]
            for item in src["N_attempts"]:
                attempts.append(short_attempt(group,item))
            for prefix in src["prefixes"]:
                if "K" in marks and prefix["birth"] > marks["K"]:
                    q=prefix["Q_signs_live"]
                    counts["all_old_words_still_return"]+=all(q[k] for k in ("omit_M_K","omit_D","omit_J"))
            if "N" in marks:
                target=record("targets",group,compressed=True)
                for kind,keys in target["by_holder_birth"].items():
                    counts.update({kind+"_"+k:v for k,v in keys.items()})
                for row in target["losses"]:
                    post.append({"group":group,**{k:row[k] for k in ("birth","knot","payer","holder","holder_birth","slot",
                                 "axes","words","all_survive","raw_local","raw_ancestral","raw_both","both_paid","primary","first_failed")}})
        counts.update({"accepted":stop["end"],"offers":stop["draws"]})
        totals.update(counts)
        groups.append({"group":group,"lower_knots":d["knot_count"],"lower_seed":d["lower_seed"],
                       "upper_seed":stop["stream_seed"],"marks":marks,"stop":stop["stop"],"conditional_coverage":dict(counts),
                       "first_Q_closures":cuts,"winner":stop["winner"]})
        if stop["winner"]:
            break
    assert groups and (len(groups)==8 or groups[-1]["winner"])
    summary.update(groups_reached=len(groups),formed={k:sum(k in g["marks"] for g in groups) for k in ("M","K","N")},
                   groups=groups,counts=dict(totals),N_exact_attempts=attempts,final_exact_attempts=post,winner=groups[-1]["winner"])
    return summary


if __name__=="__main__":
    print(json.dumps(summarize(),indent=2))
