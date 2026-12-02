# Referee R1 · Can the meeting rule grow a crossing carrier on five middle triples?

**Confirmed with fixes. No Block.**

No stage grown under the registered meeting rule contains a crossing carrier with a direct cover on every triple of a sufficient middle binding. The reading uses nine disjoint blocks of three. Each birth takes at most once, loose distinctions are dealt in the next round, and each distinction has at most two holders at the start. Either fresh count, every eligible take choice, any number of outside laws and any number of completed rounds are allowed.

The five-triple exclusion is computed. Its **36,288 surviving rows represent 2,268 distinct carriers**. Each row allows two choices of seeded blocks. Requiring outside holders of seeded members to follow both early holders excludes **all 72,576 choices**.

## What holds

| Recount | Result |
| --- | ---: |
| Inclusion-minimal covers by number of laws, four through eight | 54 / 324 / 8,370 / 28,728 / 324 |
| Deposited masks missing / extra / duplicated | 0 / 0 / 0 |
| Labelled five-triple middle bindings / relabelling classes | 324 / 1 |
| Choices tried at the five successive triples | 205 / 126,477 / 118,464,885 / 71,627,292 / 9,754,944 |
| Rows retained after the take and chronology tests at each step | 117 / 18,795 / 11,364 / 9,024 / 350,016 |
| Complete rows failing / passing the seeded-block test | 313,728 / 36,288 |
| Distinct carriers in those two groups, preserving the reading | 11,314 / 2,268 |
| Recorded growth rejections / admissions / undecided | 36,288 / 0 / 0 |
| Independent growth rejections / admissions / undecided, one check per surviving class | 2,268 / 0 / 0 |

**Completeness.** There are 64 underlying states for each equal majority word, `000` and `111`. Complementation pairs their exclusion requirements. I enumerated sets of crossing laws that exclude all those states and leave a private excluded state for every law. The search has no size cutoff. Its 37,800 masks equal the deposited list. The six unequal words have constant-block witnesses for every list of crossing laws. The five-law covers all have holding counts `(1,1,3), (1,2,2), (1,2,2)` up to relabelling. The middle representative has block degrees 3 on one block, 2 on four and 1 on four. Four of the 1,296 upper relabellings fix it, and its 324 images exhaust the five-triple bindings. [Cover and middle counts](cover_counts.json)

Fix that middle representative. At each step, permuting members of previously untouched blocks fixes every earlier law. Apply the permutation attaining the least current cover to the entire continuation. Induction gives a representative of every choice before sound pruning. The successive option counts are 205, 1,081, 6,303, 6,303 and 1,081. Two independent classifications agree on the class of every one of the 350,016 retained rows. Each surviving class appears exactly 16 times. All 2,000 deposited survivor lists match the reconstructed prefix in order. [Search recount](search_counts.json) · [Full relabellings](orbit_counts.json) · [Second classification](orbit_audit.json)

A binding of the free middle readings contains an inclusion-minimal binding. Retain its triples, then choose an inclusion-minimal direct cover on each one. A raw crossing law determines its three blocks uniquely, so the retained covers use disjoint sets of laws. A stage containing the original carrier still contains each retained law in full. This is why pruning the reduced carrier excludes every extension, even when the reduced laws alone would not constitute a grown stage.

**C1, take count.** Order a selection of $n\ge2$ laws by birth round, breaking ties arbitrarily. Every third or later selected holder of a distinction must take it. A loose distinction goes to only one birth in a round, and a take needs two holders before the round starts. The first two selected laws contribute no such holdings. Thus $\sum_x(h_x-2)_+\le n-2$, regardless of outside laws. For complete three-place target laws, total holdings equal $3n$, while $\sum_{x\in b}\min(h_x,2)=2D_b-N_{1,b}$, where $D_b$ counts used members and $N_{1,b}$ counts those held once. This gives the stated lower bound $2n+2$ on the sum over blocks. A finished block has its final contribution. An unfinished block can contribute at most six. Each remaining cover needs at least four new laws. Even this optimistic completion must pass C1 to continue.

