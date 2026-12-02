# Referee R2 · The laying rule for the substitution tower
**Confirmed with fixes. Block on one control comparison. No Block on the tower construction, the strict all-laws-needed theorem, or the obstruction to every fixed bound.**

With the seven-law pattern T7 and a pair order supplied, unbounded laying grows its repeated substitution from one knot at every height. The bound of one grows height three and fails at height four. Two qualifications change the comparison the owner sees. A disconnected control has a 125-law component that only the laying rule can grow. And on the fourth reading already in A339, **strict up to forced laws**, the two rules demonstrably grow different stages.

## What holds

### Proofs

| Claim | Independent check and scope |
| --- | --- |
| Lemma 1, missing words | Of the 16 complement-closed relations on a triple, exactly five have all pairs free. One has all eight words and four exclude one complementary pair each. Removing two or more complementary pairs leaves the remaining words in a tied pair relation. |
| Lemma 2 and Theorem 1, necessity | Adding any number of already implied unsigned laws changes zero allowed states. Inductively the born laws, including the current birth, entail every laid law at every later stage. Deleting a laid law cannot change a fixed reading of the states. A stage whose every law is individually needed therefore has an order of accepted births legal under both rules. This covers the first three A339 necessity tests. |
| Lemma 3 and Theorem 2, reach | Restricting witnesses from a faithful target supplies all pair words, all eight words on each unlisted triple, and all six unequal words on each target law. The only new knots to lay are omitted target laws whose equal words are impossible. Each law reached in the supplied order has a previously held pair and at most one new distinction. All 164 pair orders of T7 reached it. All 8,640 pair orders of the complete pattern on three pairs reached it. |
| Theorems 3 and 4, every height | One group can take arbitrary values while the other two take opposite constants. This supplies every word on pairs and on triples repeating a group. An unlisted triple across groups has at least one position absent from T7. Pulling back the eight base words at that position supplies all eight in the power. T7 is faithful on 106 states. Its six shared-pair links connect all seven laws, and changing one letter at a time connects every power. |
| Theorem 5, layer readings | Each copy of the seven laws forces unequal majorities on its nine values. Induction gives containment at the next layer. Conversely, repeating each value of an allowed lower stage throughout its block realizes the entire lower state at once. Of all 512 nine-bit words, exactly T7’s 106 occur at height two. At height four all 343, 49 and 7 specified intermediate crossings bind, and each layer’s crossings alone bind the next. The top has six words. |
| Lemma 4, budget and start | From at most |C| − k − 2 held laws of a (k+1)-robust set C, the first accepted step to reach |C| − k − 1 must complete C. A law involving an unheld distinction could be made all zero by pair freedom and free extension. Thus every missing implied law really is visible to the gate. At most one of the added laws of C is born. At least k+1 must be laid. The recorded lower-stage copies hold 28 of 247 and 12 of 303, below the respective cutoffs 245 and 300. |
| Lemma 5, complete patterns | For positive group sizes and a specified all-zero law, with aᵢ≥1 zeros in group i, the broken count is ∏aᵢ + ∏(mᵢ−aᵢ). If one group is all zero the count is at least its size. Choosing a smallest group all zero and one zero in each other group attains μ = min mᵢ. Otherwise μ≥2 and the arithmetic–geometric mean bound is at least 2(μ−1)^(3/2)≥μ. Complementation covers all-one laws. The minimum matched across 11,811 assignments in 35 complete patterns. |
| Lemma 6 and Theorem 6, every fixed bound | Assign disjoint sets of letter positions to the three groups. At a position assigned to one group choose between two T7 laws differing only there. All combinations occur and give the complete pattern of the stated sizes. With t=⌊h/3⌋≥1, equal sizes 2^t give robustness 2^t−1. At 2^t≥k+2 the pattern has at least (k+2)³ laws and one founder meets Lemma 4’s cutoff. The bound fails from height 3⌈log₂(k+2)⌉ onward. For h=1,2, order-zero robustness is automatic. |

