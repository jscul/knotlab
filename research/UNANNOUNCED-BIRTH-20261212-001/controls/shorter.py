"""Replay the referee's alternative on the same families as the main rule."""
import argparse
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from types import SimpleNamespace

root = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("scoring", root / "replay/check.py")
score = module_from_spec(spec)
spec.loader.exec_module(score)
reader = score.load("physical", root / "selection/read.py")


def completion(ordinary, earlier, audit):
    t, trace = ordinary.copy(), []
    audit.options(t, ((score.V, score.I), (score.V, score.J)))
    r, _ = score.take(t, score.V, earlier, "both possible openings", trace)
    audit.options(t, ((score.K, score.K),))
    s, _ = score.take(t, score.K, score.K, "use last ordinary group", trace)
    first = audit.compare(t, r, s, False)
    audit.options(t, ((s, s),), [first])
    a, _ = score.take(t, s, s, "use second refused group", trace)
    before = t.copy()
    audit.options(t, ((r, r),))
    b, _ = score.take(t, r, r, "first product", trace)
    audit.options(t, ((r, r),))
    c, _ = score.take(t, r, r, "second product", trace)
    last = audit.compare(t, b, c, True)
    audit.inspect(t, set(), [last])
    score.swapped_siblings(before, t, b, c)
    parents, ancestors = score.current_ancestry(t)
    assert {score.U, score.V} <= ancestors[r]
    assert all(score.F in ancestors[i] for i in (r, s, b, c))
    assert parents[a] == (s, s) and parents[b] == parents[c] == (r, r)
    # 6 is the last knot of the seven-knot preparation, indexed from zero.
    assert score.K < r < s < a < b < c and c - 6 == 10
    return dict(pairs=trace, refusal=first, meeting=last,
                births_from_start_or_matching_extra=[c - i for i in range(6, score.K + 1)])


def verify(pilot):
    audit = score.Audit(SimpleNamespace(read=reader.read_short))
    prefixes, _ = score.ordinary(audit)
    ends = [completion(prefixes[-1], earlier, audit) for earlier in (score.I, score.J)]
    cases = json.loads((root / "replay/results.json").read_text())["off_prefix_recoveries"]
    assert len(cases) == 124
    totals = Counter()
    remaining = []
    for entry in cases[:1] if pilot else cases:
        case = entry["case"]
        slot = case["slot"] - 1
        t = prefixes[slot].copy()
        t.write(case["chosen_pair"], "extra")
        paths = score.beyond_prefix(t, slot, audit)
        assert json.loads(json.dumps(paths)) == entry["recovery_branches"]
        costs = {len(p["schedule_after_recovery_starts"]) for p in paths}
        assert len(costs) == 1 and costs <= {8, 9, 10}
        totals[costs.pop()] += 1
        remaining.extend(h["remaining_births"] for p in paths for h in p["all_compatible_role_checks"])
    return dict(ordinary=ends, off_prefix_classes_by_additional_births=dict(sorted(totals.items())),
                max_with_swapped_role_dates=max(remaining), counts=dict(audit.counts))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--pilot', action='store_true')
    print(json.dumps(verify(cli.parse_args().pilot), indent=2))
