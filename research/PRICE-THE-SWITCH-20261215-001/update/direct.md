# Pay from the minimum words alone

[Question](../plan/prices.md) · [Minimum-word inverse](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md) · [Count argument](../../KEEP-THE-BLOCK-20261215-001/futures/count.md)

For any whole reachable opening from the eight-name seed let M be its minimum missing words, recorded as the sets of positions carrying a 1. They all have size \(k=N/4\). The following rule acts on M itself. It does not need to expand the other missing words, group inputs from an earlier history or decide which birth is preferred.

Test a proposed pair a,b. Take all partitions of the N names into k classes of even positive sizes with these two properties.

1. Every set choosing one member of each class belongs to M.
2. The two names a,b belong to the same class C.

If there are none, refuse. Otherwise issue six fresh names W. For each retained partition and each choice of one name in each class **other than C**, use either of these completions.

* Pick two distinct fresh members of W.
* Pick one fresh member and one surviving name from C.

Take the union over the answers, allowing duplicates only once. This is exactly the new minimum table. The second option is unavailable at a class consisting just of a,b. Growth itself draws as before. Nothing requires the offered pair or the completion to be selected by this observation.

## The group containing the paid pair

Treat a,b as one piece and all other names as singleton pieces. Test a tuple of binary sums on these pieces, allowing every label to be flexible. It is viable if *both* old words satisfying those labels were missing. For any viable tuple the [affine argument](../../KEEP-THE-BLOCK-20261215-001/futures/count.md) keeps it in a binary affine set of viable tuples cut out by at most k equations, including total parity. Every solution has at least k one labels. Solving on basis columns now forces exactly k independent columns, every one used for the right side. A column of weight at least two in that basis would save at least one of those columns. A zero column contradicts the total equation. The classes of equal columns therefore require odd label sum separately. This is the [minimum-word argument](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md) on the pieces rather than the individual names.

Every preserved witness equation is invariant under complementing all **individual** names. A singleton label toggles and the a,b label does not. Consequently every class of columns has an even number of singleton labels. Restoring the a,b names in one class gives only even classes. Every choice of one name in each class is now an old minimum word. Moreover the two given old words have odd sum in each resulting class. Thus every viable pair of fillings has a *common* partition of the required kind. Mere separate coverage of the two words would not give that conclusion.

Conversely any partition in the test has its whole odd-sum set in the old relation by [the inverse](../../KEEP-THE-BLOCK-20261215-001/scale/recover.md#why-no-extra-word-is-introduced). The two orientations on a,b are then interchangeable at that sum. In particular the proposal is legal exactly when the test retains some partition.

## Which new words have minimum weight

At a new missing word the two old fillings are a viable tuple for these pieces, and W is mixed. For the common partition just proved, all classes other than C have odd sum, and the surviving portion of C has the **same** sum as W. This follows from the old paid sum \(1+p(W)\) and the odd total on C. Remaining words satisfying these conditions and mixing W are missing by the same test in reverse.

A new minimum has \(k+1\) ones. The unaffected \(k-1\) classes each need one and cannot use an extra two because W is mixed. The surviving portion of C together with W therefore gets exactly two ones. Either completion displayed above suffices, and there are no others. This proves that the union is exact at every legal step. Since only its minimum words are kept, a new test must allow **all** compatible partitions there. Restricting the next step to a single inherited partition would be an added choice.

An equivalent fixed-base question is particularly useful. For an old minimum B avoiding a,b, the word with ones on \(B\cup\{a,b\}\) is missing if and only if B chooses one name in each class of one of the retained partitions. Indeed the pair with equal letters has old fillings exactly B and that word. This gives an old-table test for the second completion. The first can be checked directly on the two old minima with opposite payer letters. The partition enumeration can be very large. This argument is about information, with no efficiency claim.
