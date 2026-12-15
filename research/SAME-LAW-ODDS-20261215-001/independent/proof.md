# Independent finite completeness check

**Result.** At four successful payments the census contains 200 unnamed relations counted separately by law. Every one of the 1,598 pairs of different relations in the same law and at that rank already differs in a per-name count derived entirely from the indexed \(S,I\) answers. No fixed-law, equal-rank collision occurs through four. [All 215 law-and-rank receipts](census.jsonl)

| Width | Laws reaching four | Fourth-rank unnamed relations | Pairs of distinct relations tested at four | Fourth-rank unordered named histories |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 2 of 4 | 2 | 0 | 2,592 |
| 6 | 3 of 7 | 16 | 91 | 3,353,400 |
| 8 | 5 of 12 | 55 | 450 | 183,254,400 |
| 10 | 10 of 20 | 127 | 1,057 | 3,575,229,840 |
| All | 20 of 43 | 200 | 1,598 | 3,761,840,232 |

There were respectively 43, 22, 36, 78 and 200 unnamed relations across the laws at ranks zero through four, hence 1,778 same-law pairs of different relations across these five ranks. All separated under the profile test. A deliberately tied control exercised the exact fallback. If two openings are the same unnamed relation, sequentially carrying any such renaming along identical draws couples every future anonymous record for the common continuation rule. The census gives this consequence through the tested opening rank. Higher ranks and marked symmetries are separate questions.

The independent program builds the projected relation from the original local rules and the actual named payments. The three source files were frozen after the lower-rank pilots and before the four-payment run. The projection, permutation and common-witness functions have no imports from earlier studies or from the other implementation. The authorized complete run took 4.77 seconds and peaked at 59,480 KiB with a 1 GiB address-space cap. [Freeze](freeze.sha256) · [Costs and controls](pilots.md) · [Run timings](timings.txt)

The independent first pass generated and visited the labels by increasing width and lexicographic weight tuple. After preserving that output, I read the registered law order, ran the frozen checker again in exactly that order, and compared the full rows including histories and counts. All 215 matched byte for byte within law and rank in 4.73 seconds. A subsequent comparison with the prior record matched each of its 172 lower-rank class counts. [Prior roster and lower-rank counts](../../BEYOND-EIGHT-20261215-001/cases/cross.json)

## All histories, with their proper multiplicities

For each \(r=4,6,8,10\), enumerate the nonzero masks on \(0,\ldots,r\), discard consecutive set bits, and require equality with the reversed mask. Calling the remaining weight set \(F\) gives respectively 4, 7, 12 and 20 laws. The seed's names are \(1,\ldots,r\). Each payment uses two distinct current names and adds the next \(r-2\) consecutive unused names. Increasing names keep a replayable example of the choices. They carry no observed age or order.

For a proposed history of \(j\le4\) payments there are exactly \(2j\) distinct hidden letters. Each appears in its original supplier and in the later copy that spends it. For each supplier \(i\) and possible number \(w\) of ones on its remaining names, form the set

\[
T_i(w)=\{b\in\{0,1\}^{2j}:w+\text{number of ones of }b\text{ incident to }i\notin F\}.
\]

For a tuple of remaining weights \(w_i\), the word is **missing** exactly when \(\bigcap_i T_i(w_i)=\varnothing\). All factors must use the same \(b\). This eliminates all actual hidden letters by their definition. It also covers a supplier with no names left. The cost of checking the hidden bits at one tuple is bounded by 256 assignments at this horizon. Repeated intersections can be reused without identifying distinct exterior words. Store the resulting zero or one for every weight tuple. [Projection](relation.py)

Try every pair represented at each proper reached opening. Extend only if the new missing set is nonempty. With all but one primitive bit specified, at least one completion is allowed, since two consecutive weights cannot both be forbidden. At a fixed setting of the other letters the missing slice on the two payers is therefore contained in a diagonal of the four-row table. A join can leave a word missing only if the two allowed slices are disjoint, hence each contains two corners and the slices have opposite payer parity. Changing one surviving bit on either side cannot keep the required complete missing slice of that same parity, since neither input relation forbids adjacent words. Allowed words also persist because any fixed payer bits in a new rule extend to an allowed word. Thus nonempty projected missing set is the required continuation test. Each enumerated parent has already survived all its earlier tests.

Names from the same supplier remain fully interchangeable in its weight table. Some names from different suppliers may also be interchangeable. For classes \(i,j\), reserve one name in each. For every possible weight vector \(u\) on all other names, check that membership at \(u+e_i\) equals membership at \(u+e_j\). This tests a literal transposition on every word whose exchanged letters are unequal. Its truth means that the transposition preserves the entire named relation. Such transpositions partition the names into classes. Indeed if \((a\,b)\) and \((b\,c)\) preserve a function then their conjugate \((a\,c)\) does as well. Every permutation within a class therefore preserves the relation.

