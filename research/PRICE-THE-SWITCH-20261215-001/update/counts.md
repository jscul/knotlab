# Another reconstruction using just counts on sets

[Direct birth rule](direct.md) · [Why minimum words suffice](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md)

For each set A of old names write \(l(A),u(A)\) for the minimum and maximum number of its members occurring in a minimum missing word. The following exact test uses these numbers, with **all** subsets eligible. It is indifferent to naming, history and which witnesses realize a minimum.

For a proposed set X of ones perform both tests below, once for X and once for its complement.

1. If \(u(A)=l(A)\), require the number of ones in A to be \(l(A)\) modulo two.
2. Consider any list of disjoint sets \(A_i\), each with \(u(A_i)-l(A_i)\le1\), whose counts of ones in the proposed set all have parity \(l(A_i)\). Require
\[
                        l(\bigcup_i A_i)=\sum_i l(A_i).
\]
This says that all those sets can have their minimum counts together in a single minimum word. Individual counts are not enough.

A set X is the support of a missing word if and only if it passes. Use the whole roster in the first test to check total parity.

## Necessity

By [reconstruction](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md), X has odd intersection with each class in a partition for which every independent choice of one member per class is a minimum missing word. When A has fixed count no class can meet both A and its complement. The count of classes contained in A is \(l(A)\), proving the parity requirement. The same partition works for the complement of X.

For each tested set of width one, at most one class can meet both sides since independent choices would otherwise give a range of two. If there is no such class, the fixed count for this partition has to be the low count because its parity is low. If there is one such class, the contained classes already give exactly the low count, and the split class has an even intersection with X in the tested portion. A class split across several tested sets must therefore have a choice outside all its tested portions. Otherwise its total intersection with X would be even. Choose each split class member this way. This gives a single minimum word meeting every lower bound together.

## Sufficiency

Use the actual history for the proof alone. At any reverse step let a current cell C carry its original index set \(I_C\), its number of absorbed reverse steps \(h_C\) and label \(a_C\) as in [the integer identity](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md#why-no-extra-word-is-introduced). For every minimum word the count on \(I_C\) is either \(h_C\) or \(h_C+1\). For the proposed word the label is that count minus \(h_C\) modulo two. If the cell is constant on minimum words its label on the proposed word must have this same value by test 1.

If a constant zero on the tested issue is possible, every cell wholly inside the issue has proposed label zero. Take exactly these cells' sets \(I_C\). All have their low parities with \(l(I_C)=h_C\), by test 1 and the integer identity. Test 2 then gives an actual minimum missing word with zero labels on *all* these cells. By the reverse filling rule this would allow a constant zero on that issue, which is impossible. The same reasoning on the complement excludes a constant one. The identical argument applies at the seed. Its total parity was already checked. These are all the reverse conditions.

Thus, for an old minimum B avoiding the two payers a,b, the one-fresh case in the [birth rule](direct.md) can also be read by applying these tests to \(B\cup\{a,b\}\). In this description the counts on disjoint sets play the role of the constraints on the earlier knots. It is not a polynomial cost bound.
