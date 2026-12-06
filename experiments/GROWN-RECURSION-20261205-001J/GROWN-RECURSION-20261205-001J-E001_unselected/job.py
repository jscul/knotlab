"""Run ordered unselected-layer histories, measuring each menu before its offers."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
import json
from pathlib import Path
import resource
from time import perf_counter

import physical


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEFAULT_OUTPUT = ROOT / "artifacts" / HERE.parent.name / HERE.name
require = physical.require


def write(path, value):
    encoded = json.dumps(value, separators=(",", ":"), allow_nan=False).encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".gz":
        encoded = gzip.compress(encoded, mtime=0)
    with path.open("xb") as dest:
        dest.write(encoded)


def pairing(knot, pair, third):
    return tuple(knot), tuple(pair), third


def reading(row):
    return row["holder"], row["slot"], tuple(row["axes"]), tuple(sorted(row["words"]))


def event_key(offer):
    return pairing(offer["knot"], offer["held_pair"], offer["third"])


def phase_receipt(reader):
    return reader.receipts() if hasattr(reader, "receipts") else reader.receipt()


class Menus:
    """An immutable menu travels with all raw offers at one stable prebirth stage."""

    def __init__(self, role, engine, reader, cap):
        self.phase, self.engine, self.reader, self.cap = role, engine, reader, cap
        self.entries, self.choices, self.disagreements = {}, {}, []
        self.before_draw()

    def before_draw(self):
        reader, engine = self.reader, self.engine
        menu = reader.menu()
        birth = reader.age + 1
        require(menu["phase"] == self.phase and menu["before_birth"] == reader.age and menu["next_birth"] == birth and birth <= self.cap
                and birth not in self.entries and menu["pre_stage_sha256"] == engine.digest(reader.stage),
                "The menu did not precede its exact accepted position")
        choices = {pairing(row["knot"], row["payer"], row["third"]): row for row in menu["qualified"]}
        require(len(choices) == len(menu["qualified"]) == menu["qualified_spellings"],
                "A registered raw spelling appears more than once in an exact menu")

        held = {pair for knot in reader.stage for pair in ((knot[0], knot[1]), (knot[0], knot[2]), (knot[1], knot[2]))}
        width = 1 + max(map(max, reader.stage))
        for law, pair, third in choices:
            require(pair in held and 0 <= third < width and len(set(law)) == 3 and law not in reader.stage
                    and tuple(sorted((*pair, third))) == law, "The paid menu assigns mass to an impossible raw spelling")
        mass = Fraction(9 * len(choices), 10 * len(held) * width)
        require(Fraction(*menu["exact_raw_mass"]) == mass, "The recorded pre-offer mass has the wrong exact denominator")
        self.entries[birth] = {"serial": len(self.entries) + 1, "phase": self.phase, "next_birth": birth,
                               "pre_stage_sha256": menu["pre_stage_sha256"], "menu_sha256": engine.digest(menu), "menu": menu,
                               "distinct_held_pairs": len(held), "present_names": width}
        self.choices[birth] = choices

    def observe(self, birth, knot, stage, *, offer):
        reader, engine = self.reader, self.engine
        entry = self.entries[birth]
        require(entry["pre_stage_sha256"] == engine.digest(reader.stage)
                and entry["menu_sha256"] == engine.digest(entry["menu"]), "The menu changed after recording it")
        choice = self.choices[birth].get(event_key(offer))
        decision = reader.observe(birth, knot, stage, offer=offer)
        disagreement = None
        if bool(choice) != bool(decision):
            disagreement = {"kind": "menu_reader_membership", "menu_mark": choice, "actual_mark": decision}
        elif decision is not None and (decision["phase"] != self.phase or reading(decision) != reading(choice)):
            disagreement = {"kind": "different_selected_reading", "menu_mark": reading(choice), "actual_mark": decision}
        entry["accepted"] = {"raw_draw": offer["raw_draw"], "knot": knot, "payer": offer["held_pair"], "third": offer["third"],
                             "qualified_choice": choice is not None, "actual_reader_mark": decision}
        if disagreement:
            self.disagreements.append({"birth": birth, "raw_draw": offer["raw_draw"], **disagreement})
            return {"phase": "menu_audit_error", "birth": birth, "reason": disagreement}
        if decision is None and birth < self.cap:
            self.before_draw()
        return decision

    def receipt(self, tape):
        counts = Counter()
        links = []
        stage_mass, raw_mass = Fraction(), Fraction()
        for birth, entry in self.entries.items():
            require(entry["next_birth"] == birth and "accepted" in entry, "An issued menu has no accepted write at the physical stop")
            counts.update(stages=1, stages_with_opportunity=bool(self.choices[birth]))
            stage_mass += Fraction(*entry["menu"]["exact_raw_mass"])
        raw_start = len(tape["raw"]) - sum(row[1] > tape["phase_start_birth"] for row in tape["raw"])
        for draw, birth, pair, third, law, verdict, _ in tape["raw"][raw_start:]:
            entry = self.entries[birth]
            qualified = pairing(law, pair, third) in self.choices[birth]
            links.append({"raw_draw": draw, "next_birth": birth, "menu_serial": entry["serial"], "qualified_choice": qualified})
            counts.update(raw_offers=1, offers_at_opportunity=bool(self.choices[birth]), qualified_offers=qualified,
                          qualified_accepts=qualified and verdict == "accepted")
            raw_mass += Fraction(*entry["menu"]["exact_raw_mass"])
            if qualified and verdict != "accepted":
                self.disagreements.append({"kind": "qualified_offer_refused", "birth": birth, "raw_draw": draw, "verdict": verdict})
        require(len(links) == len(tape["raw"]) - raw_start and len(self.entries) == tape["terminal_birth"] - tape["phase_start_birth"],
                "The raw proposals and accepted menu chronology have different coverage")
        totals = {**counts, "sum_exact_raw_mass_across_stages": [stage_mass.numerator, stage_mass.denominator],
                  "sum_exact_raw_mass_across_draws": [raw_mass.numerator, raw_mass.denominator]}
        return {"phase": self.phase, "menus": list(self.entries.values()), "raw_to_menu": links,
                "totals": totals, "disagreements": self.disagreements, "raw_sha256": tape["raw_sha256"]}


def donorfolder(output, group):
    return output / "donors" / f"group-{group}.json"


def upper(group, design, code, donor_seal, output):
    import receiving
    import source

    started, engine = perf_counter(), physical.registered()
    authority = physical.authorize(design, code, group)
    engine.check_seal(code, tuple(HERE / name for name in ("source.py", "receiving.py", "physical.py", "job.py")))
    engine.check_seal(donor_seal, tuple(donorfolder(output, i) for i in physical.GROUPS))
    for i in range(group):
        earlier = engine.read(output / "streams" / f"group-{i}" / "stop.json")
        require(earlier["winner"] is None and earlier["stop"] != "menu_audit_error"
                and earlier["authority"]["design"] == design and earlier["authority"]["physical_code"] == code,
                "An earlier registered group has no matching terminal negative receipt")

    donor = engine.read(donorfolder(output, group))
    destination = output / "streams" / f"group-{group}"
    stop_path = destination / "stop.json"
    require(not stop_path.exists(), "This prospective group already has a terminal receipt")
    base = physical.checked_donor(donor, authority)
    shared = {"group": group, "authority": authority, "lower_donor_seal": donor_seal, "donor_sha256": engine.digest(donor)}
    if base is None:
        result = {**shared, "stop": "spent_lower_group", "marks": {}, "winner": None, "draws": 0, "end": 0}
        write(stop_path, result)
        return result

    reader = source.Source(base)
    first = physical.phase("M", donor, authority, reader.observe, destination / "M.json")
    marks, menu_totals = {}, {}
    winner, ledger = None, first
    if not first["decision"]:
        reason = "no_M_at_cap"
    else:
        mark = first["decision"]
        require(mark["phase"] == "M" and mark["birth"] == first["terminal_birth"] == reader.age,
                "First source selection did not stop on its drawn birth")
        marks["M"] = mark
        m_log = Menus("R", engine, reader, reader.age + physical.CAPS["R"])
        ledger = physical.phase("R", donor, authority, m_log.observe, destination / "R.json", parent=first)
        receipt = m_log.receipt(ledger)
        write(destination / "R-menus.json.gz", receipt)
        menu_totals["R"] = receipt["totals"]
        if receipt["disagreements"]:
            reason = "menu_audit_error"
        elif not ledger["decision"]:
            reason = "no_drawn_R_at_cap"
        else:
            marks["R"] = ledger["decision"]
            require(marks["R"]["phase"] == "R" and marks["R"]["birth"] == ledger["terminal_birth"] == reader.age,
                    "The actual R did not stop on its pre-offer menu")
            origin = reader.origin()
            require(origin["birth"] == reader.age and engine.digest(origin["stage"]) == ledger["stage_sha256"],
                    "The new source comparisons do not identify the actual frozen physical mark")
            write(destination / "receiving-source.json.gz", origin)
            reader2 = receiving.Receiver(origin)
            r_log = Menus("use", engine, reader2, reader2.age + physical.CAPS["use"])
            ledger = physical.phase("use", donor, authority, r_log.observe, destination / "use.json", parent=ledger)
            receipt = r_log.receipt(ledger)
            menu_totals["use"] = receipt["totals"]
            write(destination / "use-menus.json.gz", receipt)
            write(destination / "use-readings.json.gz", reader2.receipts())
            if receipt["disagreements"]:
                reason = "menu_audit_error"
            else:
                winner = ledger["decision"]
                reason = "provisional_complete_use" if winner else "no_drawn_use_at_cap"
    write(destination / "source-readings.json.gz", phase_receipt(reader))
    result = {**shared, "stop": reason, "marks": marks, "winner": winner,
              "draws": len(ledger["raw"]), "end": ledger["terminal_birth"], "stage_sha256": ledger["stage_sha256"],
              "menu_totals": menu_totals, "seconds": perf_counter() - started}
    write(stop_path, result)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("lower", "upper"))
    parser.add_argument("--group", type=int, required=True)
    parser.add_argument("--design-seal", required=True)
    parser.add_argument("--code-seal", required=True)
    parser.add_argument("--donor-seal")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))
    if args.phase == "lower":
        require(args.donor_seal is None, "The lower selection does not open an upper offer")
        receipt = physical.select_donor(args.group, args.design_seal, args.code_seal, donorfolder(args.output, args.group))
        summary = {name: receipt[name] for name in ("group", "seed", "seed_count", "outcome", "base_sha256")}
    else:
        require(args.donor_seal is not None, "All lower selections must be sealed before the first upper offer")
        summary = upper(args.group, args.design_seal, args.code_seal, args.donor_seal, args.output)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
