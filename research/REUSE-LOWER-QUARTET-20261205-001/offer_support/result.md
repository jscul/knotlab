# Probability of proposing the two successful births directly

**The registered free pair weighting gives these two raw proposals, in order, probability 27/453,592,000, about one in 16.8 million.** This is conditional on the fixed history through birth 26. Both whole-stage gate certificates pass, so the same number is a lower bound for obtaining these as the next two accepted births when retries are allowed. [Birth 27 certificate](../../../artifacts/TWO-HIDDEN-LOWER-20261205-001/TWO-HIDDEN-LOWER-20261205-001-E001_starting_knot/gates/rank-148.json.gz) · [Birth 28 certificate](../../../artifacts/REUSE-LOWER-QUARTET-20261205-001/REUSE-LOWER-QUARTET-20261205-001-E001_next_use/gates/rank-130.json.gz)

| Saved stage | Next raw knot | Distinct held pairs | Sole paying pair | Old third | Raw probability |
|---|---|---:|---|---:|---:|
| Through 26 | (15,19,27) | 118 | (15,19) | 27 | 9/36,580 |
| Through 27, including (15,19,27) | (2,15,28) | 120 | (15,28) | 2 | 3/12,400 |

The sampler selects a distinct held pair uniformly. With probability 9/10 it draws the third uniformly from all 31 old names. A repeated member or an already written knot spends that raw proposal. Each successful pair occurs in two earlier knots. Pair (15,19) occurs in starting knot 29 and birth 3. Pair (15,28) occurs in births 11 and 16. Each still receives one share. The first birth introduces pairs (15,27) and (19,27), accounting for the second denominator. [Sampler](../../../experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py) · [Registered one-birth driver](../../../experiments/REPEAT-FREE-USE-20261204-001/REPEAT-FREE-USE-20261204-001-E001_independent_history/growth/history_growth.py)

The fractions use the declared 9/10 weighting and independent draws. With independent fair bits, CPython's comparison against binary64 `0.9` selects an old third on exactly 8,106,479,329,266,893 of 2⁵³ possible coin values, a slightly greater share. The check also exhibits one `random.Random` state that produces exactly the two named offers and exhausts 450 raw choices per step on a separate small fixture. A fixed pseudorandom state determines its offers. Frequencies across integer seeds or fresh starting layers require a separate sampling study. [Check and finite-bit calculation](check.py)
