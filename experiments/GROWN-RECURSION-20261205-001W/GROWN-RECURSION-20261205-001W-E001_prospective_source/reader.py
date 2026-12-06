"""Exact paid four-grown reading checks on the fixed b41 scientific source."""

from collections import Counter
from functools import cache
from fractions import Fraction
from pathlib import Path
from time import perf_counter

import physical


M = "GROWN-RECURSION-20261205-001M"
M_CODE = "9275c95c5332b90255f395e26fe80e6f66269961"
M_READER = Path("experiments",M,f"{M}-E001_continue","reading.py")
ROLES = ("physical","omit_41","omit_D","omit_J","fresh_true_41","fresh_null_41")
SIGNED_ROLES = ("omit_41","omit_D","omit_J")


@cache
def previous():
    return physical.load(M_CODE,M_READER,"w_signed_previous_reader")


prior = previous()
require = physical.require


def layout(stage, shifts=(), private=()):
    return {"roster":stage,"shifts":shifts,"private_bits":private}


def origin(case):
    b41 = physical.MARK
    base,births = case["base"],case["births"][:b41]
    stage = base+births
    j,lower = case["role"],case["lower"]
    li = lower["lower_index"]
    mi,ji = len(stage)-1,len(base)+physical.INTRO-1
    p,q = lower["matched_first_mark"]["private"]
    a,_ = lower["matched_first_mark"]["anchor"]
    g = physical.HOLDER
    J_payer = tuple(j["actual_J"]["held_pair"])
    cuts = {"physical":(),"omit_41":(mi,),"omit_D":(li,),"omit_J":(ji,),"fresh_true_41":(),"fresh_null_41":(mi,)}
    matched = lower["matched_first_mark"]
    require(digest(stage)==case["source"]["actual"]["stage_sha256"] and p==g+1 and q==p+1 and J_payer==(5,23)
            and stage[ji]==(5,23,32) and stage[mi]==(2,24,32) and stage[li]==physical.LOWER,
            "The paid source layouts do not bind the expected actual source, lower and introducing writes")
    require(j["registered_two_write_J"]["passes"] and matched["passes"] and lower["lower_actual_payments"]["passes"]
            and lower["lower_actual_payments"]["historical_substitutions"]==[],"The archived source changed its history of actual payers")
    private = ((p,a,1),(q,case["events"][b41-1]["third"],1))
    layouts = {"physical":layout(stage),"omit_41":layout(stage[:-1]),"omit_D":layout(stage[:li]+stage[li+1:]),
               "omit_J":layout(j["registered_two_write_J"]["stage"],((g,1),),((g,J_payer[0],1),)),
               "fresh_true_41":layout(matched["true_stage"],((p,2),),private),
               "fresh_null_41":layout(matched["neutral_stage"],((p,2),),private)}
    return {"base":base,"births":births,"stage":stage,"events":case["events"][:b41],"cuts":cuts,"layouts":layouts,
            "past_all_exact":True,"ancestry_payment_exception":None,"source41":case["source"],
            "exact_original_cohorts_at_41":lower["exact_original_cohorts"],"references":case["references"]}


def digest(value):
    return physical.digest(value)


