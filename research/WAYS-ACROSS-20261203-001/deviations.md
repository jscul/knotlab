# Deviations recorded before each run

- 2026-12-03, before `run_b.py`: the frozen window rule takes R as the source's steps to the nearest rim member. A
  corner source (an extra member or a pure sum) lies on the rim, so R would be 0 and the window [4, 16]. Every source
  of one structure therefore uses the balanced member's window. The balanced member of a roster is taken as the
  member whose greatest witnessed steps to the extra members is least (ties to the least name), which is the graph
  centre on these rosters (an extra member is the farthest member from every sum), and avoids a full eccentricity
  scan of 12,349 members at m = 4, round 41 (R1: the roster there has 12,345 members).
- 2026-12-03, after the close consultation (the advisor found it): the first `run_b.py` read the four-chain roster at
  round 32, not 41. The growth engine stops after the first round that leaves more than 50,000 knots (`kwr.py` 51),
  the history has 52,492 knots at round 32, and `run_b.py` read the last round grown without a check. `b.json` of that
  run (5,988 members, R = 7) is kept as `b_round32.json`. The rerun raises the engine's knot bound to 400,000 for this
  read only and asserts the round reached, so the four-chain roster is read at round 41 as frozen. The same rerun adds
  one reading not frozen: the exponent read from the count at exactly k steps (1 + its slope on [2, R]), since the
  slope of the cumulative count lags on small windows (the advisor's point). Part A reached every round it read.
