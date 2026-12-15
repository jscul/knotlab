**Verdict — confirm the observed two-keeper losses and the planted controls. Correct the narrowing census and narrow the causal claim.** Under the study’s removal rule, unprescribed growth produced 3 two-keeper losses in 2 of 100 first-name histories and 16 in 7 of 100 uniform-pair histories. Both removals retained the birth that caused the loss for only 3 of those 19 pairs. In each of the three, a shared omission of just one or two earlier births restored the meeting. The revised decision correctly counts zero of the 19 under its stricter test. The original result establishes dependence on either of two specified removals. Whether two independent earlier choices jointly determined these sampled refusals remains open. [All 19 positive pairs](counts_replay.json) · [Single-birth controls](matched_results.json) · [Uniform-pair follow-up](matched_retained_results.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · free growth under two weightings | Partially successful | Replayed losses, incomplete narrowing detector |
| Local direction · counting keepers | Retire as a test of independent choices | The removals share later births |
| Broader exploration · dependence of a later permission | Known alternatives | A fixed losing birth and independently varied earlier inputs |
| Long-term goal · G6 Growth of emergent information | Obstruction learned | The keeper count alone cannot count independent contributions |

**Next step:** Research directions — no next action selected. STOP at the referee brief. A stricter causal test is a possible successor.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Find the smallest sufficient earlier set at the two surviving single-keeper divisions | 2/3 · Substantial | 3/3 · Ready | Keep the losing birth and both queried names while testing smaller omissions → identify a sufficient earlier set or mark the comparison undefined | Alternative · deferred |
| 2 | Vary two earlier choices independently | 2/3 · Substantial | 2/3 · Testable | Seek four legal choice combinations preserving the queried names and the same later birth → evaluate that meeting in all four | Alternative · deferred |

The first direction is the study’s preferred follow-up. The second would distinguish two contributions to a common later decision from restoration by one shared omission. The open part is finding the four matched histories under a declared weighting.

**Corrections:** Narrowing. The division-only census misses qualifying narrowings. The two-engine receipt covers one pair per positive birth. The independent returns support a weaker causal reading than counting distinct choices.

**Goals:** G5 Dynamics, G6 Growth of emergent information and G17 on the weighting of meeting patterns. This referee report changes no goal.

**Assumptions:** The conclusions use the eight-name law and the two declared draw weightings. Sensitivity to withholding a group of births is the study’s operational definition of a keeper.

**Scaffolds:** Seeded draws, named tapes, a sample of losses, a 40-birth lookback and minimal candidates. The study records its keeper test as assumption A604. The referee varied the narrowing detector, matched removal size and tested shared omissions.

### What the planted tapes establish

| All-B tape | Losing birth and queried pair | Log₁₀ chance from the seed, first names / pairs | Earlier births whose single omission restores the meeting | Keepers / keepers retaining losing birth |
| --- | --- | ---: | --- | ---: |
| Two contributions | 17 · (13, 3) | −43.312531 / −42.635081 | 5, 7, 12, 13, 16 | 4 / 3 |
| Three contributions | 23 · (68, 135) | −60.389213 / −60.278087 | 5, 7, 9, 15, 16, 19, 20 | 5 / 5 |

Each probability is an exact product for an ordered sequence of **named, unordered payments**. With a part of size *m* and *N* eligible names, the first-name weighting gives its specified pair chance 2/[N(m−1)]. Uniform legal pairs gives the reciprocal of the total number of legal unordered pairs. The price of this one sequence leaves other ways of producing the same refusal open. Both referee readers agreed on all 42 prefix menus. The eighth earlier birth eligible for a single omission on the longer tape issues name 135, so omitting it leaves the query undefined. All five and all seven defined single omissions restore their respective meetings. The planted keeper tests drop zero additional users. [Exact fractions, menus and omissions](price_replay.json)

The exact restart result applies under first names. The opening payment leaves the restart relation on two sixes, verified on all 4,096 words. Each fixed local continuation recurs almost surely in separate trials, up to a correspondence of names and with unrelated births allowed between the local payments. This supports occurrence of the **specified constructions** in free growth under that weighting. It supplies no frequency per global birth for this keeper detector. [Restart calculation](price_replay.md) · [Restart theorem](../../MOVE-CHOICES-20261212-001/free/occurrences.md#an-exact-restart-under-uniform-first-names)

### Where the narrowing census loses events

A closure starts with the six names issued by one birth. When both payers belong, their six also belongs. When one payer belongs, spending it removes an unpaid member without adding the new six to the closure. A nonempty closure is narrow once each part containing one of its unpaid names contains only its unpaid names. To find a **narrowing**, distinguish a closure already narrow at issue from an existing closure becoming narrow. The table below concerns existing closures with at least one inside birth, excluding the spent-parent type (one inside birth, six outward payments and four unpaid names).

Under uniform pairs, in seed 2 immediately before birth 16, closure 4 has name 29 in a part of 58 and names 75–80 in a separate part of six. Birth 16 spends 70 and 29. The acting part grows from 58 to 62 names without dividing. The closure now consists precisely of names 75–80. This is a first narrowing with one inside birth, four outward payments and six unpaid names. Literal evaluation of the eight-name predicates and the independent incidence menus agree before and after. A test that runs only at divisions misses it. Even at a division, inspecting only closures represented in a successor of the acting part can miss the closure whose last member there was paid. [Reproducible example and complete menus](narrowing_detail.json)

| Births | Published first names | Corrected first names (count) | Published uniform pairs | Corrected uniform pairs (count) |
| --- | ---: | ---: | ---: | ---: |
| 1–200 | 5.200 | 6.300 (252) | 1.875 | 3.250 (130) |
| 201–400 | 3.500 | 4.175 (167) | 0.625 | 1.025 (41) |
| 401–800 | 2.750 | 3.7625 (301) | 0.1375 | 0.450 (36) |
| 801–1,600 | 3.0125 | 3.7875 (606) | 0.04375 | 0.225 (36) |

Rates are per 1,000 births, using the original seeds 1–200 per weighting and the census’s own draw stream. The corrected count includes 276 additional qualifying first-name narrowings and 125 additional uniform-pair narrowings. The uniform-pair rate still declines across the four bands. In the final band the count rises from 7 to 36. The later first-name rate is about 3.8 per 1,000 births. [Recorded counts](counts.json) · [Corrected first names](narrowing_first.json) · [Corrected uniform pairs](narrowing_pairs.json)

For each birth the referee tested the closures of the payers and possible closures containing an entire successor part. Every newly narrow, nonempty closure either lost its final mixed member in the acting part or contains an entire successor part. Unaffected parts preserve their memberships. This check matched an exhaustive scan of every nonempty closure after every birth for the first 200 births of 20 seeds per weighting. The separate incidence reader also checked the part memberships at every twentieth birth in those 40 prefixes. [Full census code](narrowing_census.py) · [Exhaustive check](narrowing_prefix.json)

### What a keeper counts

Each name carries the origins of its enclosing closures. The new six inherits the origins common to the two payers and adds its own birth. By induction each such list is a chain of containing origins. Removing every candidate that contains another candidate therefore excludes nested candidates correctly. Births directly inside two incomparable candidates are disjoint. A later birth may use a name issued by each, so subsequent omissions can overlap. At first-name seed 36, birth 81, one keeper omits 46 births, all included among the other keeper’s 59. [Reconstructed births and omissions](replay_tapes.json)

The recorded detector considered a closure once it had an inside birth and had been first marked narrow at ages **0 through 40 inclusive**. At a division it tried up to 200 proposals to obtain up to three ordered surviving pairs, excluding pairs both in a closure newly marked narrow there. It could accept the reverse of a previously accepted pair. The raw totals include 109 such repeats under first names and 19 under uniform pairs, all with fewer than two keepers. The history generator also consumes these loss-sampling draws. Matching a seed requires reproducing the failed proposals as well as the accepted ones. [Sampling implementation](../code/keeper.py) · [Reconstructed prefixes](replay_tapes.json)

| Births | First-name two-keeper losses / distinct losses tested | Uniform-pair two-keeper losses / distinct losses tested | Uniform-pair distinct tested losses with a candidate |
| --- | ---: | ---: | ---: |
| 1–200 | 2 / 8,754 | 12 / 9,552 | 3,258 |
| 201–400 | 1 / 5,905 | 3 / 3,955 | 675 |
| 401–800 | 0 / 9,272 | 1 / 4,032 | 209 |
| 801–1,600 | 0 / 17,041 | 0 / 4,026 | 160 |

Under the recorded detector, the latest positives were at births 273 and 799 respectively. The maximum observed was two. The unit in the table is a tested unordered pair at a birth. Several pairs can belong to one division or history. Under uniform pairs the candidate share among tested losses fell from 34.1% to 4.0%. Conditional on having a candidate, the rates were 3.68, 4.44, 4.78 and 0 per 1,000. The decreasing rate across *all* tested pairs and the late zeros are valid descriptions of that sample. They do not establish eventual disappearance, a population trend conditional on a candidate, or a maximum for free growth. [Losses, histories and denominators](counts.md)

### Which earlier births restore the meeting

The literal replay passed at all four requested births. In each row below the queried names were present and met immediately before the full birth, survived and separated immediately after it, and met after each individual keeper removal. The birth numbers in the last column identify the two closures by when their sixes were issued.

| Draw | Seed | Birth | Replayed loss pairs | Keeper origins |
| --- | ---: | ---: | --- | --- |
| First names | 36 | 81 | (239, 424), (423, 242) | 8, 2 |
| First names | 60 | 273 | (355, 193) | 17, 33 |
| Uniform pairs | 6 | 62 | (206, 343) | 5, 1 |
| Uniform pairs | 3 | 67 | (193, 152) | 5, 13 |

The four prefixes reproduced all 228 recorded loss draws, in order. A fifth literal replay covered both positive pairs at uniform-pair seed 54, birth 119. Across these five prefixes the literal solver checked 1,789 retained payments and 48 before-and-after readings, including the common omissions described below. It conjoined the primitive eight-name predicates and existentially forgot the paid names. The earlier referee engine supplied a variable ordering for efficiency. For seed 6 the literal solver also reproduced the readings with chronological ordering. A separate check against the original unprojected clauses confirmed 18 of 82 proposed missing words and reached its conflict cap for the other 64. The projected literal solver completed every selected comparison. [Four requested replays](replay_literal.json) · [Fifth replay](replay_retained_pairs_literal.json) · [Ordering check](replay_literal_birth_order.json)

For all 19 recorded positives the independent incidence replay found both names present and meeting immediately before the division, both present and separated immediately afterward, and meeting again after either legal keeper removal. The study’s two-engine file checks one pair per `(draw, seed, birth)`. It covers all 14 positive dividing births and 14 of the 19 distinct positive pairs. Five additional pairs at the same births are absent. Its negative flag also conflates an illegal full replay with separation. The independent check asserts legality separately and covers all five additional pairs. [Two-engine receipt](../results/keeper_events_check.json) · [Independent replay of all 19](counts_replay.json)

Across all 19 losses, neither removal kept the losing birth for 10 pairs, one kept it for 6, and both kept it for 3. The two omitted sets shared 4–179 births in every case. Withholding just their intersection was legal for all 19 and restored 14, including all three with the losing birth retained. The study’s 15–500 figure counts **additional users**. Including the directly withheld inside growth gives 16–501 total births. [Per-loss comparisons](counts_replay.json) · [Raw size audit](counts.json)

The three comparisons that retain the losing birth have particularly small explanations. At first-name seed 60, withholding birth 269 alone restores (355, 193) after birth 273. Its six has no later user through that birth. At uniform-pair seed 54, withholding birth 101 and its sole user through the comparison, birth 106, restores both (483, 94) and (508, 95) after birth 119. These earlier births are shared by both keeper removals. A shared later payment can carry the effect of two earlier choices. Establishing that reading would require varying the choices separately while fixing the later comparison. The common omissions show that the present test alone cannot distinguish it. [First-name witness](matched_results.json) · [Uniform-pair witnesses](matched_retained_results.json)

### Size-matched random earlier births

For the two requested first-name births and the earliest two positive uniform-pair births in distinct histories, the referee enumerated all **479** possible single earlier births and withheld each with all its users through the tested division. The primary control drew uniformly from earlier births outside the directly withheld inside growth of all keepers for that loss, matching the **total** number withheld within ±10%. Enumeration gives the exact chance for that conditional draw on each fixed history. An absent queried name counts as a failed restoration and is also tallied separately. Each fraction below counts all matched controls, including those where a name disappears. [Selection rules and every replay](matched_results.json)

| Weighting, seed, birth | Queried loss | First keeper · total omitted · control returns | Second keeper · total omitted · control returns |
| --- | --- | --- | --- |
| First names, 36, 81 | (239, 424) | 8 · 46 · 1/2 | 2 · 59 · 2/3 |
| First names, 36, 81 | (423, 242) | 8 · 46 · 1/2 | 2 · 59 · 2/3 |
| First names, 60, 273 | (355, 193) | 17 · 74 · 3/3 | 33 · 32 · 4/8 |
| Uniform pairs, 6, 62 | (206, 343) | 5 · 33 · 1/3 | 1 · 40 · 0/2 |
| Uniform pairs, 3, 67 | (193, 152) | 5 · 45 · 0/2 | 13 · 32 · 3/3 |

Pooling the matched comparisons gives **17 restorations in 31**, or **17 in 21** when both queried names survive. All replays were legal. Ten comparisons lost a queried name. Only six matched comparisons retained the dividing birth, and two of those restored the meeting. Exact size matches gave 2/5 restorations, ±20% gave 31/54, and the primary width with starting births also excluded from both keepers’ entire omission sets gave 8/22. The same division or control can contribute to several rows. Keepers were selected for restoring the meeting, so their success rate on these preselected positives cannot establish a causal advantage over the controls. Only three primary controls had entire omission sets disjoint from both keeper omission sets, all for the same comparison. All three kept the names separate. These are descriptive controls on selected positive cases. Removal size alone does not determine restoration, and the table supplies no general measure of how much closure identity adds. [Control outcomes and sensitivity checks](matched_results.json)

### The eventual three-payment bound

The earlier theorem under uniform legal pairs applies almost surely from a history-dependent stage onward. It counts earlier **single** payments whose omission restores one specified lost meeting while the remaining payments and the queried names stay available. Five and seven single omissions on prescribed finite tapes are compatible with that conclusion. Keeper removals may suppress later users and even the losing payment, so three supplies no upper bound on their number. The theorem’s examples with three individually necessary payments arbitrarily late likewise do not predict a late three-keeper event for this detector. [Bound and sharpness proof](../../FREE-CAUSE-20261212-001/turnover/price.md)

### Reading the revised study decision

The decision adopts a stricter test after the original count. Both removals must retain the division, withholding their shared births alone must fail to restore the meeting, and age-matched controls must restore it less often. **None of the 19 passes.** The first two conditions suffice to establish that null here. The authors’ age-matched comparison addresses a different question from the ±10% removal-size control above. Zero successes in 100 histories per weighting is an observed count. If histories are modeled as independent draws, the one-sided 95% binomial upper limit for the chance that this procedure detects at least one such loss in a 1,600-birth history is about 2.95%. That limit leaves unsampled pairs and other definitions outside its scope. [Revised decision](../decision.md) · [Authors’ reclassification](../results/keeper_reclassified.json) · [Independent check](counts_replay.json)

The referee also kept the **actual tapes and sampled pairs fixed**, rescoring 40,972 distinct first-name probes and 21,565 uniform-pair probes with the complete narrowing detector. Under the reading that requires a genuine change from wide to narrow, all 3 and 16 original two-keeper pairs survive, none is added, and the maximum stays two. Under the reading that also counts a closure already narrow when issued, the counts are **1 and 16**. In first-name seed 36, the six issued at birth 46 was narrow at issue and later grew inside. As a recent nested candidate it excludes the larger keeper from birth 2 without itself restoring either loss at birth 81. The keeper from birth 8 remains. All fixed probes remained eligible under both readings. A fresh draw of losses with the corrected exclusions could follow a different random stream. [Wide-to-narrow check](window_all_transitions.json) · [Narrow-at-issue check](window_all.json)

The revised decision separately reports keepers whose direct inside removals need **zero additional users** withheld. I confirmed its 24 first-name loss pairs at 17 dividing births in 15 histories, and zero uniform-pair losses. For **18 of the 24**, the directly withheld inside growth includes the losing birth. Omitting just that birth restores the meeting. The six remaining pairs come from two late divisions, three pairs each at seed 80 birth 839 and seed 81 birth 1,300. Omitting the whole group of 9 or 26 earlier inside births restores them while the losing birth remains legal. Of those inside births, respectively 2 and 8 admitted legal single omissions without extra users, and none restored a meeting. The decision’s “single keepers at every length” holds for counting one selected closure in each sampled band. Earlier growth alone with the same losing birth retained is established here only in the final band. The minimum restoring sets for those two divisions remain open. [Zero-extra-user replay](counts_zero.json)

### Scope of the check

Literal evaluation covered seven of the 19 original positive pairs, including every requested pair. Incidence replay covered all 19. Fixed-probe comparisons covered the original 100 histories per weighting through birth 1,600, and the narrowing census used all 200 histories per weighting. The intervention comparison drew on selected positive histories. A fresh sample under corrected eligibility, untested pairs at the original divisions, histories beyond birth 1,600, and a rate for independent joint control remain unmeasured. The restart and late-payment theorems were read from their existing proofs. This review used the earlier referee implementations and the authors’ records as inputs. [Arithmetic and link check](check_report.py)
