# What is certified by a newly lost possibility?

**Standard statement.** Under the eight-variable law a legal join on two interchangeable variables cannot remove the simultaneous exclusion of 00 and 11 on a disjoint pair of surviving variables. Here interchangeability means invariance under their transposition with **every other variable fixed**. We give a structural argument under the [proved representation for this law](../COMMON-SETTING-20261215-001/inverse.md). Separately we compute the exact probability of loss on the next two actual payments after zero through five freely drawn payments from the single seed.

**Nearest known result.** [The earlier two-draw certificate](../FREE-PERMISSION-20261215-001/certificate.md) held at one 40-name opening. Its alternate openings defeat the same implication when the equal fillings were already absent. The new condition tests for a **change** in that capability. [Independent freeze](test.md) · [Support proof](orientations.md) · [Independent census](census/README.md) · [Referee](review/loss.md)

## The result from the unprepared start

First let k payments occur. Call the next two pairs p and q in order. Nothing is reserved. If q has two old parents, ask whether there was a setting of every other letter with both 00 and 11 missing on q, before p paid. Then ask that question again immediately after p. The exterior may be chosen anew between questions. It has to be identical for the two fillings **within** either question. Only a transition from yes to no counts. The fact that q actually pays then guarantees the opposite fillings still work.

| Prior payments k | Living names | Exact probability of a new loss | Approximate share | Of the full draw, loss with p interchangeable |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 8 | 0 | 0 | 0 |
| 1 | 12 | 0 | 0 | 0 |
| 2 | 16 | 0 | 0 | 0 |
| 3 | 20 | 83/24035 | 0.34533% | 0 |
| 4 | 24 | 266597/52997175 | 0.50304% | 0 |
| 5 | 28 | 26759537603/5793566375520 | 0.46188% | 0 |

These are probabilities from the seed, including how often growth reaches each opening, the choice of p and all competition for q. The windows overlap. Do not sum the rows. The first nonzero case is at the third cut, so the success of the implication has positive examples. Every new loss in these six cuts admits a rival in q's own part that avoids all four named inputs, leaves the same q legal and retains both equal fillings. The probabilities are unchanged if this rival is required, since it exists on every positive history. No probability for choosing a counterfactual rival is multiplied into the mass.

## Why the implication holds

The [structural proof](orientations.md) makes a claim distinct from the six exact rates. Hold other letters z fixed and let K(v,z) mean both equal fillings of q are missing when p has letters v. A new issue on p requires both orientations of a fixed parity on p. Thus q retains its equal fillings exactly when K contains v and its two-bit reversal at the same z. This observation does not require sampling a missing word.

A swap symmetry of p immediately supplies both orientations whenever any old K witness has p opposite. An equal p is a genuine difficulty because a swap then does nothing. The normalized representation rules out this difficulty. Within one part the transposition must exchange two names entering the same local requirement. A parity-only requirement always permits reversing them together. At a restrictive requirement with direct names, the excluded rows have those two places equal. If there is another branch unused by q, put p opposite, adjusting that branch once if necessary to preserve parity in **both** old q trials. If no branch is free, there are exactly four places admitting exactly two ones. Both other places change when q reverses. Equal p would make one of the two trials impossible. These cases cover the representation. In a different independent part the former q witness remains available outright.

So a preserving exchange cannot cause this loss at **any finite stage covered by the fixed-law representation**. This inference uses the previous reconstruction theorem, including that its representation is carried along by any symmetry. The census alone would give only a finite exclusion. No all-stage claim about the probability of loss or the existence of a disjoint rival is inferred.

## A small witness and what the pretest supplied

From the one eight-name knot, pay (1,2), (3,9), (4,10). A mixed group of four remains on 5,6,7,8. Ask about 7,8. The two other letters can be kept opposite, allowing 00 and 11 on 7,8 at one exterior. Now 5 pays with 11, leaving a required mixed three. Whichever letter remains on 6, it can match one of 00 or 11. The two equal fillings no longer work together, though 7,8 can still pay. Paying 15,16 instead in that same part keeps both alternatives. [Explicit letters and the swap check](orientations.md)

By contrast, after (1,2), (3,9), (4,10), (5,11), (6,12), the names 13,14 already have to be opposite in missing words. Paying the interchangeable 7,8 before 13,14 gives an even-only second issue without removing anything. The other [inherited control](../FREE-PERMISSION-20261215-001/review/certificate.md) puts the parents in an already mixed three and spends two unrelated names. At the old 40-name opening itself, (41,51) newly removes support for (43,44), while (52,53) and (41,42) retain it. We checked all controls separately.

The pretest supplies a comparison of two relations at different stages on **the same old names**, including knowledge that they had the option before. Its answer is not written as an extra bit by growth. A new loss has a real consequence for the second issue's internal permissions by the [checked single-issue test](../FREE-PERMISSION-20261215-001/minimum.md). Seeing a second payment by itself gives neither this prior information nor a literal observation of a refusal. Interchangeability is tested on the first pair before it pays, not on the second pair, and rules out a new loss. Failure of interchangeability by itself does not guarantee loss.

## Whole-draw accounting

The following disjoint columns sum to one in each row with the loss probability above. “One new” and “two new” count q payers issued by p. The other columns concern two old payers. Each new loss and each inherited absence has even-only output, but they have different histories. There is no absent-to-present mass by the pre-payment criterion. Stopped mass is zero at every cut and both subsequent draws. The original knot has offers, and any new six at a legal birth supports an entire mixed parity class at some exterior, supplying sibling offers.

