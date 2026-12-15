**Verdict — the three named minima are upheld. The census double-counted a two-seed pilot, and the 200-replay cap hid the largest case.** The 200 free histories contain **1,326 eligible first narrowings**. With all six capped searches resolved, the window maxima are **11, 11, 9 and 15**. The means stay between 1.45 and 1.59 to two decimal places. The record supports a finite sample description. A common distribution and progressively richer causes along one free history remain open. [Completed window counts](window_summary.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Three named first narrowings | Successful | Literal witnesses settle every smaller replay |
| Needed history in the four windows | Partially successful | A repeated pilot and six omissions change the totals and maxima |
| Free growth under first-name weighting | Known alternative reading | Count what the narrowing needs beyond issuance |
| G5 Dynamics and G17 meeting patterns | Capability gained | A free narrowing can require births beyond the final payment’s issuers |

### The census, counted once

At each birth the draw chooses uniformly among eligible first names and then uniformly among that name’s legal partners. There are no loss-sampling draws between births. The table counts each eligible closure’s first narrowing once, so a history with several events contributes several observations. The endpoints are inclusive. A closure is narrow when it has unpaid names and every part containing one of them contains only its unpaid names.

| Births | Earlier corrected census, eligible | Spent parent, excluded | Originally resolved, counted once | Mean among those resolved | Original resolved maximum | Mean, all eligible | Need ≥5, all eligible | Maximum, all eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1–200 | 252 | 226 | 251 | 1.550 | 6 | 1.587 | 8/252 (3.17%) | 11 |
| 201–400 | 167 | 158 | 165 | 1.442 | 11 | 1.539 | 9/167 (5.39%) | 11 |
| 401–800 | 301 | 194 | 299 | 1.401 | 9 | 1.449 | 12/301 (3.99%) | 9 |
| 801–1,600 | 606 | 382 | 605 | 1.559 | 10 | 1.581 | 19/606 (3.14%) | 15 |
| **Total** | **1,326** | **960** | **1,320** | | | | **48/1,326** | **15** |

The four disjoint 50-seed files contain 2,286 first narrowings of closures with at least one inside birth. The 960 exclusions each have one inside birth, six outward payments and four unpaid names. The [two-seed pilot](../results/needed_1_3_1600.json) repeats **21** complete event records from the [first 50-seed file](../results/needed_1_51_1600.json), including ten exclusions and eleven eligible events. Adding that pilot back reproduces every published size-frequency cell. It accounts exactly for the reported 2,307, 970 and 1,337. In the four deduplicated, originally resolved samples, the counts needing at least five are 7, 7, 10 and 18. [Reconciliation](window_summary.py) · [Original summary](../results/needed_summary.json)

Regrowing seeds 1–200 to birth 1,600 recovered every one of the 2,286 event identities, including the first birth, inside count, outward count and unpaid count. Two referee detectors agreed on all 83,214 first narrowings before eligibility filtering. The earlier correction added 44, 27, 81 and 124 eligible events to the division-only census by window. Only **167** of the 1,326 eligible closures narrowed at an inside birth. At **1,079**, the final payment used one of the closure’s names. At **80**, it used neither. The selection rule asks whether the closure has had an inside birth by the time it first narrows. [Regrown census](census_replay.json) · [Earlier corrected first-name census](../../UNAIDED-CONTROL-20261214-001/referee-R1/narrowing_first.json)

### Literal replay of the three named cases

| Draw seed | Narrowing birth | Closure issued at | Inside births available | Minimum kept | Longest successive issuer chain, including final birth | Smaller issuer-closed sets if final birth may be omitted | Of those still narrow |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 40 | 216 | 60 | 12 | 11 | 7 | 39 | 0 |
| 125 | 1,013 | 158 | 14 | 10 | 8 | 36 | 0 |
| 197 | 747 | 107 | 13 | 9 | 8 | 27 | 0 |

The exact replay found the first narrowing at each stated birth. In both the full and the minimum-kept replay, the literal allowed predicates permit a meeting between an inside and an outside name just before the final payment. Just after it, the unpaid members have fixed parity on the missing words. A meeting with one outside name would change that parity. Each reported kept set therefore succeeds. [Seed 40](literal_successes_40.json) · [Seed 125](literal_successes_125.json) · [Seed 197](literal_successes_197.json)

Keeping the actual final birth forces both its named inputs to have been issued. Repeating that requirement recovers the entire reported set in each case. Hence there are **zero** smaller issuer-closed sets that retain that birth. The authors’ three zero counts for “one smaller tested” express this logical bound. As a stronger check, I allowed the final birth to be omitted and tested **all 102** smaller issuer-closed sets. Every replay was legal. A literal pair of missing words witnesses a meeting between an inside and an outside name in every one. [Seed 40 failures](literal_alternatives_40.json) · [Seed 125 failures](literal_alternatives_125.json) · [Seed 197 failures](literal_alternatives_197.json)

The 11, 10 and 9 count **distinct births in the ancestry**. For example, in seed 40 neither birth 88 nor birth 90 issued a name used to produce the other, yet both are necessary for birth 216. Each of the other two ancestries also contains incomparable issuers. Their longest successive chains have lengths **7, 8 and 8**. The opening birth of the closure is excluded from both counts. [Issuer lists and replay checks](literal_findings.md)

### Why the minimum is well defined

The quantity is the **minimum number** of inside births kept on this particular history, with the original surviving payments and names. Withholding a birth also withholds all later users of its outputs. Keeping every inside birth gives at least one successful set, so the minimum size exists on every eligible event. Several sets can attain it. In the separate keeper-stream control for seed 81, two distinct sets of six attain the minimum. Also, a minimum of zero is possible when the narrowing can occur with all inside births withheld. This happened in **291** of the 1,326 cases. [Keeper controls](control_findings.md) · [Size distributions](window_summary.json)

Even when the final payment is outside, a successful replay must execute it. To see this, consider a retained history omitting that payment. All retained births have their issuers. They can be performed first in the actual prefix ending one birth earlier. This follows by commuting a withheld birth past retained payments that do not use its outputs. The same named payments give the same final relation after the reordering. If the shorter history already had a narrow closure, adding the other payments could never make it wide. Every legal pair would lie wholly inside the closure or wholly outside it, and the six new names would inherit that choice. This contradicts the wide closure immediately before the actual first narrowing. The same argument shows that success persists when more inside births and their issuers are retained. [Commuting payments](../../FREE-CAUSE-20261212-001/turnover/proof.md) · [Persistence under subsequent births](../../EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices)

### The six capped searches

For each inside birth, I withheld it and its later users while retaining every other available payment. If this leaves the closure wide, every successful kept set must contain that birth, by persistence. In each capped case, keeping exactly the births required in this way, together with those forced by the instrument, succeeded. A second reader reconstructed the parts directly from the original eight-name records. It checked each positive and produced an inside/outside meeting for each single omission from the full history of a required birth. It also tested every smaller issuer-closed set capable of executing the final payment. [Kept sets and required births](support_censored.json) · [Independent witnesses and smaller-set counts](capped_crosscheck.json)

| Seed | Narrowing birth | Closure issued at | Minimum | Inside births needed to issue the final inputs | Additional inside births required |
| --- | ---: | ---: | ---: | ---: | ---: |
| 69 | 159 | 2 | 11 | 10 | 1 |
| 51 | 210 | 3 | 10 | 9 | 1 |
| 90 | 336 | 1 | 9 | 9 | 0 |
| 128 | 602 | 16 | 8 | 8 | 0 |
| 21 | 637 | 1 | 9 | 9 | 0 |
| 66 | 960 | 33 | 15 | 13 | 2 |

At seed 66, the one size-13 set and all eight size-14 sets capable of executing the final payment failed. The successful size-15 replay left 32 unpaid closure names. Withholding birth **132** and its users from the full history still lets the final payment occur, but names **263 and 915** can meet. Withholding birth **249** and its users also lets the payment occur, but names **357 and 915** can meet. These are two concrete ways to distinguish issuing the final inputs from making the closure narrow. [Named witnesses](capped_crosscheck.json)

For all **1,320** originally resolved cases, a separate search checked the reported kept set and every smaller admissible set. All reported sizes held, in **3,534** replays. The study reused the earlier referee’s two-completion engine. This search shares that engine, with its own draw reconstruction, candidate enumeration and replay. The literal checks on the three named histories and the independent reading of the six capped cases provide separate tests of the outcomes. [Search program](support_check.py) · [All 1,320 results](support_resolved.json)

On the keeper draw, closure 188 of seed 80 first narrows at 839 with a minimum of six, and closure 148 of seed 81 first narrows at 1,300 with a minimum of six. Closure 189 of seed 80 first narrows at 738 with a minimum of five. In seed 81 the three previously sampled meetings give a lower bound. Checking the entire closure supplies the matching upper bound. The equivalence of the three sampled losses to whole-closure narrowing over all 8,425 control sets was not checked. [Whole-closure control results](control_results.json) · [Earlier three-meeting check](../../SINGLE-KEEPER-20261214-001/referee-R1/search_findings.md)

### What this says about free growth

“The four windows had similar means and shares needing at least five” is fair for these event-weighted histories. The latter shares run from **3.14% to 5.39%**. A literal 3–5% interval misses the second window. “One law along the history” would imply more than these summaries establish. The windows pool different numbers of first narrowings from the same 200 histories. The completed maxima **11, 11, 9, 15** exceed eight in every window and show no successive increase. The largest closure sizes among all eligible events are **69, 102, 137 and 315**. [Completed counts](window_summary.json) · [Event census](census_replay.json)

The owner’s question asks whether a simple output can keep acquiring a richer producing history under free choices. One way to distinguish two meanings of “richer” is to count the inside births needed beyond those that supplied the actual final payment, following named issuers through outside payments too and counting the final birth itself if inside. In **1,134 of 1,326** cases that ancestry alone suffices. The other **192** require further inside births. The largest such additional counts by window were **3, 3, 3 and 6**. In seed 146 at birth 1,072, the closure issued at 59 needs six inside births, although the final payment could still be issued without any of them. This is a stronger witness for the owner’s question than the three named ancestries. The six births may themselves depend on one another. A progressive increase along one history and a common distribution across histories remain untested. [Counts beyond final issuance](window_summary.json) · [Checked minimum for seed 146](support_resolved.json)

The replay fixes the original surviving payments and reads the resulting closure, whose unpaid names can change under withholding. Histories after birth 1,600, other weightings, new payments drawn after withholding and an asymptotic claim about growth are outside this check. The study directory had no decision note at review. All referee writes are local to this directory.

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Additional births along one free history | 2/3 · Substantial | 3/3 · Ready | Compare successive narrowings within a seed using the same issuance count → reassess at a prespecified horizon | Alternative · deferred |

**STOP** for this referee assignment. The finite census and the three minima are settled. A within-history comparison would directly test the owner’s growth question and can reuse the checked measure. Extending only the pooled maxima would still change the number of opportunities to observe a record.

**Corrections:** Narrowing. Count the two-seed pilot once, include the six completed searches, distinguish ancestry size from successive chain length, and describe the four distributions as a sample.

**Goals:** G5 Dynamics and G17 meeting patterns under first-name weighting. The free sample contains births required beyond issuance for a one-bit outcome. Sustained growth remains open.

**Assumptions:** The eight-name law, original names, specified draw and event weighting define the comparison.

**Scaffolds:** The 200 seeds, four windows, closure definition, spent-parent exclusion and withholding users remain part of the measurement. The referee resolved all six cases affected by the 200-replay cap.
