"""Retrospective literal withdrawal panel for the already sealed winner."""

from collections import Counter
import json

from gate_census import held, mask, obeys, require, word
from readings import OLD_LOST, Project, Q
from replay import HERE, input_archive


def run():
    evidence = json.loads((HERE/"raw_replay.json").read_text())
    terminal = evidence["terminal_paid_winner"]
    require(terminal["rank"] == 834 and terminal["knot"] == [3, 24, 30]
            and terminal["axes"] == [3, 22, 28, 30], "The archived winner changed")
    base, births, _, _, _ = input_archive(evidence["design_revision"])
    original = base + births
    offer, new = tuple(terminal["knot"]), tuple(terminal["axes"])
    diagnostics = []
    comparison = {}
    for i, removed in enumerate(original):
        prior = original[:i] + original[i + 1:]
        row = {"origin": "start" if i < 32 else "birth", "index": i if i < 32 else i - 31, "law": removed}
        for phase, stage in (("before_25", prior), ("after_25", prior + (offer,))):
            with Project(stage) as solver:
                panels = {}
                for name, axes, targets in (("old", Q, OLD_LOST), ("new", new, ("0000", "1111"))):
                    cases = {}
                    for value in targets:
                        state = solver.obtain(axes, value)
                        cases[value] = hex(state) if state is not None else None
                        if state is not None:
                            require(word(state, axes) == value and obeys(state, tuple(map(mask, stage))),
                                    "A retrospective restoration did not retain the literal counterpart roster")
                    panels[name] = cases
                if i == 54:  # real birth 23
                    signed = {v: {h: hex(s) for h, s in solver.table((30,), ("0", "1"), complement=False, more=held(Q, v)).items()}
                              for v in OLD_LOST}
                    comparison[phase] = {"old_words": list(solver.table(Q)), "new_words": list(solver.table(new)),
                                         "sign_30_at_the_old_restored_words": signed}
            row[phase] = panels
        diagnostics.append(row)
    tallies = Counter()
    for row in diagnostics:
        for phase in ("before_25", "after_25"):
            for name in ("old", "new"):
                restored = [v is not None for v in row[phase][name].values()]
                require(restored[0] == restored[1], "The complementary endpoint words do not agree on a static withdrawal")
                tallies[f"{phase}_{name}_pair_available"] += restored[0]
    require(len(diagnostics) == 56, "The registered winner's old-law denominator changed")
    out = {"scope": "Post-selection static withdrawals of the 56 written old knots", "fixed_offer": offer,
           "old_axes": Q, "new_axes": new, "science_revision": evidence["science_revision"],
           "tallies": dict(tallies), "omit23_full_tables": comparison, "rows": diagnostics}
    (HERE/"single_laws.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    result = run()
    print(json.dumps({k: result[k] for k in ("tallies", "omit23_full_tables")}, indent=2))
