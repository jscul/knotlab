"""Run the single registered unconditioned suffix with pre-offer menus."""

from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
import gzip
import json
from math import log1p
from pathlib import Path
import resource
from subprocess import check_output

import reading


HERE, ROOT, require = reading.HERE, reading.ROOT, reading.require
TICKET = HERE.parent.name
DESIGN = "ae8e1a6845baaf8e05d141bac8a62919697c89fd"
AMENDMENT = "20b73c0f1624c027a5627e98c57f9a99a11dcde9"
CONTRACT = HERE.relative_to(ROOT) / "contract.json"
PREREG = Path("research", TICKET, "preregistration.md")
CONTROL = Path("research", TICKET, "control_amendment.md")
OUTPUT = ROOT / "artifacts" / TICKET / HERE.name / "history.json.gz"


def authorize(code_seal):
    """Bind the one seed and the amended science before constructing any RNG."""
    seal = check_output(["git", "rev-parse", "--verify", code_seal + "^{commit}"], cwd=ROOT).decode().strip()
    for required in (DESIGN, AMENDMENT):
        check_output(["git", "merge-base", "--is-ancestor", required, seal], cwd=ROOT)
    frozen, contract_ref = reading.sealed(DESIGN, CONTRACT)
    contract = json.loads(frozen)
    require(contract["status"] == "Frozen" and contract["ticket"] == TICKET and contract["input_revision"] == reading.D_SEAL
            and contract["preregistration"] == PREREG.as_posix() and type(contract["seed"]) is int,
            "The sealed design does not authorize this source and seed")
    prereg, prereg_ref = reading.sealed(DESIGN, PREREG)
    amended, amendment_ref = reading.sealed(AMENDMENT, CONTROL)
    for path, earlier in ((CONTRACT, frozen), (PREREG, prereg), (CONTROL, amended)):
        require((ROOT / path).read_bytes() == reading.sealed(seal, path)[0] == earlier, "The sealed design or amendment changed")
    code = []
    for name in ("reading.py", "physical.py"):
        path = HERE / name
        raw, ref = reading.sealed(seal, path.relative_to(ROOT))
        require(path.read_bytes() == raw, f"Cannot execute unsealed code: {path}")
        code.append(ref)
    return contract["seed"], {"contract": contract_ref, "design": prereg_ref, "control_amendment": amendment_ref, "code": code}


def inherited_physical():
    """Use the immutable absolute-clock adapter used by the B free histories."""
    observed = reading.prefix.inherited("physical")
    return observed.inherited("physical").prior()


class Menus:
    """Bind each raw proposal to a menu computed before that proposal's stable prefix."""

    def __init__(self, reader, digest):
        self.reader, self.digest = reader, digest
        self.entries, self.choices = {}, {}
        self.before_draw()

    def before_draw(self):
        menu = self.reader.menu()
        age, serial = menu["before_birth"], len(self.entries) + 1
        require(age == reading.START + serial and menu["pre_stage_sha256"] == self.digest(self.reader.stage),
                "The pre-offer menu differs from the next stable chronology")
        self.entries[age] = {"serial": serial, "before_birth": age, "menu_sha256": self.digest(menu), "menu": menu}
        self.choices[age] = {reading.spelling(row) for row in menu["qualified"]}

    def accept(self, age, knot, stage, *, offer):
        entry = self.entries[age]
        require(entry["menu"]["pre_stage_sha256"] == self.digest(self.reader.stage), "The accept followed a different menu")
        key = tuple(knot), tuple(offer["held_pair"]), offer["third"]
        decision = self.reader.observe(age, knot, stage, offer=offer)
        match = key in self.choices[age]
        require(match == bool(decision and decision["status"] == "primary"), "The drawn spelling and reader disagree on qualification")
        entry["accepted"] = {"raw_draw": offer["raw_draw"], "knot": knot, "payer": offer["held_pair"],
                             "third": offer["third"], "qualified": match, "decision": decision}
        if decision is None and age < reading.START + reading.CAP:
            self.before_draw()
        return decision

    def bind_raw(self, tape):
        """Expand each stable menu to its successive rejected, repeated and accepted offers."""
        links, counts = [], Counter()
        exposure, survival, hazard = Fraction(), Fraction(1), 0.0
        for draw, local, pair, third, knot, verdict, _ in tape["raw"]:
            age = reading.START + local
            entry = self.entries[age]
            match = (tuple(knot), tuple(pair), third) in self.choices[age]
            mass = Fraction(*entry["menu"]["exact_raw_mass"])
            require(not match or verdict == "accepted", "A qualified audited offer reached a physical refusal")
            require(draw == len(links) + 1 and 0 <= mass < 1, "The raw chronology or menu mass is malformed")
            exposure += mass
            survival *= 1 - mass
            hazard -= log1p(-float(mass))
            links.append({"raw_draw": draw, "menu_serial": entry["serial"], "before_birth": age, "qualified": match,
                          "verdict": verdict, "exact_raw_mass": reading.prefix.ratio(mass)})
            counts.update(raw_offers=1, raw_offers_with_nonempty_menu=bool(mass), qualified_offers=match)
        require(len(self.entries) == tape["terminal_local_birth"] and all("accepted" in row for row in self.entries.values())
                and tape["raw_sha256"] == self.digest(tape["raw"]), "One or more accepted chronology menus are absent")
        counts.update(prebirth_menus=len(self.entries), nonempty_menus=sum(bool(row["menu"]["qualified"]) for row in self.entries.values()))
        return {"menus": list(self.entries.values()), "raw_to_menu": links, "counts": dict(counts),
                "raw_sha256": tape["raw_sha256"], "sum_conditional_raw_masses": reading.prefix.ratio(exposure),
                "one_minus_mass_product": reading.prefix.ratio(survival), "cumulative_hazard": hazard}


def run(*, code_seal, output=OUTPUT):
    """Return the single full receipt, written exclusively inside this study's artifacts."""
    seed, authority = authorize(code_seal)
    output = Path(output).resolve()
    require(output.parent == OUTPUT.parent and output.name == OUTPUT.name and not output.exists(), "Use the one unissued registered history path")
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024 ** 3, 3 * 1024 ** 3))
    physical = inherited_physical()
    reader = reading.fixed()
    menus = Menus(reader, physical.registered().digest)
    tape = physical._stream(reader.stage, seed, reading.START, reading.CAP, menus.accept)
    require(tape["terminal_absolute_birth"] == reader.age and tape["stage_sha256"] == menus.digest(reader.stage)
            and ((reader.decision is None and reader.age == reading.START + reading.CAP) or tape["stop"] == "observer"),
            "Physical growth and the chronological reader stopped at different stages")
    proof = menus.bind_raw(tape)
    status = reader.decision["status"] if reader.decision is not None else "cap"
    result = {"status": status, "authority": authority, "origin": reader.origin,
              "physical": tape, "readings": reader.receipts(), "exposure": proof}
    output.parent.mkdir(parents=True, exist_ok=True)
    blob = json.dumps(result, separators=(",", ":")).encode()
    with output.open("xb") as handle:
        handle.write(gzip.compress(blob, mtime=0))
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--code-seal", required=True)
    args = parser.parse_args()
    result = run(code_seal=args.code_seal)
    print(json.dumps({"status": result["status"], "end": result["readings"]["end"],
                      "decision": result["readings"]["decision"], "counts": result["exposure"]["counts"],
                      "sum_conditional_raw_masses": result["exposure"]["sum_conditional_raw_masses"],
                      "output": str(OUTPUT)}, indent=2))


if __name__ == "__main__":
    main()
