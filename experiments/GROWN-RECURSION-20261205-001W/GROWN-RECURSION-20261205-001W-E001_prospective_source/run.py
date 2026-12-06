"""Run the declared unchanged W continuation or its closed calibration."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import resource
from subprocess import check_output
from time import perf_counter

import physical
import reader


HERE,ROOT = physical.HERE,physical.ROOT
TICKET = HERE.parent.name
DESIGN = "21c7a9b668b1e25a30b6f9dea99c071377864123"
OUT = ROOT / "artifacts" / TICKET / HERE.name
CALIBRATION = ROOT / "research" / TICKET / "calibration"


def write(path,data):
    path.parent.mkdir(exist_ok=True,parents=True)
    document = (json.dumps(data,separators=(",", ":"),allow_nan=False)+"\n").encode()
    blob = gzip.compress(document,mtime=0) if path.suffix==".gz" else document
    with path.open("xb") as output:
        output.write(blob)
    return {"path":path.relative_to(ROOT).as_posix(),"sha256":sha256(blob).hexdigest()}


def authorize(design,code,case):
    require = physical.require
    require(design==DESIGN and code,"W new draws need the frozen design and released producer code")
    for left,right in ((physical.Q_SCIENCE,design),(physical.S_SCIENCE,design),(design,code)):
        check_output(["git","merge-base","--is-ancestor",left,right],cwd=ROOT)
    rel = HERE.relative_to(ROOT)
    paths = (Path("research",TICKET,"preregistration.md"),rel/"contract.json")
    bindings = {}
    for path in paths:
        original,ref = physical.sealed(design,path)
        require(original==(ROOT/path).read_bytes()==physical.sealed(code,path)[0],f"The frozen W design differs at {path}")
        bindings[path.name] = ref
    for name in ("physical.py","reader.py","run.py"):
        archived,ref = physical.sealed(code,rel/name)
        require((HERE/name).read_bytes()==archived,f"W producer source differs from its release at {name}")
        bindings[name] = ref
    contract,_ = physical.read(design,rel/"contract.json")
    require(contract["status"]=="Frozen" and contract["input_revision"]==physical.S_SCIENCE,"The W contract does not admit this source")
    for path,stamped in contract["input_sha256"].items():
        contents,_ = physical.sealed(design,Path(path))
        require(sha256(contents).hexdigest()==stamped,f"An admitted W predecessor differs at {path}")
    return {"design":design,"code":code,"registered_files":bindings,"dependencies":case["references"],
            "known_absolute_end":physical.START,"known_raw_end":physical.RAW}


def spelling(knot,pair,third):
    return tuple(knot),tuple(pair),third


class Window:
    """Attach each frozen menu to every offer during its unchanged physical stage."""

    def __init__(self,observer,first_menu,*,cap=physical.CAP):
        self.observer,self.start,self.cap = observer,observer.age,cap
        self.menus,self.keys = {},{}
        self.undrawn_terminal_menu,self.stop = None,None
        self.add_menu(first_menu)

    def add_menu(self,menu):
        birth = self.observer.age+1
        require = physical.require
        require(menu["before_birth"]==self.observer.age and menu["next_birth"]==birth
                and menu["pre_stage_sha256"]==physical.digest(self.observer.stage) and birth not in self.menus,
                "The recorded W menu has a different physical stage")
        if menu.get("permanent_zero"):
            require(not menu["qualified"] and menu["exact_raw_mass"]==[0,1],"Permanent zero has a legal next offer")
            self.undrawn_terminal_menu = menu
            self.stop = {"status":"irreversible","birth":self.observer.age,"reason":menu["permanent_zero"],
                         "stage_sha256":menu["pre_stage_sha256"]}
            return
        require(birth<=self.cap,"A next-offer menu was issued beyond the registered endpoint")
        keys = {spelling(row["knot"],row["payer"],row["third"]):row for row in menu["qualified"]}
        require(len(keys)==len(menu["qualified"])==menu["qualified_spellings"],"A qualified spelling was counted twice")
        self.menus[birth] = {"serial":len(self.menus)+1,"before_birth":self.observer.age,"next_birth":birth,
                             "menu_sha256":physical.digest(menu),"menu":menu}
        self.keys[birth] = keys

    def observe(self,age,law,stage,*,offer):
        require = physical.require
        require(self.stop is None and age in self.menus,"An accepted write arrived without an active W menu")
        entry = self.menus[age]
        require(entry["menu_sha256"]==physical.digest(entry["menu"]),"A pre-offer menu changed after the offer")
        key = spelling(law,offer["held_pair"],offer["third"])
        prediction = self.keys[age].get(key)
        actual = self.observer.observe(age,law,stage,offer=offer)
        entry["accepted"] = {"raw_draw":offer["raw_draw"],"actual_spelling":key,"in_menu":bool(prediction),"actual_mark":actual}
        if bool(prediction)!=bool(actual) or (actual and not any(
            tuple(row["axes"])==tuple(actual["axes"]) and row["holder"]==actual["holder"] and row["slot"]==actual["slot"]
            and tuple(row["words"])==tuple(actual["words"]) for row in prediction["panels"]
        )):
            self.stop = {"status":"menu_reader_disagreement","birth":age,"actual_mark":actual,"menu_candidate":prediction,
                         "stage_sha256":physical.digest(stage)}
        elif actual:
            self.stop = actual
        elif age==self.cap:
            self.stop = {"status":"cap","birth":age,"stage_sha256":physical.digest(stage),"raw_draw":offer["raw_draw"]}
        else:
            self.add_menu(self.observer.menu())
        return self.stop

    def receipt(self,rows):
        require = physical.require
        totals,links = Counter(),[]
        stage_mass,raw_mass = Fraction(),Fraction()
        for birth,record in self.menus.items():
            require("accepted" in record,f"A recorded W prebirth menu lacks its accepted boundary at {birth}")
            stage_mass += Fraction(*record["menu"]["exact_raw_mass"])
            totals.update(stages=1,stages_with_options=bool(self.keys[birth]))
        for draw,birth,pair,third,knot,verdict,_ in rows:
            entry = self.menus[birth]
            qualify = spelling(knot,pair,third) in self.keys[birth]
            require(not qualify or verdict=="accepted","A published exact W menu disagrees with the physical gate")
            raw_mass += Fraction(*entry["menu"]["exact_raw_mass"])
            links.append({"raw_draw":draw,"menu_serial":entry["serial"],"birth":birth,"qualified":qualify})
            totals.update(raw_offers=1,offers_at_option=bool(self.keys[birth]),qualified_offers=qualify,accepts=verdict=="accepted")
        require(totals["accepts"]==totals["stages"]==self.observer.age-self.start,"W raw and accepted exposure clocks differ")
        totals["mass_over_stages"] = [stage_mass.numerator,stage_mass.denominator]
        totals["mass_over_raw_offers"] = [raw_mass.numerator,raw_mass.denominator]
        for key in ("stages","stages_with_options","raw_offers","offers_at_option","qualified_offers","accepts"):
            totals[key] += 0
        return {"initial_age":self.start,"end_age":self.observer.age,"menus":list(self.menus.values()),
                "raw_to_menu":links,"totals":dict(totals),"undrawn_terminal_menu":self.undrawn_terminal_menu,"stop":self.stop}


def calibrate():
    physical.budget()
    case = physical.fixed()
    native = physical.calibrate()
    _,scientific = reader.replay_closed(case)
    audit = reader.Observer(reader.origin(case))
    closed = Window(audit,audit.menu(),cap=physical.START)
    for event in case["events"][physical.MARK:physical.START]:
        law = tuple(event["knot"])
        closed.observe(event["birth"],law,audit.stage+(law,),offer=event)
    window = closed.receipt(case["tape"]["raw"][87:])
    physical.require(window["stop"]["status"]=="cap" and window["totals"]["raw_offers"]==21,
                     "W observer did not reproduce the ten known accepted births without reading further")
    result = {"native":native,"science":scientific,"observed_closed_window":window,
              "older_Q_stop_for_different_reading":case["stop"]["stop"],"new_draws":0,
              "peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    artifact = write(CALIBRATION/"joint.json.gz",result)
    return {"receipt":artifact,"native_seconds":native["seconds"],"reader_seconds":scientific["seconds"],
            "archived_actual_events":window["totals"],"new_draws":0,"next_menu":scientific["pre_raw_109_menu"]["qualified_spellings"]}


def run(design,code):
    physical.budget()
    t = perf_counter()
    physical.require(not OUT.exists(),"W already has an issued run output")
    case = physical.fixed()
    authority = authorize(design,code,case)
    observer,source = reader.replay_closed(case)
    window = Window(observer,source["pre_raw_109_menu"])
    old = case["tape"]
    issued = {}
    if window.stop is None:
        tape = physical.checked_extension(case["base"],old,physical.CAP,window.observe)
        boundary = tape["native_boundary"]
        physical.require(boundary["birth"]==physical.START and boundary["next_raw"]==physical.RAW+1
                         and physical.plain(window.stop)==tape["decision"] and tape["terminal_birth"]==observer.age,
                         "Synchronized scientific and native endpoints differ")
        rows = tape["raw"][physical.RAW:]
        report = {**tape,"authority":authority,"new_raw_offers":len(rows),"new_accepted_births":observer.age-physical.START,
                  "previous_physical_reference":authority["dependencies"]["Q_physical"],
                  "previous_rng_unchanged":True,"absolute_cap":physical.CAP}
        issued["physical"] = write(OUT/"physical.json.gz",report)
    else:
        rows = []
    menus = window.receipt(rows)
    issued["menus"] = write(OUT/"menus.json.gz",menus)
    issued["readings"] = write(OUT/"readings.json.gz",{"source_calibration":source,"all_actual_results":observer.receipts(),"authority":authority})
    result = {"authority":authority,"start":physical.START,"end":observer.age,"cap":physical.CAP,"known_since_mark":physical.START-physical.MARK,
              "new_accepted":observer.age-physical.START,"new_raw":len(rows),"source_roles":list(observer.roles),
              "stop":window.stop,"exposure":menus["totals"],"terminal_source_slot_witnesses":observer.signs(observer.literal(observer.stage)),
              "conclusions":{"same_seed":True,"observed_not_replaced":True,"independent_verification_pending":window.stop["status"]=="provisional_complete"},
              "artifacts":issued,"seconds":perf_counter()-t,"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    write(OUT/"summary.json",result)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("calibrate","run"))
    parser.add_argument("--design-seal",default=DESIGN)
    parser.add_argument("--code-seal")
    args = parser.parse_args()
    print(json.dumps(calibrate() if args.mode=="calibrate" else run(args.design_seal,args.code_seal),sort_keys=True),flush=True)


if __name__=="__main__":
    main()
