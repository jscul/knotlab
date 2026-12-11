# The whole binding at the saved stages

The whole binding selects `X` at the saved choices and survives its use
by the Q claim. It ceases to select a unique partner when the first
advance of `X` finishes. The second advance also matches. The actual
offer to the earlier H remains the pair with `X`. This is the same in
both starts at `T=4,8,16`. [Instrument](../instrument.md) · [Saved order](../../RELATION-RETURNS-20261211-001/partners.py).

## The compared stages

Write `Z₁` and `Z₂` for the first and second advances of `X` in this
table. Each complete output outside the two earlier readings is tried
with each of its own two inputs. The saved stages have 56, 128 and 238
such candidates at the three counts, including candidates already used.

| Stage | Full matches | Actual eligible partner |
| --- | --- | --- |
| Just before X finishes | None | None |
| Saved choice | X | X |
| Advance of Y, claim and finish | X | X |
| P and Q, each claim and finish | X | X |
| First advance of X, claim | X | X |
| First advance of X, finish | X and Z₁ | X |
| Second advance of X, claim | X and Z₁ | X |
| Second advance of X, finish | X, Z₁ and Z₂ | X |
| First advance of X with Q pending, claim | X | X |
| First advance of X with Q pending, finish | X and Z₁ | X |

The full record has 14 stages per configuration. All tentative writes
are checked against the unordered reader before they are made. Its
independently read offers score the finished stages. The earlier H's
next target is vacant throughout. In the Q-pending branch, Q remains
unfinished even after the first advance of X finishes.

## The smallest conflict in actual names

In the five-knot start at `T=4`, the earlier products are names 21 and
65, the initial A is name 5 and the common finishing name is 1. Both
of its letters are tested. These are the three measured lists at the
second finish.

| Output read | Names in the exact projection |
| --- | --- |
| X | `1, 5, 21, 65, 125, 129` |
| First advance of X | `1, 5, 21, 65, 129, 163` |
| Second advance of X | `1, 5, 21, 65, 129, 165` |

Each lacks only `011110` and `100001`. For X the successful input
is its V, name 125. Both advances instead use X, name 129, as the
successful input. In the second advance, taking its other input 163
leaves both proposed missing words available. The advance of Y has
additional missing words for either of its inputs. Q admits both
proposed missing words whichever of its inputs is measured.
At `T=8,16` the successful relations have seven and eight names
respectively, and the same complementary form.

Each accepted relation passes K1–K3 in knotlab on its exhaustive literal
projection. At the common solution take `a` zero, the other common name
one, each initial third and completed signal zero, and each private
claim distinction one. Every measured name flips alone there. This
uses distinct inputs at each claim, including the pending claims that
appear in the comparison.

## Recovery and controls

The two earlier projections identify each H output as the other name
agreeing with `a` in both missing words. The repeated starting pair and
its overlap with the two lists identify `a`. For each live stage the
checker decodes completed makers and pending claims directly from the
unordered triples. It starts with the original thirds. In a remaining
claim, two already recognized inputs leave one possible private name.
The finish with that name recovers the completed output, if present.
This reconstruction agrees with the independently scored reader.

After setting aside `a` and the recovered H outputs, the test removes
earlier products with two original inputs or a pair in which one input
directly made the other. It recovers precisely the earlier selected
products in every stage. Among their inputs exactly one original third
occurs, the initial A. In the first example the earlier H names are
29 and 77, and the recovered A is 5. The candidate test takes the
resulting earlier requirements as a set. Its recovery uses the supplied
list membership and the actual physical production information.

Each supplemental filter gives the actual offer set on all 84 stages.
The first rejects a match with one production input used directly to
make the other. The second rejects a match with an immediately matching
input. The third rejects a match with any matching production ancestor.
Both advances of X are removed under all three controls. These tests
use actual input identities. The direct condition by itself admits
completed Q and other refused outputs. In the smallest five-knot case
it leaves 12 candidates before X finishes, 13 at the saved stage and
15 after Q finishes. Completion and ancestry refer to actual productions.

## Reproducibility

There are 1,895 checks of distinct noninitial writes and 23,764
candidate-input checks on the original stages. The input checks are
repeated on permuted names and shuffled physical triples. The 108
successful input tests count witnesses before grouping by candidate.
Both required exclusions are queried for every distinct list. For
each potential match the remaining words are enumerated as well.
Renaming transports the recovered requirements, match sets, offers
and exact recorded word tests. The initial one-start pilot took 0.42 s.
The full retained run took 24.69 s and 28,628 KiB peak resident memory
under a 256 MiB virtual memory cap. [Checker](check.py) · [Stages, names, words and counts](results.json).

```bash
(ulimit -v 262144
.venv/bin/python -B research/WHOLE-CHOICE-20261211-001/replay/check.py)
```
