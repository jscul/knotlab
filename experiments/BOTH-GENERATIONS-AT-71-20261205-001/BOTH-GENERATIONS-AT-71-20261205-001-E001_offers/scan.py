"""Walk the sealed distinct-payer list at one fixed growth stage."""
from contextlib import ExitStack
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import argparse
import json
import sys
from time import perf_counter

FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
TICKET = FAMILY.parent.name
RECORD = ROOT / "research" / TICKET
OUT = ROOT / "artifacts" / TICKET / FAMILY.name
PLAN = "de089fc481d37cb1bce73bbfde73087eedba8cf2"
ORDER = "76ba1e3b756ef0d72cd2ad1a401a1b19d1c3db8c"
PARENT = "REQUEST-AND-FURTHER-USE-20261205-001"
PREVIOUS = ROOT / "experiments" / PARENT / (PARENT + "-E001_two_tests")
sys.path.insert(0, str(FAMILY))


def load(name, path):
    spec = spec_from_file_location(name, path)
    value = module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


earlier = load("both_growth_further", PREVIOUS / "further.py")
read = earlier.read
offers = load("both_growth_offers", FAMILY / "offers.py")
native = load("both_growth_canonical", ROOT / "research/DIRECT-DEEP-REUSE-20261205-001/native_readings.py")
AXES = tuple(earlier.R[:slot] + (46,) + earlier.R[slot+1:] for slot in range(4))


def short_cuts(cuts):
    return {name: {"restores":cut["restores"], "only_R":cut["only_R"], "only_Q":cut["only_Q"]}
            for name,cut in cuts.items()}


def read_target(pre, post, donor, slot, axes, before, after):
    prior, current = read.table_mask(before), read.table_mask(after)
    assert current & ~prior == 0
    words = read.listed(prior ^ current)
    exact = prior == 65535 and len(words) == 2 and words[0].translate(read.FLIP) == words[1]
    row = {"slot":slot,"axes":axes, "before_mask":prior,"after_mask":current,"words":words,"exact":exact}
    if not exact:
        return row
    canonical = native.verified(tuple(read.listed(current)),slot)
    assert canonical["is_knot"]
    row["canonical"] = canonical
    cohorts = [earlier.siblings(pre, post, axes, w, slot) for w in words]
    cuts = {name: earlier.tables(roster, axes, words) for name,roster in earlier.split(post, donor).items()}
    both_singles_exclude = all(cuts[name]["raw"]["signed"] == [None,None] for name in ("M","K"))
    distinct = all(cuts[name]["only_R"] and cuts[name]["only_Q"] for name in ("MK","D","J"))
    row.update(cohorts=cohorts, original_survival=all(cohort["passes"] for cohort in cohorts),
               cuts=cuts, cut_summary=short_cuts(cuts), immediate=cuts["omit_51"]["only_R"],
               singles_exclude=both_singles_exclude, older=both_singles_exclude and distinct)
    row["both_raw"] = row["original_survival"] and row["immediate"] and row["older"]
    return row


class Reads:
    def __init__(self, origin):
        self.donor, self.stage = origin["donor"], origin["stage"]
        self.width = earlier.mask_of(self.stage)
        with ExitStack() as stack:
            pre = read.Projection(stack, self.stage, self.width)
            self.before = [pre.table(axes) for axes in AXES]

    def apply(self, law):
        post = self.stage + (law,)
        rows = []
        with ExitStack() as stack:
            q = read.Projection(stack, post, self.width)
            for slot,axes in enumerate(AXES):
                before = self.before[slot]
                after = q.table(axes, prior=before, new_mask=read.law_mask(law))
                rows.append(read_target(self.stage,post,self.donor,slot,axes,before,after))
        return rows


def fixed_originals_for_winner(stage, axes, words, donor):
    return {name:earlier.returning_inputs(roster, axes, words)
            for name,roster in earlier.split(stage,donor).items() if name in ("omit_51","MK","D","J")}


