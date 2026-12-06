# Finite checks of the grown-only alternation

Four schedules completed four transfers from the shortened source. The first, with introduction partner 36 and closing partners 40 then 28, completed twenty transfers and enrolled all 69 comparison histories through compact birth 96. All 40 added physical writes use grown distinctions. There were 1,500 exact-payer and whole-stage checks on those writes across the live histories, with additional checks on every new private comparison. The construction specifies the writes in advance and made zero random draws. [Four-transfer screen](screen.json.gz) · [Twenty-transfer certificate](twenty.json.gz)

| Odd partner | Even partner | First four transfers |
| ---: | ---: | --- |
| 40 | 28 | Complete |
| 40 | 32 | Complete |
| 40 | 35 | Second close refused |
| 42 | 28 | Complete |
| 42 | 32 | Complete |
| 42 | 35 | Second close refused |

Both even-35 rules lose the required word `011` on the unwritten triple `(23,45,46)` at compact birth 60. With `23=0` and `45=46=1`, the preceding introduction `(36,45,46)` forces `36=0`. The proposed close `(35,45,46)` forces `35=0`. Actual birth 31 already wrote `(23,35,36)`, so those values cannot coexist. Complementation gives the second missing word `100`. The specified real payer `(45,46)` was held under every comparison's name map. [Exact gate and payer refusals](screen.json.gz)

For the twenty-transfer schedule, read `(28,32,35,v)` with `v` the new distinction. Odd transfers exclude `0001` and `1110`. Even transfers exclude `0000` and `1111`. Each reading has all sixteen words before its close and fourteen after. Each odd sign has 611 supporting original assignments with an intact sibling, and each even sign has 609. The actual sets of original assignments recur by parity. The last reading is `(28,32,35,64)`. [Exact signed sets and witnesses](twenty.json.gz)

On both signs and at every tested transfer, the same 609 original assignments return from omitting the compressed source close at 56, 96 return from omitting the actual source at 54, 240 return from the introducing comparison and 25 return from the designated lower omission. Every return requires its assigned earlier word. Every newly enrolled close later returns exactly the original set that supported its lost word before it closed. Every applicable fixed-original reversal covers all the original assignments in its respective restoration. This includes the matched reversal of the still-retained 28 and the two-holder reversal when an earlier measurement's holder has been replaced. Each successful local preparation chose pair `(0,9)` as its first available original sponsor. [Paid projections and set digests](twenty.json.gz)

Calibration reproduced U's exact shortened source and all nine initial paid histories in 2.15 seconds. The six short schedules took 8.03 seconds. The extended run took 44.4 seconds for the one specified schedule, after a conservative 110-second projection. The twenty-transfer entry point reproduces the complete signed receipts and paid projections of the four already sealed steps before accepting its longer result. These measurements cover the registered finite prefixes. [Source calibration](calibration.json) · [Extended summary and hashes](twenty_summary.json) · [Frozen scope](../../../proofs/GROWN-RECURSION-20261205-001V/GROWN-RECURSION-20261205-001V-P001_upper_alternation/plan.md)

These commands issued the original write-once receipts from the repository root.

```bash
finite=research/GROWN-RECURSION-20261205-001V/finite
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python -B "$finite/trace.py" calibration
.venv/bin/python -B "$finite/trace.py" short
.venv/bin/python -B "$finite/through_twenty.py"
```
