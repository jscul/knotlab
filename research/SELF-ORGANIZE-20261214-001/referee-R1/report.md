**Refuted.** Under the existing eight-name law, two contributions can jointly decide whether a later birth using their join is legal. In a matched set of four 18-birth histories, that birth is legal in AA, AB and BA and forbidden in BB. Every history has the same 80 available names under the declared matching. A further payment can carry the same three-of-four permission to a fresh name. L3, L4 and the corollary fail. L1 and L2 survive with the parity bookkeeping below. The exclusion of agreement-only and disagreement-only patterns in L5 survives by a different proof. [Four histories and all pair counts](joined_short.json) · [Replacement proof](no_matching.md)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · outside legality | **Status:** Successful referee test | A reachable outside pair changes |
| Local direction · organization by joining | Continue | A later use depends on both contributions |
| Broader exploration · repeated joint control | Unresolved | One further use is demonstrated |
| G5 Dynamics and G18 Comparing growth laws | Capability gained | The existing law realizes the finite effect |

## One inside payment changes a meeting outside

Number the seed names 1–8. Each payment issues the next six integers. Take the following nine common payments, in order.

```text
(1,2) (3,4) (5,6) (7,8) (15,21) (9,10) (11,12) (13,14) (39,45)
```

The first payment issued 9–14. Let S contain those names and all names subsequently issued by paying two of its members. It has stayed closed. Names 16 and 27 have no ancestry in S. At the ninth birth all 44 unpaid names can meet one another. Both alternatives below pay two names of S. Swapping 41 and 51 aligns the remaining names and fixes every outside name.

| Tenth payment | Sizes of the resulting parts | Can 16 and 27 meet? | Number of missing words |
| --- | --- | --- | ---: |
| (40,51) | 6, 16, 26 | No | 20,269,796,400,000 |
| (40,41) | 48 | Yes | 41,697,866,880,000 |

The six-name and 16-name parts in the first row are both wholly outside S. The outside itself has split. In the second row one missing word has ones exactly at 20, 26, 32, 37, 38, 50, 55, 56, 61, 62, 67 and 68. Flipping 16 and 27 gives a second missing word. The checker conjoined each physical knot's odd-or-constant predicate, existentially forgot the paid names, and checked every pair against the complement. [Code](counterexample.py) · [Full parts and witnesses](counterexample.json)

The parity calculation locates the error. After the first four payments, all four fresh sixes are mixed, their total parity is even, and their four parities cannot all be odd. In that last case the seed could be constant. After (15,21), let d be the parity of 27–32, and r the combined parity of the remainders of 15–20 and 21–26 and the fresh 33–38. Besides mixing and total parity, the outside condition requires d or r to be zero. Flipping 16 and 27 toggles both, so the two-flip requires d+r odd. Inside S, paying three disjoint pairs and then (39,45) gives the same two-bit condition on the third six and the other names of S. Payment (40,51) toggles both bits in its two old completions. Both can pass only at odd old inside parity, hence even new inside parity. At birth ten the whole missing parity is even. This forces even outside parity and eliminates the outside two-flip. The other payment leaves an outside witness. A one-bit restriction suffices to transmit the effect.

## Two contributions change a later use of their join

Use the same seed convention. The first two payments issue S1 = 9–14 and S2 = 15–20. In each alternative below A uses the first listed partner and B the second. The name matchings swap 12 with 21 for the first B and 18 with 33 for the second B. Every remaining payment in this display uses the same physical names in all four histories.

```text
Issue the two sixes       (1,2)    (3,4)
Grow S1 in A or B         (9,10)   (11,12 or 21)
Grow S2 in A or B         (15,16)  (17,18 or 33)
Join, then join again     (13,19)  (14,20)
Common later payments     (5,6)    (7,8)    (57,63)
                          (51,52)  (53,54)  (55,75)  (56,81)
                          (45,46)  (47,48)  (49,99)
```

The first join issued 45–50. The later birth (47,48) used two of those names and issued 105–110. **The birth (50,105) is legal in AA, AB and BA only.** Both names are outside both original closures and retain their physical identities. With the other contribution set to B, switching either one from A to B removes permission. This uses the study's original A/B intervention. What changes is the common order after the join. [Generator and primitive check](joined_short.py) · [All four named tapes](joined_short.json)