def run(code):
    start = perf_counter()
    earlier.check_seal(PLAN,(RECORD/"preregistration.md", FAMILY/"contract.json"))
    earlier.check_seal(ORDER,(RECORD/"offer_register/register.json",FAMILY/"offers.py"))
    earlier.check_seal(code,(FAMILY/"scan.py",FAMILY/"controls.py",FAMILY/"job.py"))
    funding = load("both_growth_payment", FAMILY/"controls.py")
    origin = offers.origin()
    menu = offers.offers(origin["stage"])
    register = json.loads((RECORD/"offer_register/register.json").read_bytes())
    assert register["offers"] == json.loads(json.dumps(menu))
    assert len(menu) == 280 and len({o["knot"] for o in menu}) == 261
    fixed, inputs = funding.Controls(origin), Reads(origin)
    assert tuple(fixed.stage) == origin["stage"]
    prior_receipt = fixed.prefix_receipt()
    frozen_prefix = RECORD / "paid/prefix.json.gz"
    earlier.check_seal(code, (frozen_prefix,))
    archived_prefix = earlier.archived(frozen_prefix)
    prefix = {"physical_stage_sha256":prior_receipt["physical_stage_sha256"], "coverage":prior_receipt["coverage"],
              "rosters":{name:case["stage_sha256"] for name,case in prior_receipt["rosters"].items()}}
    assert all(archived_prefix["rosters"][name]["stage_sha256"] == digest for name,digest in prefix["rosters"].items())
    rows, logicals, seen, paid = [], [], {}, []
    winner = None
    for proposal in menu:
        law, rank = proposal["knot"], proposal["rank"]
        g = fixed.gate(proposal)
        physical = bool(g["arms"]["physical"]["passes"])
        if law not in seen:
            seen[law] = len(logicals)
            panels = inputs.apply(law) if physical else []
            logicals.append({"knot":law,"first_rank":rank,"physical":physical,"panels":panels})
        logical = logicals[seen[law]]
        assert logical["physical"] == physical
        accepted = []
        checked = []
        if physical:
            for panel in logical["panels"]:
                if not (panel["exact"] and panel["original_survival"] and (panel["immediate"] or panel["older"])):
                    continue
                detail = fixed.score(proposal, {"slot":panel["slot"],"axes":panel["axes"],"words":panel["words"]}, gates=g)
                coverage = bool(detail["paid_coverage"])
                paid_both = bool(detail["paid_both"])
                assert coverage == bool(g["passes"])
                assert detail["raw_local"] == panel["immediate"] and detail["raw_ancestral"] == panel["older"]
                checked.append({"slot":panel["slot"], "detail_index":len(paid), "paid_coverage":coverage,
                                "paid_both":paid_both})
                paid.append({"rank":rank,"slot":panel["slot"],"detail":detail})
                if panel["both_raw"] and coverage and paid_both:
                    accepted.append(panel)
        rows.append({"rank":rank, "knot":law, "payer":proposal["payer"],"third":proposal["third"],
                     "logical_index":seen[law],"gates":g,"paid_readings":checked,
                     "winning_slots":[v["slot"] for v in accepted]})
        if accepted:
            panel = min(accepted,key=lambda v:(v["slot"],v["words"][0]))
            winner = {"rank":rank,"knot":law,"payer":proposal["payer"],"slot":panel["slot"],
                      "axes":panel["axes"],"words":panel["words"]}
            winner["restoring_inputs"] = fixed_originals_for_winner(origin["stage"]+(law,),panel["axes"],panel["words"],origin["donor"])
            winner["gate_evidence"] = fixed.gate(proposal, include_certificates=True)
            break
    assert winner or len(rows) == len(menu)
    out = {"plan":PLAN,"order_seal":ORDER,"code_seal":code, "prefix":prefix,
           "total_labels":len(menu),"bound":len(rows),"distinct_laws":len(logicals),
           "winner":winner,"rows":rows,"logicals":logicals,"paid_details":paid,
           "candidate_seconds":round(perf_counter()-start,4)}
    earlier.write_compressed(OUT/"scan.json.gz",out)
    return {"bound":len(rows),"distinct_laws":len(logicals),"winner":winner and {k:v for k,v in winner.items() if k not in ("restoring_inputs","gate_evidence")},
            "physical_labels":sum(row["gates"]["arms"]["physical"]["passes"] for row in rows),
            "seconds":out["candidate_seconds"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--code",required=True)
    print(json.dumps(run(parser.parse_args().code)))
