# Independent referee report on losses from one prepared guard

**Verdict — uphold the construction and the result above one at 64 groups. Correct the successor counts and narrow the free-growth claim.** On the same 300 histories per expansion order, a loss on the 64-six guard had **2.08** direct successors on average for oldest-first expansion and **1.73** for newest-first. Several later losses can need one earlier loss. The histories do not measure how many of those later losses can repeat the process.

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt · one-odd guard and direct successors | Partially successful | The guard holds. The published counter misses witnesses. |
| Local direction · the 64-six loss | Conditional result upheld | 624 and 519 direct successors in 300 draws each |
| Broader exploration · free formation | Finite sample checked | Six three-group guards and no larger whole guard of untouched issued sixes |
| G5 Dynamics · accumulating causal depth | Unresolved | The relevant count concerns fresh returns to the same kind of loss. |

## The guard

Here the guard describes the **missing words** of a whole part. Every six must be mixed, meaning it contains both bit values, and exactly one six has odd parity. Literal replay from the eight-name seed gave equality with that entire relation and showed that the exterior factors independently at **4, 8 and 16 sixes, in both orders**. At each size there are exactly $32n\,30^{n-1}$ missing words. Every pair in the part could meet. Paying the first names of two groups left precisely $n-2$ separate mixed-even spectator sixes and one sixteen containing the new six. The sixteen has 27,900 missing words. [Guard evidence](guard_results.json) · [Literal checker](guard_check.py)

