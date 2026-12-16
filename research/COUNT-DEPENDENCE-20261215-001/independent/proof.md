# The single count at the fifth meeting

For the ten-name law forbidding 1, 3, 7 and 9 ones, there are 20 different unnamed relations after five successful meetings. The total number of positive I answers is different for every one of the 190 pairs. The least difference is 105. This finite calculation exhausts the registered fifth stage. It leaves higher stages and other laws open. [Design](../design.md) · [Exact receipts](receipts.jsonl)

| Successful meetings | Living names | Different relations | Different indexed readings | Legal named histories | Pairs first separated by total I |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 10 | 1 | 1 | 1 | 0 |
| 1 | 16 | 1 | 1 | 45 | 0 |
| 2 | 22 | 2 | 2 | 5,400 | 1 |
| 3 | 28 | 6 | 6 | 1,247,400 | 15 |
| 4 | 34 | 12 | 12 | 263,964,960 | 66 |
| 5 | 40 | 20 | 20 | 52,292,580,480 | 190 |

## All possible openings

A missing word is an assignment to the living names for which every assignment of the spent letters fails at one or more copies of the rule. The seed uses names 1 through 10. At each meeting the next eight fresh names receive consecutive labels. Fix one named payment history. Give each spent name one bit, used with the *same value* at its issuing rule and the rule that spends it. At the fifth meeting there are ten such bits, hence 1,024 assignments. At each rule j with exposed weight u, retain precisely those assignments h satisfying

\[
u+\sum_{b\text{ spent at or issued by }j}h_b\notin\{1,3,7,9\}.
\]

Here the sum uses only spent names incident with that rule. The common intersection across the six rules gives every possible completion of a given exposed word. An empty intersection marks the word missing. Interchange of two living names issued by the same rule preserves all these tests, so one entry for each tuple of issuing-group weights stores the whole predicate. Each entry represents every assignment with those weights. [Full hidden-letter elimination](../../SAME-LAW-ODDS-20261215-001/independent/relation.py)

The second elimination takes the complete parent missing predicate H and two actual living payers. For a fixed word u on the remaining old names and fresh weight w, the new word is missing precisely when

\[
\bigwedge_{h\in\{0,1\}^2}\bigl[ H(u,h)\ \lor\ w+|h|\in\{1,3,7,9\}\bigr].
\]

Indeed an allowed completion requires one payer assignment that the parent can complete and that the new rule permits. Every older hidden bit has already been quantified inside H. This formula yields a new full table using four lookups in the parent. Every candidate at every level was evaluated by both eliminations. They agreed on failures and, for a success, on every membership bit with the actual named classes aligned. [Four-filling elimination](fifth.py)

Two names are interchangeable in H if their transposition preserves H for every word. This forms classes since conjugating the exchange of b and c by the exchange of a and b gives the exchange of a and c. To test two issuing groups, reserve one name in each and compare their two unequal fillings for every feasible tuple of weights on all the other names. Equal fillings already agree. All within-group permutations were symmetries before combining any classes. H therefore depends only on the total weight in each resulting class. Any name isomorphism must carry these classes to classes of the same size, and every bijection within a class preserves H. Sorting the sizes and trying all orders among equal-sized classes gives an exact code, the least full byte table in that order. Equality compares the entire table. A change of letters on an individual name is outside the equivalence. [Exact relation code](../../SAME-LAW-ODDS-20261215-001/independent/relation.py)

For a class of size a there are a(a−1)/2 possible intra-class payments. Two different classes of sizes a,b give ab pair choices. One actual named representative of each choice type suffices because the remaining names can be permuted within their respective classes and one copy of the same rule is used at every payment. Full-relation isomorphisms transport all resulting choices of a representative. It follows by induction that expanding every full relation at each level covers every legal history. Multiply the number of histories reaching a parent by these named multiplicities and sum separately for each exact child code. This counts each unordered named payment history once. A draw weighting would be additional information.

For this law there is a second check on the number of legal pairs. All missing local weights are odd, so for any fresh weight the new rule allows both payer assignments of at least one parity. For a word to be missing after the meeting, the parent must exclude both assignments of that parity for the same filling of the remaining old names. Thus a legal payment requires two old missing words separated by reversing precisely its two payers. Conversely, if both 00 and 11 are missing on one old exterior, fresh weight zero forbids 01 and 10. If 01 and 10 are missing, fresh weight one forbids 00 and 11. In either case the proposed payment leaves a missing word. This proves that its legality coincides here with S. The calculation still computed legality by elimination for each pair.

The twelve level-four parents supplied 180 candidate types. Exactly 83 gave a legal fifth meeting. Summing the legal multiplicities at each parent against its number of histories agrees with the independently fixed total of 52,292,580,480. The receipts record every successful and failed candidate, its actual payment names and its multiplicity, followed by its child index when it has one. A separate parse checked each individual child’s received mass and the full tables obtained from each representative in the earlier four-stage archive. [Prior catalogue](../../SAME-LAW-ODDS-20261215-001/independent/census.jsonl) · [Receipt check](audit_receipts.py)

## The indexed comparison