**C2, chronology.** A latest selected law needs a distinct take on each of its members with at least three selected holders. At most one is possible. Removing any eligible law lowers the remaining counts and preserves the existence of a removal order. The test therefore works on every prefix and subcollection. For $n\ge2$, a successful removal order implies C1 by reducing excess by at most one per removal until two laws remain. This explains the use of C1 as a cheap bound on a *completion* before testing the current prefix.

**C3, seeded blocks.** In each of the 54 four-law covers the four laws meet pairwise on six different members. If all four are starts, the cover supplies both early holders of every member. A lone round-one birth can take at most one member. Two laws tied in the latest positive round must both take their common member, so each receives its other two from the two earlier laws. Three cannot tie there. A lone latest birth in round $r\ge2$ receives at least two members from cover laws in round $r-1$. Those two spend their takes on their common member and receive from the fourth law in round $r-2$. In each case, two whole blocks have both early holders supplied by the cover for both members it uses. [Predecessor’s two-block proof](../../ANY-CARRIER-20261201-001/referee-R1/report.md)

Different covers cannot both supply those holders on the same block because two member pairs among three intersect. If two blocks of a triple are seeded by other covers, set the omitted member of each to one and everything else to zero. A law avoiding both ones would need two takes. Every law possible under this designation therefore has a one and a zero while all three majorities are zero. This contradicts a direct cover on free readings. Selecting *any two* of a four-law cover’s actual seeded blocks is sufficient. The search tests every designation, including when three blocks are actually seeded. This reasoning applies to collections of intact covers. The implementation uses C3 only on complete carriers. It would accept vacuously with no four-law cover. Every one of the 350,016 rows has at least two.

**Why the survivors fail.** In a designated block, every foreign holder of a seeded member must follow both owner laws strictly. Repeat C2, allowing removal of an owner law only after every such foreign holder has been removed. This is a necessary test for the same latest-law reason, and eligibility can only increase under removal. It rejects all 72,576 designations, even without separately charging the obligatory takes. Charging those takes while dropping the precedence requirement leaves 2,304 rows. [Designations, alternative checks and controls](seed_counts.json)

**Growth and controls.** An independent checker assigned a first and second holding round to each distinction. Both may be zero at the start, or the second follows the first by one round. A later holder spends its take strictly after the second. A missing holder can be outside the selection, and a still-loose distinction can be assigned a prospective second round. A child receives once per parent and cannot take a distinction its parent holds. Rounds, start size and outside laws have no imposed upper bound. Every registered history projects to these conditions. The positive fresh minimum only strengthens them on a complete three-place law.

| Independent growth check | Checked | Rejected under the registered rule | Admitted with up to two takes |
| --- | ---: | ---: | ---: |
| All surviving classes, one per reading-preserving relabelling class | 2,268 | 2,268 | Not run on every class |
| Uniform sample without replacement from all 36,288 surviving rows | 200 | 200 | 145 |
| Uniform sample without replacement from all 313,728 seeding failures | 200 | 200 | 143 |
| Reconstructed study draw from the 200,000-row failure prefix | 200 | 200 | 143 |

There were zero undecided registered checks. The full-failure draw reached 74 rows beyond the original prefix. Two-take admissions are assignments to the relaxed conditions. All 36 selected archived growth controls were admitted with their recorded roles fixed and with roles free. The original record saves aggregates and the first 2,000 survivors. Its 1,848.3-second timer covers enumeration. The run register leaves about 158 minutes for both growth batches and overhead together. [Independent growth checks and witnesses](growth_counts.json) · [Sample weightings and seeds](growth_inputs.json) · [Record comparison](record_counts.json)

