"""Read every accepted use on the unchanged N continuation. No draws in this module."""
from collections import Counter
from copy import deepcopy
from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from subprocess import check_output


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
P = "GROWN-RECURSION-20261205-001"
SOURCE = Path("research")/(P+"T")/"calibration/science_source.py"
MSEAL = "9275c95c5332b90255f395e26fe80e6f66269961"
OLDER = (28,29,32,35)
CURRENT = (28,32,35,45)
ROLES = ("physical","omit_D","omit_J","omit_54","fresh_true_54","fresh_null_54",
         "omit_58","fresh_true_58","fresh_null_58")
CAP = 105


def load(name, path):
    spec = spec_from_file_location(name,path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@cache
def previous():
    rel = Path("experiments")/(P+"M")/(P+"M-E001_continue")/"reading.py"
    if (ROOT/rel).read_bytes() != check_output(["git","show",f"{MSEAL}:{rel.as_posix()}"],cwd=ROOT):
        raise ValueError("The inherited signed reader differs from its terminal source")
    return load("t_scientific_predecessor",ROOT/rel)


prior = previous()


class Observer(prior.Reader):
    def __init__(self, origin):
        self.origin = {**origin,"ancestry_payment_exception":None,"past_all_exact":True}
        self.start = self.age = 58
        self.stage,self.base,self.births = (prior.read.laws_of(origin[x]) for x in ("stage","base","births"))
        self.events = list(origin["events"])
        self.axes,self.words = CURRENT,("0000","1111")
        self.routes = {role:{"axes":axes,"holder":holder} for role,axes,holder in (
            ("omit_58",CURRENT,45),("omit_54",OLDER,28),("omit_D",OLDER,None),("omit_J",OLDER,None))}
        self.alignment = {s:{"omit_58":s,"omit_54":a,"omit_D":a,"omit_J":a}
                          for s,a in (("0000","0100"),("1111","1011"))}
        self.neutral = {"fresh_null_54":"omit_54","fresh_null_58":"omit_58"}
        self.cuts = {k:tuple(v) for k,v in origin["cuts"].items()}
        self.arms = prior.engine._arms(origin["layouts"])
        self.roles = tuple(self.arms)
        self.basis = set(range(27))
        self.slots = (0,1,2,3)
        self.grown_count,self.rung = 4,"four_grown_all_retirements"
        prior.require(self.stage==self.base+self.births and len(self.births)==len(self.events)==self.age
                      and len(self.base)==32 and self.births[7]==(12,24,28) and self.base[11]==(4,12,23)
                      and self.births[53]==(23,28,35) and self.births[55]==(35,36,45) and self.births[57]==(29,35,45)
                      and self.stage==self.arms["physical"].stage and set(self.roles)==set(ROLES)==set(self.cuts)
                      and all(self.cuts[a]==self.cuts[b] for a,b in self.neutral.items()),
                      "The sealed T source, identities, or matched chronology changed")
        self.book=prior.sat.gate_book()
        self.born,self.steps,self.losses={ },[],[]
        self.decision=None
        self.first_paid_failure,self.first_lost_slot=None,{}
        self.initial={role:self.book.check(arm.stage) for role,arm in self.arms.items()}
        prior.require(all(v["passes"] for v in self.initial.values()),"An enrolled source roster is unfaithful")
        prior.sat.verify_maps(self.stage,self.cuts,self.arms,prior.engine.source.width(self.stage))
        self.start_routes=self.signs(self.literal(self.stage))
        prior.require(all(not entry["blocked"] for entry in self.start_routes.values()),
                      "The retrospective T mark already has an impossible start slot")
        self.known_replayed=0

    def observe(self,birth,knot,full_stage_after,*,offer):
        prior.require(59<=birth<=CAP,"T's physical ceiling or start changed")
        super().observe(birth,knot,full_stage_after,offer=offer)
        step=self.steps[-1]
        for panel in step["panels"]:
            retained=set(panel["axes"])
            panel["retained_ancestral_holders"]=[name for name in (28,45) if name in retained]
            panel["withdrawn_name"]=self.axes[panel["slot"]]
        if self.decision:
            winners=[{k:row[k] for k in prior.MARK_FIELDS} for row in self.losses if row["birth"]==birth and row["complete"]]
            self.decision={**self.decision,"status":"primary","all_at_birth":winners,"raw_draw":offer["raw_draw"]}
        elif self.first_paid_failure or len(self.first_lost_slot)==4:
            self.decision={"status":"irreversible","birth":birth,"first_paid_failure":self.first_paid_failure,
                           "first_lost_slot":self.first_lost_slot,"stage_sha256":prior.sat.stamp(self.stage),
                           "raw_draw":offer["raw_draw"]}
        elif birth==CAP:
            self.decision={"status":"cap","birth":birth,"raw_draw":offer["raw_draw"],"stage_sha256":prior.sat.stamp(self.stage)}
        return self.decision

    def receipts(self):
        results=super().receipts()
        counts=Counter()
        uses=0
        for step in self.steps:
            if step["panels"]:uses+=1
            for panel in step["panels"]:
                counts[str(tuple(panel["retained_ancestral_holders"]))]+=1
        return {**results,"prior_origin_sha256":prior.sat.stamp(self.origin["stage"]),"source_status":self.start_routes,
                "accepted_since_58":self.age-58,"known_replayed":self.known_replayed,
                "actual_postmark_holder_uses":uses,"actual_panels_by_retained_source_holders":dict(counts),
                "complete_roles_at_stop":[{k:v[k] for k in prior.MARK_FIELDS} for v in self.losses if v["complete"]]}

    def __call__(self,birth,knot,full_stage_after,*,offer):
        return self.observe(birth,knot,full_stage_after,offer=offer)


def build_observer(fixed):
    """Check the sealed source and consume exactly archived 59/60 before physical.extend."""
    origin=load("t_scientific_origin",ROOT/SOURCE).origin()
    observer=Observer(origin)
    known=prior.read.laws_of(fixed["births"])
    events=fixed["events"]
    prior.require(len(known)==len(events)==60 and known[:58]==observer.births
                  and prior.read.laws_of(fixed["base"])==observer.base,"The fixed physical checkpoint differs from T's source")
    for i in (58,59):
        result=observer.observe(i+1,known[i],observer.stage+(known[i],),offer=events[i])
        prior.require(result is None,"The sealed data already stopped inside the known two writes")
        observer.known_replayed+=1
    prior.require(observer.stage==prior.read.laws_of(fixed["stage"]),"Restored state is not the closed N birth 60")
    return observer
