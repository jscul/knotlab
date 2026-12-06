# Independent decision on the paired offer weightings

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — Eight matched lower layers | **Status:** Successful | All 16 histories and their signed comparisons replayed |
| Local direction — The two fixed weightings | Retire this comparison | The complete registered sample is spent |
| Broader exploration — Freely drawn reuse | Known alternatives | Enrolling a reading and subsequently reusing it are separate observations |
| Long-term goal — G18 Comparing growth laws | Obstruction learned | Increased offer weight on a fixed stage can coexist with fewer actual marks |

Uniform and newest-pair recorded initial marks on 8/8 and 4/8 histories, higher readings on 2/8 and 1/8, and at least one qualifying receiving offer on 1/8 and 0/8. No history drew a qualified receiving use. The replay verified 744 accepted births, 2,060 raw offers, and the exact candidate and paid comparisons on all 224 formation stages and 47 receiving stages. It reproduced the initial marks without assigning a complete qualifying menu before an initial mark. [Exact totals and all sixteen receipts](comparison_summary406.json)

The only open receiving trajectory used uniform growth and came from the eighth lower layer. Across its 35 open stages, 110 raw attempts drew zero qualified offers. Pricing those same receiving states under both laws gives summed per-attempt masses of 0.02933495 for uniform and 0.13251691 for newest-pair. The actual newest-pair histories reached one receiving stage with an empty qualifying menu. At that stage the newest distinction 37 was incident to four held pairs. One of them, `(8,37)`, was missing in both comparisons that omitted the higher reading. The probability of selecting any missing payer on that fixed stage rises from `6/161` to `185/1288` under the newest-pair weighting. [Open receiver](comparison_group7_uniform.json.gz) · [Missing-payer exception](comparison_group3_newest_pair.json.gz)

On the same rosters, newest-pair raised the price of three of the fifteen actually drawn mark spellings and halved the other twelve. The first uniform path's recovered M/R files are byte-identical to the earlier seal. Its receiving stream begins at raw offer 57 immediately after the original R cursor at 56. [Kernel calculation](menu406.py) · [Checkpoint replay](comparison_group0_uniform.json.gz)

The released cohort is `2d11030c737fedd7bcc529e6d5dadfc38cc32cd3`. To reproduce the exact read and comparison, run both commands from the repository root. [Independent reader](comparison406.py)

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/GROWN-RECURSION-20261205-001Q/independent/comparison406.py --release 2d11030c737fedd7bcc529e6d5dadfc38cc32cd3 --design 7bde57fc1635612132439367f28f36f0ecd0d1e0 --donors 6b95f14a5cb0f56db8aac657922b59f1aa87fc54 --groups 0 1 2 3 4 5 6 7
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv/bin/python -B research/GROWN-RECURSION-20261205-001Q/independent/comparison406.py --release 2d11030c737fedd7bcc529e6d5dadfc38cc32cd3 --design 7bde57fc1635612132439367f28f36f0ecd0d1e0 --donors 6b95f14a5cb0f56db8aac657922b59f1aa87fc54 --collect
```

**Next step:** Research directions — No next action selected.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Compare the shares of qualifying payers on fixed stages | 2/3 — Explains local price changes | 3/3 — Exact mixture identity | Check incident and total shares → stop at the fixed-stage contrast | Alternative · deferred |

The difference in the two prices is the difference between the mean number of qualifying thirds per incident pair and per held pair, multiplied by half the common probability of drawing a specified old third. The identity holds on the recorded stages. How often either law reaches those stages remains an empirical question outside this sample.

**Corrections:** A one-stage count serialized zero as `false`. The referee reads it numerically. The original sealed prefix and its recovered copy have identical raw and accepted clocks.

**Goals:** G18 Comparing growth laws. G6 Growth of emergent information is secondary context.

**Assumptions:** No new independent assumptions were adopted.

**Scaffolds:** The two payer weightings, paired lower layers, seed register, and fixed reading and payment criteria are those of the frozen study.