Merge these full transposition classes and retain their sizes and the exact table of remaining weights. Each merged weight can be divided among its previous groups in any feasible way. The result is independent of that choice. Sort the class sizes, try all permutations of classes of equal size, and take the lexicographically first full table. Two relations have the same code exactly when they agree under some name bijection, since such a bijection must carry the full transposition classes and conversely a matching of those classes transports every word. The actual bytes are compared. Digests in the receipt identify records for repeat checks.

In a class of \(n_i\) names, one internal representative accounts for \(\binom{n_i}{2}\) unordered choices. Across two classes it accounts for \(n_i n_j\) choices. These cases partition all pairs; each case is equivalent under actual permutations of the current full relation. Future joining and forgetting commute with those permutations. Every reached label history represented by a parent has exactly the indicated number of children in that case, each in the same new isomorphism class. Summing the products of the parent's history count and these multiplicities proves the named counts by induction. Only exact full-relation isomorphisms are used for this continuation. Uniform growth probabilities are a different quantity.

## Common witnesses and a simultaneous matching

To test a pair reversal or two reversals, mark the two, three or four *distinct* participating names. At every assignment \(b\) of those bits, membership in \(H\) is a Boolean array on weights of the unmarked names. Its entry at \(u\) is the original table at \(u+w(b)\), where \(w(b)\) counts marked ones in each class. The array index is a mixed-radix encoding of \(u\). Shift the table accordingly and mask to the feasible unmarked weights, preventing a shift from crossing a group boundary. Check for a common entry of the two arrays for \(S\). For \(I\), intersect the arrays at \(b,b+p,b+q\) and the complement of the array at \(b+p+q\). At an overlap the shared bit cancels. A nonzero intersection gives a single unmarked word usable in every trial: take any word with that weight tuple. The marked weights are the only differences among the trials. Existence over all \(b\) returns the required bit. [Queries and comparison](readings.py)

For each name count four quantities in its actual indexed reading. Count successful \(S\) entries containing it, true overlapping \(I\) entries with it in the shared position, true overlapping entries containing it in an unshared position, and true disjoint entries containing it. The sorted multiset of these four-count profiles is invariant under a common renaming. For example, on a multiset of four classes with \(k_i\) places in class \(i\), there are \(\prod_i\binom{n_i}{k_i}\) distinct choices of four names and three distinct pairings for each. The analogous triple has three choices of shared position. Add the named incidence multiplicities to their classes and divide by the respective class sizes to get the profiles for individual names. This computes an invariant defined entirely by \(S,I\); the group compression is a means of evaluating it.

Different profiles exclude a match. A profile tie triggers the following exact test. Find the transpositions that preserve **every indexed answer**. For names \(a,b\) in different supplied classes, test every occurring configuration of roles in \(S\), overlapping \(I\) and disjoint \(I\). If \(a\) participates while \(b\) lies outside, replace only the class at \(a\)'s position, checking that \(b\) can indeed lie outside. If both participate, exchange every feasible pair of their positions. The case where only \(b\) participates is the reverse of the first test. Other entries stay fixed. The corresponding classes are merged only if all these tests succeed. This recovers precisely the transposition classes of the **reading** and can merge names whose transposition changes the full relation.

As with the full relation, try all permutations of equal-sized resulting classes. Record every true indexed type, treating a pair as unordered, distinguishing the shared position of overlapping pairs, and treating disjoint pairs and their two constituents as unordered. A canonical equality is sufficient because one class mapping now transports the two entire indexed arrays together. Each such match between different full-relation codes is also replayed directly on the leaf names: enumerate every named pair, all three overlapped arrangements per named triple, and all three pairings per named quartet using the candidate bijection. The witness receipt then gives that single map and both original named histories. If it is reached, the forecast calculation belongs to the separate payment experiment. [Census and receipt generator](census.py)

## Challenge cases

The small physical control explicitly assigns each shared and exposed letter at two payments of four six-name laws, projects the original allowed rows, and compares *every* remaining word with the intersection calculation. Another control checks all 15 single-pair and 105 two-pair answers on an asymmetric six-name relation against direct enumeration of the literal missing words. It then splits every group into individual names and reverses their supplied order. The full-relation code, per-name profiles and exact reading code still agree. Changing one word or one reported bit is rejected at the corresponding stage.

A six-cycle of true \(S\) answers and two disjoint triples, with all \(I\) answers false, have identical per-name profiles. The exact matcher rejects their equivalence. These are prepared reading arrays solely for testing the matching code. Pure even and pure odd four-name missing classes have different relation codes but identical readings, as required for the comparison across different laws. The short-lived eight-name rule has one unnamed first-payment opening with all twelve names in one reading transposition class. Paying two names from one supplier or one from each nevertheless yields different full-relation codes. This is the marked-choice control and is not entered as two different openings at rank one.

## Reproduction

From this directory, the complete output has SHA-256 `55a0090a240ca1d40f9054063efcf2ae23c2693e7b1f6af77c6dd28a3ccf4a7d`. The checks use standard-library Python. Every reported state's named history determines its complete projected relation.

~~~sh
sha256sum -c freeze.sha256
prlimit --as=1073741824 python3 -B census.py --controls
prlimit --as=1073741824 python3 -B census.py --depth 4 | cmp - census.jsonl
~~~
