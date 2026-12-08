# Steps from the old third to the paying pair in the known paid joins (step 1)

Computed (`steps.py`, `steps.json`); part of SELF-LAYER-LAW-20261208-001. Corrected after the advisor's review: the first
version counted 18 rows of one supplied ten-birth history as separate joins and read only the three writes that make each
join (see Correction).

A step is one shared knot. For each paid depth-two join (the 67 ladder joins READER-GUARD checked part by part, all
valid, and the two archived joins at 47 and 139 originals; 53 distinct histories once rows with the same lower and the
same births up to the join are merged), the joining write and its two part closings are read on the stage before each,
with the paying pair a pair of the knot held before it; the ancestry adds the earlier upper old writes holding a pair of
one of those three knots.

| Most steps a join needs | Three writes, as written | Three writes, bound over orders | With ancestry, as written |
|---:|---:|---:|---:|
| 1 | 0 | 1 | 0 |
| 2 | 1 | 6 | 0 |
| 3 | 26 | 32 | 18 |
| 4 | 21 | 13 | 27 |
| 5 | 5 | 1 | 8 |

The bound over orders reads each write on the stage just before the joining write with that write left out; no order can
do better, and the bound need not be met. So a law whose old thirds lie within four steps of the paying pair holds 45 of
the 53 joins with their ancestry as written, and five steps hold all. The other old writes on the same tapes sit at the
same numbers of steps (mode 3, up to 8), so on bases of 47 to 139 originals a bound of four or five steps restricts little; it
matters only on a history that keeps growing.

**Depth three needs more.** The archived depth-three join (139 originals, birth 22) closes with its third 6 steps from the
paying pair, and it is the last write. The shortest route runs through the original the two halves share, each half's
output 3 steps from it. In the every-depth construction (FIFTH-JOIN-TAIL) an output's only knots at its join are
(p, u, h) and (u, h, v), so by the advisor's count (by hand) a depth-j output lies about j/2 + 2 steps from the shared
original and the combining third 6, 6, 8, 8, 10 steps from its pair at depths 3 to 7: a fixed bound of r steps hosts the
family only to depth r − 2.

**What follows for the law.** A third drawn uniformly among the names within r steps cannot give the protected-attempt
argument a chance bounded after every past when r ≥ 2 (the advisor's counterexample: a fan of K² pairs two steps from a
fresh name), and a fixed r caps the depth. The study therefore draws the old third as the end of a walk from the paying
pair, of random length (A477), which removes both limits.
