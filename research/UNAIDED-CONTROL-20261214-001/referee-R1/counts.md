# Narrowing census and keeper sample audit

**Verdict.** Independent reaggregation agrees with the published census and keeper tables at their reported precision. The two-engine receipt covers 14 dividing births and 14 of the 19 positive pairs. Independent incidence replay reproduces all 19 losses and both recorded restorations for each. Both restorations retain the original dividing birth for three pairs. Each of those three restorations also occurs when only the births shared by the two omissions are withheld. [Counting code](counts.py) · [Counts and input digests](counts.json) · [Replay](counts_replay.json)

The narrowing logs and histories agree on seeds 1–200 per weighting, 1,600 births per history. The four birth bands have 40,000, 40,000, 80,000 and 160,000 births per weighting. Excluding closures with no inside birth and the spent-parent type, the first-name rates are 5.2, 3.5, 2.75 and 3.0125 per 1,000 births. The uniform legal-pair rates are 1.875, 0.625, 0.1375 and 0.04375. The detector included 578 first-name and 80 uniform-pair records where the closure was already narrow when it was formed. Counts describe the recorded detector.

The keeper logs agree with the raw records for every seed 1–100 per weighting. The cap of three applies to ordered records. There are 109 reverse duplicates under first names and 19 under uniform legal pairs. All positive pairs remain after removing reverse duplicates. The sample contains at least one test at 18,594 first-name births and 13,554 uniform-pair births. The raw records omit dividing births at which the selection found no loss, and report neither the number of eligible losses before the cap nor whether the 200 attempts found all of them.

| Weighting | Births | Unique tested losses | With a candidate | With two keepers | With two keepers per 1,000 tested | With two keepers per 1,000 tested with a candidate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First names | 1–200 | 8,754 | 6,611 | 2 | 0.228 | 0.303 |
| | 201–400 | 5,905 | 4,052 | 1 | 0.169 | 0.247 |
| | 401–800 | 9,272 | 6,203 | 0 | 0 | 0 |
| | 801–1,600 | 17,041 | 10,782 | 0 | 0 | 0 |
| Uniform legal pairs | 1–200 | 9,552 | 3,258 | 12 | 1.256 | 3.683 |
| | 201–400 | 3,955 | 675 | 3 | 0.759 | 4.444 |
| | 401–800 | 4,032 | 209 | 1 | 0.248 | 4.785 |
| | 801–1,600 | 4,026 | 160 | 0 | 0 | 0 |

Under uniform legal pairs, the share of tested losses with a candidate falls from 34.1% to 4.0%. The three nonzero birth bands show a decrease across all tested losses and an increase across just the tested losses with a candidate. Those last two nonzero bands have only three and one positive losses. Losses at one birth and losses within one history share the same sampled growth. The largest observed keeper count is two. The largest candidate counts are six under first names and four under uniform legal pairs. The latest positives occur at births 273 and 799, respectively. Among the positive withholdings, the total count of omitted births, including initial choices inside a closure, is 16 to 501. The cited range of 15 to 500 counts additional users.

Five different unordered positive pairs are absent from the two-engine receipt. Its event key omitted the two names. The receipt also encodes an illegal full replay as `full_meets: false`, the same as a legal replay with the meeting lost. This leaves full replay legality to the independent checks. [Receipt](../results/keeper_events_check.json) · [Receipt generator](../code/event_check.py)

| Weighting | Seed | Birth | Names omitted from receipt |
| --- | ---: | ---: | --- |
| First names | 36 | 81 | 242, 423 |
| Uniform legal pairs | 19 | 204 | 141, 962 |
| Uniform legal pairs | 42 | 171 | 196, 594 |
| Uniform legal pairs | 54 | 117 | 244, 266 |
| Uniform legal pairs | 54 | 119 | 95, 508 |

The candidate comparison includes integer ages 0 through 40. Sampling stops at either three accepted ordered pairs or 200 proposals. At a dividing birth with *n* survivors and *m* eligible unordered losses, the probability of recording zero is `(1 − 2m/[n(n − 1)])^200` for *n* at least two. This follows by multiplying the probability of a rejection on each attempt. With the zero-record births and their eligible counts absent from the receipts, the measured rate describes the fixed selection rule and its candidate window. In the regenerated history for uniform legal pairs seed 94, 87 of the 197 dividing births through birth 799 yield zero sampled losses. [Keeper code](../code/keeper.py)

## Independent replay of recorded positives

The earlier referee incidence engine checked the original eight-name law through all 14 positive dividing births. The replay matched the sampled losses in their original order on each prefix. For all 19 positive pairs, the names were present and met before a legal dividing birth, then both survived and no longer met. Retesting the saved candidates and sampled losses at those births reproduced the two keeper outcomes for each positive, including the five absent from the two-engine receipt. This covers the recorded candidates and pairs at those births. [Replay code](counts_replay.py) · [Full replay and deletion sets](counts_replay.json)

| Weighting | Both withholdings retain the dividing birth | One retains it | Neither retains it |
| --- | ---: | ---: | ---: |
| First names | 1 | 0 | 2 |
| Uniform legal pairs | 2 | 6 | 8 |

The two inside birth sets are disjoint for every pair. Their full omissions always overlap, by 4 to 179 births. Omitting the shared births alone gives a legal replay in all 19 cases and restores 14 meetings. This includes all ten cases where the shared deletion contains the dividing birth. In the six cases where one withholding retained that birth, shared deletion restores one meeting. In all three cases where both withholdings retained the dividing birth, shared deletion also restores the meeting after the same dividing birth. This occurred once under first names at seed 60, birth 273, with 20 shared omissions, and for two distinct pairs under uniform legal pairs at seed 54, birth 119, with 14 shared omissions each. These observations leave open whether the two closures separately contribute through those shared later births.

The longest prefix pilot took 11.36 seconds. The full replay with the shared-deletion check took 16.04 seconds on one CPU and used 61,284 KiB peak memory. The full 100-history keeper sampling was not rerun.

## Zero additional users

Reaggregation confirms 24 first-name losses with exactly one keeper that drops zero additional users. All 24 are different unordered targets. They occur at 17 dividing births with 17 distinct closures in 15 histories. Uniform legal pairs supplied zero tests of this kind with a positive outcome.

| Births | Positive pairs | Dividing birth omitted | Dividing birth retained |
| --- | ---: | ---: | ---: |
| 1–200 | 3 | 3 | 0 |
| 201–400 | 7 | 7 | 0 |
| 401–800 | 3 | 3 | 0 |
| 801–1,600 | 11 | 5 | 6 |

The 18 omissions of the dividing birth remove the birth that separated the pair. Omitting that birth alone restores the meeting by definition because both names survive and the meeting was available immediately before it. The six retentions occur in two histories under uniform first names. For seed 80 at birth 839, dropping nine earlier inside births of the closure issued at birth 188 restores three sampled pairs. For seed 81 at birth 1300, dropping 26 earlier inside births of the closure issued at birth 148 restores three sampled pairs. Both restorations preserve every birth outside the closure's inside choices, including the dividing birth.

Among the nine inside births, two can be withheld singly with a legal replay and zero extra omissions. Among the 26, eight can. None of these single omissions restores any of the six meetings. This rules out an individual inside birth under the fixed-tape, zero-extra-user test for these six pairs. The least restoring sets and possible cuts outside those closures remain open. Independent incidence readings confirm the legal original and withheld end states. The 15 seeded prefixes reproduced all their recorded sampled losses through the relevant births. The audit took 4.03 seconds on one CPU. [Audit code](counts_zero.py) · [Raw audit](counts_zero.json)
