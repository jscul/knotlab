# Independent replay of the all-past exact-payer trial

| Scope | Verdict | Why |
| --- | --- | --- |
| First actual fully strict receiving use | **Failed in the fixed sample** | Zero hits in all seven assigned suffixes |
| Eligible source and ordered exposure | Verified | Both prior enrollments checked, with one strict source |
| G18 Comparing growth laws | Bounded obstruction measured | Six exact-pair losses and one full-cap suffix |

The only eligible source among the two earlier actual enrollments was birth 49 on the sixth independent lower layer. It had all 388 exact retained payer positions across the eight source histories. The other enrollment's omission of the original-reading birth, at its birth 12, lacked the actual `(22,28)` and used `(3,28)`. The strict study reached all seven previously unused replicates for the eligible source. [Source and archived pilot](source_and_archived_pilot404.json.gz) · [Full independent receipt](referee-through-rep7.json.gz)

The replay reproduced 467 raw offers, including 110 accepted, 335 refused and 22 repeats. Of these, 382 raw offers were made on 86 stages with a nonempty eligible menu. None drew a qualifying spelling. Their path-specific sum of exact per-offer probabilities was approximately `0.0802593`. The 25 accepted direct uses supplied 87 holder-and-place readings, with no observed word loss on any of them. The exposure measures these reached prefixes under the registered weighting. [Full independent receipt](referee-through-rep7.json.gz)

| Replicate | Last birth | Raw offers | First exact-payer obstruction |
| --- | --- | --- | --- |
| 1 | 61 | 59 | Both immediate controls lacked `(22,38)` |
| 2 | 64 | 49 | Both immediate controls lacked `(22,38)` |
| 3 | 55 | 23 | The designated lower omission lacked `(1,23)` |
| 4 | 51 | 10 | The original-reading omission lacked `(25,29)` |
| 5 | 66 | 66 | Both immediate controls lacked `(7,22)` |
| 6 | 96 | 217 | Reached 47 accepted births with all eight comparisons paid |
| 7 | 60 | 43 | The introducing-birth omission lacked `(22,29)` |

Each early stop was a chronological refusal of the actual payer. Replicate 7 had another held pair in that comparison, `(29,45)` in physical names. The registered exact rule required `(22,29)`. No early stop's undrawn terminal state contributed to opportunity. [Full independent receipt](referee-through-rep7.json.gz)

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Availability of the same payer after removing its earlier source | 2/3 — explanatory | 3/3 — exact | Check payer availability on separately enrolled sources → stop at the registered finite limit | Alternative · deferred |

**STOP.** The full seven-suffix sample is spent. The repeated loss of the immediate controls illustrates a direct dependence on when a required paying pair first becomes available. Once that pair is missing at a retained birth, later availability cannot pay that earlier birth under the strict rule.

**Corrections:** The signed result needs no correction. The design's input revision includes the earlier independent receipt.

**Goals:** G18 has a fixed-source failure count for the fully exact chronology.

**Assumptions:** Exposure is conditional on the one eligible source and the registered raw weighting.

**Scaffolds:** The source reading, eight comparison histories and exactly seven previously assigned seeds were fixed before the study.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001N/independent/source404.py
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B \
  research/GROWN-RECURSION-20261205-001N/independent/replay404.py \
  --design bcebd0b928dfb63acc087d7ed51468cb9184810c \
  --release 1b50a4bae295536cea01290699c7a4bde2aaefbd --through-rep 7
```
