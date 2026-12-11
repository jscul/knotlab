# Physical replay of successive relations

The [registered comparison](../instrument.md) uses the
[predecessor's physical replay](../../PRODUCT-HELPER-20261211-001/referee/replay.py)
with both starts. The two runs keep the replay's completed
writing order through the return from 4. For each reading,
the full relation is read at the first completed write of
its last H name. The solver also checks that every later
write leaves that reading the same. The old seven-name
relation is the [closed predecessor's example](../../PRODUCT-HELPER-20261211-001/hidden/proof.md).

Use the common ordered names H(1,0), the initial A(1,5),
V(1,5), V(2,14) and H(3,0). Read the remaining names after
them in the following order.

| Names read | Remaining names in order | Last write, five-knot start | Last write, six-knot start | Intact words |
| --- | --- | --- | --- | --- |
| 7 | R₁(3,7), H(4,0) | 75 | 76 | 126 |
| 8 | R₁(3,7), B(4,20), H(5,0) | 135 | 136 | 254 |
| 9 | R₁(3,7), B(4,20), R₀(5,15), H(6,0) | 139 | 140 | 510 |
| 10 | R₁(3,7), B(4,20), R₀(5,15), R₀(6,10), H(7,0) | 143 | 144 | 1,022 |

The sole exclusions are the word starting `1111`, ending
in `1` and having zeros in between, and its complement.
Each intact reading passes K1–K3 in canonical
`knotlab check`. The separate solver also recovers all six
mixed words on every one of the 143 or 144 written not-all-equal
knots in the largest tested prefixes.

For each of the six earlier-to-later choices and each start,
omitting either knot writing the earlier H output frees both
readings. The checker encodes the intact earlier table with
two clauses, one for each of its forbidden words, and adds
only those clauses on the original names. All the earlier
allowed assignments are admitted. The later reading is
exactly the intact one. The restored eight-name reading
matches the table used as the donor for the nine-name
repair, word for word. The seven-name table also restores
the nine- and ten-name readings directly. Each one-name
omission from the earlier table
gives a full proper projection and supplies no constraint.
Restoring any such projection leaves the later reading full.
Replacing the removed physical knot also restores the
intact later reading.

The fixed-letter results distinguish the two repairs. In
each row the counts are the same for either value of a with
b opposite a.

| Later reading | Intact or physical replacement | Cut | Whole earlier relation restored |
| --- | --- | --- | --- |
| 8 names | 232 | 248 | 247 |
| 9 names | 480 | 496 | 495 |
| 10 names | 976 | 992 | 991 |

The 15 extra words per sign remain possible after the
whole-relation repair. Forgetting the pair gives exact
restoration because those words already extend in the
other sign in the intact system. Each tested Q omission
keeps both fixed-letter relations and the full projection.

Either physical omission in the writing of H(2,0)
removes the common implication into H(3,0). Adding the
earlier table then preserves that table while the later
reading has every word. For each formerly forbidden
later word, the solver found an extension with a opposite
its common first four letters and with the old donor
output equal to a. Removing all operating knots in the
actual recorded ancestry of the donor gives the same
failure to restore. This comparison removes 70, 122
or 134 operating knots for the three tested donors and
keeps the initial facts and every written name. The
positive result relies on the earlier common implication
remaining in the context.

The capped pilot took 0.461 seconds and the [recorded
full replay](results.json) took 3.526 seconds. Run from the
repository root.

```sh
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/RELATION-RETURNS-20261211-001/logic/check.py --pilot
prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B research/RELATION-RETURNS-20261211-001/logic/check.py
```