The engine replay reproduced 300 final stages from 296 distinct census entries, 3,944 laws, 2,405 takes and 1,500 half-size subcollections. C1 and C2 held throughout. All final stages included a law wider than three places, so the general excess-holding form of C1 matters. In 31 stages and 1,190 subcollections every law was removable immediately. Only 202 stages and 58 subcollections even had three initially blocked laws, a prerequisite for a nonempty remainder. Once a stage passes C2, all five of its sampled subcollections must pass by heredity. The 60 two-law subcollections also pass both tests by size. A four-law control passes C1 and fails C2.

**Opportunity to see the target in those controls.** The smallest survivor needs 22 complete three-place laws on at least 23 distinctions. Only 19 of the 300 stages cleared both counts. Zero contained even one of the four-law cover patterns, and every survivor needs at least two. Thus **0/300** could have contained a survivor. The claim about every allowed start rests on the necessary conditions. [Engine replay, altered fixtures and opportunity counts](stage_counts.json)

**Whole-family result and credit.** The earlier carrier referee proved the other sizes. With $D$ used members the take bound gives $n\le D-1$. Four triples of the minimal four-triple binding use at most 18 members, forcing at least three four-law covers to seed six blocks. Six middle triples allow at most 26 laws, forcing at least four four-law covers to seed eight blocks. In either case a further cover would need two foreign-seeded blocks, or the designated pairs themselves would need more blocks than exist. Seven or more triples need at least 28 laws on at most 27 members. The earlier work also supplied the 37,800-cover list, the all-four-law exclusion and the chronology argument. The earlier free-reading census already counted the 324 labelled five-triple bindings. The earlier all-four-law result already excludes 168 of the 350,016 rows, all rejected by C3. Each of the 2,268 surviving classes has at least two larger covers. Excluding these completes the five-triple case. [Earlier carrier referee](../../ANY-CARRIER-20261201-001/referee-R1/report.md) · [Free-reading census](../../ONE-BLOCK-20261201-001/referee-R1/crossing_patterns.json) · [Four objects-index searches](record_counts.json)

## The fixes

| Verdict | Exact source text | Replacement or action |
| --- | --- | --- |
| Narrowing | `decision.md:15`, “Complete carriers passing C1 (take count) and C2 (chronology)”. The G18 checkpoint in `docs/RESEARCH_GOALS.md` says “36,288 survivors, all rejected.” | Say “350,016 search rows representing 13,582 distinct carriers” and “36,288 surviving rows representing 2,268 distinct carriers, all rejected.” Use the same units in the five-triple objects-index row. The levels count attempted extensions after prefix pruning. |
| Narrowing | `README.md:24`, “Each holds for any set of laws of a stage grown under the registered rule, so also for partial carriers”. The opening of `dfs5.py` repeats the claim. | C1 as printed requires at least two laws, and its per-block form requires complete three-place laws. An empty selection and a singleton both violate the literal $n-2$ bound. C2 applies to all subcollections. C3 requires intact covers. Every searched prefix already contains at least four laws. |
| Not a block | `README.md:30–32`, “no two covers share such a block”. | Say “two covers cannot both seed the same block.” Other covers can use the block. Any law using a member whose two early holders are already supplied must take that member. |
| Narrowing | `decision.md:24–26`, “C1 and C2 are proved (LAY-TWO's Lemma 1 and ANY-CARRIER's referee) and hold on every engine-grown stage tried (300 stages, 1,500 sub-collections, `out/ctl_peel.json`).” | Attribute the original control to C2 alone and the direct C1 replay to this review. The subcollection passes also follow from the whole-stage C2 passes. |
| Narrowing | `README.md:38–39`, “C3 is cross-checked by running a seeded sample of 200 carriers that pass C1 and C2 but fail C3 through `roles.py`; all 200 are rejected there too.” Also the cross-check row in `decision.md:19`. | State the weighting. The draw was uniform without replacement over the **first 200,000** of 313,728 failure rows. All eligible rows had four-law covers on the first two triples. That pair already prevents any valid designation on this middle binding. The other 113,728 rows had zero inclusion probability. |
| Narrowing | `decision.md:47,50`, “Each extra holding of a distinction is a take, and a birth takes once.” and “On five triples the take count leaves just enough slack that some carriers pass the first two tests, but then the four-law covers among them have no blocks left to seed.” | A third or later holder takes, and a birth takes **at most** once. Block designations exclude 313,728 rows. Every one of the other 36,288 has two designations. Requiring their holder precedence excludes both. |
| Narrowing | `decision.md:33,59`, “Joint constructions (no middle triple with its own cover), such as the 27-knot carrier.” and “The registered rule's one take per birth and next-round dealing cannot pay for a second layer”. | Restrict the latter to a second layer with an independently sufficient set of directly covered crossing triples. A mixture can lie outside the exclusion when its directly covered triples do not suffice to bind the top. The specific 27-knot example has a separate exclusion in the earlier growth study. [Prior exclusion](../../LAY-TWO-20261201-001/proof.md) |
| Not a block | `decision.md:34`, “Laws outside the 27 read distinctions, and bindings on actual states not forced by crossing triples.” | Arbitrary outside laws are allowed in a containing stage. What the study leaves open is a binding that *needs* such laws or extra restrictions on actual states. |
| Not a block | `decision.md:27`, “All 37,800 minimal covers were enumerated by brute force (`out/covers.json`), matching ANY-CARRIER's counts.” | `covers.py` stops at size eight. Credit the predecessor’s exhaustive list for the upper bound or cite the uncapped recount here. |

