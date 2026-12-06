# What a free repeat must distinguish at birth 24

The physical source has 30 distinctions. Only two knots have used 28: its introducing knot J at 20, (14,23,28), and the original restricting knot M at 24, (8,21,28). The intact reading on Q=(3,4,18,25) excludes 0110 and 1001. In the M omission the first sign forces 28=0; in the J omission it forces 28=1. The signs reverse for 1001. Each omission has two complete original inputs per sign, and four full assignments on the 30 distinctions per sign. [All four full assignments and their partners](historical.json)

Fix every name other than 28 to any assignment satisfying the common roster and one of those forbidden words. Each of J and M on its own admits at least one value of 28, since it is a three-name law forbidding only the two uniform triples. The intact history admits no value. The respective allowed sets of values of 28 must therefore be disjoint, nonempty subsets of a two-element set. They are singleton complements. **Flipping 28 alone pairs the complete states in the two omissions**, with every original and every other grown name fixed. Any later law omitting 28 preserves this correspondence while both are read on the common continuation.

If no further law containing 28 has been accepted up to and including the first repeat K, then K cannot remove the old Q words in the M omission while leaving them available in the J omission. A J-preserving repeat therefore requires a further written incidence on 28 by K. The repeat itself can omit 28 if an earlier shared write has distinguished the two assignments. A mere later occurrence of 28 need not do that. For example, if the two other operands are opposite on the relevant states, both values of 28 satisfy that law.

The forward implication is directional. If K omits 28 and some state survives it in the J omission, its mate under the 28 flip must already have failed in the M omission just before K: that mate reads the same three values on K. If K contains 28, a surviving state can instead have a valid mate immediately before K which K itself then excludes. Different states can first fail at different writes; each case can be settled at the reached K without another physical draw.

## Why 28 cannot itself be the next marked reading

Suppose an intermediate target replaces one Q position by 28. Its three retained Q coordinates agree with at most one of the complementary forbidden Q signs. For restoration exclusively through Q, that same sign must therefore occur in each of the three restoring cuts. In the joint M/K omission J remains and requires 28=0 on Q=0110. In the J omission M remains and requires 28=1 there. A single proposed target word cannot assign both values. The complementary Q case gives the same obstruction. This holds throughout every continuation from this marked source and for all four slots. It does not rule out 28 occurring as a partner in a successful knot whose reading uses another holder.

The two archived birth-25 rosters illustrate the distinction. The observed (0,21,22) removed all four full assignments per sign in both omissions. The recorded alternative (0,21,28) removed all four in the M omission and retained all four in the J omission; each surviving state's mate was valid up to 24. In the historical fixed-stage census, all 36 semantic repeats preserving both the J and D source signs contained 28, including all 13 passing the physical stage check. On the given alternative, all 12 old-holder/slot panels still admit all 16 physical words. Holder 27 has one conditionally possible bit at the compatible Q sign across MK,D,J, 29 has both, and 28 has none. There is no claim here about later offers on the archived alternative. [Literal full-state changes](historical.json) · [Per-holder signed source inputs](eligibility.json)

## Reading the released histories

The checker records the first physical 28 incidence, the first counterexample to the full-state flip in each direction, any reduction or disagreement in the sets of complete original inputs, and the first complete loss of Q under each omission. It checks all prefixes through the first K or the repeat cap. Having the same projected originals does not prove that each full extension has a valid mate. A mismatched full assignment may also disappear after more laws are written. Vacuous truth after a cut loses every state is recorded separately from live correspondence.

For a full-state check, a shared receiving law omitting 28 already holds in the flipped state. For every other receiving law the solver asks explicitly whether a source state satisfying the signed Q can make the flipped triple 000 or 111. A positive answer is checked literally on both full assignments. The absence of a counterexample across the receiving laws proves the directional implication on that finite roster. For survivors under J, the checker also asks at which specific post-24 birth their mates first cease to satisfy the M-omitted history, requiring all earlier laws on the mate. Each signed original may admit several such completions. This is a partition by full states; its projected input counts need not add.

Run the source comparison from the repository root.

```sh
.venv/bin/python -B research/FREE-FROM-BIRTH-24-20261205-001/analysis/flip.py --write
.venv/bin/python -B research/FREE-FROM-BIRTH-24-20261205-001/analysis/eligibility.py --write
```
