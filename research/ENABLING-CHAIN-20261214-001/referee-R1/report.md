# Independent referee report on enabling payments

**Verdict — The two reported rival checks hold. The proposed general explanation is false.** An old pair that meets after a payment already met before it. Two alternative payments can nevertheless remove different meetings. Even when both payments belong to the old name’s part, one can issue six names that meet it and the other can issue six that do not. A separate construction realizes two such steps in succession, each reading one more independent choice.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · enabling payments | **Status:** Successful | Exact criterion, two replays, constructive counterexample |
| Local direction · saved first gate and rival pool | Retire for a same-part first comparison | Zero qualifying cases across all 1,402 rivals |
| Broader exploration · successive choices | Known alternative | Two same-part comparisons in an eight-history preparation |
| Long-term goals · G5 Dynamics and G18 Comparing growth laws | Capability gained | Which payment is made can control how a later input is read |

**Next step:** Research directions — No next action selected. **STOP** at the completed referee brief.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Keep the study’s original gadget and name restrictions | 2/3 | 2/3 | Vary the first gate with a same-part rival → two strict steps or exhaustion of a declared pool | Alternative · deferred |
| 2 | Explain a saved gate with four missing words | 1/3 | 3/3 | Apply the parity criterion to one strict pair → exhibit four missing words for its gate and an allowed word in every proposed set of four for its rival | Alternative · deferred |

The first would test whether the original restrictions support the independent-choice example. The original rival pool is exhausted for its fixed first gate. The second would explain a specific payment using its old missing words. The exact criterion is proved below.

**Corrections:** Narrowing — The earlier seed-120 gate-versus-rival result stands. Its recorded rival being in another part suffices to explain the loss. The proposed universal prepayment-part explanation is refuted.  
**Goals:** G5 and G18. This is a referee finding within the study.  
**Assumptions:** “Same part” in the control is measured immediately before either alternative payment.  
**Scaffolds:** The preparations, matched names, gate and rival choices, and rule for which payment to make are supplied. The checks vary the rival, one input at a time, and the order of the three inputs in the separate construction.

## What one payment implies

A word is an assignment on all unpaid names. It is missing when the earlier knots admit no completion of it. Two distinct unpaid names *meet* when some missing word stays missing after flipping exactly those two letters. A *part* is a class of mutually meeting unpaid names at the specified time. The part before payment and the part containing the new six after payment are different tests.

Let a legal payment consume old names `a,b` and issue a fresh six `U`. Write `w^ab` for an old word with exactly `a,b` flipped. Each of the following statements is exact for every finite history under the eight-name rule.

| Query after payment | Necessary and sufficient condition before payment |
| --- | --- |
| Surviving old names `z,t` | For some old word `w`, all four of `w, w^ab, w^zt, w^abzt` are missing. |
| Fresh `u` in `U` and surviving old `z` | With all other old letters fixed, all four assignments of one parity on `a,b,z` are missing. Equivalently, the four old words are `w, w^ab, w^az, w^bz`. |

**Proof.** Write `s` for the six new letters. The eight-name rule admits every odd-weight word and the two constant words. Thus it admits both payer assignments of parity opposite to the parity of `s`. When `s` contains both letters, those are exactly the two assignments it admits. For the new word to be missing, each of these two old completions must be missing. When `s` contains both letters this condition also suffices.

For the first row, flipping `z,t` keeps `s` fixed. Hence the same two payer assignments must be missing both times, as the four words in the row specify. Conversely, choose a six containing both letters of the required parity. Those four missing completions give the required meeting.

For the second row, flipping `u,z` reverses the parity of `s`. The two missing payer assignments for the first value of `z` and the two of opposite parity for the second value give all four triples of one parity on `a,b,z`, with every other old letter unchanged. Conversely, choose `s` of the required parity with both a zero and a one among the five letters other than `u`. Both sixes then contain both letters, so the four missing old completions suffice. This proof includes the two constant-word exceptions in the primitive.

The first row proves that an old meeting can be retained or lost. The second implies that if `u,z` meet, then `z` met **each** payer before payment, by flipping `a,z` or `b,z` in the four old words. A rival in a different part from `z` therefore guarantees refusal in that history. Knowing that all three old names were in one part gives only separate two-letter witnesses. The new meeting needs one fixed setting of the other letters for all four missing words.

## Two successive same-part comparisons

Begin with names 1–8. Pay (1,2), (3,4), (5,6), (7,9) in that order. Each payment issues the next six consecutive names, beginning with 9–14. At this point every pair of the 24 unpaid names meets. Compare the following payments. The second row starts after the first row’s gate payment.

| Payment on the actual history | Legal rival from the same part | Next pair | After gate | After rival |
| --- | --- | --- | --- | --- |
| (10,11) issues 33–38 | (8,15) issues 33–38 | (21,33) | Legal | Refused |
| (21,33) issues 39–44 | (12,16) issues 39–44 | (22,39) | Legal | Refused |

All 28 unpaid names meet pairwise before the second comparison. Every queried name survives under both alternatives. In the first comparison the common **old** pair (12,21) also meets after the gate and is refused after the rival. After each rival, names 21–26 form a part of their own. Every missing word then has even parity on 21–26, which explains why changing just one of them together with a name outside that six fails. The literal check also found both parities on the survivors of 21–26 after each gate.

I checked the payments by conjoining the eight-name allowed relations and existentially forgetting the two payers at each birth. Every reported part was recovered from tests of **every** pair of unpaid names. For each named positive query, two explicit missing words were also checked against the physical knot clauses. For each refusal, the search for a common pair of missing words was unsatisfiable. An exhaustive first-payment control compared all 4,096 unpaid words with all 16,384 physical assignments. [Literal replay](literal_small.py) · [Words, parts and parity checks](literal_small.json)

