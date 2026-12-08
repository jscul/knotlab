# Steps from the old third to the paying pair in the known paid joins (step 1)

Computed (`steps.py`, `steps.json`); preliminary, part of SELF-LAYER-LAW-20261208-001.

A step is one shared knot. For each paid depth-two join (the 67 ladder joins READER-GUARD checked part by part, and the two
archived joins at 47 and 139 originals) the old writes that make the join are the joining write and its two part closings.

| Most steps a join needs, over its three old writes | Joins (as written) | Joins (best order) |
|---:|---:|---:|
| 1 | 0 | 1 |
| 2 | 1 | 6 |
| 3 | 26 | 32 |
| 4 | 37 | 29 |
| 5 | 5 | 1 |

"Best order" reads each write on the stage just before the joining write with that write left out, a bound no order of
the same knots can beat. So every depth-two join but one fits a law whose old thirds lie within four steps of the paying
pair, and 39 of 69 within three. The other old writes on the same tapes sit at the same distances (mode 3), so on these
bases of 47 to 139 originals four steps is close to no restriction: the bound matters only on a history that keeps
growing.

**Depth three needs more.** The archived depth-three join (139 originals, birth 22) closes with its third 6 steps from
the paying pair, and it is the last write, so no order helps. The shortest route runs through the shared original of the
two halves: each half's output is 3 steps from it. In the every-depth construction (FIFTH-JOIN-TAIL) the two halves of
each level meet only at that original, and a new output is born beside the previous one, so the third of each combining
write is expected to lie farther from its pair as the depth grows (by hand; not computed past depth three). A law with a
fixed bound on the steps can host this family only to the depth that bound allows.
