**Confirmed with fixes.** The named histories reproduce the reported counts on the authors’ completed comparisons. Removing their size cutoff gives **7 of 427** losses directly kept at 240 family births after every separated side acted, up from **4 of 421**. Redeeming an ordinary released pair ends that pair’s contribution. A different contribution from the same birth can survive its redemption. The control establishes that withholding a birth with its users can change later divisions even when the birth separated no surviving old names.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — kept divisions under withholding with users | **Status:** Successful with corrections | Uncapped independent replay and explicit counterexamples |
| Local direction — following the separated labels | Continue | Seven observed losses survive service on every side |
| Broader exploration — dependence of a later division on an earlier one | Known alternatives | Keeping the birth while withholding its users distinguishes two effects |
| G5 Dynamics and G17 Typical and rare meeting patterns | Capability gained | Named tests identify which earlier omission restored a meeting |

The random counts below pool losses on ten 1,500-birth histories, seeds 101–110, with a uniform name followed by a uniform partner in its part. Each eligible loss counts once. The 83-birth history was constructed by hand. “At 240” counts subsequent births in all descendants of the acting part. All birth numbers in this report start at one. The random per-loss files use zero-based keys for the later losses.

## The law and the recorded histories

I reconstructed the missing words from the prescribed two completions. The seed has all even words except the constants. For a payment of names `x, y`, the fresh six must be mixed and both old orientations of parity `1 + p(fresh six)` (modulo two) must be missing. The independent implementation keeps local parity conditions connected by shared auxiliary bits. Paying two names tests both orientations in every intervening condition. A forced shared bit separates two independent factors. Each remaining condition admits a change of any two specified letters. Orienting those changes consistently gives two missing words that differ on any chosen pair in the same part. Separate parts have separately fixed parity. This certifies complete partner sets on the actual histories and their replays. [Source identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Independent law](law.py)

Direct physical enumeration checked 135,424 exterior words and 334 candidate pairs on small histories. A separate physical calculation agreed at 524 cuts of the recorded history and its replays. The latter check tested 33,058 within-part pairs on actual parts, 171,497 under single withholding, and 706,051 under withholding with users. The law processed all 18,000 actual births on the twelve long tapes. On the long replays, complete partner sets were certified through the local conditions. The implementation also checked legality and coarsening of the partition on common names. [Law validation](law_validation.py) · [Recorded checks and literal links](short_results.json)

| Recorded birth | 16 | 25 | 32 | 35 | 54 | 63 | 70 | 80 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Meetings lost between surviving old names | 608 | 608 | 368 | 20 | 608 | 608 | 368 | 20 |

These are all the losses. On the 35-birth prefix, withholding 16 restores 84, 36 and 20 meetings at 25, 32 and 35. Withholding 25 restores 36 and 20 at 32 and 35. Withholding 32 restores 20 at 35. On the 83-birth tape, loss 35 has 20 direct pairs initially, 60 at its pair’s redemption at 43, and 480 at 83, out of 1,352 whole kept pairs there. Its later losses are 54, 63, 70 and 80, restoring 84, 84, 36 and 20 meetings. Single withholding closes at 71, the first use of its six, and finds the first three. Withholding with users skips only 35 and 71. The original replays of 16, 25 and 32 stopped before the end. Their direct counts at 83 are now 2,828, 3,296 and 2,916. Every recorded loss remains directly kept through the last cut. [Full recorded trajectories](short_results.json) · [Independent check of the interrupted replays](uncensor_results.json)

## What the definitions establish

The withheld births are the least set containing the focal birth *h* and closed under actual use of a name issued by a member. Keep the other births on their recorded names. A common name is currently alive in both histories. One can also prove legality. Interchange a withheld birth followed by a kept one. Their inputs are disjoint, and the latter uses none of the former’s six. At a fixed exterior, either order requires both fresh sixes mixed and the same four combinations of old input orientations. The final missing witness supplies legality in the reversed order. Repeating the interchange puts every kept birth first. The remaining withheld births can only separate existing parts. On presently common names the replay therefore permits every meeting that occurs in fact.