At that cut, of the 1,540 pairs wholly outside both closures, 432 meet in every history, 1,036 in none, and **72 in exactly AA, AB and BA**. All 144 pairs taking one name from each closure meet in AA alone. The survey covers all 3,160 unordered pairs of the 80 live names. It groups interchangeable names only when they come from the same issuing knot in every comparison. A separate 26-birth construction gives the same three-of-four result for names 116 and 153. [18-birth survey](joined_short.json) · [26-birth check](joined_probe.json)

**A further use.** From the 18-birth cut, (105,106) is legal in all four histories and issues name 117 in each. The new proposal (50,117) still has permission in exactly AA, AB and BA. At this cut 120 of the 1,770 outside pairs have that pattern. In a separate comparison, hold the whole AA past fixed and pay either the conditionally available (50,105) or its legal rival (50,100). Their unused names align by swapping 100 and 105. The physically identical pair (22,102) met before either payment. It loses permission after the first and keeps it after the rival. The pair (22,117), using the fresh name common to both alternatives, gives the same two verdicts. Across the 3,403 pairs of names literally available after either payment, 504 are legal only after the rival and 837 are legal after either payment. This establishes a causal consequence of **taking** the conditionally available birth. The four-history comparison and the fixed-AA rival comparison answer distinct questions. Indefinitely repeated joint control, increasing complexity, and selection of this order by the law remain open. [Downstream primitive replay](literal_second_use.json)

## Proof findings

| Claim | Verdict | Reason |
| --- | --- | --- |
| L1 · closed-set reading | Confirmed with a parity offset | For the whole history the side predicates and one total parity suffice. Fix missing words in other parts before restricting to one part. Their parity contributes a constant. |
| L2 · first join | Confirmed with the same convention | The fresh six must be mixed. The two old completions test both values of each paid name. This preserves the side restrictions under one total parity. |
| Complete menus | Confirmed | After substituting forced auxiliary bits, any two names of one remaining part have a two-flip witness. Different parts have fixed parity separately. |
| Factor update | Confirmed for the stated cross between different factors | Both projections require **both** values to work. The fresh six contributes all mixed words under the total parity. Already separate parts cannot rejoin. |
| Factor description of every later split | Refuted | Fixing the only remaining both-parity factor to the required parity can split it further. A one-parity predicate can itself factor. |
| L3, L4 and the corollary | Refuted | An inside payment separates two outside names. The second construction reaches a name issued by a genuine join. |
| L5 · no agreement-only or disagreement-only legality | Confirmed by a replacement proof | The available parities of a single closure are nested across its two alternatives. Cross-closure pairs require two independent single flips. |

For L1, counting all physical knots while keeping only the active part's names can flip the stated parity. After (1,2), (9,10), (11,15), (16,21), (17,22), (18,23), the opposite pair 19,20 has separated. Its missing words have odd parity. The missing parity of the seven physical knots is even and the other part therefore has odd parity. Fixing the separated pair contributes exactly the missing offset. The root in L1 is an **issued** six with two paid names. The eight-name seed enters as a physical knot on the other side. [Earlier literal split](../../SECOND-KIND-20261214-001/referee-R1/literal_replay.json) · [Submitted proof](../proof/joins.md)

The cited complete-menu result factors the whole missing relation over its actual parts. An arbitrary group of names in a representation under a total parity requires a separate irreducibility check. Even its both-parity condition can contain names unable to change singly. Within-factor births can also retain an old condition on the fresh parity. For example, paying two names in a mixed six leaves four old names R and six fresh names U, with U mixed and the additional requirement “R is mixed or U is even.” The study engine itself restricts a last both-parity block and refines the resulting fixed-parity relation. The proof that outside factors merely keep their placements skips this operation. Simultaneous departures and a sole remaining outside factor are covered by the counterexample above. The local cross formula and the persistence of a separation of **actual parts** remain valid. [Complete-menu proof](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) · [Birth calculation](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Engine normalization](../code/law3.py)