## What was not run

A forward census of starts and rounds, and a growth-condition solve for every C3 failure, were not run. The five-triple case still depends on finite enumeration. The independent growth checker ran once per surviving relabelling class. Arbitrary extra laws in a containing stage are allowed. A construction that needs unread distinctions, projection of a wider law, or binding only on the states left by additional laws falls outside this test. Full growth under two takes, later dealing, a different reading, or a start with three holders of one distinction remains outside the verdict.

## How it was checked

From the repository root, the following commands reproduce the count files and the growth checks. The script times prefixes before the full runs, uses one computational process at a time and sets a memory limit. The only reused study implementation is the recorded `pm.py` engine for the control replay.

```sh
bash research/FIVE-LAYER-20261201-001/referee-R1/rerun.sh counts
bash research/FIVE-LAYER-20261201-001/referee-R1/rerun.sh growth
```

[Exact commands](rerun.sh) · [Uncapped covers](verify_covers.py) · [Five-triple enumeration](enumerate.cpp) · [Record comparison and sampling](enumerate_replay.py) · [First relabelling check](orbit_count.py) · [Second relabelling check](orbit_audit.py) · [Seeded order](seed_orders.py) · [Growth conditions](growth_check.py) · [Stage controls](stage_check.py) · [Source and prior-work queries](record_check.py)

## Position and next directions

| Scope | Verdict | Evidence |
| --- | --- | --- |
| Five-triple referee check | **Status: Successful** | Both the seeded birth-order check and the independent growth checker exclude every surviving class. |
| Direct-cover family under the registered rule | STOP | The earlier proof covers every other minimal middle size. |
| G18, comparing growth laws | Obstruction learned | The conclusion depends on the crossing reading, direct covers, one take, next-round dealing and the start-holder bound. |

**Next step:** Research directions. No next action selected in this closed-study review.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test a joint construction under the same rule | 3/3 | 2/3 | Exhibit a new binding whose directly covered triples are insufficient, then check its holder order. | Outside this review |

**Corrections:** Narrow the counting unit, condition domains, control evidence, sampling, explanation and family wording as specified above. No Block.  
**Goals:** G18 retains the direct-cover exclusion.  
**Assumptions:** A334 gives the crossing reading. A336 and A338 specify the growth rule.  
**Scaffolds:** Nine blocks of three, direct covers, and at most two starting holders per distinction delimit the result.
