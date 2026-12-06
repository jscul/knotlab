"""Run one registered two-window history and retain its pre-offer menus."""

from collections import Counter
import gzip
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "artifacts" / HERE.parent.name / HERE.name / "streams"
PLAN = ROOT / "research" / HERE.parent.name / "preregistration.md"
DESIGN = "ff56bfa0d81331aaba7e423b2569ad59f0c4a015"
PARAMS = {}
RECEIVING_ROLES = ("omit_mark", "fresh_true_mark", "fresh_null_mark")


def load(name):
    file = HERE / f"{name}.py"
    spec = spec_from_file_location(f"_observed_recursion_{name}", file)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def setup(params):
    PARAMS.update(params)


def cases():
    index = int(PARAMS["stream"])
    if index not in range(8):
        raise ValueError("The stream index is outside the registered order")
    yield f"stream-{index}", index


def save(path, value):
    raw = json.dumps(value, separators=(",", ":"), allow_nan=False).encode("ascii")
    path.write_bytes(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)


def stop_record(index):
    return json.loads((OUT / f"stream-{index}/stop.json").read_bytes())


def authorize(engine, index, physical):
    code = PARAMS["code"]
    contract = HERE / "contract.json"
    engine.check_seal(DESIGN, (PLAN, contract))
    calibrated = tuple(PLAN.parent / name / "calibration.json" for name in ("physical", "menu", "reader"))
    engine.check_seal(code, (PLAN, contract, *calibrated, *(HERE / f"{name}.py" for name in ("physical", "job", "menu", "receiving"))))
    plan = engine.read(contract)
    expected = {"first_birth": physical.BIRTH_OFFSET + 1, "per_stage_accepted_cap": physical.FIRST_CAP,
                "proposal_seeds": [physical.SEED_START + i for i in physical.GROUPS], "present_third_weight": 0.9}
    engine.require(DESIGN != code and plan["status"] == "Frozen" and plan["schedule"] == expected
                   and physical.FIRST_CAP == physical.NEXT_CAP, "The executable does not match the registered sealed schedule")
    for earlier in range(index):
        past = stop_record(earlier)
        engine.require(past["code_seal"] == code and past["design_seal"] == DESIGN and past["seed"] == physical.SEED_START + earlier
                       and past["winner"] is None and past["stop"] in ("first_47_birth_cap", "first_preparation_unpayable", "second_47_birth_cap"),
                       "An earlier registered history has no matching negative terminal receipt")
    return DESIGN, code


def proposal_key(knot, pair, third):
    return tuple(knot), tuple(pair), third


def panel_key(panel, words):
    return panel["holder"], panel["slot"], tuple(panel["axes"]), tuple(sorted(panel[words]))


