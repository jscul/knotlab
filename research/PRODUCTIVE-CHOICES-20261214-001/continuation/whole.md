# One family and several families give different limits

**Correction.** The [earlier one-bit decision](../../SECOND-KIND-20261214-001/decision.md) states its proved result for one closed set correctly. Its closing claim about *any* set of whole births goes too far. Four disjoint payments on the eight original names already suffice. There is no need to change the law.

Let $p$ denote parity, and let a mixed word contain both letters. The [one-bit proof](../third/proof.md) uses a connected collection of knots on **each** side of the reading. The hidden names are held twice. On either side the odd rows alone can fit the entire required parity class of assignments to the shared names. Thus if a specified inside word can be missing at all, the only other information needed about that word by the outside is its parity. Empty answers are excluded. Those hypotheses hold for the descendants of one six while all their uses have stayed inside.

## Four births

Pay four disjoint pairs of original names for $A,B,C,D$. The missing words are precisely four mixed sixes of even total, excluding the case where all four are odd. In the backwards test, the paid pairs can take all orientations at the sums required by their sixes. Constant originals would yield an allowed completion. They are possible exactly when all four sixes are odd. A purported earlier payment failure would also have left no missing word here. Now read $A,B$ against $C,D$.

| Inside parities | Outside parities that give missing words |
|---|---|
| 00 | 00 or 11 |
| 11 | 00 |
| 01 or 10 | 01 or 10 |

Those are three **nonempty** outside readings, with every listed word mixed in each six. The first two rows even have the same inside total. Any pair in this full list can flip together at some missing word: choose a third or unmarked group even, hold the marked tails mixed and adjust the total. So the four sixes are in one part of the permission test. Each side is a union of whole births with separate ancestry after the seed.

## No constant bound even with a connected inside

For $n\ge1$ obtain $n+1$ full sixes at one total: start with the seed double, then repeat $n-1$ times three crosses on two full groups. Each use leaves two mixed triples and makes three mixed sixes. Reserve the last fresh six $Q$. In each other six use two disjoint doubles to make $U_i,V_i$, leaving the original pair $A_i$. This is $5n-2$ births. All older knots and all $U_i$ are inside. Only the final $V_i$ knots and $Q$ are outside, each with all six fresh names. These outside knots were never used as parents. Every inside knot has a chain of older inside knots back to the seed. The outside has $n+1$ separate knots.

The [two-double calculation](../../PAYING-TWENTY-TWO-20261214-001/price/limit.md) gives an exact description. Besides one fixed total, the triples, all sixes and $Q$ must be mixed, and in each group

$$
 M(A_i)\quad\text{or}\quad p(U_i)=0\quad\text{or}\quad p(V_i)=0.
$$

Here $M$ means mixed. Every old group can fit all needed parities, so the prefix is legal. Every name in a group has a one-letter flip at some choice of the other letters. For a name of $A_i$ take $U_i$ even. For a name of a six take $A_i$ opposite, holding the five other letters mixed. Co-flip with $Q$ at the common total, choosing orientations of these two letters. This puts all the names in one complete menu.

For each subset $S$ of the indices, keep the triples fixed and mixed. For $i\in S$ set $A_i$ equal and $U_i$ mixed odd. For $i\notin S$ set $A_i$ opposite and $U_i$ mixed even. **The inside total stays exactly the same**, since every contribution is odd. The outside sixes $V_i$ must be even just at the required indices, with the other parities free, and $Q$ can always fit the total. The outside word with only $V_i$ odd among the $V$ groups tests membership of $i$ in $S$. Thus there are at least $2^n$ different nonempty readings. Even the opposite orientation has at least $2^n$: the possible parity subsets of the $V_i$ with $Q$ adjusted give as answers the distinct collections of $S$ disjoint from those subsets.

**Exact number.** For an arbitrary inside word giving a nonempty answer let $S$ consist of the indices with equal $A_i$ and odd $U_i$. The only tests of the outside word are mixing in every six, the total and whether the set of odd $V_i$ avoids $S$. For $n\ge2$ any $S$ admits both inside parities by varying one of the earlier mixed triples. At either parity the table of which subsets avoid one another has all rows distinct and all columns distinct, as seen on its singletons. Opposite total parities require disjoint outside words. There are exactly $2^{n+1}$ nonempty readings in either direction. At $n=1$ there is no triple. Only the empty $S$ admits both inside parities. This gives three nonempty readings in either direction. [Independent count](../regenerate/independent.md#exact-stock-readings)

**Actual use and limit.** Pay a name of $V_i$ against a name of $Q$. At a fixed inside word above there is a missing word after the payment exactly if $i\notin S$. Indeed the backwards test tries both parities on $V_i$. When neither is barred, mixed tails on the two groups, even choices on all other $V$ and a mixed receipt fitting the total work. Without fixing the inside, the payment is always possible. This is a distinction between completions. A different [matched physical switch](../arms/proof.md) makes an unconditioned meeting change by changing one actual earlier choice. The [product test](../binding/proof.md) uses the difference for a further decision.

The [physical checker](check.py) uses the full exterior relation after every payment. For $n=1,2,3,4$ it checks one word for every pair of masks, all $2^n$ resulting distinct profiles and a fixed survivor assignment after each actual $V_i$–$Q$ probe, always starting the probe from the same prefix. [Saved answers](checks.json). No choice of a fixed word is counted as an act of the growth law.