A label follows one resulting part of *h* through its actual descendants. The direct set compares different labels among common names. Initially it counts exactly the old meetings lost at *h*. Later it gives a fair reading of whether those *lineages* still meet differently at that cut. The names can turn over. Neither identity of the original pair nor transmission of a particular excluded word follows from the count. The whole set also includes divisions later made within a label. A study “transfer” is counted at a later **kept loss**, on its **surviving old common names**, immediately after that loss.

**Once empty, the direct set stays empty.** A withheld birth can remove common names. A kept birth consumes two common names of one actual label in one replay part. Its new six carries that label there, subject to any further separation. No replay part acquires a previously absent label. A last pair lost at a withheld birth was used up. At a kept birth, if the replay part stayed together, the new six of the acting label would still meet the other label. Emptying there therefore requires a separation on the replay. This classifies the final event. It allows earlier use-up of individual witnesses. As an additional test, I kept the label on each replay-live name that a withheld descendant consumed in fact. For **all 424** emptyings in the uncapped eligible sample, this larger set was empty both at the emptying birth and at 240. [Augmented-label test](classify_empty.py) · [Per-loss results](classify_empty.json)

## Where the healing proof holds

Before redemption, the untouched triple on the replay remains mixed and is seen by the rest only through parity. At redemption the two opposite orientations work. The equal orientations would require the triple’s remaining singleton to be mixed. Consequently the fresh six is independently mixed and even on both histories. Descendants of the redeemed pair contribute zero direct pairs thereafter. For a cross between two ordinary mixed groups, each exterior name could meet a name of the first group beforehand. Its two exterior values remain available, and the parity of the new mixed six can accommodate either value. Each group remainder of size at least three can likewise meet the six. Only the released pair or pairs separate from this remainder. In this case the whole direct set is empty **by the last redemption**. [Submitted proof](../proof/heal.md)

Three reachable seed histories distinguish the stronger claims. I also enumerated the decisive missing-word tables literally and checked every meeting between common names. [Construction and enumeration](proof_witnesses.py) · [Named payments and counts](proof_witnesses.json)

| Claim challenged | Exact check |
| --- | --- |
| An unredeemed pair keeps a change indefinitely | In a six with one mixed triple and three free names, cross a triple name with one free name. Withheld users spend the other two free names against the fresh six. Direct pairs go 4 → 2 → 0 while the released pair is still idle. |
| With two ordinary triples the whole set empties exactly at the second redemption | Cross the two triples in their own six-name part. The four direct pairs join the two released pairs on the replay. Redeeming the first clears all four while the second remains idle. |
| Releasing no other pair suffices for whole-set healing at redemption | With the proof’s written hypothesis allowing any outside name, the payment can also set an old six apart. Redeeming the sole pair leaves 12 of the original 28 direct pairs between other labels. |

There is also a counterexample **on a requested tape**. At birth 478 of seed 110 the children have 12, 20 and 2 names. Only one is an opposite pair. Its redemption at birth 611 reduces that label’s contribution from 60 to zero. At the same birth the whole direct count goes from 204 to 144, and it is 260 at tape end. The outside name in this case matters for the distinction between the proof as written and a cross expressly restricted to two ordinary mixed groups. [Named trace](replay_heal_110_478_trace.json)

I followed **every pair release to tape end** on seeds 103 and 110. Their 591 pair-producing losses released 625 pairs. Of 604 pairs certified as ordinary triple remainders, 210 were redeemed. All 210 isolated their new six on both histories and made zero subsequent direct contribution. Of the 21 other pairs, six were redeemed. Altogether 409 pairs remained unredeemed at the final cut. In five ordinary two-pair losses both redemptions occurred on tape, and all five whole sets emptied at the second. The counterexample above explains why that finite observation cannot fix the equality time. A count equal to twice the number of other old survivors identifies a division of a given size, but alone cannot certify the old mixed triple. [Seed 103](replay_heal_103.json) · [Seed 110](replay_heal_110.json)