For L5, let m count a closure's issuing knot and its entirely internal births. We prove that every nonempty local predicate offers parity m modulo two, including after payments with an outside partner. Its possible values of “local parity plus m” are therefore either zero alone or both values. For a pair wholly outside the closure, switching to the alternative offering the additional value can only add permissions, whichever way the other contribution grew. Agreement-only or disagreement-only permission would require this direction to reverse. For a pair with one name in each closure, each side must allow a single-name flip. Those two independent requirements give a conjunction and allow a one-of-four result. An outside pair can give the three-of-four result above. This proof uses disjoint original closures and a coherent physical matching for each intervention. The two common joins are allowed. Overlapping contributions are outside that comparison. [Full parity proof](no_matching.md) · [Local finite check](parity_depth5.json)

## What the tests measured

| Test | Verified record | Qualification |
| --- | --- | --- |
| One contribution | 87 of 88 eligible pairs of histories differed. At all 3,033 recorded differing checkpoints, removing all descendants of S1 restored agreement. | There were 40 proposal slots per trial, 3,437 accepted follow births and 83 skips. Checks precede proposals, so a skipped draw can repeat a state. First difference 1–26, median 3, counts proposal indices. |
| Two contributions, at the join | All 9,292,818 pairs in 1,031 prepared quartets had unchanged legality. | Of 1,200 attempts, 169 lacked an eligible second six. Nine quartets later reached the engine's size cutoff. |
| Two contributions, completed | The 1,022 quartets comprised 506 on the study engine and 516 on the earlier referee engine. They had 38,416 accepted follow births and zero matching patterns. | Of 40,357,936 endpoint pairs, 35,261,104 were unchanged, 4,873,968 depended on one way, and 222,864 were one- or three-of-four. The completed trials skipped 2,464 draws. The aggregate 2,484 includes partial trials. |

The source surveys all pairs, including pairs outside both closures. The endpoint tables verify the stated localization **at those endpoints**. The intermediate surveys explicitly save matching events. The other pattern counts per intermediate step cannot be recovered from the saved summaries. The one-contribution test used descent through **either** parent, a larger set than closure through **both** parents. Agreement after removing descendants says exactly that pairs with both names in the remainder agree. In the seed-1001 descent file alone there are 52,380 changed pairs between a shared descendant and a first-only descendant and 52,558 between a shared descendant and a second-only descendant. A name's full list of partners can change. The 6,000-stage paired-engine agreement and 706, 78 and 341 expansion checks for L1–L3 reconcile with the study record. The expansion checks read the study engine's own representation. [Results](../results.md) · [Single test](../code/matched.py) · [Four-history survey](../code/twobytwo.py) · [Descent counts](../results/twobytwo_B_uniform_descent_1001_100_20.json)

**Independent literal census.** From the two untouched sixes issued by (1,2) and (3,4), I tested both A/B and A/C, first with one varied contribution, then with two. I exhausted all 378 common next payments in each single-variation family and all 630 in each four-history family, and read every next pair menu. That is 2,016 choices, 6,552 successor menus, and 1,357,776 pair tables. All menus were disjoint complete menus. At that depth every outside-pair check passed and none of the 982,800 four-history pair tables was a matching pattern. In the A/B four histories 8,836 pairs were legal in exactly one case across those continuations, and in A/C there were 5,184. The physical solver also agreed with direct enumeration of every joint assignment on the seed and the one- and two-birth controls, including 1,048,576 assignments on the last control. The 18-birth witness shows why a one-payment exhaustive follow-up alone cannot settle locality. [Literal method](literal_histories.py) · [Matched pairs](literal_matched.json) · [Four histories, B](literal_four_B.json) · [Four histories, C](literal_four_C.json)