class Menus:
    """Attach each raw position to exactly one menu read before it was drawn."""

    def __init__(self, module, engine, offset):
        self.module, self.engine, self.offset = module, engine, offset
        self.book = module.gate_book()
        self.entries = {}
        self.choices = {}
        self.disagreements = []

    def before_draw(self, reader, spec, age):
        self.engine.require(age == reader.age + 1 and age == self.offset + len(self.entries) + 1,
                            "Each stable prebirth must be read once, in physical order")
        menu = self.module.on_reader(reader, spec, book=self.book)
        stage_sha = self.engine.digest(reader.stage)
        self.engine.require(menu["pre_stage_sha256"] == stage_sha and menu["phase"] == spec["phase"],
                            "A pre-offer menu refers to a different stage or phase")
        choices = {proposal_key(row["knot"], row["payer"], row["third"]): row for row in menu["qualified"]}
        self.engine.require(len(choices) == len(menu["qualified"]), "The menu duplicates an exact payer-third spelling")
        self.entries[age] = {"serial": len(self.entries) + 1, "before_birth": age, "phase": spec["phase"],
                             "pre_stage_sha256": stage_sha, "menu_sha256": self.engine.digest(menu), "menu": menu}
        self.choices[age] = choices

    def observe(self, reader, spec, end):
        """Leave the reader authoritative for an observed mark, keeping menu comparisons as evidence."""
        self.before_draw(reader, spec, reader.age + 1)

        def accept(age, knot, stage, *, offer):
            entry = self.entries[age]
            self.engine.require(entry["pre_stage_sha256"] == self.engine.digest(reader.stage),
                                "An accepted offer reached a menu for a different predecessor")
            match = self.choices[age].get(proposal_key(knot, offer["held_pair"], offer["third"]))
            decision = reader.observe(age, knot, stage, offer=offer)
            disagreement = None
            if bool(match) != bool(decision):
                disagreement = {"kind": "accepted_menu_reader_disagreement", "birth": age, "raw_draw": offer["raw_draw"],
                                "menu_qualified": bool(match), "reader_mark": decision}
            elif decision is not None:
                expected = min(panel_key(panel, "lost") for panel in match["panels"])
                seen = panel_key(decision, "words")
                if seen != expected:
                    disagreement = {"kind": "same_offer_different_ordered_mark", "birth": age, "raw_draw": offer["raw_draw"],
                                    "menu_mark": expected, "reader_mark": seen}
            entry["accepted"] = {"raw_draw": offer["raw_draw"], "knot": knot, "payer": offer["held_pair"], "third": offer["third"],
                                 "menu_qualified": bool(match), "reader_mark": decision}
            if disagreement is not None:
                self.disagreements.append(disagreement)
                return {"birth": age, "menu_audit_error": disagreement}
            if decision is None and age < end:
                self.before_draw(reader, spec, age + 1)
            return decision

        return accept

    def seal(self, tape):
        """Bind accepted, refused and repeated rows to their common predecessor menu."""
        raw_links = []
        phase_totals = {phase: Counter() for phase in (1, 2)}
        for entry in self.entries.values():
            tally = phase_totals[entry["phase"]]
            tally.update(prebirth_menus=1, nonempty_payable_menus=bool(entry["menu"]["qualified"]))
        for draw, local, pair, third, knot, verdict, _ in tape["raw"]:
            age = self.offset + local
            entry = self.entries[age]
            matches = proposal_key(knot, pair, third) in self.choices[age]
            raw_links.append({"raw_draw": draw, "menu_serial": entry["serial"], "qualified_choice": matches})
            tally = phase_totals[entry["phase"]]
            tally.update(raw_offers=1, qualified_raw_offers=matches, qualified_accepts=matches and verdict == "accepted")
            if matches and verdict != "accepted":
                self.disagreements.append({"kind": "qualified_menu_offer_refused", "birth": age, "raw_draw": draw, "actual_verdict": verdict})
        self.engine.require(len(self.entries) == tape["terminal_local_birth"]
                            and all("accepted" in entry for entry in self.entries.values())
                            and len(raw_links) == len(tape["raw"]), "The raw tape or paid menu index is incomplete")
        return {"menus": list(self.entries.values()), "raw_to_menu": raw_links, "counts": dict(phase_totals),
                "disagreements": self.disagreements, "raw_sha256": tape["raw_sha256"]}


def second_reader(receiving, engine, fixed, first, tape):
    """Prepare the single actually observed first mark before resuming its proposal tape."""
    decision = tape["decision"]
    events = fixed["events"] + tuple(tape["accepted_events"])
    births = fixed["births"] + tuple(map(tuple, tape["births"]))
    age = tape["terminal_absolute_birth"]
    event = events[-1]
    engine.require(age == decision["birth"] == event["birth"] and engine.encode(decision["knot"]) == engine.encode(event["knot"])
                   and engine.encode(decision["payer"]) == engine.encode(event["held_pair"]) and event["verdict"] == "accepted"
                   and event["stage_sha256"] == tape["stage_sha256"], "The first mark must be the actual terminal drawn and paid write")
    result = receiving.prepare(fixed["base"], births, events, first, decision)
    next_reader = result["reader"]
    disposition = {key: value for key, value in result.items() if key != "reader"}
    mark = disposition["enrollment"]["mark"]
    engine.require(mark["birth"] == age and engine.encode(mark["knot"]) == engine.encode(event["knot"])
                   and engine.encode(mark["payer"]) == engine.encode(event["held_pair"])
                   and disposition["passes"] == (next_reader is not None), "Local preparation selected a different mark or inconsistent state")
    if next_reader is not None:
        engine.require(next_reader.age == age and engine.digest(next_reader.stage) == tape["stage_sha256"],
                       "The second reader must start on the unchanged actual marked stage")
    return next_reader, disposition