## What stayed directly kept

| Uniform-name cohort | 60 family births | 120 | 240 | Side idle, kept / observed at 240 | Every side acted, kept / observed at 240 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Authors’ 1,231 completed comparisons | 1,040 (84.5%) | 928 (75.4%) | 810 (65.8%) | 806/810 | 4/421 |
| All 1,238 eligible losses | 1,044 (84.3%) | 932 (75.3%) | 814 (65.8%) | 807/811 | 7/427 |

The corresponding whole-set counts are 1,132, 1,114 and 1,124 on the original cohort, and 1,139, 1,121 and 1,131 on the complete one. Every compared direct count, whole count, per-target transfer and side flag agreed on the overlapping comparisons. Of 12 losses whose original calculation stopped for size, seven had 240 later family births. The other five ran out of tape first. Of 14 interrupted controls, ten were eligible. Every one of the 424 complete-cohort direct sets that emptied did so at a kept birth. Four of those losses still had a side idle at 240. “Every side acted” counts a birth anywhere in each side’s descendants. One such birth need only use two names. [Horizon replay](replay.py) · [Interrupted cases](uncensor_results.json)

Using the full eligibility rule on each tape gives the following counts. The 60, 120 and 240 columns use the eligible losses in that row as their denominator.

| Seed | Eligible losses | Direct at 60 | At 120 | At 240 | Idle, kept / observed | Every side acted, kept / observed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 101 | 108 | 89 | 81 | 70 | 70/70 | 0/38 |
| 102 | 136 | 119 | 100 | 88 | 88/89 | 0/47 |
| 103 | 193 | 170 | 162 | 143 | 142/142 | 1/51 |
| 104 | 151 | 127 | 119 | 106 | 106/109 | 0/42 |
| 105 | 174 | 154 | 142 | 129 | 128/128 | 1/46 |
| 106 | 28 | 18 | 17 | 14 | 10/10 | 4/18 |
| 107 | 152 | 131 | 115 | 101 | 101/101 | 0/51 |
| 108 | 59 | 39 | 32 | 23 | 23/23 | 0/36 |
| 109 | 117 | 102 | 84 | 75 | 75/75 | 0/42 |
| 110 | 120 | 95 | 80 | 65 | 64/64 | 1/56 |

On the authors’ size-based “pair release” grouping, the original idle-side counts are 747/751 for that group and 59/59 for other losses. With every side acted they are 1/402 and 3/19. The 401 that healed in the first group are an empirical count. Under the structural check, that group includes eight acted releases without the ordinary-triple certificate and leaves out twelve acted two-pair releases.

| Seed / focal birth | Direct pairs at 60 | At 120 | At 240 | Later losses counted through 240 | Of these, lost entirely if the focal birth is kept and only its users are withheld |
| --- | ---: | ---: | ---: | ---: | ---: |
| 103 / 213 | 4,806 | 17,658 | 29,150 | 3 | 0 |
| 105 / 33 | 3,408 | 10,704 | 30,800 | 1 | 0 |
| 106 / 135 | 2,226 | 4,378 | 7,164 | 3 | 1 |
| 110 / 89 | 432 | 660 | 2,496 | 4 | 1 |
| 106 / 14, recovered | 798 | 2,072 | 7,452 | 2 | 1 |
| 106 / 31, recovered | 936 | 1,840 | 6,560 | 3 | 2 |
| 106 / 33, recovered | 8,856 | 14,986 | 29,784 | 6 | 2 |