For an unordered pair p let x+p reverse both its bits. S(p) asks for a missing x with x+p also missing. For distinct p,q, I(p,q) asks for a single missing x with x+p and x+q missing, and x+p+q allowed. To compute a query, mark the two, three or four participating names. Fix a filling of those marked names. In all tested words use the same tuple of weights on the unmarked names, with at most the actual number of unmarked names available in each class. Intersect the required tests on that tuple, then take existence over all its feasible values and all marked fillings. A shared payer reversed twice retains its initial bit. This reads one Boolean per query regardless of the number of witnessing words. [Common-word test](../../SAME-LAW-ODDS-20261215-001/independent/readings.py)

For each true type, first count distinct labelled placements as the product of falling factorials of class sizes, one factor per class in the query. Divide by those symmetries of the roles that preserve their assigned classes. S can exchange its two positions. Overlapping I can exchange its two unshared positions. Disjoint I can exchange positions within each pair and can exchange the two whole pairs. This gives exact counts O for overlapping and D for disjoint. At population 40 the totals over true and false entries were 780 for S, 3 × C(40,3) = 29,640 for overlapping I and 3 × C(40,4) = 274,170 for disjoint I. A check by incidences at each named position recovered the totals a second way. The separate receipt check explicitly summed entries over every named pair, the three arrangements of every named triple and the three pairings of every named quartet.

For the full comparison, repeat the transposition test using **only the S and I answers**. From two different current classes, a transposition can replace one marked name by an available name in the other class or exchange two occupied positions. Check every such change of a query leaving the roles correctly indexed. Initial classes interchangeable for H are interchangeable for the reading. The tests find all further interchangeable names for the reading, after which only permutations of equal-sized resulting classes remain. Use a single arrangement of these classes simultaneously for S, overlapping I and disjoint I. Compare the least full reading code under these arrangements. Sizes determine which role assignments exist, so storing the true entries recovers every false entry as well. Original payment labels and the weight table of H do not enter this final equivalence test. Every pair received both full comparisons even when the first total separated it. [Reading equivalence](../../SAME-LAW-ODDS-20261215-001/independent/readings.py)

The table gives the full fifth-stage separation certificate. The index selects the named history and both full codes in the fifth-stage receipt. O+D was the first registered test. All 20 entries in that column are different.

| Index | Positive S | O | D | O+D |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 84 | 504 | 0 | 504 |
| 0 | 105 | 609 | 0 | 609 |
| 3 | 84 | 504 | 210 | 714 |
| 2 | 147 | 1,428 | 882 | 2,310 |
| 5 | 147 | 1,428 | 1,092 | 2,520 |
| 4 | 147 | 1,428 | 2,058 | 3,486 |
| 7 | 133 | 1,533 | 2,562 | 4,095 |
| 6 | 154 | 1,638 | 2,562 | 4,200 |
| 10 | 196 | 2,457 | 3,444 | 5,901 |
| 12 | 120 | 1,680 | 4,676 | 6,356 |
| 8 | 238 | 4,158 | 9,408 | 13,566 |
| 11 | 301 | 5,082 | 10,290 | 15,372 |
| 16 | 231 | 3,444 | 13,244 | 16,688 |
| 13 | 231 | 4,620 | 13,748 | 18,368 |
| 9 | 379 | 8,943 | 19,782 | 28,725 |
| 14 | 378 | 9,828 | 26,852 | 36,680 |
| 17 | 378 | 7,770 | 34,790 | 42,560 |
| 18 | 561 | 15,012 | 64,904 | 79,916 |
| 15 | 780 | 29,640 | 65,156 | 94,796 |
| 19 | 780 | 25,818 | 103,586 | 129,404 |

For example, indices 1 and 3 each have three active groups of eight and 16 names unused by any positive query. Each has 3 × C(8,2) = 84 positive single reversals and 9 × C(8,3) = 504 positive overlaps. At index 3 every disjoint pairing of four names from the group 27–34 also gives a positive I. This one additional type contributes 3 × C(8,4) = 210. Index 1 admits zero positive disjoint pairings. Their respective named histories are (1,2), (3,4), (5,6), (11,12), (19,20) and (1,2), (3,4), (5,11), (12,13), (19,20). Both histories were tested in the same catalogue. [Named histories and full entries](receipts.jsonl)

No two different full relations agreed even on the first total. The forecast trigger requiring a full indexed match therefore has no qualifying pair in this test. The total describes what a reader can infer given this law, this stage and the catalogue. Its calculation introduces no new growth rule.

## Reproduction

The driver and the three reused independent modules were fixed by digest after the four-stage pilot and before the fifth stage. The latter run took 24.81 seconds with peak resident memory 301,284 KiB under a 1 GiB address-space cap. A second run returned byte-identical receipts in 24.80 seconds. A post-run receipt check took 0.60 seconds. Inputs to the computation were the ten-name rule, the named seed and the primitive payment and reading definitions. The previous independent controls and memberships checked old stages. No other implementation’s fifth-stage output was used. [Driver](fifth.py) · [Frozen digests](freeze.sha256) · [Pilot and bound](pilots.md) · [Run time](timing.txt)

From this directory, the complete JSON Lines output has SHA-256 `d8e060b2312b797b8245bffb5209526ad7ae9c4903876e6dddd4e76b5167e20e`.

~~~sh
sha256sum -c freeze.sha256
prlimit --as=1073741824 python3 -B fifth.py --controls
prlimit --as=1073741824 python3 -B fifth.py --depth 5 | cmp - receipts.jsonl
prlimit --as=1073741824 python3 -B audit_receipts.py
~~~