class Observer(prior.Reader):
    """Reuse the four-slot signed and paid observer with the enrolled W layouts."""

    def __init__(self,source):
        self.origin = source
        self.start = self.age = physical.MARK
        self.stage,self.base,self.births = (physical.roster(source[field]) for field in ("stage","base","births"))
        self.events = list(source["events"])
        self.axes,self.words = physical.AXES,physical.WORDS
        self.routes = {role:{"axes":self.axes,"holder":physical.HOLDER if role=="omit_41" else None} for role in SIGNED_ROLES}
        self.alignment = {word:dict.fromkeys(SIGNED_ROLES,word) for word in self.words}
        self.neutral = {"fresh_null_41":"omit_41"}
        self.cuts = {role:tuple(indices) for role,indices in source["cuts"].items()}
        self.arms = prior.engine._arms(source["layouts"])
        self.roles = tuple(self.arms)
        self.basis = set(range(27))
        self.slots,self.grown_count,self.rung = (0,1,2,3),4,"W_four_grown_all_retirements"
        self.book = prior.sat.gate_book()
        self.born,self.steps,self.losses = {},[],[]
        self.decision = None
        self.first_paid_failure,self.first_lost_slot = None,{}
        require(self.stage==self.base+self.births and len(self.births)==len(self.events)==self.age
                and set(self.roles)==set(ROLES)==set(self.cuts) and self.cuts["omit_41"]==self.cuts["fresh_null_41"],
                "The W observer was given the wrong frozen chronological roles")
        self.initial = {role:self.book.check(arm.stage) for role,arm in self.arms.items()}
        require(all(row["passes"] for row in self.initial.values()),"A source41 whole-stage gate fails at enrollment")
        prior.sat.verify_maps(self.stage,self.cuts,self.arms,prior.engine.source.width(self.stage))

    def menu(self):
        menu = super().menu()
        held,newest,incident = physical.native().pair_context(self.stage)
        unit = Fraction(9,10*menu["width"])
        mass = Fraction()
        for row in menu["qualified"]:
            pair = tuple(row["payer"])
            p = Fraction(1,len(held)) if not incident else Fraction(1,2*len(held))
            if pair in incident:
                p += Fraction(1,2*len(incident))
            raw = p*unit
            row["newest_pair_raw_mass"] = [raw.numerator,raw.denominator]
            mass += raw
        return {**menu,"uniform_counterfactual_mass":menu["exact_raw_mass"],"exact_raw_mass":[mass.numerator,mass.denominator],
                "newest_real_upper":newest,"incident_held_pairs":len(incident),"pair_weighting":"newest_pair"}

    def observe(self,age,law,stage,*,offer):
        answer = super().observe(age,law,stage,offer=offer)
        step = self.steps[-1]
        for panel in step["panels"]:
            panel["retired_name"] = self.axes[panel["slot"]]
            panel["older_holder_retained"] = physical.HOLDER in panel["axes"]
        if answer:
            complete = [{k:row[k] for k in prior.MARK_FIELDS} for row in self.losses if row["birth"]==age and row["complete"]]
            self.decision = {**answer,"status":"provisional_complete","all_at_birth":complete,"raw_draw":offer["raw_draw"]}
        return self.decision

    def source_cohorts(self):
        labels = {"omit_41":"literal_first_mark_cut","omit_D":"lower_cut","omit_J":"introducing_cut",
                  "fresh_true_41":"matched_true","fresh_null_41":"matched_neutral"}
        prior_sets = self.origin["exact_original_cohorts_at_41"]
        raw = self.literal(self.stage)
        raw["fresh_true_41"],raw["fresh_null_41"] = self.stage,raw["omit_41"]
        results = {}
        for role,written in raw.items():
            width = prior.engine.source.width(self.stage)
            by_word = {word:prior.engine.original_models(written,self.axes,word,width) for word in self.words}
            competing = self.arms[role]
            for word,models in by_word.items():
                for model in models.values():
                    lifted = competing.lift(model)
                    require(prior.third.transfer.deep.law_holds(lifted,competing.stage),f"Paid lift failed on {role} source word")
            results[role] = {word:sorted(hex(u) for u in cohorts) for word,cohorts in by_word.items()}
            require(all(set(values)<=set(prior_sets[labels[role]][word]["originals"]) for word,values in results[role].items()),
                    f"A retained write reopened an original assignment for source word in {role}")
        return results


def replay_closed(case):
    """Consume only the ten already-issued b42–51 events and their exact pre-offer menus."""
    started = perf_counter()
    reader = Observer(origin(case))
    start_sets = reader.source_cohorts()
    known_menus = []
    for event in case["events"][physical.MARK:physical.START]:
        t = perf_counter()
        menu = reader.menu()
        require(not menu.get("permanent_zero"),"The paid source could not lawfully reach this archived birth")
        law = tuple(event["knot"])
        pair = tuple(event["held_pair"])
        predicted = any(tuple(row["knot"])==law and tuple(row["payer"])==pair for row in menu["qualified"])
        decision = reader.observe(event["birth"],law,reader.stage+(law,),offer=event)
        require(not predicted and decision is None and reader.first_paid_failure is None,
                "The closed archival extension contains a W mark or a failed comparison")
        known_menus.append({"at":menu["before_birth"],"qualified":menu["qualified_spellings"],"exact_raw_mass":menu["exact_raw_mass"],
                            "actual_raw_draw":event["raw_draw"],"seconds":perf_counter()-t})
    require(reader.stage==case["stage"] and reader.age==physical.START,"The scientific replay does not reach the physical cursor")
    tail_menu = reader.menu()
    end_sets = reader.source_cohorts()
    require(start_sets==end_sets and all(not row["blocked"] for row in tail_menu["source_signs_by_slot"].values()),
            "The closed W pilot disagrees with the independently maintained source opportunities at 51")
    receipt = {"references":case["references"],"source_sets_at_41":start_sets,"source_sets_at_51":end_sets,"known_menus":known_menus,
               "reading_replay":reader.receipts(),"pre_raw_109_menu":tail_menu,"new_draws":0,"seconds":perf_counter()-started}
    return reader,receipt
