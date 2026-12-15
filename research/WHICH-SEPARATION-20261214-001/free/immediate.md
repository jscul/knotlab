# Near and late predictions have opposite signs

Use the [same event and two choices](prediction.md). In a large pure ordinary part of size v let a be the number of names belonging to triples, \(0<a<v\). Conditional on this part paying, the first loss pattern occurs on exactly the \(a(v-a)\) pairs from a triple and another group of size at least four. An internal double causes no old loss in this ordinary stock. A cross of two triples separates two pairs and has the wrong loss pattern. The other crosses separate none. On a qualifying split there are two separated old names, \(b=v-4\) former partners and six fresh names. The latter two sets stay in the same part of size \(v+2\).

Thus this one part contributes to the immediate chance of the two-payment event, including every competing draw, exactly
\[
     \frac{2a(v-a)}{N(v-1)}\,
     \frac{v+2-30/(v+1)}{N+4}.
\]
The subtracted term is for choosing two fresh names. Other parts contribute additively. Old names from the wrong part cannot be used at the second payment to meet the stated event.

Choose the initial proportions in the favorable-swap proof so a positive fraction are members of triples and that fraction is strictly below one half, by a fixed margin. This is possible with the stock in [the supply calculation](supply.md#a-proportion-of-all-births) by leaving enough untouched whole sixes. Its bounds on the conditional mean and the number of swaps do not require that triples be a majority. A bounded number of preparatory swaps keeps both fractions below one half for large v. The actual X result has three more triple members than the Z result and the same v. Therefore

* X gives strictly **higher** probability of this event immediately,
* X gives strictly **lower** probability of the same event at every sufficiently late rank, with all draws free.

Exactly these two inequalities hold again after [fourteen common payments](prediction.md#one-earlier-choice-after-use) have spent every slot of W and Q. The comparison of late probabilities at the earlier rank includes all ways the future may develop, even those that never use W this way. The statement is not a monotonicity assertion, nor does it give a time at which the probabilities are equal.

The entropy proof for identical successful occurrences in the [late prediction](prediction.md#a-lower-bound-under-the-actual-weighting) now applies to this immediate one too. The increment for one swap in that observation is bounded below by a positive constant times \(N^{-2}\) for the fixed favorable v. Revealing even an approximation to the immediate chance within a sufficiently small fixed multiple of \(N^{-2}\) therefore separates its possible counts given the exposed record. The entropy lower bound of \(\tfrac12\log_2 n-O(1)\) does not depend on infinite precision. It does require precision increasing with n. Aggregate uncertainty in the number of equally priced swaps is of order \(\sqrt n\), so their one-outcome probabilities can differ by very little.
