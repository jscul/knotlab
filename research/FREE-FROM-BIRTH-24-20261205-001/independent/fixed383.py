"""Recover the sealed actual origin and its previously chosen comparisons."""

from functools import cache
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
B381 = ROOT / "research/FROM-UNSELECTED-LAYERS-20261205-001/independent"
sys.path.append(str(B381))

from donors381 import path as ancestral_path, scheduled as prior_seed
from records381 import check_tape, digest, git_bytes, read_at, require
from source381 import first_M
from paid370 import PaidSourceAudit


PARENT_SEAL = "ee2fc34449ec51180e75f15ff77536f7277bbc32"
MARK = 24
GROUP = 2
TICKET = HERE.parent.name
FAMILY = f"{TICKET}/{TICKET}-E001_free"
ARTIFACT = f"artifacts/{FAMILY}"
GROUPS = tuple(range(8))
OLD_STAMP = "2af4116ba2ec3620ecade5a51f5220cd6382bbf50639635b6bd273a99402cdf2"


def seed(group):
    require(type(group) is int and group in GROUPS, "A proposed replay seed lies outside the preregistered groups")
    return 202612052383000 + group


def locator(category, group, *, compressed=False):
    return f"{ARTIFACT}/streams/stream-{group}/{category}.json" + (".gz" if compressed else "")


def save(name, value, *, compressed=False):
    p = HERE / name
    raw = (json.dumps(value, indent=None if compressed else 2, separators=(",", ":") if compressed else None) + "\n").encode()
    raw = gzip.compress(raw, mtime=0) if compressed else raw
    p.write_bytes(raw)
    return {"file": name, "sha256": sha256(raw).hexdigest()}


@cache
def fixed():
    donor_path = ancestral_path("donors", GROUP)
    prefix_path = ancestral_path("formation", GROUP)
    archived = {p: sha256(git_bytes(PARENT_SEAL, p)).hexdigest() for p in (donor_path, prefix_path)}
    donor = read_at(PARENT_SEAL, donor_path, archived[donor_path])
    formation = read_at(PARENT_SEAL, prefix_path, archived[prefix_path])
    base = tuple(map(tuple, donor["base"]))
    births, payers, tape = check_tape(base, formation, GROUP, prior_seed(GROUP)[1], 64)
    require((len(base), len(births)) == (34, MARK) and digest(base + births) == OLD_STAMP
            and formation["terminal_birth"] == MARK and formation["decision"]["birth"] == MARK,
            "The inherited physical origin differs from the exact birth-24 roster")
    source, roots, check_M = first_M(base, births, payers)
    require(source["birth"] == MARK and source["axes"] == (3, 4, 18, 25)
            and source["forbidden"] == ("0110", "1001") and source["lower_index"] == 13 and source["lower_law"] == (4, 13, 21)
            and source["prior_introduction"]["birth"] == 20 and source["prior_introduction"]["holder"] == 28,
            "The inherited original reading, lower knot or introducing birth differs")
    audited = PaidSourceAudit(base, births, payers)
    _, retained = audited.lower_history(source["lower_index"])
    limits = [r for r in retained["old_draws"] if r["actual_cut_payer"] != r["drawn"]]
    require(len(limits) == 1 and limits[0]["birth"] == 7 and limits[0]["drawn"] == (4, 13)
            and limits[0]["actual_cut_payer"] == (13, 26) and tape["raw_draws"] == 73,
            "The inherited chronology did not preserve its one sanctioned earlier lower alternate")
    original_events = {"original_raw_draws": tape["raw_draws"], "original_raw_sha256": formation["raw_sha256"],
                       "events_sha256": digest(formation["accepted_events"]), "donor_seed": donor["seed"],
                       "donor_sha256": digest(base), "original_upper_seed": formation["seed"]}
    return {"base": base, "births": births, "payers": payers, "source": source, "roots": roots, "stage": base + births,
            "inherited_D_b7": limits[0], "physical_archive_seed": prior_seed(GROUP)[1], "old_gate_replay": tape,
            "first_M": check_M, "archive_sha256": archived, "original_events": original_events}