These are seven births, with five isolating an intact six issued by an earlier birth. On seed 105, birth 33 collects six old names from two earlier births **with its own fresh six** in a 12-name part. On seed 110, birth 89 separates a pair. These examples establish neither seven distinct kinds nor a common inherited restriction. All seven were still directly kept at tape end, after 261 to 1,370 later family births. Four had decreases between individual cuts after 240. On the two uniform-legal-pair tapes, 577/582 were directly kept at 240 and just one eligible loss had every side acted. [Longer follow-up](follow_seven.json) · [Seed 105 replay](replay_name_105.json) · [Uniform-pair seed 201](replay_pair_201.json) · [Seed 202](replay_pair_202.json)

## How fair is the control?

The every-fourth sample starts at the first birth with zero lost meetings between **surviving old names**. I checked the selection against all ten named histories. Twelve of the 3,008 sampled controls separate the fresh six alone. One of these reached 240 family births, and contributed zero transfers. The original comparison shares histories and a family-birth horizon, but the two groups differ in starting size, preparation, and which observations close. Grouping by three size ranges does not match individual births.

| Comparison | Zero-loss controls | Losses |
| --- | ---: | ---: |
| Later losses counted within 240, original completed cohort | 2,372/1,013 = 2.342 | 2,222/1,231 = 1.805 |
| Same count, all eligible | 2,403/1,023 = 2.349 | 2,241/1,238 = 1.810 |
| Below 100 names, original cohort | 351/68 = 5.16 | 377/67 = 5.63 |
| 100–399 names | 1,206/190 = 6.35 | 1,067/205 = 5.20 |
| 400 or more names | 815/755 = 1.08 | 778/959 = 0.81 |
| Single withholding, closed comparisons only | 373/2,197 = 0.170 | 220/2,234 = 0.098 |

The original control mean exceeds the loss mean in each of the ten histories. All seven newly eligible losses and ten newly eligible controls are below 100 names. Their inclusion changes the small-size means to 382/78 = 4.90 and 396/74 = 5.35. The literal counts and all first-use dates agree with independent named replays, including open comparisons. Closing selects births whose six was used before the tape ended. [Recount and size comparisons](comparison.json) · [Independent literal replay](short_tapes.py)

**One-to-one match.** I paired a loss to a true no-division control in the same history and same continuing part, at most 25 tape births apart. Acting sizes could differ by at most four names or 5% of the smaller size, whichever was greater. After a division the child with the most surviving old names continues its parent for this match, with smallest name breaking ties. Pairing used the smallest relative size difference first, then the smallest birth gap, without replacement or use of the outcome. Among **819 matched pairs**, controls had 1,680 later losses (2.051 per birth) and losses had 1,330 (1.624). The control was higher on all ten tapes. Exact size leaves only 16 pairs, with 68 against 47. In 1,086 matched pairs of closed single omissions, the counts were 258 against 115. The result survives this match. Acting size and age do not exhaust the differences between payments. [Matching rules](compare.py) · [Matches on the complete cohort](matched_full.json)

**Same birth and same omitted users.** I also ran the more direct comparison suggested at design review. I kept the focal birth and omitted exactly its strict users. I compared this with omitting both, counting on the same old common names immediately after each later kept loss. Of 2,241 transfers from losses, **1,844** still qualified with the focal birth kept and **397** disappeared. In seven further cases the event still qualified but restored fewer pairs. For the controls, **1,683** of 2,403 still qualified, **720** disappeared, and two further cases restored fewer pairs. The extra effect of omitting the focal payment can therefore also occur when it separated no old pair. On the recorded tape all four transfers from 35 disappear with 35 kept and its users omitted. On seed 105, the sole transfer from birth 33 restores the same 20 pairs in both comparisons, even while 33 itself has 30,800 direct pairs at 240. [Paired intervention](users_only.py) · [Counts and named cases](users_only.json)

The control supports a specific reading. The amount of spread alone cannot identify inheritance of a division. It also shows why a blanket assertion that no particular later loss depends on the focal payment goes too far. Establishing inheritance in the glossary’s stronger sense requires following the same earlier exclusion into the later relation. These comparisons count restored pair meetings.

## Frozen predictions and decision

