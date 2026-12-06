# Original helpers in an immediate further transfer

## Standard statement

Fix one of the six certified birth-66 rosters. Introduce the next
distinction on any held pair of grown names. In the immediately following
birth, reuse that distinction in a knot with two distinct older grown
names. For each of the four positions in (45,48,44,46), require all
sixteen new reading words before the close and exactly two complementary
losses after it. Under literal omission of the recorded birth 66, each
lost word must return through its aligned older missing word alone.

## Nearest known result

The preceding study classified the two-write transfer from birth 64.
Its six positives introduce on original 1 or 19 and close on three grown
distinctions. A canonical source-only test for dropping the youngest
holder at 66 was already negative. The new case distinction covers every
grown introductory pair on all six source rosters, including a pair that
omits the outgoing holder, and each outgoing position separately.
[Prior transfers](../../../research/GROWN-RECURSION-20261205-001I/decision.md)
· [Canonical calibration](../../../research/GROWN-RECURSION-20261205-001/retiring_originals/finding.md)

## Finite obstruction

**Every registered case fails the literal signed condition at birth 66.**
Replacing 48 gives 54 exact two-word shapes, with 66 supported payer
spellings. None restores either sign after the omission. The other three
positions give 96 exact shapes. Fifty-six return through words incompatible
with either older missing sign. The remaining 40 return through the
required word and also through a different older word for the same lost
target sign. Thus none proceeds to the later signed, paid or fixed-original
conditions. [Direct conditional checker](check.py) · [Complete result](result.json.gz)

| Outgoing holder | Raw 16-to-14 shapes | Incompatible older sign, with a literal return | Aligned shapes | No literal return in aligned cases | Aligned return and wrong-word bypass | Pass |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 48 | 54 | 0 | 54 | 54 | 0 | 0 |
| 45 | 36 | 20 | 16 | 0 | 16 | 0 |
| 44 | 30 | 18 | 12 | 0 | 12 | 0 |
| 46 | 30 | 18 | 12 | 0 | 12 | 0 |

There are 192 held pairs on each source, ten with both ends grown.
For each such introductory pair, the direct closing support contains
49 payer spellings before the reading tests. Across six sources that
gives 2,940 supported spellings for each outgoing position, or 2,836
distinct choices when the payer labels on the same closing knot are
merged at a fixed introduction. All 60 introductory pairs pass the
physical fresh gate. Forty-two remain payable in all 23 corresponding
comparisons. For replacement of 48, 42 introductions leave all sixteen
words open and 36 also pay in all 23 histories. Thirty of the 54 aligned
shapes introduce on a pair that omits 48. [Case denominators and exact payers](result.json.gz)

## Exact projection and completeness

Let \(F\) be the old roster, \(A=\{a,b\}\) the introductory pair,
\(C=\{c,d\}\) the closing partners, and \(h\) the next distinction.
Fix a complete old state \(\alpha\) of \(F\) and a value \(s\) of \(h\).
The two writes hold exactly when

\[
(\alpha(a)\ne s\ \lor\ \alpha(b)\ne s)
\quad\land\quad
(\alpha(c)\ne s\ \lor\ \alpha(d)\ne s).
\]

Each disjunction is the not-all-equal condition with \(h=s\). It applies
when the pairs are disjoint, overlap at one old name, or coincide. If
they coincide, the second knot repeats the first and the word table
stays the same. For an introductory table, keep just the first
disjunction. For a closing table, test the existential choices of an
opposite endpoint in each pair against the old roster and the three
retained values. The same formula applies with the old roster replaced
by its literal omission. This uses only old state queries. A closing
with another fresh distinction also preserves every old assignment
because that extra value can always extend the knot. The required closing
therefore has exactly \(h\) and two already held grown participants.

After the introduction, the only paying pairs containing \(h\) are
\((a,h)\) and \((b,h)\). Every other paying pair is old. A supported
closing on \(C\cup\{h\}\) therefore has precisely the old payer \(C\)
if held, and the new payer \((x,h)\) for each \(x\in A\cap C\).
This includes a direct reuse with \(h\) as the third on an old pair
disjoint from the introductory pair. With 22 grown old names and ten
grown held pairs, the count for a fixed \(A\) is nine possible old
payer spellings and 20 possible thirds on each of its two new payers.
The repeated closing \(C=A\) is excluded from both counts.

The checker evaluates the complete post-introduction and closing
four-name tables for all supported candidates whose opening table is
full. Two complementary missing words leave every three-name projection
full, since their restrictions to any three names differ. An older
missing word is all zero or all one. Its three shared coordinates must
therefore have a uniform value on the targeted sign. The direct checker
counts exact losses with nonuniform retained values separately and
states whether they have a literal return.

On a uniform sign, three coordinates of the old birth-66 word are already
fixed by the new target. The old outgoing coordinate is the only
remaining choice. Holding it at the uniform value tests the aligned
return. Holding it at the opposite value tests all wrong-word returns
for that same target. An independent query with it free confirms that the
two tests exhaust all literal returns. Both complementary signs are
checked directly.

## Why the two failures differ

For replacement of 48, every shaped close uses 47 and one of the retained
44,45,46 with incoming 49. It removes 49 zero when those three retained
distinctions are zero. At birth 64 the reading (45,47,44,46) already
excluded 0100. It forces 47 to zero on that same retained sector.
Omitting 66 leaves birth 64 intact. The candidate close would still
require 49 to differ from the two zeros, even if the introduction supplied
a lawful payer. Complementation gives the same obstruction for the other
sign. Eighteen shaped payer spellings preserve the introductory and
closing payer under omission of 66, yet still have this signed failure.
[Primary old-sector checks](result.json.gz)

For a rotated outgoing holder \(x\) in 45,44,46, every sign-compatible
shape closes \(x,47,49\) and removes incoming value one in the retained
zero sector. Omitting 66 admits a correctly aligned assignment with
\(x=0\). It also admits an assignment with \(x=1\), \(47=0\) and the same
retained zeros. The latter satisfies the closure at incoming value one,
while its earlier word has a one at \(x\). For example, on the first
source, introduce 49 on (44,45) and close on (45,47,49).
For target 1000 on (49,48,44,46), the old state **0x147fc01de** with
incoming 49 one gives the aligned source word 0000 on (45,48,44,46).
Old state **0x200147fc01d6** with the same incoming value gives source
word 1000 on those older names. Both satisfy the same two virtual writes
in the 66 omission. The result contains validated old-state witnesses
for each such case and each sign. [Concrete wrong-word returns](result.json.gz)

## Verification and scope

The checker binds the frozen plan and the six independent I source
records by digest. It replays their already archived pair of writes and
reconstructs the registered three comparison histories at 66. It
reproduces the earlier positive from birth 64 using the old-state
calculation, including its exclusive signed return. Its direct
enumeration of every supported closing law differs from the
forced-partner filter used in the canonical preview. The full run
completed in 26.24 seconds on one CPU with a 3 GiB address-space cap.
The evidence is a finite-instance classification and exact obstruction
on inherited rosters. External novelty is unassessed.

The conclusion covers the six archived sources and their immediate
two-write continuations. Longer preparations, other source rosters and
prospectively sampled ancestry remain open. The campaign's unsteered
criterion permits original paying names. The obstruction concerns
retiring them from both writes at these sources.