Birth 35 pays names 201 and 207. Birth 36 redeems the separated opposite pair 151 and 152. Doubling the redeemed six's three pairs gives three mixed sixes with one odd. Each subsequent expansion uses seven payments. Its two retained outputs are both even at an even entrance. At an odd entrance either output can be the single odd one. The executed builder matches the record, including the last payment of the fifth name of the private six with the second name of the most recent receipt. Its opening code comment describes a different operation. The record's ten-payment opener does give the four-six guard when used once at the redeemed six. Repeating all ten on a terminal six gave zero or two odd among seven groups. [Physical opening and return](../../OFFERED-RETURNS-20261214-001/positive/proof.md#physical-opening-and-return) · [Named controls](guard_findings.md)

## The successor counts

Each row uses the published draws, a uniform eligible family name followed by a uniform legal partner, for $10n$ family births. The corrected test counts a birth once if **any** pair of surviving names meets before it, loses that meeting afterwards, and meets both before and after it when only the source loss is withheld. A spectator successor is assigned by descent from one of the $n-2$ released parts. The last column divides those births by the number of starting spectators over all draws.

| Sixes | Expansion | Draws | Recorded mean | Corrected total | Corrected mean | From spectator families | Per spectator |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | Oldest first | 100 | 0.080 | 17 | 0.170 | 2 | 0.0100 |
| 8 | Oldest first | 100 | 0.150 | 19 | 0.190 | 15 | 0.0250 |
| 16 | Oldest first | 300 | 0.523 | 162 | 0.540 | 139 | 0.0331 |
| 16 | Newest first | 300 | 0.410 | 135 | 0.450 | 109 | 0.0260 |
| 32 | Oldest first | 300 | 0.887 | 269 | 0.897 | 247 | 0.0274 |
| 32 | Newest first | 300 | 1.150 | 346 | 1.153 | 326 | 0.0362 |
| 64 | Oldest first | 300 | 2.080 | 624 | 2.080 | 607 | 0.0326 |
| 64 | Newest first | 300 | 1.713 | 519 | 1.730 | 495 | 0.0266 |

The replay reproduced every archived histogram in the three main seed streams, the tagged subtotals and the overall loss totals. The study takes one representative name from each part made by a loss. That pair can fail the omission test even when a different pair succeeds. The complete count compares all surviving names across the two readings of the history. It found **41 additional losing births** over the 2,200 histories. The two extra oldest-first 100-draw rows yielded 33 and 102 direct successors at 16 and 32 groups, respectively. The separate five-draw pilot used a fixed 60 family births and is excluded from the table. [Audit code](count_audit.py) · [100-draw stream](count_11.json) · [Oldest-first 300-draw stream](count_12.json) · [Newest-first 300-draw stream](count_13.json) · [Fixed-horizon pilot](count_pilot.json)

For a small example, take the four-group guard, draw 14 of the oldest-first sample. Family birth 4 pays 296 and 238. Names **233 and 239** could meet before this birth and lost that meeting afterwards. With only the source withheld, they could meet on both sides of the same payment. The study chose 285 and 239. Name 285 was issued by the withheld source, so that choice has no reading on the omitted history. A separate query of the record's physical rows confirmed all 17 four-group witnesses, including the nine the shortcut missed. [Four-group literal readings](four_group_watches.json) · [Record-based checker](four_group_watches.py)

The study also labels a witness “spectator” when either watched name is any old terminal name other than the two spent by the source. That includes ten survivors of the two paying groups. Conversely, a loss within a spectator's descendants can be witnessed entirely by newer names. At 64 groups, **1,102 of 1,143** corrected successors came from spectator families, or **0.0296 per starting spectator**. Their paying parts held **14 to 50 names** when the losses occurred. At four groups only two of the 17 came from spectators. At 64 groups, 162 oldest-first and 176 newest-first draws gave zero direct successors. The maxima were 40 and 32. The two expansion orders produce the same source relation up to renaming. The draws support a finite trend. Newest-first already exceeded one at 32, and the data do not locate a population threshold. [Counting and tagging implementation](../code/fanout_physical.py#L76)

The window ends **before** the first payment using any of the source's six new names. In 2,184 of the 2,200 replays this payment occurred within the horizon. The other 16 ran through the horizon. The implementation also stops if an earlier payment becomes impossible on the omitted history. This never happened in these 2,200 histories. Once a required name is missing, skipping its user would change the stipulated comparison. [Window implementation](../code/fanout_physical.py#L83)

### Literal checks at 16 and 32 groups

The checks retained every other payment on its actual inputs with its original six output names. They queried all surviving pairs for the selected histories and checked individual witnesses against physical predicates. Trial numbers and family births below both start at one.

| Sixes, expansion, draw | Family birth | Paid names | Watched names | Actual before / after | With only the source withheld |
| --- | ---: | --- | --- | --- | --- |
| 16, oldest first, seed 12 trial 68 | 52 | 931, 816 | 460, 466 | Meet / lose | Meet / meet |
| 32, newest first, seed 13 trial 40 | 60 | 1684, 1588 | 226, 1587 | Meet / lose | Meet / meet |

At 16 groups, 44 of 56 lost pairs at that birth survived the omission. The shortcut chose a pair containing the source-issued name 789. It reported zero successors for the trial, which had two. At 32, 84 of 168 lost pairs survived, while the shortcut chose the absent name 1463. The complete trial had ten successors and 23 further losing births that failed the direct test. In oldest-first trial 1, the literal tests agreed with the archive on all three successors at 16 and both at 32. [16-group checks](replay_oldest_16.json) · [32-group and newest-first checks](replay_newest.json) · [32-group oldest-first controls](replay_oldest_32.json) · [Literal replay program](replay_successors.py)

Across ten selected histories at 16 and 32 groups, literal replay counted **29 direct successors**. The shortcut found 24. There were also 46 losses for which withholding the source preserved none of the lost meetings. The selection included first-trial controls, missed successors and losses at cutoff. In oldest-first 32-group trial 21, family birth 55 lost 40 pairs. Omitting the source preserved 28, including names 796 and 803. The record's separate solver confirmed this missed successor and the 16-group oldest-first example above. [Oldest-first 32-group readings](replay_oldest_32.json)

The stopping birth itself can lose meetings. At 16, oldest-first trial 32 lost 64 pairs on family birth 27. It used source-issued name 791, so its omission comparison was unavailable. Family birth 26 still counted. At 32, newest-first trial 54 lost 40 pairs at the first use on family birth 9, with 1465 missing on omission. The recorded window excludes both stopping births correctly.

## The free histories

All 100 seeds under each weighting reproduced the published free-growth rows through birth 1,600. **Every history reached 50 untouched sixes together at a sampled birth in each of the windows 401–800 and 801–1,600.** The study samples every 20 births and takes a maximum within each window. For example, first-name seed 83 had only **37** at birth 420. The published medians use the upper of the two middle observations. For the last window their midpoints are 204.5 under first names and 361.5 under pairs. [First-name replay](free_first.json) · [Uniform-pair replay](free_pairs.json)

The independent check also examined each newly changed part after every birth, 320,000 births altogether. Under uniform first names it found **six appearances of an exact three-six guard** and one whole part of four untouched sixes that failed the guard test. Under uniform legal pairs it found no whole part made up of three or more untouched issued sixes. Thus **no whole guard of four or more such sixes appeared in either sample**. This checks the study's physical grouping of intact issued sixes. Holdings inside a larger part or arbitrary regroupings of the names are separate questions. The three-six examples also correct the draft's statement that untouched sixes in free parts are coupled only by total parity. Three odd groups would have the required odd total and are excluded in these examples. The physical rows confirmed all seven candidate classifications. [Free-history evidence](free_findings.md) · [Checker](free_audit.py)

The family weighting has an exact conditional interpretation. Given the prepared source, removing waits for service outside its family gives precisely the free first-name process at its family births. Separate parts never join again, and outside service leaves the legal family pairs unchanged. The study therefore gives a rate per prepared source and family-birth horizon. Its draws establish neither a rate per global birth nor a frequency of forming the starting guard. The finite named preparation has positive probability under either free weighting. Under uniform first names an earlier result supplies infinitely many independent mixed-even sixes, each served through every finite local prefix almost surely. Starting the preparation inside them gives eventual occurrences of every fixed finite guard size. The finite-sample question is how often and how soon those guards appear. [Family service law](../../OFFERED-RETURNS-20261214-001/context.md) · [Independent starts under first names](../../FREE-CAUSE-20261212-001/turnover/frontier.md#why-positive-probability-would-suffice)

## What follows for depth

There is a finite depth statement here. At 16 groups, withholding birth 35 restored a meeting lost at the prepared cross. Withholding that cross in turn restored a meeting lost at a later family birth. These are two successive, separately witnessed links. Counting additional losses that need the same cross adds more examples at that second step. Extending one of them requires withholding the later loss itself and following its descendants. [Opening omission](guard_results.json) · [Successor omission](replay_oldest_16.json)

A released six **can** grow another one-odd guard of any prescribed finite size on a chosen continuation. Several such returns can occur on the same history. For the free first-name weighting, the earlier proof bounds the expected sum of $\ell-2$ over **direct one-odd successors** of sizes $\ell$, divided by the source's $n-2$, by $5/42+16/[63(n-2)]\le 47/126$. It contracts on iteration through these kinds. In particular, a 64-six source averages **less than 0.124 direct 64-six returns over all time**. Even allowing other kinds of causal intermediary, the expected number of wholly unused, genuinely reached 64-six copies is **less than 0.297 at every family count through 862**, which includes this study's 640. [Direct successors of any arity](../../OFFERED-RETURNS-20261214-001/positive/proof.md#direct-successors-of-any-arity-over-all-time) · [Fixed-count bound](../../OFFERED-RETURNS-20261214-001/positive/ranks.md)

The earlier study of rebuilt splits gives one prescribed history that renews indefinitely. Under uniform first names, arbitrarily deep finite examples occur almost surely if their starting loss may change. It bounds the mean for one specified two-link return through newly prepared tens by $3/26$. Survival from **one fixed loss** under unrestricted first-name growth remains open. For that question the finite positive test requires a reachable kind that produces more than one genuinely reached, wholly unused copy of itself on average at a common family count. For uniform legal pairs the earlier extinction result already applies. [Rebuilt splits](../../REBUILD-SPLITS-20261213-001/decision.md) · [Finite positive test](../../CARRY-CAUSES-20261213-001/accumulation/finite.md) · [Uniform legal pairs](../../FREE-CAUSE-20261212-001/turnover/pairs.md)

## Limits and disposition

The complete guard relation was checked literally through 16 groups. The 32- and 64-group aggregate replays used the earlier referee's exact factored law, which the authors also wrapped. The separate literal successor checks cover selected histories at 16 and 32 and all positive four-group events. No 64-group successor was individually verified by a second literal solver. The study and referee did not follow these sampled successors through another generation, estimate the frequency of 64-group guards beyond the free sample, or run a successor count under uniform legal pairs. The preceding bounds on returns are results of the earlier records. No decision file was available at review.

**Next step:** Continue — selected #1. **STOP** this referee round. The observable discrepancies are reproducible on the original draws.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Correct the study's count and spectator attribution | 2/3 — Substantial | 3/3 — Ready | Check every surviving pair and track its paying family → match the referee totals and named controls | Selected · referee check complete, author revision pending |
| 2 | Test returns through other kinds of loss | 2/3 — Substantial | 2/3 — Testable | Choose a reachable kind and a fixed family count → measure wholly unused matching returns | Alternative · deferred |

The first direction repairs the quantity used to assess the 64-six loss using the same finite draws. The second addresses depth and needs a candidate outside the already bounded direct one-odd returns.

**Corrections:** Narrowing. The recorded successor statistic misses links, the spectator tag misassigns ancestry, and total parity alone fails in observed free three-six guards. The width statement holds for window maxima. The 64-group conclusion survives.

**Goals:** G5 Dynamics. This referee check establishes a finite count from one prepared loss. Survival from one fixed loss remains open.

**Assumptions:** The earlier eight-name law and the same-input single-omission test define the comparison. No new model assumption was needed.

**Scaffolds:** The birth-35 preparation, expansion order, choice of two groups, finite seeds, first-name family weighting, first-use window and $10n$ family-birth horizon. Both expansion orders were checked. The free-history census examined the study's grouping into whole untouched issued sixes.
