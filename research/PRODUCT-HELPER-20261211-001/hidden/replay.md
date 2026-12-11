# Replay with the products hidden

The [checker](check.py) uses the [earlier physical roster](../width/check.py)
for the five-seed start. That replay wrote through H at (T+1).
This check completes the first interior R from (T) and writes
the legal H advance to (T+2) using that R. It then reads the
names in the [frozen order](../hidden_design.md), keeping guide V
observations at 1, 2 and 4 when present. All other names are
quantified away.

An allowed-state solver reads every word up to the complement
symmetry of the physical not-all-equal knots. The canonical
`knotlab check` verifies K1–K3 on each exact projection. Under
each physical deletion, all originally allowed words still
extend because every remaining constraint is from the original
roster. The solver tests both originally forbidden words
against that full surviving roster.

| Terminal count | Observed names | Physical knots | Allowed words | Words after either birth or H use deletion | Words after either Q use deletion |
| --- | --- | --- | --- | --- | --- |
| 2 | 7 | 75 | 126 | 128 | 126 |
| 4 | 9 | 139 | 510 | 512 | 510 |
| 8 | 11 | 289 | 2,046 | 2,048 | 2,046 |
| 16 | 13 | 515 | 8,190 | 8,192 | 8,190 |

Each intact reading excludes just the word with all earlier
observations equal to one and final word `001`, plus its
complement. All 28 selected birth deletions and all 28 H use
deletions release both words. All 28 Q use deletions retain the
exact original exclusion, including at the return from 4 where
the next guide V is hidden. Each intact reading passes K1–K3.
Each released full reading fails K1 and passes K2 and K3.

Adding `V(8,56)` to the terminal-8 comparison gives a
12-name reading with 4,092 words. Each old allowed word admits
both values at the extra name. Adding the same observation to
the terminal-16 comparison gives 16,374 of 16,384 words. In
that case the earlier subset of observations suffices for the
added V condition. Both added-name readings fail K2, since
forgetting V at 8 recovers the original constrained relation.
These are projections of actual single-producer rosters.

The [recorded replay](checks.json) took 1.214 seconds under a
1 GiB address-space cap. The terminal-2 pilot took 0.075 seconds.
Run from the repository root.

```sh
prlimit --as=1073741824 -- env PYTHONPATH=tools .venv/bin/python -B research/PRODUCT-HELPER-20261211-001/hidden/check.py --pilot
prlimit --as=1073741824 -- env PYTHONPATH=tools .venv/bin/python -B research/PRODUCT-HELPER-20261211-001/hidden/check.py
```