| Prediction | Referee score | Evidence |
| --- | --- | --- |
| P1, literal 0.08–0.13 and switched 0.13–0.22 | Held on these samples | Literal 220/2,234. Archived switched 255/1,696 = 0.150. An independent uniform rival draw gave 282/1,706 = 0.165, including closures at illegal births. |
| P2, whole above 80% and direct below half at 60 | Failed as a conjunction | On all eligible losses, whole 1,139/1,238 = 92.0%, direct 1,044/1,238 = 84.3%. |
| P3a, ordinary pair healing | Confirmed for the redeemed label only under the written hypothesis | For the ordinary two-group case, empty by the last redemption. Timing equality, indefinitely kept idle pairs, and the broader whole-set clause have counterexamples. |
| P3b, recorded loss 35 stays directly kept through 83 | Held | 480 direct pairs at 83, with no intervening emptying. |
| P4, deepest chain longer under withholding with users | Held on each uniform-name tape | Depth 7–12 losses against 2–4 under single withholding, including uncapped replay. Fifteen literal links fall outside the corresponding 240-birth transfer lists. Seed 101, birth 108 to birth 595, is one. |
| P5, lower direct fraction at 240 than 60 | Held strictly | 814 versus 1,044 among the same 1,238 losses. Once-empty gives the weak inequality. The observed 230 additional emptyings give strictness. |

**GO under the written rule.** All seven acted cases stay directly kept through 240 family births with at least one transfer. The rule could also pass with an idle side and an unrelated later difference. Even among the seven, the three transfers from seed 103 birth 213 and the one from seed 105 birth 33 survive with the focal birth kept. Finite survival and a later transfer together leave the identity of the inherited restriction open. A permissible order can also postpone a direct emptying indefinitely. In the use-up example, repeatedly pay two names of the newest withheld six while leaving the two free survivors untouched. Every payment is legal and withheld, the replay stays fixed, and all four direct pairs remain. This rules out a single bound covering *all orders*. It supplies no positive-probability conclusion under uniform name then partner.

**Words and limits.** “Directly kept” and “healed” here have the study’s local meanings and require a cut or an emptying birth. A “kept birth” is one replayed on its recorded names. The glossary already uses **transfer** for a later excluded word that depends on a corresponding earlier exclusion. Qualify this study’s count as a later loss whose surviving pair is restored on replay. The exact original switched rival choices were not recorded in the named rows. I recounted their saved outcomes and independently drew uniform rivals using sorted names. The runs stop at their tape ends. They do not determine the probability of indefinite keeping, how long each later restored meeting lasts, or whether the seven cases share an excluded word. The report uses the supplied instrument as the frozen specification. Its freeze date was not independently authenticated. [Glossary](../../../publication/knotlab/INTUITIONS.md#glossary) · [Switched-pair draws and closures](switched_results.json) · [Depth check](replay_chain_summary.json)

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Determine what restriction survives in the seven cases | 2/3 — Substantial | 3/3 — Ready | Compare the named exclusions at 240 and at a later loss → identify a common exclusion or a counterexample | Selected · awaiting go-ahead |
| 2 | Count divisions by the parts they form | 2/3 — Substantial | 3/3 — Ready | Distinguish intact sixes, mixed old and fresh sixes, and released pairs → classify the seven histories | Alternative · deferred |

**Corrections:** Narrowing. Restrict the healing theorem to its proven labels, include interrupted eligible comparisons, qualify the control and its inference, and distinguish the seven observations from distinct kinds. The proposed corrections are recorded here within the referee’s write scope.

**Goals:** G5 and G17 gain a checked finite comparison and counterexamples to the stronger timing claim.

**Assumptions:** A596 selects withholding with users and descent labels as the reading of keeping. The control comparisons give empirical tests of that choice.

**Scaffolds:** Named finite tapes, the two weightings, the constructed recorded history, the three horizons, the every-fourth control, the rival draw, the referee’s matching tolerances, and the choice to retain labels of names consumed by withheld births in the additional check.
