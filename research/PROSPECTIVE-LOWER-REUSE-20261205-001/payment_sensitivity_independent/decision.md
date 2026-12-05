# Independent replay of the retrospective payment repair

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — replay the repaired paid histories | **Status:** Successful | The first source repair passed and all three paid arms reached birth 62. |
| Local direction — payment after the starting omission | Obstruction removed in this history | The added rule `(11,22,30)` supplied the missing pair at birth 24. |
| Broader exploration — transfer to other starts | Unresolved | The history and added rules were chosen retrospectively. |
| Long-term goal — G18 Comparing growth laws | Capability gained | Extending every prior state can still change what a later birth can pay for. |

The source replay independently found `(11,22)` as the only pair originally held by `(0,11,22)` that its omission removes. At birth 1 the first eligible companion was `1`. The two additions, `(1,11,30)` and `(11,22,30)`, were funded in all three original paid arms and passed every required triple-word check. Giving distinction `30` the value opposite `11` works on all eight local assignments. All 46 source-table state witnesses extend without changing any previous value. The independent source rosters matched the sealed repair receipt exactly. [Plan](../payment_sensitivity_plan.md) · [Independent receipt](receipt.json.gz)

The repaired comparison retained all 61 saved births through birth 62. At birth 24, `(11,22,26)` can use `(11,22)` in the arm that omits the starting knot because the new rule `(11,22,30)` supplies that pair. At birth 62, `(5,9,35)` uses the original drawn pair `(5,35)`, the sole common payer. In the three paid arms it is `(5,39)`, held by `(5,12,39)`. [Chronological funding and exact gates](receipt.json.gz)

| History at birth 62 | Target words before | Target words after | After reinstating the earlier exclusion |
| --- | ---: | ---: | ---: |
| Intact | 16 | 14 | 14 |
| Omit only the forming birth | 16 | 16 | 14 |
| Omit only the starting knot | 16 | 16 | 14 |

The real and paid tables agreed on every word in all comparisons. The missing words were `0100` and `1011` on `(0,8,9,35)`. Both single omissions restored both words. The earlier four-name relation excluded those restorations again. All four complete saved real states extended in the corresponding private cut with every physical value fixed, and none extended in the intact paid arm even with all private names free. Exact enumeration separately recovered identical original-input support sets in the real and paid contexts, with all 68 inputs for each sign surviving at the opposite holder value. The native canonical check passed. [Full-state and input-set checks](receipt.json.gz)

This replay took 3.20 seconds and peaked at 35,732 KiB. It uses the saved trajectory and the additional source-only repair. The registered eight-history result used the original comparison.

```bash
.venv/bin/python -B research/PROSPECTIVE-LOWER-REUSE-20261205-001/payment_sensitivity_independent/replay.py \
  --source-seal a589e303cb16681f7fd63454c840baf67e0a4073 \
  --source-receipt research/PROSPECTIVE-LOWER-REUSE-20261205-001/payment_sensitivity/source.json
```

**Next step:** Research directions — No further action selected for this retrospective replay.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Test when a missing pair can be supplied while preserving all states | 2/3 | 2/3 | For a separately fixed roster derive the new required triple-word tests from the two added rules → stop at a checked general criterion or a counterexample | Alternative · deferred |

The intuition is to forget the new distinction first. For every value assignment of the three earlier distinctions, setting `30` opposite `11` satisfies both new rules. Both rules still enter the growth rule's list of pair donors. This exact identity explains how the same earlier state relation can permit a different later payment. [Local extension and withheld-pair calculation](receipt.json.gz)

**Corrections:** None. The registered payment failure was reproduced under its original comparison.

**Goals:** G18 gains a separately verified retrospective repair of the payment at birth 24.

**Assumptions:** The fixed history, input and randomized-growth scopes remain those in the primary record. The repair replay uses the source ranking fixed in the separate plan.

**Scaffolds:** The case, two extra rules, one fresh distinction, companion order and three original paid arms were supplied.
