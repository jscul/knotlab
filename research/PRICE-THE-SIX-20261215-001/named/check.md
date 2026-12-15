# Two equal-price orders with different earlier causes

The same actual seed history first pays `(1,2)` and uses four single distinctions of its issue G in the next four births. This sets aside `(13,14)` from G and `(7,8)` from the original knot. Pay `(7,8)` at birth 6 and use the resulting whole even six to make J at birth 9. Its actual pair `(45,51)` separates `(43,44)` as an opposite pair from the sixteen. The whole cross issue C pays at births 10–12 in the three doubles `(57,58)`, `(59,60)`, `(61,62)`. [Seed source](../../ONE-COMMON-LOSS-20261214-001/reverse/check.md) · [Replay](switch.py)

The two histories interchange only the payments of `(43,44)` and `(13,14)` at births 13 and 14. Each payment acts on an independent opposite pair and issues an independent mixed even six. At birth 14 the complete actual allowed relations and all 64 live names agree by identity, including the first issue `(81,…,86)` and the second `(87,…,92)`. All subsequent payers and outputs are identical within the two scored continuations. The two redemption orders have the same actual price `1/840` conditional on the common prefix. On the named source rival `(45,49)`, the price of paying `(43,44)` comes from a 30-name part while `(13,14)` still pays in a two-name part. The changed-order products are both `1/24360`. [Both-test ledger](both.jsonl)

## All earlier actual losses and all their alternatives

There are just two earlier actual losses through birth 14. Birth 5 loses 76 old meetings and birth 9 loses 20. Every pair in the actual paying part at those births is checked as a possible replacement. Keep all intervening physical payers and issue slots, and score every old meeting lost by the actual target, including the nominated one. A missing input stops that replay. Replacing birth 9 by `(45,49)` keeps its own watch `(43,50)` both at birth 9 and after all of C pays. [Replay](switch.py) · [Erasing-window ledger](erase.jsonl)

| Earlier loss | Legal replacements | Stop on missing input | Pay through an insensitive target, with zero restorations | Pay through the first sensitive J and restore at least one watch |
| --- | ---: | ---: | ---: | ---: |
| Birth 5 | 275 | 86 | 189 | 0 |
| Birth 9 | 90 | 25 | 65 | 30 |

All 30 restoring replacements of birth 9 also save some meeting it originally lost. Of them, 25 preserve both nominated watches. The named `(45,49)` rival is one of those 25. The other 35 alternatives at birth 9 that pay through the sensitive target save no watch there. The counts of earlier sources and later payments are distinct. In the positive history one earlier birth supplies 30 alternatives for the one later payment. [Erasing-window ledger](erase.jsonl)

The primitive relation just before birth 5 requires mixing in each of the three-name groups `(6,7,8)` and `(12,13,14)`. An alternative at birth 5 that spends either intended redeemer makes that redemption unavailable. If it spends the third member of a group, both orientations of that member force the remaining two opposite. If it leaves the third member, that member is already spent on actual and cannot be a common later payer. The redemption still needs both orientations with that one member fixed, making equal-pair redemption impossible. Thus either legal named redemption of those pairs has an even issue under all viable comparisons changing birth 5. Birth 9 occurs in a family already separate from `(13,14)`. Its alternatives have no access to that pair. [Replay](switch.py) · [Earlier four-single criterion](../../CROSSED-RETURN-20261214-001/free/barrier.md)

## An anonymous count over the full observation window

Make two disjoint doubles in the first new six and pay the cross `(93,99)` at birth 17. It loses 20 actual meetings, including the fixed watch `(85,94)`. A cut-before loss saves some watch at this cross exactly in the history that redeems `(43,44)` first. The first three common later births therefore suffice to give different anonymous counts. As a control, applying the same J test to the second six instead of erasing it produces a second loss at birth 20, with the two histories interchanging which test is saved. Their anonymous counts through both tests agree. [Both-test ledger](both.jsonl)

For the longer common observation, after the first test double inside the second six, make four singles on the new issue, redeem its residual pair, and test J in that fresh output. Finish with two disjoint doubles in the last issue. This makes exactly 14 matched payments through birth 28. The eraser's fourth single is itself an actual loss. The following redemption is independently even under either whole mixed entrance parity, as checked at the literal relation. [Separate entrance checks](local_sections.py) · [Erasing-window ledger](erase.jsonl)

| Later birth | Paid pair | Nominated watch | Actual old losses | Saved by any pre-cut loss, sensitive first | Saved, insensitive first |
| --- | --- | --- | ---: | --- | --- |
| 17 | `(93,99)` | `(85,94)` | 20 | Yes | No |
| 22 | `(114,129)` | `(90,115)` | 36 | No | No |
| 26 | `(147,153)` | `(145,148)` | 20 | No | No |

All 365 alternatives at the two earlier losses are checked through each later loss in both histories. Neither an alternative to birth 5 nor one to birth 9 restores any of the old meetings lost at birth 22 or birth 26. The anonymous counts over births 15–28 are one and zero. The old issue C has fully paid in this comparison. Omitting its birth instead leaves `(57,58)` missing at the first retirement payment. [Erasing-window ledger](erase.jsonl) · [Local checks](sections.json)

The plain three-payment list in the first readout and the plain eleven-payment list in the second both run at either full mixed entrance parity. Tests of their paid rows use disjoint physical names in the two families. Fresh issue constraints at the observation cut see these two readouts only through their entrance parities. So plain later work in these two families permits each parity supported at the cut, even on an alternative where they are coupled through other names. The watched meeting can depend on the parity despite this common feasibility. [Local checks](sections.json)

## Prices and finite information

All prices include global competition under a uniform eligible first distinction and a uniform legal partner. The actual named prefix through birth 14 has exact price `1/41467851414665097117696000000` in either order. The full common suffix to 28 has price `1/2256523302633985452121585090560000000`. Each complete history therefore has mass approximately `1.0686823666e-65` from the seed. These are finite events of the original drawing. The exact paths and every component price are in the ledger. The shorter control with C left unspent moves the swap to births 10–11 and the first question to birth 14, with the same source-replacement verdicts. [Erasing-window ledger](erase.jsonl) · [Unspent control](short.jsonl)

Let the observation give the complete state at birth 14 by physical names and all later named payments through 28. These two histories contribute mass \(p\) each to the same observation and opposite answers to whether its anonymous count is positive. The conditional-entropy contribution is at least \(2p\) bits, using \(h_2(r)\ge 2\min(r,1-r)\) for the two conditional probabilities. This bound allows all other histories from the seed. It establishes strict ambiguity at this finite rank. Its value alone gives no growth order for the conditional entropy. [Erasing-window ledger](erase.jsonl)

Run `python3 -B research/PRICE-THE-SIX-20261215-001/named/switch.py --window erase` from the root for the full window. The default checks both J tests without erasure. Use `--unspent --window one` for the shorter version and `local_sections.py` for the plain-suffix parity and omission controls. The 2,000,000 KiB cap was used throughout. The small pilot took 0.45 seconds. The erasing, both-test and unspent censuses took 35.23, 18.12 and 5.53 seconds, peaking at 447,184, 389,128 and 215,220 KiB respectively. The separate local checks took 0.42 seconds and 48,940 KiB. [Frozen question](../plan/unprepared.md)
