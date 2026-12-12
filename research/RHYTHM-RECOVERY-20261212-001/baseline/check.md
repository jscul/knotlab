# The unchanged preference after one interruption

Start on the affirmative seven-knot record. Make the two opening crosses
`(33,39)` and `(34,40)`, producing `U = 45–50` and `V = 51–56` from
`F = 33–38` and `G = 39–44`. The resulting 40 available names give
780 unordered pairs. Of these, 576 are legal, in 23 physical symmetry
classes. The unchanged preference would already accept 48 of these
pairs, comprising one whole interruption class.

For every class, write one representative as the extra birth. Transport
that write to every other pair in the class by a bijection of the
original physical names, preserving all shared names and availability.
Read the old preference directly from its two-inspection implementation
and compare every subsequent pair with the physical menu. The menus
come from the decision diagram of the actual projected constraints.
A separate projection from the unordered knots checks each representative
record. Directly conjoining and projecting a trial knot checks one
representative per accepted alternative. A renaming and a shuffle of
each unordered record preserve the rule's complete accepted list.
[Unchanged reader](../../CHOOSING-PARTNERS-20261212-001/local/read.py)

| First decision after the interruption | Interruption classes | Labeled legal interruption pairs |
| --- | ---: | ---: |
| One legal symmetry class of choices | 16 | 379 |
| Two inequivalent, legal classes of choices | 4 | 141 |
| Silence | 3 | 56 |
| Any illegal choice | 0 | 0 |

The four ambiguous lists arise at interruptions `(12,16)`, `(12,27)`,
`(12,45)` and `(27,45)`. Silence occurs at `(16,35)`, `(16,41)` and
`(35,41)`. Each silent record has 718 legal physical pairs. Thus the
unchanged rule alone fails to guarantee a next write, let alone
recovery, from these starts. The last example is a third cross on
the very same original groups F and G. [Exact decisions](results.json)

## Compatible orders

For each of the 23 interrupted records, consider all 120 seven-knot
subrecords. Retain those physically isomorphic to the affirmative
start and test each assignment of F and G and each order of the
remaining births. The first two must be actual crosses on those F
and G. The result is 52 distinct marked interpretations. Twenty-one
class representatives give two orders, one gives four, and one gives
six. Replaying each interpretation recovers the identical allowed
relation and the identical decision after transporting names.

The four-order case is `(12,13)`. The extra double can be the one
displayed as H or the earlier double on the same holder. In the
third-cross case `(35,41)`, each of the three equivalent outputs can
be H. The reader is silent in all six orders.

## Three selected paths and a supplied recovery

In each of three paths choose the least named pair among those accepted
by the old rule. This convention selects a test path. On that path
observe pairs of successive post-interruption births while both of
their six-name outputs remain wholly available. Test all 36 crosses.
For a later meeting, require use of both first groups after the
refusal and both later groups to descend from the first comparison.

| Extra birth in the displayed history | Result on the selected path |
| --- | --- |
| Double `(21,22)` in a separate part | Refusal at write 4, meeting at write 7 |
| Cross `(35,45)`, which the old rule would select itself | Refusal at write 3, meeting at write 6 |
| Double `(49,50)` on the first opening output U | Both comparison values occur, with no pair meeting the ancestry and use test on this path through 15 writes |

The third row is one path through the old preference. The checker
continues to test the actual comparison after the physical role
differs from the original prescription.

The silent third-cross record also admits a supplied legal recovery
using `(36,45)`, `(37,38)`, `(63,64)`, `(69,70)`, `(65,75)`,
`(66,76)` and `(67,68)`. The first comparison yields zero of 36
crosses at write two, and its first group admits odd parity in a
missing word. The later comparison yields all 36 crosses at write
seven. Both first groups have actually been used, and the later
groups descend from the first side of the refusal. The first supplied
pair is role-informed. In the displayed order name `45` belongs to U.
In another compatible order its holder can be H. This path establishes
existence for the displayed roles. [Physical paths](results.json)

## Replay

From the repository root with the prior replay's Python environment, run

```bash
set -o pipefail
/usr/bin/time -f 'pilot %e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/RHYTHM-RECOVERY-20261212-001/baseline/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 60s prlimit --as=536870912 -- \
  env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/RHYTHM-RECOVERY-20261212-001/baseline/check.py \
  | cmp - research/RHYTHM-RECOVERY-20261212-001/baseline/results.json
```

The four-class pilot took 1.31 seconds and peaked at 64,228 KiB.
The full run took 9.14 seconds and peaked at 120,708 KiB under a
512 MiB address-space cap. The first-decision census covers every
interruption in the specified record. The later paths are bounded
physical examples with the choices stated above.
