"""Exact signed readings of independent old-name offers at birth 24."""
import importlib.util
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUTPUT = ROOT / "artifacts" / HERE.parent.parent.name / HERE.parent.name / HERE.name
PREVIOUS = "REUSE-JOINT-23-20261204-001"
PRIOR_PATH = ROOT / "experiments" / PREVIOUS / f"{PREVIOUS}-E001_later_free_use" / "readings/reader.py"
spec = importlib.util.spec_from_file_location("immediate_joint23_prior_reader", PRIOR_PATH)
PRIOR = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PRIOR)
require = PRIOR.require
store = PRIOR.store

TARGETS = (27, 28, 29)
WIDTH = 31
BIRTH = PRIOR.SOURCE_BIRTH + 1
UNARY = tuple((h,) for h in TARGETS)
BINARY = tuple(
    (h, p)
    for h in TARGETS
    for p in range(WIDTH)
    if p != h and (p not in TARGETS or p > h)
)
AXES = UNARY + BINARY


class ArmReader(PRIOR.Reader):
    """Reuse the two exact interventions with a complete old-pair roster."""

    def __init__(self, base, births):
        super().__init__(base, births)
        self.panels = {}
        require(self.width == WIDTH and tuple(v for v in range(PRIOR.N, self.width) if v != PRIOR.OLD_HOLDER) == TARGETS,
                "Sealed prefix no longer has the specified old holders")

    def axes(self, knot, old_width):
        require(old_width == WIDTH and max(knot) < old_width, "Reader accepts only independent old-name offers")
        return TARGETS, BINARY, len(BINARY)

    def changes(self, axes):
        before = [PRIOR.projection(self.before, fixed, axes) for fixed in PRIOR.FIXED]
        after = [PRIOR.projection(self.after, fixed, axes) for fixed in PRIOR.FIXED]
        return self.panel(axes, before, after)

    def panel(self, axes, before, after):
        require(before[1] == PRIOR.alternate(before[0]) and after[1] == PRIOR.alternate(after[0]),
                "Signed projection disagrees under complementation")
        require(set(after[0]) <= set(before[0]), "An old-name law added a possible word")
        size = len(axes)
        eligible = set(after[0]) < set(before[0]) and PRIOR.open_marginals(before[0], size)
        if size == 1:
            eligible = eligible and len(after[0]) == 1
        else:
            eligible = eligible and PRIOR.open_marginals(after[0], size)
        self.panels[axes] = {
            "axes": axes,
            "before": before,
            "after": after,
            "newly_absent_words_first_bin": sorted(set(before[0]) - set(after[0])),
            "eligible_loss": eligible,
        }
        if eligible:
            return before, after
        return None


def alias_rows(nominee, law, held):
    """Check coverage of every paying pair and choose the first for the record."""
    ranked = sorted(nominee["aliases"], key=lambda row: tuple(row["held_pair"]))
    prior_pairs = [pair for pair in combinations(law, 2) if pair in held]
    require(prior_pairs and [tuple(row["held_pair"]) for row in ranked] == prior_pairs,
            "Nominee omits, duplicates or adds an alias")
    for row in ranked:
        require(tuple(sorted((*row["held_pair"], row["third"]))) == law, "An alias does not pay for the nominee")
    return ranked


def annotate(item, law):
    axes = (item["target"],) if item["partner"] is None else (item["target"], item["partner"])
    item["incident_to_nominee"] = bool(set(axes) & set(law))
    item["in_b353_reading_scope"] = len(axes) == 1 or item["incident_to_nominee"]
    item["old_joint_restoring_cuts"] = sum(all(s["old_joint_restores"] for s in signed)
                                         for signed in item["cuts"].values())


def score_arm(nominee, gate):
    """Score one gate-legal menu item against the saved parent, with no new draw.

    Return the raw signed panels, every eligible loss with its two omissions, and
    strict positives in the earlier comparator schema. Branch arms never share
    mutable solver state. Gate checking belongs to the independent menu reader.
    """
    require(gate.get("passes") is True, "The nominee must have a passing whole-stage gate")
    law = PRIOR.TABLE.knot(nominee["knot"])
    rank = nominee["rank"]
    require(type(rank) is int and rank >= 1 and max(law) < WIDTH, "Invalid old-name nominee")
    if "knot" in gate:
        require(tuple(gate["knot"]) == law, "Gate refers to another nominee knot")
    if "rank" in gate:
        require(gate["rank"] == rank, "Gate refers to another nominee rank")
    fixture = PRIOR.source_fixture()
    with ArmReader(fixture["base"], fixture["births"]) as reader:
        aliases = alias_rows(nominee, law, reader.held)
        canonical = aliases[0]
        offer = {
            "birth": BIRTH, "held_pair": canonical["held_pair"], "third": canonical["third"],
            "knot": law, "verdict": "accepted", "proposal_kind": "enumerated_gate_legal",
            "nominee_rank": rank,
        }
        # A dead post bin leads the predecessor's observer to skip old-name
        # losses. Its exact empty projections are still part of this census.
        hits = reader.observe(law, offer)
        prefix, = reader.prefixes
        live = all(prefix["intact_bins_live"])
        if not live:
            with PRIOR.Minisat22(bootstrap_with=PRIOR.SAT.clauses(reader.base + tuple(reader.births[:-1]))) as before:
                for axes in AXES:
                    reader.panel(axes, [PRIOR.projection(before, fixed, axes) for fixed in PRIOR.FIXED], [[], []])
        require(tuple(reader.panels) == AXES, "The nominee did not receive all signed projections in rank order")
        for axes, panel in reader.panels.items():
            panel["incident_to_nominee"] = bool(set(axes) & set(law))
            panel["in_b353_reading_scope"] = len(axes) == 1 or panel["incident_to_nominee"]
        for item in [*reader.rows, *hits]:
            annotate(item, law)
        for item in hits:
            item["arm_rank"] = rank
            item["payer_aliases"] = aliases
        nearest = {}
        for row in reader.rows:
            key = row["outcome"]
            closeness = (row["old_joint_only_cuts"], row["old_joint_restoring_cuts"])
            current = nearest.get(key)
            if current is None or closeness > (current["old_joint_only_cuts"], current["old_joint_restoring_cuts"]):
                nearest[key] = row
        counts = reader.summary()["phase_counts"]
        counts.update({
            "unary_signed_tables": len(UNARY), "binary_signed_tables": len(BINARY),
            "nonincident_binary_signed_tables": sum(not reader.panels[axes]["incident_to_nominee"] for axes in BINARY),
            "both_cuts_restore_through_old_joint": sum(row["old_joint_restoring_cuts"] == 2 for row in reader.rows),
        })
        return {
            "arm_rank": rank, "knot": law, "payer_aliases": aliases, "canonical_offer": offer,
            "source_stage_sha256": fixture["complete_stage_sha256"], "stage_sha256": reader.summary()["stage_sha256"],
            "intact_bins_live": prefix["intact_bins_live"], "old_pair_reachable_by_cut": prefix["old_pair_reachable_by_cut"],
            "counts": counts, "panels": list(reader.panels.values()), "rows": reader.rows,
            "nearest": nearest, "candidates": hits,
        }
