"""Compare a nominated new quartet with the two historically appropriate paid switches."""
from contextlib import ExitStack
import gzip
import importlib.util
import json
from pathlib import Path


FAMILY = Path(__file__).resolve().parent
ROOT = FAMILY.parents[2]
PREVIOUS = "REPAIR-QUARTET-24-20261205-001"
OLD_FAMILY = f"{PREVIOUS}-E001_paired_controls"
old_path = ROOT / "experiments" / PREVIOUS / OLD_FAMILY / "readings/compare.py"
spec = importlib.util.spec_from_file_location("registered_quartet_control", old_path)
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

MATCH = {
    "intact_on": "actual",
    "lower_on": "actual",
    "intact_on_omit24": "omit24",
    "lower_off": "lower",
}


class PaidComparison:
    def __init__(self):
        evidence = ROOT / "artifacts" / PREVIOUS / OLD_FAMILY
        receipt = json.loads(gzip.decompress((evidence / "funding/holder-14.json.gz").read_bytes()))
        layout = receipt["layout"]
        assert receipt["passes"] and layout["q"] == 43 and layout["h"] == 59
        _, stages, _, private, self.reference, self.reference_map, self.interface = old.construct(layout)
        pre, post = stages["before_24"], stages["after_24"]
        self.stages = {
            "actual": post["actual"], "lower": post["omit_lower"], "omit24": pre["actual"],
            "intact_on": post["private_on"], "lower_on": post["private_lower_on"],
            "intact_off": post["private_off"], "lower_off": post["private_lower_off"],
            "intact_on_omit24": pre["private_on"],
        }
        assert self.stages["intact_on"] == self.stages["intact_on_omit24"] + (old.WINNER,)
        assert self.interface == (3, 5, 6, 22, 24)
        # A private source and its two/three paid constraints meet the actual
        # history only on these five variables. The separate reference meets
        # both only on a subset of them.
        with ExitStack() as stack:
            self.source_domains = {
                which: set(old.projected_interface(self.world(stack, laws), self.interface))
                for which, laws in private.items()
            }

    def world(self, stack, laws):
        return old.World(stack, laws, self.reference, self.reference_map)

    def table(self, world, axes):
        allowed = {}
        for word in old.WORDS:
            state = world.state(old.PRIOR.indicators(axes, word))
            if state is not None:
                allowed[word] = world.parts(state)
        return allowed

    def check(self, candidate):
        law = tuple(candidate["knot"])
        axes = tuple(candidate["axes"])
        slot = candidate["replaced_slot"]
        signs = candidate["lost_by_bin"]
        retained = axes[:slot] + axes[slot+1:]
        assert len(signs) == 2 and set(retained) == set(old.ORDER) - {old.ORDER[slot]}
        parents = {name: set(k for k in stage if max(k) < 31) for name,stage in self.stages.items()}
        for arm, raw in MATCH.items():
            assert parents[arm] <= parents[raw]
        assert parents["intact_on"] - parents["omit24"] == {old.WINNER}
        assert parents["lower_on"] <= parents["lower"]
        quarters, table_differences, positives, restorations = {}, [], [], []
        with ExitStack() as stack:
            for phase, extra in (("before_25", ()), ("after_25", (law,))):
                worlds = {name: self.world(stack, stage+extra) for name, stage in self.stages.items()}
                tables = {name: self.table(world, axes) for name,world in worlds.items()}
                quarters[phase] = tables
                for arm, raw in MATCH.items():
                    if set(tables[arm]) != set(tables[raw]):
                        table_differences.append({"phase":phase, "arm":arm, "matched_raw":raw,
                                                  "raw_only":sorted(set(tables[raw])-set(tables[arm])),
                                                  "private_only":sorted(set(tables[arm])-set(tables[raw]))})
                for word in signs:
                    triple_word = word[:slot] + word[slot+1:]
                    triple = old.PRIOR.indicators(retained, triple_word)
                    positive = old.projected_interface(worlds["actual"], self.interface, triple)
                    assert positive
                    for arm in ("intact_on", "lower_on"):
                        check = old.evaluate_extension(positive, self.source_domains["on"], worlds[arm],
                                                       expect_extension=True)
                        positives.append({"phase":phase, "reading":word, "retained_word":triple_word,
                                          "private_arm":arm, **check})
                    if phase == "before_25":
                        assert word in tables["actual"]
                        continue
                    assert word not in tables["actual"]
                    fixed = old.PRIOR.indicators(axes, word)
                    for raw, off, on, off_source in (
                        ("omit24","intact_on_omit24","intact_on","on"),
                        ("lower","lower_off","lower_on","off"),
                    ):
                        released = old.projected_interface(worlds[raw], self.interface, fixed)
                        assert released
                        allowed = old.evaluate_extension(released, self.source_domains[off_source],
                                                         worlds[off], expect_extension=True)
                        if raw == "omit24":
                            # Necessity of the removed law, for *all* states of
                            # this word. Directly test both mixed-value clauses,
                            # then verify pinned representatives in the paid ON.
                            assert worlds["actual"].state(fixed) is None
                            for state in released.values():
                                assert old.PRIOR.bits(int(state["actual_state_hex"],16),old.WINNER) in ("000","111")
                            on_domain = set()
                        else:
                            on_domain = self.source_domains["on"]
                        denied = old.evaluate_extension(released, on_domain, worlds[on], expect_extension=False)
                        restorations.append({"reading":word,"raw_arm":raw,"off_arm":off,"on_arm":on,
                                             "off":allowed,"on":denied,"passes":allowed["passes"] and denied["passes"]})
        full_tables = not table_differences
        full_intact = all(test["passes"] for test in positives)
        full_release = all(test["passes"] for test in restorations)
        return {"rank":candidate["arm_rank"],"law":law,"axes":axes,"signs":signs,
                "interface":self.interface,"tables":quarters,"table_differences":table_differences,
                "relevant_intact":positives,"restorations":restorations,"tables_match":full_tables,
                "relevant_intact_preserved":full_intact,"all_restoration_switches":full_release,
                "passes":full_tables and full_intact and full_release}
