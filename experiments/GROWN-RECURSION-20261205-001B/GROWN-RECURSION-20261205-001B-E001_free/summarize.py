"""Check the ordered experiment and count real offers at each distinct prebirth stage."""
from collections import Counter
from fractions import Fraction
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2] / "artifacts" / HERE.parent.name / HERE.name


def load(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def summarize():
    rows, available = [], []
    total = Counter()
    opportunity_mass = {1:Fraction(), 2:Fraction()}
    union = {1:set(), 2:set()}
    for index in range(8):
        path = OUT / "streams" / f"stream-{index}"
        stop, menu, tape, first = [load(path / name) for name in ("stop.json","pre_offer_menus.json.gz","physical.json","first_readings.json.gz")]
        assert stop["menu_disagreements"] == len(menu["disagreements"]) == 0
        assert stop["seed"] == tape["seed"] == 202612053392000 + index
        assert stop["stream"] == index and stop["start"] == 58 and stop["end"] == 58 + stop["new_births"]
        assert len(menu["menus"]) == stop["new_births"]
        assert len(menu["raw_to_menu"]) == len(tape["raw"]) == stop["new_offers"]
        assert menu["raw_sha256"] == tape["raw_sha256"]
        secondary = stop["second_primary"]
        assert secondary == stop["winner"]
        counts = Counter(streams=1, first_marks=int(bool(stop["first_primary"])), second_marks=int(bool(secondary)),
                         new_offers=stop["new_offers"], births=stop["new_births"])
        counts.update(row[5] for row in tape["raw"])
        for k in ("panels","changed","exact"):
            counts["first_"+k] = first["tally"].get(k,0)
        if (path/"second_readings.json.gz").exists():
            second = load(path/"second_readings.json.gz")
            for k in ("panels","changed","exact"):
                counts["second_"+k] = second["tally"].get(k,0)
        # All raw offers, including repeats/refusals, use the menu formed before that offer.
        attached=Counter(row["menu_serial"] for row in menu["raw_to_menu"])
        assert sum(attached.values()) == len(tape["raw"]) and len(attached)==len(menu["menus"])
        for entry in menu["menus"]:
            phase, serial, m = entry["phase"],entry["serial"],entry["menu"]
            union[phase].add(m["pre_stage_sha256"])
            prefix=f"phase{phase}_"
            counts[prefix+"stages"]+=1
            counts[prefix+"raw_offers"]+=attached[serial]
            counts[prefix+"structural_knots"]+=len(m["structural_candidates"])
            counts[prefix+"signed_knots"]+=len(m["pure_signed"])
            counts[prefix+"funded_spellings"]+=len(m["qualified"])
            mass=Fraction(*m["exact_raw_mass"])
            assert bool(mass)==bool(m["qualified"])
            if mass:
                exposure=attached[serial]
                counts[prefix+"available_stages"]+=1
                counts[prefix+"raw_offers_while_available"]+=exposure
                opportunity_mass[phase]+=mass*exposure
                available.append({"stream":index,"birth":entry["before_birth"],
                                  "serial":serial,"prestage":m["pre_stage_sha256"],"phase":phase,"offers":exposure,"mass":m["exact_raw_mass"],
                                  "choices":[{"knot":o["knot"],"payer":o["payer"],"third":o["third"]} for o in m["qualified"]]})
        for phase,numbers in menu["counts"].items():
            counts[f"phase{phase}_qualifying_draws"]=numbers.get("qualified_raw_offers",0)
        rows.append({k:stop[k] for k in ("stream","seed","start","end","stop","first_primary","preparation_status","second_primary")} | {"counts":dict(counts)})
        total.update(counts)
        if stop["winner"]:
            break
    for phase in (1,2):
        total[f"phase{phase}_distinct_stages"]=len(union[phase])
    return {"counts":dict(total),"streams":rows,"available":available,
            "sum_of_conditional_offer_masses_over_reached_draws":{str(k):[v.numerator,v.denominator] for k,v in opportunity_mass.items()},
            "winner":rows[-1]["second_primary"],"shared_lower_knots":34,"shared_originals":27,"archived_observed_births":58,"archived_raw_offers":184}


if __name__=="__main__":
    print(json.dumps(summarize(),indent=2))
