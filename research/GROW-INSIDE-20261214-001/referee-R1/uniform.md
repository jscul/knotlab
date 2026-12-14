# Uniform inside births

**Confirmed with fixes.** The replay matches all 2,470 saved rows in 200 samples with seed 11. The survival flag measures the presence of a joint factor anywhere in the family. The width measures the current widest factor. A paid factor can disappear or divide while that flag stays on.

## Dissolution under the uniform inside weighting

Each birth pays two names sampled uniformly without replacement from the selected factor. The replay uses the earlier referee's two-completion rule and the stored ordering for the seed-11 comparison. The original limit counts compressed variables and can censor a birth during the expansion of a touched group. To complete the matched histories, I kept the first payment that would have exceeded the limit and continued each such history with a separate pseudorandom stream, seed 20261214. I also ran 200 complete histories from seed 17, paying inside the widest exact factor. The exact selection uses the study's width and word-count ranking, with ties in the stored ordering. [Replay code](uniform.py) · [Seed 11 data](uniform_seed11.json) · [Seed 17 data](uniform_seed17.json)

| Sample | No joint factor by birth 30 | Censored | Reached birth 30 with a joint factor | First birth with half dissolved |
| --- | ---: | ---: | ---: | ---: |
| Seed 11 with the size limit | 140 | 58 | 2 | 11 |
| Matched seed 11 with the 58 histories completed | 154 | 0 | 46 | 11 |
| Independent seed 17 | 141 | 0 | 59 | 14 |

The archive's product-limit estimate reaches 50.2% dissolved at birth 11 and 63.8% at birth 16. In the matched completions those proportions are 50.0% and 62.5%. Birth 11 is already fixed by the archive for these 200 starts. Through birth 10 there are 97 observed dissolutions and just two censored histories, so even treating both censored histories as dissolved gives fewer than 100. At birth 11 there are already 100 observed dissolutions.

The capped hazards are 7.0–9.5% at births 3–8 and 3.0–7.9% at births 9–17. Later rates vary, with fewer histories left in the capped risk sets. The following ratios give observed dissolutions divided by the number of histories with an observable birth at that stage.

| Birth | Capped seed 11 | Completed seed 11 | Independent seed 17 |
| ---: | ---: | ---: | ---: |
| 18 | 1/51 | 1/71 | 2/86 |
| 19 | 1/43 | 1/70 | 0/84 |
| 20 | 2/38 | 4/69 | 3/84 |
| 21 | 4/33 | 5/65 | 6/81 |
| 22 | 1/25 | 3/60 | 2/75 |
| 23 | 1/18 | 2/57 | 2/73 |
| 24 | 0/12 | 1/55 | 0/71 |
| 25 | 0/7 | 0/54 | 3/71 |
| 26 | 1/6 | 3/54 | 1/68 |
| 27 | 0/5 | 2/51 | 2/67 |
| 28 | 0/5 | 1/49 | 2/65 |
| 29 | 0/4 | 0/48 | 3/63 |
| 30 | 0/2 | 2/48 | 1/60 |

The capped mean widths after births 5, 10 and 20 are 28.11, 42.64 and 73.72 among the 153, 101 and 36 observed survivors, respectively. The completed histories reach mean widths 76.60 and 108.02 at births 20 and 30 among 65 and 46 survivors. The largest condition after birth 30 covers 124 names in both complete samples. The matched capped sample has 1,267 recorded relation signatures.

## What a change in width measures

I compared each exact successor factor's names with the unspent names of the paid factor. A split into joint descendants requires at least two joint factors to retain unspent names. Each descendant among the named witnesses below retains several old names. A switch selects a factor with zero unspent names of the paid factor. The paid factor is lost on this local reading when every surviving joint factor is disjoint from its unspent names. The global stop requires the absence of any joint factor. Local predicates may share the part's total parity. Inheritance by names describes the change of support at a birth, and semantic identity of a relation is a separate question.

Among the 2,272 observed births that left a joint factor, 1,915 selected factors grew by four names and carry all unspent names and all six new names. All 283 increases of two carry the fresh six and release exactly one opposite pair of unspent names. The other 74 consist of 57 decreases, 15 unchanged widths and two increases of three. Six decreases retain all unspent names while the fresh six separates from their factor.

- **Seed 11, sample 35, birth 7.** Paying `(30,35)` divides a 34-name factor into two joint descendants of widths 9 and 8. Their names are `{39,41,44,45–50}` and `{5–8,16–18,20}`. Both consist of surviving old names. The raw changed predicate has 46,592 compressed words, the product of 208 and 224 before normalization by parity.
- **Seed 11, sample 168, birth 10.** Paying `(61,43)` divides a 40-name factor into two joint descendants. One has width 28, with 22 old names and the fresh six `{69–74}`. The other has width 9, with old names `{59,60,62–68}`. The raw changed predicate has 5,376 words, the product of 192 and 28 before normalization by parity.
- **Seed 11, sample 35, birth 11.** Paying `(80,44)` removes a 21-name joint factor. Its unspent names `{39,47–49,65–79}` now belong to plain factors. The joint factor `{5–8,16–18,20}` keeps the same local words and becomes the widest. It has none of those 19 surviving names and none of the fresh six `{81–86}`. This is the only disjoint replacement in the matched histories. The study records an ordinary decrease from 21 to 8 because a joint factor remains.
- **Seed 17, sample 7, birth 15.** Paying `(100,60)` in a 22-name factor leaves a joint descendant `{69,70,73,81–86}`. The unchanged disjoint factor `{52,53,56,75–80}` wins the tie by the stored ordering. Each has width 9 and 14 compressed words. The selector moves even though a joint descendant continues.

For these witnesses I checked the raw transformed predicates with explicit word-table factoring and checked equality of the expanded missing-word relation across normalization, including the part parity. The seed-11 run with all censoring removed checks exact products on 15,351 stored block observations, including 2,238 above eight variables. All those blocks are prime and their joint classifications agree with the independent reader. Seed 17 contributes 17,906 observations and three cases where exact factoring changes the widest selection. Repeated observations of the same block count at each birth. [Witnesses and risk sets](uniform_seed11.json) · [Independent sample and factor checks](uniform_seed17.json)

| Seed 17 sample and birth | Stored width | Exact factor widths | Compressed word count | Exact widest width |
| --- | ---: | --- | ---: | ---: |
| 7 at birth 12 | 29 | 20 and 9 | 9,016 = 644 × 14 | 20 |
| 99 at birth 24 | 25 | 8, 8 and 9 | 504 = 6 × 6 × 14 | 9 |
| 99 at birth 25 | 29 | 8, 8 and 13 | 432 = 6 × 6 × 12 | 13 |

All three products were checked by both decision diagrams and explicit word tables. The birth-25 payment follows the exact factor used at birth 24. The original readings and the uncapped exact sample therefore have different selectors on histories where the stored product search misses a split.
