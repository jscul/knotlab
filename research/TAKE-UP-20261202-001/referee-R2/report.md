# Referee R2 · The laying rule for the substitution tower
**Confirmed with fixes. Block on one control comparison. No Block on the tower construction, the strict all-laws-needed theorem, or the obstruction to every fixed bound.**

With the seven-law pattern T7 and a pair order supplied, unbounded laying grows its repeated substitution from one knot at every height. The bound of one grows height three and fails at height four. Two qualifications change the comparison the owner sees. A disconnected control has a 125-law component that only the laying rule can grow. And on the fourth reading already in A339, **strict up to forced laws**, the two rules demonstrably grow different stages.

[What holds](#what-holds) · [The fixes](#the-fixes) · [What was not run](#what-was-not-run) · [Rerun commands](#how-it-was-checked)

## What holds

### Proofs

| Claim | Independent check and scope |
| --- | --- |
| Lemma 1, missing words | Of the 16 complement-closed relations on a triple, exactly five have all pairs free. One has all eight words and four exclude one complementary pair each. Removing two or more complementary pairs leaves the remaining words in a tied pair relation. |
| Lemma 2 and Theorem 1, necessity | Adding any number of already implied unsigned laws changes zero allowed states. Inductively the born laws, including the current birth, entail every laid law at every later stage. Deleting a laid law cannot change a fixed reading of the states. A stage whose every law is individually needed therefore has an order of accepted births legal under both rules. This covers the first three A339 necessity tests. |
| Lemma 3 and Theorem 2, reach | Restricting witnesses from a faithful target supplies all pair words, all eight words on each unlisted triple, and all six unequal words on each target law. The only new knots to lay are omitted target laws whose equal words are impossible. Each law reached in the supplied order has a previously held pair and at most one new distinction. All 164 pair orders of T7 reached it. All 8,640 pair orders of the complete pattern on three pairs reached it. |
| Theorems 3 and 4, every height | One group can take arbitrary values while the other two take opposite constants. This supplies every word on pairs and on triples repeating a group. An unlisted triple across groups has at least one position absent from T7. Pulling back the eight base words at that position supplies all eight in the power. T7 is faithful on 106 states. Its six shared-pair links connect all seven laws, and changing one letter at a time connects every power. |
| Theorem 5, layer readings | Each copy of the seven laws forces unequal majorities on its nine values. Induction gives containment at the next layer. Conversely, repeating each value of an allowed lower stage throughout its block realizes the entire lower state at once. Of all 512 nine-bit words, exactly T7’s 106 occur at height two. At height four all 343, 49 and 7 specified intermediate crossings bind, and each layer’s crossings alone bind the next. The top has six words. |
| Lemma 4, budget and start | Write m for the size of a (k+1)-robust set C. From at most m−k−2 held laws of C, the first accepted step to reach m−k−1 must complete C. A law involving an unheld distinction could be made all zero by pair freedom and free extension. Thus every missing implied law really is visible to the gate. At most one of the added laws of C is born. At least k+1 must be laid. The recorded lower-stage copies hold 28 of 247 and 12 of 303, below the respective cutoffs 245 and 300. |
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

K27, the complete 27-law pattern, takes six top words at heights one and two. All 27 height-two crossings bind. It takes 18 births and eight implied knots at height one (at most two per birth) and 216 births and 512 implied knots at height two. At height one the full 27-law set is 2-robust, and the refusing greedy order stops at 15. At height two the full 729-law set is 3-robust. Its two heights have zero top-needed laws. Counting only born laws in T7’s one-knot histories gives **22/295** at the top under breadth-first laying and **19/295** under the bound-one order. With the supplied copy counted among the born laws the counts are 21/295 and 12/295. The height-four one-knot history has 62/1,633. [Control readings](reading_audit_controls.json) · [Control growth](reading_audit_growth.json) · [Born-law deletions](reading_audit_born.json)

At height three the all-nine-slot control N7 and each connected single-law deletion reached its full target. Their largest 1-robust sets have 139 laws for N7 and 118, 118 and 132 for deletions 0, 3 and 6. N7 has **0/56** bound intermediate crossings and all eight top words. Deleting any one of base laws 0, 3 and 6 gives 191 births, 24 implied knots and eight top words. Each holds 62/81 distinctions. **None of its 36+6 candidate crossings has every raw distinction held.** Among 126,225 labelled seven-law patterns connected by shared pairs, 23,625 use all nine slots. All 23,625 are faithful, 1,728 bind the top and 21,897 leave it free. N7 was chosen from the latter group. Its raw state `000 100 100` has three zero majorities. Repeating that assignment on the last slot of every word makes every intermediate reading zero, at any height. Complementation and constant unequal groups supply the other words. N7 tests the implementation on a fully held pattern, but its free upper readings already follow from the choice of the base. [Pattern enumeration](record_catalogue.json) · [Control witnesses](reading_audit_controls.json)

**The strict-subset exclusion holds for the 49 specified laws and the nine fixed majority blocks.** Only the seven listed crossings can bind, and only their full family among 128 families binds the top on otherwise free readings. Of 2⁴⁹ labelled subsets, 29 laws must be present to retain those seven crossings. Exactly 18,225 of the remaining 2²⁰ choices retain all seven. Their 100 inclusion-minimal subsets have 39–41 laws, of which 23–28 are individually top-needed. Every larger candidate contains a dispensable law. All 18,225 are connected by shared pairs, so removing the connectivity cuts introduced **zero** disconnected candidates capable of changing the conclusion. The 35-law control needs all 35 at the top but binds only three crossings. The 40-law control binds all seven and needs 24 at the top. [Subset counts and deletion witnesses](subset_audit.json)

### Rates

Under the earlier pair-tower study’s weighting, each of 300 seed indices per bias was replayed in all four arms, including refusing. The cap counts the founder among 49 born laws. All 900 ordered refusing endpoints, all 321 laying endpoints available when the independent growth replay ran, and the 900 paired growth-only comparisons agreed. The unbounded arm laid 27, 151 and 284 knots in total by bias, with maxima of 5, 3 and 6 at one birth. All 1,029 implied knots over the three laying arms follow from born laws alone. All 389 brute-force before/after comparisons on laying events through 20 distinctions agree. [Full growth replay](rates_audit_census.json)

| Out of 300 per bias | 0.3 | 0.6 | 0.9 |
| --- | ---: | ---: | ---: |
| Histories laying anything, unbounded, all pairs offered | 12 | 72 | 48 |
| Histories laying anything, bound one, all pairs offered | 3 | 36 | 33 |
| Histories laying anything, unbounded, born knots offering pairs | 12 | 72 | 48 |
| Histories where born-only pair offers change the unbounded ordered endpoint | 2 | 23 | 13 |
| Stalls, identical across arms seed by seed | 2 | 20 | 144 |

The rates closed during this audit. At launch the summary held 181, 59 and 59 completions for the unbounded, bound-one and born-pair arms, and the full growth archive was still absent. At the two-hour cutoff the runner archives held **212, 59 and 70** successful readings. The independent replay agrees with all **3,600** records in the final growth archive and all 12 bias-by-arm summaries. This archive stores per-seed counts and history-equality flags. The ordered sequences were regenerated from the seeds. All no-laying histories can transfer the original readings because both rules have the same ordered stages, pairs and draws until the first laying. All 194, 58 and 63 final archive reuses matched their respective earlier histories and checkpoints. The older 65-case fresh-reading check agreed on all 370 checkpoints of its 64 no-laying cases. [Final archives and denominators](rates_audit_final_archive.json) · [Reconciliation against the final growth records](rates_audit_final.json)

For the unbounded rule, the completed first-layer counts were 75/75, 64/69 and 17/68. Only **18 of 132** histories that differed from refusing received full readings (0, 11 and 7 by bias). Five timed out and 109 had no result. All 18 and all their refusing twins eventually showed a first layer. The counts of strict triples differed from the twin’s in **18/18** histories, at 52 of 126 matched checkpoints. One history at bias 0.9 first showed a layer at 14 born knots under laying and 49 under refusal. All screens in these 18 changed histories and their twins returned zero bindings, even counting undersized stages. Among the 18 changed histories, 13 reached 27 distinctions at a checkpoint, eight reached four compatible crossings there, and **zero** reached five, which are necessary to involve all nine readings in a binding on free readings. A three-layer reading needs 81 distinctions and had zero opportunities under the cap. Across the full design, even after transferring known readings, the eligible free-reading screen remains unresolved for 12, 61 and 6 unbounded histories per bias. [Changed cases and opportunities](rates_audit_final.json) · [Fresh checkpoint readings](rates_audit_readings.json) · [Earlier first hit](rates_audit_final_readings.json)

## The fixes

1. **Block — the disconnected control.** In `decision.md` line 90 replace “the founder's component only (1 to 27 laws), both rules” and “same”. At height two the founder components for deletions 1, 2, 4 and 5 have 1, 4, 25 and 9 laws. At height three they have 1, 8, **125** and 27. Deletion 4 removes the base law (2,4,7). Laying reaches its 125-law component in 112 births with 12 implied knots. The component contains a complete eight-law pattern. All 64 assignments on its six distinctions confirm that violating one law violates at least two, so **no refusing order** can finish the component from a founder. The other three height-three components were reached without laying. The original exact-gate archive omitted this case. [Control orders and obstruction](reading_audit_growth.json)

2. **Narrowing — A339.** In the G18 checkpoint (`docs/RESEARCH_GOALS.md` line 6241), the first study row of the objects index and `decision.md` lines 22, 211 and 235, replace “on A339's readings the two rules grow the same stages” with “the rules grow the same stages on the joint, layered and strict tests requiring every law to be individually needed. Only laying grows the complete 729-law stage under strict up to forced laws.” Add the fourth verdict to `proof.md` line 66 and A339’s study history. In `decision.md` lines 67, 137 and 165, “layered form” needs “crossings alone bind the next layer, with spare laws”. The earlier 190-law stage has four laws needed for no crossing. [190 individual deletions](subset_audit_lean.json)

3. **Narrowing — the every-height headline.** In lesson 12.3 of `publication/knotlab/INTUITIONS.md` lines 6229–6237 replace “grows any stage that implies no tie and no relation of another shape” and “every middle triple bound”. Use “From one knot, with T7 and a pair order supplied, laying every implied not-all-equal knot with no bound per birth reaches every height. Every specified crossing binds. The same reach theorem holds for every faithful target connected by shared pairs.” Two disjoint knots are faithful and unreachable from either founder. Only seven of 84 middle triples bind at height two. Qualify the every-height headline, G18’s checkpoint and “growing anything faithful” in the final report (`decision.md` line 230) accordingly. In lines 16–18 change “binds nothing” to “top free and zero of 56 intermediate crossings bound”. N7’s 343 raw knots bind. [Projection counts](subset_audit.json)

4. **Narrowing — histories, orders and the converse.** In `proof.md` lines 57–64 “history” means the sequence of **accepted births**. On the same five-law stage, one further attempt is refused by one rule and accepted with two implied knots by the other. At lines 130–132 “any pair order of the rest” must extend the supplied copy. A 42-law order of the complement starts at a law sharing zero distinctions with the copy. At lines 92–93 the claim that an implied knot “need not share a pair with any held knot” is unestablished for unrestricted targets. In every three-group target, if pair b,c is unheld, assign zero to b, c and the whole third group, and one to the other members of the first two groups. All held laws are satisfied and the proposed triple can be all zero. Thus each pair of an implied law was already offered. The eight disconnected controls offer **zero** outside laws even on their founder component’s distinctions. Qualify A341’s “exactly when” by this three-group hypothesis. `decision.md` line 130 asks about containment in a larger connected target, distinct from connectivity of the reached stage. [Order and pair witnesses](proof_checks.json) · [Actual offered pairs](pair_support.json)

5. **Not a block — proof wording and boundary cases.**

   | Location and original wording | Replacement or addition |
   | --- | --- |
   | `proof.md` line 33, “the words left would be the other two pairs” | The remaining words **lie in** the other two pairs. This includes a third or fourth missing pair. |
   | Lines 70–72, “the relations P implies” | The **additional** implied relations on unlisted triples. When P=S is one knot it also implies its held law. |
   | Lines 149 and 159, “S_(h−k)” and “It does not meet ‘every law needed’” | Define S₀ as one law on the three group distinctions. The failure of strict necessity begins at height two. All seven base laws are needed. |
   | Lines 174–180, “of which one is born” | At most one new member of C is born. Include the held-distinction argument above and the numeric start cutoff in the robustness objects-index entry. An unclosed start one law above the cutoff can finish in one birth, and a closed start can already contain C. |
   | Lemma 5, “sizes m1, m2, m3”, and Theorem 6, “with a=b=c=⌊h/3⌋” | Specify positive group sizes. For h=1,2 use any singleton to witness zero-robustness. |
   | Lines 208–209 and 222, “no … robust set” | No **nonempty** such set. The empty set is robust at every order. In `decision.md` line 71 call the eight-law sets examples. Their 247-law union is another. |

6. **Narrowing — validation coverage.** In `decision.md` lines 38–40 qualify “every implied knot in every run” and the brute-force cutoff of 22. The 19 reach files record 1,089 implications checked against the born laws and 259 sampled birth checks, with **zero** recorded brute-force before/after comparisons. The rates code uses 20. The 500 small-stage reader tests compare projected defects. At line 108 the 982 reader rows are 942 distinct labelled stages. Of 224 unfaithful rows, 220 had signed extras and 82 unsigned extras. Only **four** had an unsigned extra as their sole fault. The independent and registered readers agreed on every verdict and extra-triple count, and exhaustive states agreed on all 500 small rows. At line 110 change “45th knot” to “45th proposed birth after the founder, the 46th knot if accepted”. At lines 112–114 specify the **one-knot** breadth-first orders. At lines 117–119 all 15 one-knot trials are evidenced in aggregate, but seed 1’s individual remainder is unavailable. [Registered comparison](registered_comparison.json) · [Exact corpus](record_reader.json) · [Archived checks](record_evidence.json)

7. **Narrowing — rates, readings and denominators.**

   - In `decision.md` lines 41–45 and G18, 0.07%, 0.35% and 0.38% are **refusing-arm evaluated proposals** (12/17,178, 85/24,492, 153/40,460). Repeated distinctions and duplicate knots do not reach the gate. The unbounded arm gives 0.07%, 0.36% and 0.42%. Identify the same refusing-arm denominator for the signed-bond and tie percentages. In `rates.py` specify the compulsory fresh third distinction at the founder.
   - Replace “Reading born knots only changes no reading” and “no reading changed” in lines 50 and 216 with agreement on **eventual run-level hit flags**. In seven of the 18 changed histories, counting all knots versus born knots changed the strict-triple count. One checked stage has 1,372 allowed states under both readings and 572 versus 592 strict triples because a laid knot excludes a candidate block. Changing the source of offered pairs also matters. At bias 0.6, seed index 3, the two arms gave 2,471 versus 2,334 strict triples at 49 born knots. Qualify “reads as its refusing twin” at lines 194–195 and in G18 using the earlier first hit reported above. [Fresh readings](rates_audit_readings.json) · [Matched twins](rates_audit_final.json)
   - In `summarize.py`, compute `f_born` with an all-knot fallback **at each checkpoint** before laying begins. The existing per-history fallback drops those checkpoints when a later born-only reading exists. The repair changes zero saved flags. In the `README.md` table replace “implied relations left unheld” with “laid knots remain held and ineligible for rebirth, but supply no pairs”.
   - In `decision.md` lines 128–129 replace “the second form’s 89 changed histories” in the unread list. Of the 89 that differ from unbounded laying, **60 match refusing and have transferable readings**. Five were already reused in the bound-one archive. The remaining 29 have no completed fresh reading. [Cutoff accounting](rates_audit_final.json)

8. **Narrowing — the scope of the closure analogy.** At `decision.md` lines 143–147 replace “a robust set is exactly where that fails” with a sufficient obstruction for the shared-pair rule. With unrestricted single-law proposals in a faithful target, deletion can stop at a nonempty 1-robust remainder. Two disjoint knots show why the shared-pair rule can fail even with no such subset. Theorem 1’s generalization at line 164 also requires the same birth proposals and admission of every faithful proposal.

9. **Not a block — credit.** At `proof.md` line 74, the earlier fast-gate argument already gives the six unequal words and the complementary equal pair. The earlier work also gives one-letter connectivity, the 106-word middle reading at height two, and constant-block lifting for the 190-law, 40-law and seven-law stages. In `decision.md` lines 154–157 credit the uniform T7 application, laying reach theorem and bounded obstruction. At lines 25–27 credit the first fixed-block connected exclusion to the two-layer referee and its independent repeat to the pair-tower referee. They visited four and six candidates on this template. The new runs visited seven and five with and without connectivity cuts. These are solver visits. All 18,225 crossing-preserving candidates were connected. [First fixed-block study](../../TWO-STACK-20261130-001/referee-R1/growth_notes.md) · [Earlier pair-tower referee](../../PAIR-TOWER-20261202-001/referee-R1/report.md) · [Earlier layer-lifting argument](../../LEAN-THIRD-20261202-001/decision.md)

The literature supplies the consequence-closure intuition, binary minimal networks, the duality between convex geometries and antimatroids, and the projection of a relational power onto a factor. In `decision.md` line 144, the complements of feasible sets of the dual antimatroid are the closed sets. The shared-pair proposal adds a separate requirement. None of these source statements supplies the measured 303-law obstruction or the tower’s per-birth bound. [Tarski on consequence](https://sites.pitt.edu/~rbrandom/Courses/2022%20Phil%20of%20Language/Reasons%20texts/Tarski_Logi%20Semantic%20Metamathematics-Chs-III%20V%20XVI.pdf) · [Montanari on binary networks](https://doi.org/10.1016/0020-0255(74)90008-5) · [Edelman and Jamison](https://doi.org/10.1007/BF00149365) · [Definition of relational powers](https://drops.dagstuhl.de/storage/00lipics/lipics-vol345-mfcs2025/html/LIPIcs.MFCS.2025.83/LIPIcs.MFCS.2025.83.html)

## What was not run

Whether a bound-two order exists at height four remains open. The referee did not search for one, classify unrestricted disconnected growth, change the 49-law pool or its blocks, or search height-three substages for strict necessity among born laws. The backward heuristics at height four were checked from their records without rerunning the seed search. Height-five robustness orders one and two and heights six and above were not enumerated. The layer readers were independently rerun on selected small checkpoints. The remaining timed-out and unreached readings at the cutoff are unmeasured. The free-reading screen does not test all possible bindings through the actual joint states.

## How it was checked

All referee code and counts are in this directory. The growth and control checks reuse the earlier pair-tower stage builder where indicated in their source. The reader comparison reuses the registered `read_law_sat`. The referee checkers import no script from the study under review. Runs used the repository environment, one numerical thread per process and timed pilots before larger computations. The concurrent rates closeout commit `89e3195b3e` captured a partial referee draft before the fixes and the final rates reconciliation. This working copy is the completed report. The referee used read-only Git operations. The raw not-all-equal relation also passed the canonical forgetting check on its six allowed words.

From the repository root, run the following. Each script invocation runs its checks serially. The rates command takes about five minutes on the machine used for the audit.

```bash
ref=research/TAKE-UP-20261202-001/referee-R2
bash "$ref/rerun.sh" math
bash "$ref/rerun.sh" rates
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tools .venv/bin/python -B -m knotlab check \
  --cnf 'A B c; ~A ~B ~c' --loops A B --contact c --json
python3 -B scripts/track.py objects "substitution tower" --exclude TAKE-UP-20261202-001 --limit 6
python3 -B scripts/track.py objects "robust" --exclude TAKE-UP-20261202-001 --limit 6
```

[All rerun commands](rerun.sh) · [Proof cases](proof_checks.py) · [Growth](growth_audit.py) · [Robustness](robust_audit.py) · [Readings](reading_audit.py) · [Fixed-block subsets](subset_audit.py) · [Corpus and controls](record_audit.py) · [Gate comparison](registered_comparison.py) · [Final rates](rates_audit_final.py)

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| Independent referee of the laying rule | Successful with fixes | One control comparison fails |
| Unbounded laying on the supplied T7 order | Settled | The reach and fixed-bound proofs hold |
| Comparing the readings | Known separation | K27 passes strict up to forced laws |
| G18 Comparing growth laws | Obstruction learned | One forced-law allowance changes the comparison |

**Next step:** Research directions — selected #1. STOP on this referee job.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Correct the closed study and its public summaries | 3/3 | 3/3 | Apply the actionable fixes above → control, readings and sampled denominators agree | Selected · outside referee write scope |
| 2 | Read the remaining changed histories | 1/3 | 2/3 | Prioritize a missing checkpoint with enough crossings → report its reading or its compute limit | Alternative · deferred |

**Corrections:** Block on the disconnected control. The report specifies the necessary scope and credit changes.  
**Goals:** G18’s strict conclusion holds. Its fourth-reading and rates sentences need the qualifications above.  
**Assumptions:** A339’s fourth reading admits K27. A340 and A341 delimit the every-height result.  
**Scaffolds:** Unbounded laying, supplied T7 and a supplied pair order. The rates use the earlier pair weighting, fixed seeds, birth cap and checkpoint screen.
