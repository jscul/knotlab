# Two different openings with the same number of joint failures

**Standard statement.** Take the Boolean relation on eight variables allowing the odd words and both constants. Start with one copy. At each meeting conjoin a fresh copy on two current names, hide both and require a nonempty complement on the surviving and fresh names. Two histories of **1,244** meetings each end on **4,984** names. They have the same pair menu up to renaming and exactly **2,778,813** positive joint-failure queries each. No name bijection preserves their full joint-failure readings. Their missing relations also have different cardinalities.

**Nearest known result.** The eight-name inverse recovers the missing relation from *all* the indexed single and joint answers. The proposed three-total balance gives an integer identity once three different local totals are known. Here all three occur on a single 14-name part, after just two local meetings. A common history supplies all required parts and their unchanged remainders. [Eight-name inverse](../../COMMON-SETTING-20261215-001/inverse.md) · [Earlier question](../../SAME-LAW-ODDS-20261215-001/decision.md) · [Registered design](../design.md)

## Three local choices

Write \(p(X)\) for parity and \(M(X)\) for containing both letters. Throughout, products describe **missing** words, namely assignments with no allowed filling of the hidden letters. For a pair \(p\), \(S(p)\) asks if some missing \(x\) stays missing at \(x+p\), where addition reverses those two letters. For different pairs \(p,q\), \(I(p,q)\) asks if \(x,x+p,x+q\) can all be missing while \(x+p+q\) is allowed. Each unordered query counts once. For overlapping pairs the shared reversal cancels.