## What happened in the two recorded comparisons

**Seed 120.** The gate (34,335) was legal in 27 of the 64 prepared histories. In every one, 334 met the gate’s payers beforehand and was apart from both rival payers (339,342). Both choices issued 351 and left 334 unpaid. The query (334,351) was legal in all 27 gate outcomes and in zero of their forced-rival outcomes. In the other 37 histories the policy paid the rival. It was in 334’s part in 16 of them, and those were exactly the 16 that allowed the query. Thus prepayment part membership predicts the full truth table for this pair under each rule, with 43 permissions under the recorded policy and 16 under the forced rival. The earlier 27-history comparison was a real difference between legal payments. The 16 other permissions matter when applying the later study’s stricter definition.

I also tried every payment in 334’s part that left 334 unpaid in those 27 histories. All 2,835 payment–history trials preserved the query, including 2,106 disjoint from the gate. The incidence replay covered all 64 histories. Direct primitive checks covered the recorded rival and the same-part rival (35,36) on the all-A history, and the recorded rival on the all-B history. [Seed replay](seed_check.py) · [Truth table and replacement results](seed_check.json)

**Step two after (7,13).** The prepared family has six independent choices, two per gadget, giving 64 histories. The first gate was paid in 48. I rebuilt the named payers, the permitted pool of rivals, and both payment outcomes from the earlier referee’s physical incidence code. I compared the computed counts with the saved records afterward. The 40 rivals are a systematic sample of the ordered pool, every 35th starting with the first. Each count below treats a rival and a candidate pair together. The same pair can qualify with several rivals.

| Rivals replayed | Rivals with 72 candidates | Rivals with zero | Qualifying rival–pair choices | Legal history occurrences with rival in old name’s prepayment part |
| --- | ---: | ---: | ---: | ---: |
| Reported 40 | 39 | 1 | 2,808 | 0 / 96,876 |
| All 1,402 eligible rivals | 1,386 | 16 | 99,792 | 0 / 3,442,824 |

A predictor that uses only the selected payers’ prepayment part wrongly predicts permission on 26,676 candidate–history occurrences in the sample and 948,024 across the full pool. It misses zero actual permissions. On the forced-rival policy both error counts are zero. The counts include each qualifying rival–pair choice on each of the 64 histories, including refusals.

A different part therefore suffices to explain the forced-rival refusal on **every positive occurrence**. It does not explain the full reading under the gate. Consider candidate (327,25) with rival (184,205). Hold five of the six preparation choices fixed. In AABAAA and AABBAA, 25 meets both 7 and 13 before payment, 25 is apart from the rival, and both alternative payments are legal. Paying (7,13) allows (327,25) on AABAAA and refuses it on AABBAA. Paying (184,205) refuses it on both. The fourth choice, belonging to the second gadget, changes the gate’s result even with prepayment membership held fixed. Both queried names remain unpaid. I checked these four outcomes again directly from the primitive. [Full rival replay](step_two.py) · [Counts and sampled candidate histories](step_two.json) · [Literal check](literal_sample.py) · [Four outcomes and witnesses](literal_sample.json)

## Can a second payment read another choice?

Yes, even if a rival in the same part must remove permission on **every** successful history. A separate preparation starts from the eight-name seed, makes eleven common payments, then offers three binary choices of legal payment. The first pays 51 with either 57 or 6, the second pays 52 with either 63 or 18, and the third pays 53 with either 69 or 24. Write `b1,b2,b3` for the three choices, assigning 1 to the first option each time. All eight combinations are legal. Swaps of the alternative payer names match the unpaid rosters while keeping every later gate and rival name fixed.

| Gate | Rival, legal in all eight histories | Histories permitting the gate | If the preceding payment is forced to its rival |
| --- | --- | --- | --- |
| (8,10) | (30,31) | `b1` · 4/8 | First gate |
| (93,20), using 93 issued at the first gate or rival | (36,37) | `b1 AND b2` · 2/8 | 0/8 |
| (99,26), using 99 issued at the second gate or rival | (42,43) | `b1 AND b2 AND b3` · 1/8 | 0/8 |

On both positive histories for the second gate, its old name 20, the first gate’s payers and the first rival’s payers all met pairwise **before** the first payment. The same check holds for old name 26 and both alternatives at the second payment on the positive history for the third gate. The queried names survive in every comparison. Thus on the all-one history both successive permissions pass the same-part control. Across the eight histories each also depends on a choice that every earlier gate ignored. A second referee computation rebuilt the physical incidences and found the same truth tables and rival refusals in all six orders of the three preparatory choices. [Physical payment list and primitive replay](choice_chain.py) · [Eight histories and missing-word witnesses](choice_chain.json) · [Order check](choice_incidence.py) · [All six orders](choice_incidence.json)

The independent-choice construction uses one supplied payment per input and reads surviving names from the prepared triples. The study’s 64 histories instead use two contributions per gadget and exclude private names from the candidate search. For the specified first gate and all 1,402 eligible rivals, exhaustive replay rules out even the first qualifying comparison with a same-part rival on a positive history. I did not test every first gate or every other preparation obeying those gadget restrictions. The preparations above demonstrate permission under selected legal payments. Whether growth itself selects those payments is open.

The numerical replays used the earlier referee engines and read the authors’ saved inputs and counts as data. Direct primitive projection covered the named small examples, the separate eight-history construction and selected large-history controls. The original 64-history census used exact physical incidence. Each Python run used the project virtual environment, an 8 GiB address-space cap, one core and a timeout of at most 20 minutes. I wrote only in the assigned referee directory and made no commit or publication.
