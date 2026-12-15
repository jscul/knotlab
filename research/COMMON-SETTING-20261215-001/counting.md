# Where the number comes from

**Standard statement.** Given the Boolean tests in [the reconstruction](inverse.md), all absolute pair counts and uniform transposition-loss fractions follow by counting on a recovered tree. The choice of measure is separately testable. This uses ordinary [sum and product elimination](https://web-static-aws.seas.harvard.edu/courses/cs281/papers/frey2001factor.pdf) on a tree from the literature. The representation is recovered from qualitative answers.

## Counting local extensions

Use one copy of each **distinct** missing word. An internal link bit is already determined by the living letters on either side, so local fillings have no hidden multiplicity. In particular there is no factor for how many past sequences, orderings or proofs of incompatibility could have led to a word.

For a pair i,j, let \(H_{ab}\) be the set of exterior words that give a missing word with these two letters fixed to \(a,b\). Write \(Z=|H|\), \(K=|H_{01}|+|H_{10}|\) and \(J=|H_{01}\cap H_{10}|\). Then
\[
 C_{ij}=2^{N-1}-K,\qquad d_{ij}=(K-2J)/Z .
\]
The first equation subtracts missing disagreements from all binary disagreements. In the second an exterior allowing **both** orientations in H contributes twice to K but neither word is lost. Equal letters never contribute. The qualitative permission for a common setting does not by itself tell how many such settings there are. It is the pattern across the roster that determines the factors used to count them.

Compute Z without fixing any letters, and the two counts in K with the indicated two leaves fixed. At a site pass to its parent, for each of the two possible link bits, the sum over admitted local rows fitting that bit of the product of the counts arriving from the children. Reverse the bit on an opposing link. At an unrestricted leaf the two messages are one and one, at a fixed leaf one and zero in the appropriate order. Sum at the root and multiply the independent part totals. The two-name part is handled directly.

To compute J fix 01 at i,j in the first copy and require 10 in the second **on that same exterior**. Across different parts this is impossible by parity. Otherwise the second internal settings are forced by the first. At every site on the i,j route keep a row only when the row with those two route places reversed is admitted too. Use exactly the same recurrence. The two-name case also obeys this rule. By induction the products combine disjoint choices, and the sums have disjoint terms by uniqueness of internal bits. This proves the algorithm without tabulating any entire H.

For a direct bound, the number of sites is linear in N. C and T have bounded arity. At P a two-entry running sum tracks even and odd parity. At Q there are at most as many admitted rows as incident places, and a product for each is enough. Thus even recomputing every product separately costs at most order \(N^2\) arithmetic operations per pair with integers of order N bits. No exponential-size word list occurs. This does not count the cost of acquiring the Boolean answers. Exchange magnitudes **alone** are not the input to this proof. The qualitative questions recover both numerical tables together.

## A hand calculation after one meeting

The [join identity](../EIGHT-MAKERS-20261211-001/proof/identities.md) says that the new six must use both letters and the old exterior must be missing at both hidden fillings with parity opposite to the new six. At the first step the six old survivors must consequently have parity opposite to the new six. If their parity is odd they already mix. If it is even, the two hidden fillings are 00 and 11 and the survivors have to mix to avoid an old constant word. Thus the missing words are exactly **two mixed sixes of opposite parity**.

One can also read the groups back. At the two restrictive sites the triple test is positive. A change confined to one six and a change confined to the other cannot interfere. For two changes crossing from one six to the other, take the two chosen places in the first six to be its only ones, and put three ones among the four unchosen places of the second, with both its chosen places zero. Both swaps work separately, and together they leave the first six constant. This works for either crossing. For four names from one six the site has six changing places. The three reversal pairings are all positive by the single-site test. These are exactly the distinctions the reconstruction uses.

There are 32 odd rows and 30 even mixed rows on six letters. Hence \(Z=2\cdot32\cdot30=1920\). Any exchange within a six preserves H. A fixed exchange across the sixes can lose a word only by taking the lone minority letter out of the odd six. Choose which six is odd, choose its minority value at the specified place, and choose an even mixed row with the opposite value at its specified place. That gives \(2\cdot2\cdot15=60\) losses, hence **1/32**. The corresponding allowed disagreement counts are \(2048-16(30+32)=1056\) within a six and \(2048-960=1088\) across. For the first count, there are 16 disagreeing rows at each parity. For the second, each of the two parities is individually balanced at any one place.

## What symmetry fixes

Among these 1,920 words, 720 have a six with just one minority letter, since there are 12 such odd rows. Call this class L. It can be recognized without the sixes by asking whether **any** exchange takes this word out of H. Only the singleton can be lost, and the other six supplies an opposite letter. All 60 losses for the chosen cross exchange lie in L.

Within L the conditional loss is 1/12 with equal word weights. Permutations within the sixes imply the lone minority is hit with chance 1/6. The other six can have two or four letters opposite to that minority, so permutations alone need not balance the second chance. Impose also invariance under independent complementation of either six, which preserves H and L. The minority is then hit with chance 1/6 and the specified other letter is opposite with chance 1/2. With this symmetry the only remaining factor for this calculation is the total mass of L.

| Weight on the same missing words | Mass of L | Loss for one cross exchange |
| --- | ---: | ---: |
| Count each word once | 3/8 | 1/32 |
| Give each L word weight two and each other word one | 6/11 | 1/22 |
| Choose L or its complement within H equally, then a uniform word | 1/2 | 1/24 |

All three have full support, preserve the qualitative observations, and respect every name permutation preserving H as well as independent complementation of the two sixes. The same two classes cannot be exchanged by such permutations since only one admits any loss. The target **fraction of words** is fixed by the definition and is always 1/32 here. Changing the weighting changes a different quantity, the probability of loss in a sampled missing word. Assigning equal weight to each joint answer has the independent rationale of counting distinct completions once without regard to their histories. Symmetries of the law need not require that convention. None of the reweightings changes the unweighted counts, the original meeting rules or the histories.

## Consequences for growth

The rule joins and hides letters without reference to the chosen counting convention. Recovery of the named relation therefore carries every legal action, its updated relation and subsequent readings under the same map on survivors and a common bijection of the new six. With every rival present and a uniform eligible name then a uniform legal partner, corresponding pairs have the same probability at each step. Coupling by that map gives the same anonymous payment record and spends corresponding earlier names together. It preserves both the chance of complete replacement by any fixed cut and the conditional law whenever that chance is positive. This is determination given a growth weighting. Compatibility alone provides no requirement to use that weighting. It also does not tell the observer the realized next draw.

## Small literal check

The [direct check](checks/first.py) uses the [canonical test routine](../WHY-EIGHT-20261215-001/checks/start.py) with seven loop distinctions and one contact to verify the original finite primitive. With weights 2,4,6 missing, there are both allowed and forbidden words, and each forgotten letter admits every remaining setting because the two completions have opposite parity. This gives K1–K3. Also forbidding weight one breaks erasure, as the negative control reports. The check separately forms the first successor by testing all four hidden assignments, verifies its two-group description and counts losses under every pair permutation and all three word weightings. This enumeration checks the example only. [Results](checks/first.json)

A six-letter check and the first 512 of 4,096 exterior tests took 0.07 seconds, suggesting an order of one second including the pair tests. The full check took 0.49 seconds under the cap. From the repository root:

~~~sh
prlimit --as=536870912 -- python3 -B research/COMMON-SETTING-20261215-001/checks/first.py | cmp - research/COMMON-SETTING-20261215-001/checks/first.json
~~~