**Independent study-size sample.** A new exact engine reconstructed each tape from the physical knots and their shared names at every surveyed stage. It agreed with literal enumeration on ten controls including a split into parts of sizes 2, 2 and 24. In the 100 single-intervention trials with seed 8621, 84 qualified, 83 differed and zero differences reached a pair entirely outside the varied closure. In the six four-history configurations with seeds 8631–8636, 526 of 600 qualified. Across 20,261 stages and 458,683,778 unordered pair-stage checks there were zero matching patterns and zero outside-pair discrepancies. The design included the study's prefixes of 10, 20 and 40, variants B and C, and 40 follow proposals under both ordinary first-name-then-partner and half closure-aimed weightings. A uniform-unordered-pair single comparison and a half descent-aimed four-way comparison each added 89 completed trials. A legal tape supplied by hand is enough to disprove a universal claim, regardless of its frequency under those weightings. [Sample summary](sample_summary.json) · [Incidence engine](sample_engine.py) · [Literal split control](sample_literal_split.json)

## What the owner can conclude

The tests hold the prefix, number of inside payments, available matched names, join, and every accepted later payment fixed across the compared histories. The alternatives deliberately change which earlier knot issued a paid name. Thus the physical past outside the intervention is controlled through the shared tape. The proposal weighting is asymmetric: a uniform live name followed by a uniform partner gives an unordered pair in a part of size m probability 2 divided by N(m−1), where N is the number of live names. A proposal illegal in the reference history is never drawn. A proposal legal there alone is observed and skipped. The menu census still detects that difference, but this acceptance rule omits its actual consequences. The fixed-AA rival comparison above supplies the missing intervention for one case. [Instrument](../instrument.md) · [Second-use replay](literal_second_use.json)

B/C, the follow weighting and prefix length were varied. Some reruns changed several of them along with the seed, and the deviations followed the first result. Four uniform descent files reclassify 342 completed histories from the closure files. Aimed descent runs also change the sampling pool and therefore the tape. Neither the horizon of 40 proposals nor the common-legality skip rule was varied by the original tests. The later joins and payments in the counterexamples were selected by hand. This separates an existence result under the law from a frequency or spontaneous-growth claim. [Design and deviations](../instrument.md) · [Decision under review](../decision.md)

A reading can depend on both contributions even earlier than an outside menu does. After the two common joins (13,19) and (14,20) in the small A/B design, take the outside word with ones exactly at 8, 50 and 56. It extends to a missing whole word in AA, AB and BA only. After the common payment (45,51), the outside word with ones at 8, 50, 56 and 62 has the same pattern. All outside-pair menus agree at those two cuts. A reading here asks whether some filling of closure names gives a missing whole word. A payment asks whether a word and its two-flip are both missing. These observations and the later legal-birth witness answer the two questions separately. [Exact readings and controls](literal_named_follow.json)

I recommend withdrawing the decision's universal prohibition and its conclusion that the law must change. The checked finite conclusion is that two separately grown contributions can jointly control a later use of their join, and paying that birth can affect another permission. The study and referee samples do not establish the frequency of that effect, that the law selects these orders without a preference, or a continuing increase in organization. The asserted extension to every other primitive with the same name-sharing limit has no proof here. This review covered the stated claims and records of this study. It did not reproduce the separate long-run, survival or probability results quoted from other studies.

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test a further independent contribution under the existing law | 3/3 — Barrier | 2/3 — Testable | Match a third contribution and one later payment → find a witness or exhaust the declared finite test | Alternative · deferred |
| 2 | Measure three-of-four outside permissions under a declared weighting | 2/3 — Substantial | 3/3 — Ready | Save every outside pattern by accepted birth → report the specified sample | Alternative · deferred |

The first direction asks whether the finite causal effect can accumulate. The second would measure how it arises under a chosen ordering. The referee assignment stops with the counterexample and the repaired theorem.

**Corrections:** Block for L3, L4, the corollary and the decision's all-orders obstruction. Narrowing for the part parity in L1, the proof of L5 and the proposal counts. The corrections are recorded here within the assigned write scope.  
**Goals:** G5 Dynamics and G18 Comparing growth laws gain a finite witness under the existing law.  
**Assumptions:** The comparisons use disjoint issued closures, matched alternatives and the stated eight-name primitive.  
**Scaffolds:** The payment orders, permutations, shared-tape acceptance rule and sampling weightings are supplied. The auxiliary holder appears only in the proof. All computations used the project interpreter, an 8 GiB address-space cap, a one-core affinity and a 20-minute limit per run. No author module was imported. No change was committed.
