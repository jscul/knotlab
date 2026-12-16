# Exact anonymous prices for the balanced openings

Both openings have 4,984 eligible names and 44,572 legal first pairs. The probability \(D\) that the next payment uses two names issued by the first differs under the registered draw.

| Opening | \(P(D)\) | Probability of exactly one fresh payer |
| --- | ---: | ---: |
| 139 middle parts | \(2524141/8093990190\) | \(7212014/4046995095\) |
| 27 low and 112 high parts | \(2968009/10301442060\) | \(9423461/5150721030\) |
| Left minus right | \(179325/7554390844\) | |

The difference is approximately \(0.00002373785044\). Both prices include one common 24-name part and 137 common 22-name parts. The exact common contribution is \(13663/93225720\). Every first payment has a nonempty second menu and leaves 4,988 eligible names. There is no stop in the comparison. The nonzero difference ends the registered check at two payments. [Exact receipt](check.json)

## Actual projected menus

The replay starts with each displayed missing predicate and tries all four hidden settings for a specified first pair. A resulting word is missing exactly when no setting satisfies both constraints. A constant fresh six permits at least three hidden settings and therefore cannot give a missing word. For a mixed six, the test checks both settings of the required parity. The procedure then tries every possible second payer type by testing a two-letter reversal in the actual successor relation. It reconstructs partner counts from those answers. A group of the same issue is permutation-symmetric, so each such test accounts for \(\binom s2\) choices within a group or \(st\) choices across groups.

| Acting part | First pair counts by degree of each of the new six |
| --- | --- |
| Low | 3 at degree 5, 33 at degree 15, 55 at degree 17 |
| Middle | 24 at degree 11, 36 at degree 15, 31 at degree 17 |
| High | 91 at degree 17 |
| Common 24 | 276 at degree 27 |
| Common 22 | 231 at degree 25 |

For each first-pair type the receipt records the local successor degrees, component sizes, and second-pair multiplicities. Untouched factors retain their complete menus and compete at both stages. For each offered pair the price sums its two orientations under uniform eligible first name and uniform partner. This gives \(30/(4988d)\) for using two fresh names after a first pair when their common degree is \(d\). The replay independently sums actual second-pair prices and checks that formula and \(2P(D)+P(\text{one fresh})=12/4988\) for each first-pair type. Both whole-record distributions sum to one.

The local mean of \(1/d\) is \(5989/85085\) in middle, \(513/7735\) in low, and \(1/17\) in high. Multiplying their weighted difference by \(14\cdot30/(4984\cdot4988)\) reproduces the exact difference from the full price.

## Controls

Uniform legal-pair sampling at both stages gives \(657427583049637510735/1956853514614451748045674\) and \(328653224047126624850/978426757307225874022837\). Its difference is \(242827335/3922711841778994\). This is a different weighting of the same menus.

Removing the unchanged parts and pricing the reduced population gives \(5989/5530525\) versus \(64811/69885725\). The altered difference \(4782/30749719\) shows the effect of removing competition. Omitting just the unchanged terms while keeping the full denominators lowers each absolute price by the same \(13663/93225720\) and happens to preserve the difference.

## Integrity and reproduction

Both versions of the earlier generator reproduce their four exact tape hashes. Each of the four tapes is replayed from the eight-name seed. It uses only living input names, and every payment has a nonempty literal projection. The replay checks each proposed split by equality with the Cartesian product of the projected missing rows. The common 966-payment prefix finishes at 139 independent mixed even sixes and the named unchanged remainders. The complete 1,244-payment histories yield the exact five predicates used in the price. The 3,038 names in the unchanged remainder are retained within each comparison. [Earlier generator receipt](../../COUNT-DEPENDENCE-20261215-001/review/assembled.json) · [Replay](check.py)

A two-type pilot took 0.03 seconds including startup. The full run visits 38 local first-pair types and reuses identical projections across the four named tapes. Allowing for the larger local factors put it within a few seconds and the full replay took 0.20 seconds at 28 MiB. Both runs used explicit time and address-space caps.

~~~sh
timeout 30s prlimit --as=536870912 python3 -B research/GROWN-PERMISSION-20261215-001/pricing/check.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/GROWN-PERMISSION-20261215-001/pricing/check.py
~~~

The result separates the two specified opening relations using a free two-payment record. It addresses the matched count of joint failures and the matched single-pair permissions. No inference about an issued distinction carrying the count enters the calculation.