[Finite proof checks](proof_checks.json) · [Complete-pattern minima and boundary starts](robust_audit_lemmas.json)

### Growth, controls and readings

| Target and start | Births after the start | Implied knots | Most laid at one birth |
| --- | ---: | ---: | ---: |
| Height 3, one knot, recorded breadth-first order | 294 | 48 | 2 |
| Height 3, 49-law copy, recorded breadth-first order | 246 | 48 | 3 |
| Height 3, one knot, recorded bound-one order | 294 | 48 | 1 |
| Height 3, 49-law copy, recorded bound-one order | 246 | 48 | 1 |
| Height 4, one knot, recorded breadth-first order | 1,632 | 768 | 6 |
| Height 3, one knot, independent order choosing the largest eligible law index | 294 | 48 | 1 |

All 2,712 recorded births in these five walks replayed exactly. The independent order had 12 additional full projection checks. Heights 1–4 are faithful, with 7, 49, 343 and 2,401 held laws. At height four the exact check covers 29,403 pairs and 2,362,041 triples. Of the three breadth-first growth histories above, the numbers of births that actually laid anything were 42, 43 and 440. The recorded eight-law patterns explain every such birth in the two one-knot histories, and miss one from the copy. They miss two of 48 laying births in the bounded one-knot history and five of 48 from the copy. Five implied knots in each bounded history share no distinction with their particular birth. [Growth and exact readings](growth_audit.json) · [Event recount](record_evidence.json)

| Height | Largest 1-robust set | 2-robust | 3-robust | 4-robust |
| --- | ---: | ---: | ---: | ---: |
| 2 | 0 | 0 | 0 | 0 |
| 3 | 247 | 0 | 0 | 0 |
| 4 | 2,137 | 303 | 0 | 0 |
| 5 | Not run | Not run | 5,451 | 0 |

Independent pruning reproduced the listed law identities and maximality. A law broken in a state violating at most ρ current laws cannot belong to any ρ-robust subset of that remainder. At the fixed point, every nonzero violation breaks more than ρ laws. Direct deletion on the listed 303-law set also covered 200 seeded pairs, then **all 45,753 pairs and all 303 singletons**, with zero freed laws in 91,809 implication queries. The positive control freed both omitted laws in a complete eight-law pattern. At height four the bound-one backward search records 15 one-knot trials and three copy trials. The retained log supplies the initial three-trial batch. Only one full remainder was saved. It holds all 303 among 887 laws. The theorem excludes every order independently of these searches. [Pair deletions](robust_audit_pairs.json) · [Heights 2–4 and controls](robust_audit_core.json) · [Height 5, order three](robust_audit_height5_3.json) · [Height 5, order four](robust_audit_height5_4.json)

| Stage | Individually needed at the top | Needed for a middle crossing | Forced by all other laws | Strict up to forced laws |
| --- | ---: | ---: | ---: | --- |
| T7, height 2 | 12/49 | 29 | 0 | Fails |
| T7, height 3 | 10/343 | 44 | 247 | Fails |
| T7, height 4 | 18/2,401 | 116 | 2,137 | Fails |
| K27, height 2 | 0/729 | 0 | 729 | Passes |

K27, the complete 27-law pattern, takes six top words at heights one and two. All 27 height-two crossings bind. It takes 18 births and eight implied knots at height one and 216 births and 512 implied knots at height two. Its two heights have zero top-needed laws. Counting only born laws in T7’s one-knot histories gives **22/295** at the top under breadth-first laying and **19/295** under the bound-one order. With the supplied copy counted among the born laws the counts are 21/295 and 12/295. The height-four one-knot history has 62/1,633. [Control readings](reading_audit_controls.json) · [Control growth](reading_audit_growth.json) · [Born-law deletions](reading_audit_born.json)

