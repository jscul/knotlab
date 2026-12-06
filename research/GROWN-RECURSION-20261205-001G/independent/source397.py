"""Immutable D evidence and independent shortest-history identity for campaign G."""

import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
D = "GROWN-RECURSION-20261205-001D"
G = HERE.parent.name
D_INDEPENDENT = ROOT / "research" / D / "independent"
sys.path.append(str(D_INDEPENDENT))

from pilot394 import exact_fraction
from six_replay394 import branches
from journal394 import git_blobs, subtree
from chronology370 import names, native_pairs
from origin387 import origin
from relations370 import digest, git_bytes, read_at, require
from replay385 import equal


D_SEAL = "9dcec69ca7c06da7056d8542fc7c4105355b9df0"
D_PREFIX = f"artifacts/{D}/{D}-E001_shortest"
D_FINISHED = f"{D_PREFIX}/six"
D_JOURNAL_CHECK = "c63918dfab1cb788c15923c179a3ad0ee1242f82c2ae134753898e82176e80ca"
D_POSITIVE_CHECK = "e951e44ac38194567e1e351af431dcfd3c54e16c2649213fe4c971caead6dcc5"


def save(filename, body, *, compress=False):
    raw = (json.dumps(body, separators=(",", ":") if compress else None, indent=None if compress else 2) + "\n").encode()
    raw = gzip.compress(raw, mtime=0) if compress else raw
    (HERE / filename).write_bytes(raw)
    return {"path": filename, "sha256": sha256(raw).hexdigest()}


def checked_read(filename, want):
    raw = (D_INDEPENDENT / filename).read_bytes()
    require(sha256(raw).hexdigest() == want, "D's independent certificate changes after this follow-up is prepared")
    return json.loads(raw)


def load():
    stop = read_at(D_SEAL, f"{D_FINISHED}/stop.json")
    four = stop["seals"]["four_birth_receipt"]
    prior = read_at(four["commit"], four["path"], four["sha256"])
    prior_checks = checked_read("journal_referee.json", D_JOURNAL_CHECK)
    positive = checked_read("six_referee.json", D_POSITIVE_CHECK)
    require(prior_checks["seal"] == positive["seal"] == D_SEAL and not prior["unrun_second_sources"], "The six-stage continuation changes prior scope")
    order = branches(prior)
    require(len(order) == 109 and stop["full_witness"]["root_rank"] == 109 and stop["full_witness"]["fresh_intro_rank"] == 16
            and len(stop["scanned_roots"]) == len(order), "There is a missing or differently ordered predecessor for the final-root suffix")
    return prior, stop, order, positive, prior_checks


def already_scanned(stop, order, original):
    """Retain D's issued science separately from independent arithmetic and identities."""
    from fractions import Fraction

    sources = [f"{D_FINISHED}/prefix-{i:03d}/{kind}" for i in range(1, len(order) + 1) for kind in ("source.json", "stages.jsonl")]
    bodies = git_blobs(D_SEAL, sources)
    earlier_qualified, gross, per_root = [], Fraction(), []
    for rank, (key, first, second) in enumerate(order, 1):
        header = json.loads(next(bodies))
        old_journal = [json.loads(line) for line in next(bodies).splitlines()]
        stage = subtree(original, first, second)
        payers = sorted(native_pairs(stage))
        report = stop["scanned_roots"][rank - 1]
        equal((header["prepared_prefix_key"], header["base_stage_sha256"], header["fresh_payers"]),
              (key, digest(stage), payers), "all already reached native D source names and paying-pair orders")
        expected = len(payers) if rank < len(order) else 16
        require(len(old_journal) == expected == report["offered_fresh_payers"], "An already sealed D prefix is incomplete or a different stop")
        closer_count = 0
        for i, row in enumerate(old_journal, 1):
            intro = row["introduction"]["offer"]
            require(row["ordinal"] == i and tuple(intro["held_pair"]) == payers[i - 1] and not intro["drawn"] and intro["raw_draw"] is None,
                    "D's frozen old prefix lists an invented draw or skipped payer")
            new = len(names(stage))
            require(intro["third"] == new and tuple(intro["knot"]) == (*payers[i - 1], new),
                    "D's fixed introducing offer uses a nonfresh distinction")
            menu = row["next_use_menu"]
            if menu is None:
                continue
            next_stage = stage + (tuple(intro["knot"]),)
            equal((menu["width"], menu["distinct_held_pairs"]), (len(names(next_stage)), len(native_pairs(next_stage))),
                  "already reached old-name third and held-pair normalization")
            p0 = Fraction(*header["path_raw_mass_through_four"])
            p1 = Fraction(1, 10 * len(payers))
            p2 = Fraction(9, 10 * menu["width"] * menu["distinct_held_pairs"])
            wrote = set()
            for q in menu["qualified"]:
                law, payer, third = tuple(q["knot"]), tuple(q["payer"]), q["third"]
                k = law, payer, third
                require(k not in wrote, "D's old signed table double-counts a raw spelling")
                require(payer in native_pairs(next_stage) and third in names(next_stage) and tuple(sorted((*payer, third))) == law,
                        "An old declared qualification lacks a physically supported payer")
                wrote.add(k)
                old_names = sorted(set(law) & set(names(original["base"])))
                earlier_qualified.append({"root_rank": rank, "intro_rank": i, "source_key": key, "introduction": intro,
                                          "law": law, "payer": payer, "third": third, "original_members": old_names,
                                          "all_grown": not old_names, "raw_path_mass": exact_fraction(p0 * p1 * p2)})
            equal((row["qualified_menu_raw_mass"], menu["exact_raw_mass"]), (exact_fraction(p0 * p1 * p2 * len(wrote)),
                  exact_fraction(p2 * len(wrote))), "the exact old journal raw mass of each distinct winning spelling")
            closer_count += len(wrote)
            gross += p0 * p1 * p2 * len(wrote)
        per_root.append({"root_rank": rank, "old_intro_rows": expected, "old_published_qualifications": closer_count})
        if rank == len(order):
            tail = {"header": header, "rows": old_journal}
    equal(exact_fraction(gross), stop["qualified_raw_mass_in_reached_menus"], "the earlier D qualified aggregate")
    require(len(earlier_qualified) == 1 and earlier_qualified[0]["root_rank"] == 109 and earlier_qualified[0]["intro_rank"] == 16,
            "Earlier declared scientific qualifications differ from the verified witness ordering")
    return {"old_qualified": earlier_qualified, "old_mass": exact_fraction(gross), "scored_before_by_root": per_root,
            "last_root": tail, "previous_science_seal": D_SEAL, "earlier_science_authority": "sealed D journal and D independent chosen-witness replay"}