def run(case_id, index):
    physical, menu, receiving = (load(name) for name in ("physical", "menu", "receiving"))
    engine = physical.registered()
    design, code = authorize(engine, index, physical)
    destination = OUT / f"stream-{index}"
    if destination.exists():
        completed = stop_record(index)
        engine.require(completed["design_seal"] == design and completed["code_seal"] == code
                       and completed["seed"] == physical.SEED_START + index, "The existing terminal history has a different registration")
        return completed
    fixed = physical.fixed()
    first = physical.inherited("reading").start(fixed["base"], fixed["births"], fixed["events"])
    menus = Menus(menu, engine, physical.BIRTH_OFFSET)
    observe_first = menus.observe(first, menu.first(), physical.BIRTH_OFFSET + physical.FIRST_CAP)
    first_tape = physical.phase(index, observe_first)
    tape, receiving_record, second_readings = first_tape, None, None
    first_mark = first_tape["decision"]
    primary = first_mark if first_mark is None or "menu_audit_error" not in first_mark else None
    secondary = None
    status = "first_47_birth_cap"
    if primary is not None:
        next_reader, receiving_record = second_reader(receiving, engine, fixed, first, first_tape)
        status = "first_preparation_unpayable"
        if receiving_record["passes"]:
            latest, true, neutral = RECEIVING_ROLES
            mark = receiving_record["enrollment"]["mark"]
            spec = menu.second(mark["axes"], mark["words"], mark["holder"], latest=latest, true=true, neutral=neutral)
            observe_second = menus.observe(next_reader, spec, mark["birth"] + physical.NEXT_CAP)
            tape = physical.phase(index, observe_second, previous=first_tape)
            second_mark = tape["decision"]
            secondary = second_mark if second_mark is None or "menu_audit_error" not in second_mark else None
            second_readings = next_reader.receipts()
            status = "observed_secondary" if secondary is not None else "second_47_birth_cap"
    linked_menus = menus.seal(tape)
    end = tape["terminal_absolute_birth"]
    if linked_menus["disagreements"]:
        status = "menu_disagreement"
    if status == "first_47_birth_cap":
        engine.require(end == physical.BIRTH_OFFSET + physical.FIRST_CAP and tape["stop"] == "cap", "The first window closes early")
    if status == "second_47_birth_cap":
        engine.require(end == primary["birth"] + physical.NEXT_CAP and tape["stop"] == "cap", "The second window closes early")
    if status == "observed_secondary":
        engine.require(end == secondary["birth"] and tape["stop"] == "observer", "The second window continued after its mark")
    result = {"stream": index, "seed": tape["seed"], "start": physical.BIRTH_OFFSET, "end": end,
              "new_births": tape["terminal_local_birth"], "new_offers": len(tape["raw"]), "stop": status,
              "first_primary": primary, "preparation_status": receiving_record["status"] if receiving_record else None,
              "second_primary": secondary, "winner": secondary if status == "observed_secondary" else None, "stage_sha256": tape["stage_sha256"],
              "menu_disagreements": len(linked_menus["disagreements"]), "design_seal": design, "code_seal": code}
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=f".pending-{index}-", dir=OUT) as work:
        folder = Path(work) / "complete"
        folder.mkdir()
        save(folder / "physical.json", tape)
        save(folder / "pre_offer_menus.json.gz", linked_menus)
        save(folder / "first_readings.json.gz", first.receipts())
        if receiving_record is not None:
            save(folder / "receiving.json.gz", receiving_record)
        if second_readings is not None:
            save(folder / "first_checkpoint.json.gz", first_tape)
            save(folder / "second_readings.json.gz", second_readings)
        save(folder / "stop.json", result)
        folder.rename(destination)
    return result