At height three the all-nine-slot control N7 and each connected single-law deletion reached its full target. N7 has **0/56** bound intermediate crossings and all eight top words. Deleting any one of base laws 0, 3 and 6 gives 191 births, 24 implied knots and eight top words. Each holds 62/81 distinctions. **None of its 36+6 candidate crossings has every raw distinction held.** Among 126,225 labelled seven-law patterns connected by shared pairs, 23,625 use all nine slots. All 23,625 are faithful, 1,728 bind the top and 21,897 leave it free. N7 was chosen from the latter group. Its raw state `000 100 100` has three zero majorities. Repeating that assignment on the last slot of every word makes every intermediate reading zero, at any height. Complementation and constant unequal groups supply the other words. N7 tests the implementation on a fully held pattern, but its free upper readings already follow from the choice of the base. [Pattern enumeration](record_catalogue.json) · [Control witnesses](reading_audit_controls.json)

**The strict-subset exclusion holds for the 49 specified laws and the nine fixed majority blocks.** Only the seven listed crossings can bind, and only their full family among 128 families binds the top on otherwise free readings. Of 2⁴⁹ labelled subsets, 29 laws must be present to retain those seven crossings. Exactly 18,225 of the remaining 2²⁰ choices retain all seven. Their 100 inclusion-minimal subsets have 39–41 laws, of which 23–28 are individually top-needed. Every larger candidate contains a dispensable law. All 18,225 are connected by shared pairs, so removing the connectivity cuts introduced **zero** disconnected candidates capable of changing the conclusion. The 35-law control needs all 35 at the top but binds only three crossings. The 40-law control binds all seven and needs 24 at the top. [Subset counts and deletion witnesses](subset_audit.json)

### Rates

Under the earlier pair-tower study’s weighting, each of 300 seed indices per bias was replayed in all four arms, including refusing. The cap counts the founder among 49 born laws. All 900 ordered refusing endpoints, 321 available laying endpoints, and the 900 paired growth-only comparisons agree. All 1,029 implied knots over the three laying arms follow from born laws alone. All 389 brute-force before/after comparisons on laying events through 20 distinctions agree. [Full growth replay](rates_audit_census.json)

| Out of 300 per bias | 0.3 | 0.6 | 0.9 |
| --- | ---: | ---: | ---: |
| Histories laying anything, unbounded, all pairs offered | 12 | 72 | 48 |
| Histories laying anything, bound one, all pairs offered | 3 | 36 | 33 |
| Histories laying anything, unbounded, born knots offering pairs | 12 | 72 | 48 |
| Histories where born-only pair offers change the unbounded ordered endpoint | 2 | 23 | 13 |
| Stalls, identical across arms seed by seed | 2 | 20 | 144 |

The saved rates summary contained 181, 59 and 59 completed histories for the unbounded, bound-one and born-pair arms. The first inspection found 190, 59 and 65 successful runner records. At the audit snapshot (07:17 UTC, 2 December) there were 197, 59 and 65. The study’s full growth file was absent. Its earlier 65 full-reading records matched, including all **370 checkpoints in the 64 histories with no laying**. With no laying, both rules see the same ordered stages, pairs and proposal draws at every step. The stored final-stage comparison is order-sensitive, so it checks every accepted prefix as well. [Archive, denominators and coverage bounds](rates_audit_archive.json)

For unbounded laying, the snapshot’s first-layer hits were 69/69, 61/65 and 15/63. Only 0, 12 and 2 completed histories respectively had a checkpoint with both 27 distinctions and four compatible crossings. Requiring five compatible crossings, necessary to involve all nine readings in a binding, leaves 0, 2 and 0. No completed eligible free-reading screen was positive. Using the independently replayed histories to transfer readings where they agree leaves that flag **unresolved for 12, 61 and 6** of the 300 seeds. A three-layer reading on 81 distinctions has zero opportunities with this cap. These are checkpoint screens under the named weighting. [Fresh checkpoint readings](rates_audit_readings.json) · [Matched histories](rates_audit_archive.json)