The old missing set has fixed parity \(h\), initially zero. For fixed surviving letters the old set can exclude at most two of the four input fillings. If the fresh six \(U\) is constant, its eight-name copy allows at least three fillings, so the joined word has an allowed filling. If \(U\) is mixed, its copy allows exactly two fillings with input parity \(1+p(U)\). The joined word is missing precisely when both are old missing fillings. Its parity is then \(h+1\) modulo two. Conversely any two old missing words differing on just the proposed pair have the same exterior and comprise the two fillings of one input parity. A mixed fresh six can supply the required parity. Hence \(S\) is exactly the current permission to meet here. A nonempty fixed-parity missing set leaves all proper allowed projections free and there is an allowed word. This is the usual legal-meeting test. [Two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

In an independent mixed even six \(E\), meaning \(M(E)\) and \(p(E)=0\), any first local meeting leaves groups \(A,B\) of sizes four and six, both mixed, with odd total parity. Indeed \(B\) must be mixed. If the four survivors in \(A\) were constant, their even parity would give \(p(B)=1\). Both equal-input completions would have to be mixed in the old six, although one is constant. A mixed \(A\) permits both completions.

The next meeting has exactly three types under permutations within \(A\) and within \(B\). Write \(C\) for the new six. In all cases the new total parity is zero. When paying one name from each old group, both values of the consumed letter must have been possible within each group, so both remainders must be mixed. When paying inside one group, opposite inputs always make it mixed. Both equal-input fillings work exactly when its remainder is mixed. The fresh parity chooses opposite inputs when \(p(C)=0\). These tests give the following complete missing predicates in addition to total even parity. Letters in the A and B columns refer to the surviving portion of that group.

| Second pair | Sizes of A, B, C | Conditions | Missing words | Positive \(S\) | Overlapping \(I\) | Disjoint \(I\) | Total \(I\) |
|---|---|---|---:|---:|---:|---:|---:|
| AB | 3, 5, 6 | \(M(A),M(B),M(C)\) | 5,580 | 91 | 822 | 2,250 | 3,072 |
| AA | 2, 6, 6 | \(M(B),M(C),[M(A)\lor p(C)=0]\) | 5,640 | 91 | 1,056 | 2,352 | 3,408 |
| BB | 4, 4, 6 | \(M(A),M(C),[M(B)\lor p(C)=0]\) | 6,432 | 91 | 1,092 | 2,397 | 3,489 |

Thus each template has every one of its \(\binom{14}{2}=91\) pairs in its menu. Ranks zero and one have only one local type each, since all choices of the first pair are equivalent in \(E\). At rank two the three totals are all different.

**Exact verification of the table.** For each of the three explicitly given predicates take \(T\) to be its indicator at the \(2^{14}\) words in binary order. Define \(T_p(x)=T(x+p)\). For every pair count the nonzero intersections \(T\cap T_p\). For every unordered pair of distinct pairs count a yes exactly when

\[
     (T\cap T_p\cap T_q)\setminus (T_p)_q
\]

is nonempty. There are \(3\binom{14}{3}=1,092\) overlapping and \(3\binom{14}{4}=3,003\) disjoint queries per template. The [literal checker](check.py) first constructs the entire relation by existentially trying the four input fillings with the original eight-name rule at each meeting. It checks equality with the displayed formula at **every** word. It then evaluates the intersections by exchanging the two blocks of \(2^i\) entries giving opposite values of position \(i\), for each indicated reversal. No count uses the number of witnesses. As a small hand check, an overlap in AB can fail precisely if two or three of its three marked names occur in one group. Putting the jointly reversed group constant makes the three separate trials mixed, and another group can supply either parity. Thus AB gives \(3[\binom{14}{3}-3\cdot5\cdot6]=822\) overlaps.

## Keeping all the releases in one history

Suppose \(H=\prod_i H_i\) is an exact nonempty product on disjoint sets of names, each with fixed parity. Any reversal crossing two factors changes the parity of each, so its \(S\) is zero. A meeting within a factor leaves all other factors intact by the two-completion identity. For \(I(p,q)\) a crossing reversal rules out its own individual trial, including when both reversals cross the same two factors. If the reversals are internal to different factors, any successful individual trials on the same base combine to another missing word. If both are internal to the same factor, its witness extends by any choice of missing words in the untouched factors. These cases cover both overlapping and disjoint queries. Consequently \(S\), overlapping \(I\) and disjoint \(I\) all add separately across the product.

Here are the exact remainders for the seven-meeting preparation and repetition. Use \(R_0\) for four mixed sixes with odd total parity, and \(R_1\) for mixed groups of sizes \(4,6,6,6\) with odd total parity. Inside either description there is only **one** total parity requirement. A cross between two separately required mixed groups shortens both by one, keeps both remainders mixed and adds a mixed six with total parity flipped. This follows from the two required completions as in AB above. Any resulting mixed group of size two has parity one and separates as an exact independent factor. Spending this separated pair keeps precisely the even mixed fresh six \(E\): its two old missing fillings are 01 and 10.

1. The first meeting from the seed leaves two mixed sixes with odd total parity, by the same constant-remainder test as for the first meeting in \(E\). Cross these two groups four times. The remainders of the original groups are now mixed pairs, and the four fresh sixes are all mixed. Five meetings have made the total odd. Removing the two parity-one pair factors leaves odd parity on the four sixes. Spend the two pairs individually. The exact missing product after seven meetings is \(E^2 R_0\).
2. From one \(E\), use one meeting to get \(A_4,B_6\) at odd parity. Cross A and B twice, producing fresh sixes C and D and leaving \(A_2,B_4\). Now cross B and C twice, producing two further fresh sixes and leaving \(B_2,C_4\). At this point the five local meetings give odd total parity. Besides the mixed pairs A and B the groups are C of size four and three sixes. Spend both pairs. The exact product from the initial \(E\) is now \(E^2 R_1\) after seven meetings.

Every displayed factor is nonempty. Each step with mixed groups can realize the required total parity since some mixed group of size at least three can take either parity. Choices made in the named factor therefore remain legal in the complete system. This verifies the preparation with the remainders retained, including the minor difference between the first remainder and each subsequent one. [Established release identities](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

Apply step 2 to one available \(E\) each time, 137 times. The common prefix of \(7+7\cdot137=966\) meetings ends at \(E^{139}R_0R_1^{137}\). From this **same** opening, treat each \(E\) by the two local meetings above. On the left use 139 copies of AA. On the right use 27 copies of AB and 112 copies of BB. The differences between the three local totals, in increasing order, are 336 and 81. Their greatest common divisor is three, so the balancing identity in lowest positive whole-copy terms is

\[
        139\cdot 3408=27\cdot3072+112\cdot3489=473712.
\]

Both histories use \(966+2\cdot139=1244\) meetings. Their whole openings have \(139\cdot14+24+137\cdot22=4984=8+4\cdot1244\) living names. Specific groups and payers only prescribe the two finite histories. Since every designated pair is legal, both histories have positive probability under the weighting uniform first among eligible names, then among their partners. No prepared label or group membership is supplied to the reading.

## Whole openings

For completeness the two unchanged remainders can also be counted directly. Every pair in one remainder can reverse, by choosing the untouched letters to leave the relevant groups mixed and adjusting total parity in a different group. For two reversals \(p,q\), failure in a particular group \(G\) requires each of \(p\cap G,q\cap G,(p\mathbin{\triangle}q)\cap G\) to be a nonempty proper subset of \(G\). Indeed at the failed joint trial the group is constant. The other three trials differ from that constant precisely on the indicated subsets. The condition is sufficient here. At least two of the marked names must lie in \(G\), so every other group has at least two unmarked places and these can be kept opposite. At least one of the four groups is untouched and can supply either parity.

Thus three marked places give all three overlapping yes answers if two of the three belong to one group, and zero otherwise. For a set of four places the following gives the number of its three disjoint pairings that answer yes.

| Distribution among mixed groups | Positive pairings |
|---|---:|
| All four in one group | 3 for a group larger than four, 0 for a group of four |
| Three in one, one elsewhere | 3 |
| Two and two | 2 |
| Two, one and one | 2 |
| Four different groups | 0 |

All groups in \(R_0,R_1\) have size at least four, as required by this table. For instance in the two-and-two case the within-group pairing has no group touched by both reversals. The other two pairings each have such a group which still has unmarked places. Counting each choice of three or four places gives the remainder rows. [Arithmetic and local replay](check.py)

| Parts counted | Positive \(S\) | Overlapping \(I\) | Disjoint \(I\) | Total \(I\) |
|---|---:|---:|---:|---:|
| One \(R_0\) | 276 | 3,480 | 20,160 | 23,640 |
| One \(R_1\) | 231 | 2,676 | 13,977 | 16,653 |
| Left, only the 139 local templates | 12,649 | 146,784 | 326,928 | 473,712 |
| Right, only the 139 local templates | 12,649 | 144,498 | 329,214 | 473,712 |
| Whole left opening | 44,572 | 516,876 | 2,261,937 | **2,778,813** |
| Whole right opening | 44,572 | 514,590 | 2,264,223 | **2,778,813** |

Match the unchanged factors identically and the 139 complete 14-name menus arbitrarily, name by name. This is a single bijection preserving the full \(S\) table. Every name bijection also preserves whether two pairs overlap. The unequal overlapping subtotals therefore disprove an isomorphism of the indexed \(I\) tables under **any** bijection. An isomorphism of the missing relations would induce one of these readings, which is impossible. There is also a direct cardinality check. The prime 47 divides the 5,640 missing words of AA and divides neither 5,580 nor 6,432. The common nonempty remainder factors cancel from a proposed equality of the two whole cardinalities.

This constructive result addresses one externally computed integer. The two separately reported subtotals already distinguish the example. The aligned menus agree on which individual next meetings can occur. No anonymous future event was priced from the balanced totals. For the question about growth controlling later growth (G19), the pair permission is part of the specified eight-name continuation. Nothing in the construction makes the counted number an issued distinction or uses it to authorize a later birth.

**Evidence and boundary.** The product and preparation are finite identities, and the local counts use exhaustive finite verification of the declared queries. The sole law, start and menu rule are inherited. The chosen histories and the reader's count are scaffolds for this counterexample. Rank two is the earliest local rank yielding three templates from \(E\). The construction provides no global minimality claim. [Run receipt](replay.md)