| k | One new | Two new | Retained equal fillings | Already absent | Newly lost |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 6/11 | 5/22 | 5/22 | 0 | 0 |
| 1 | 1/2 | 1/8 | 3/8 | 0 | 0 |
| 2 | 42/95 | 3/38 | 91/190 | 0 | 0 |
| 3 | 9/23 | 5/92 | 52963/96140 | 0 | 83/24035 |
| 4 | 185706452/536331411 | 44149867/1072662822 | 2680817267/4469428425 | 273649/35331450 | 266597/52997175 |
| 5 | 34470913500521/112176450995400 | 3797627811377/112176450995400 | 19382875689883/30452332957200 | 3863033123/217803247200 | 26759537603/5793566375520 |

The part of “already absent” on which exchanging the first payers **preserves** the relation has mass \(890/2119887\) after four payments and \(57566065687/35066322799200\) after five. Dropping the before-test therefore fails even inside the bound. Conversely many changing first exchanges retain support. The [exact receipt](cuts.json) splits each category by that exchange answer, omitting zero entries.

## Coverage and finite proof of the sums

| k | Different ordered tables used | Named histories to k | Named histories through both subsequent draws |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1,848 |
| 1 | 1 | 28 | 221,760 |
| 2 | 3 | 1,848 | 42,134,400 |
| 3 | 16 | 221,760 | 11,629,094,400 |
| 4 | 123 | 42,134,400 | 4,283,377,459,200 |
| 5 | 1,192 | 11,629,094,400 | 2,018,033,682,739,200 |

Histories here count unordered named payments in growth order. These tables are not a census of isomorphism classes. Slots issued in a single birth that have never paid are interchangeable. Keep those surviving groups in birth order, including the initial eight. An assignment is therefore described by its list of numbers of ones in each group. Retain all attainable lists for the missing relation, without treating their frequencies as probabilities.

1. A group pair i,j has \(n_i n_j\) possible named choices for different groups, or \(\binom{n_i}{2}\) in one group. Delete the two selected slots from their sizes. For each weight tuple z in the remaining ranges, let \(e_i\) increment the i-th count by one. In the original missing table H the two tests are
\[
 X(z)=H(z+e_i)H(z+e_j),\qquad Y(z)=H(z)H(z+e_i+e_j).
\]
These test opposite and equal fillings respectively. Both are correct when i=j. There is an offer iff at least one works somewhere. The original transposition changes the relation iff \(H(z+e_i)\ne H(z+e_j)\) somewhere. This compares all words, including the equal letters which are fixed automatically.
2. The new table consists of X followed by any weight 2 or 4 for the fresh six, or Y followed by 1,3 or 5. For q on old names repeat the two tests separately inside X and inside Y. Combine only **after** checking both desired orientations in the same table. For one old name and a fresh name one needs a single-letter change between X and Y. If available it permits either type of filling by keeping the other five fresh letters mixed at the needed parity. For two fresh names the remaining four can stay mixed and have either parity. These tests therefore include every new competitor.
3. At each table add the actual named partners for each slot. Multiply the number of choices in step 1 by \((1/d_i+1/d_j)/N_+\), with both orders counted even in one group. Check the sum is one and advance each history by its product of these factors. Merge only identical ordered group sizes and identical missing predicates. This preserves the entire next-step calculation by slot symmetry, while adding the probabilities and integer multiplicities independently. Score the full two payments at each cut **before** forgetting the earlier names. Hold q fixed when testing rivals. Remove its two names and, for disjointness, p's two names from rival multiplicities. Test that the rival is in the same original part and that the same q can still supply equal fillings. One successful alternative suffices, regardless of how many there are.
4. The [primary calculation](cuts.py) uses one bit per tuple with radix 9 initially and 7 at every issue. Shifts implement the increments in step 1 and a mask restricts the survivor ranges, preventing carry across groups. The [independent calculation](census/README.md) uses sparse weight tuples and exact integer accounting. Both include the old letters, all partner choices, fresh inputs and stops. Seed weights and the projection identity are the same as in the [first study](joint.md).

**Compute.** The pilot through cut two took about 0.01 seconds including startup. Allowing for at most 18 and 180 tables at cuts three and four and at most 225 pair-type combinations per table gave a three-second budget for this intermediate check. It took 0.23 seconds. From 123 actual tables at four, at most 1,845 followed, with about twice as many pair-type combinations and at most sevenfold bit length. The estimate was under 65 seconds for the full census. The run took 12.04 seconds and 41,892 KiB peak. No cuts were omitted.

~~~sh
r=research/JOINT-PAYMENT-20261215-001
prlimit --as=805306368 -- python3 -B "$r/cuts.py" 2
prlimit --as=805306368 -- python3 -B "$r/cuts.py" 4
prlimit --as=805306368 -- python3 -B "$r/cuts.py" 5 | cmp - "$r/cuts.json"
~~~

**Independent checks.** We compared all four old transitions and both kinds of new-parent draw for each exchange answer at each cut. All 72 rational cells, the probabilities of reaching and stopping, the counts of ordered tables, and the mass with a disjoint same-part rival agree with the [independent receipt](census/receipt.txt). A fresh build reproduced its pilot and full receipt byte for byte. The [referee's six-letter table](review/loss.md) shows why the structural assumption matters. In a different Boolean relation even a preserving payment can newly remove equal support despite fixed parity and symmetry under complementing every letter. That control is outside the original reachable class.
