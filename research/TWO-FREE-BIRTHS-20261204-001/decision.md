# Can a second free birth complete the reading after a legal first repair?

At the saved 600-birth continuation, none of the 35,714,838 ordered sequences in the frozen population legally determined distinction 92 from the earlier distinctions. Its first 124 choices were precisely the legal single births that settled one specified older input word. For each first choice the second offer ranged over its whole updated menu, including every pair newly made available. The two registered offer weightings admit the same choices. [Design](preregistration.md) · [Counts and branch files](../../artifacts/TWO-FREE-BIRTHS-20261204-001/TWO-FREE-BIRTHS-20261204-001-E001_conditioned_pairs/census.json)

| Scope | Verdict | Why |
| --- | --- | --- |
| Complete the second reading on the conditioned branches | Obstructed | Zero legal determinations after all 124 first repairs |
| Resolve the chosen input without sacrificing older words | Unresolved beyond the 124 first choices | Other first births can change what a second offer does |
| G18 Comparing growth laws | Obstruction learned | All four distinct determining triples were already permanently illegal |
| G1 Space from a law | Capability gained in the companion study | Lower dependence can extend beyond immediate contact |

Distinction 92 was first introduced when birth 200 used an earlier freely formed reading. The question here was whether the values of the 92 distinctions present beforehand could determine its value at a later stage. Two complete allowed states with the same older inputs and opposite outputs refute determination. The law also requires that, on every retained triple, every mixed word remains possible. A legal determination would have triggered the registered later-use, single-deletion and fresh-pair controls. None reached that stage. An older successful determination with both gates passing was recovered as a positive control. [Independent census](independent/receipt.json) · [Comparison against the producer's certificates](independent/comparison.json) · [Companion spacing study](../READING-AND-SPACING-20261204-001/decision.md)

## What the two births did

| Outcome | Count |
| --- | ---: |
| Ordered sequences with an old third at the second offer | 35,563,189 |
| Ordered sequences with a fresh third at the second offer | 151,649 |
| Second offers newly available because of the first, counted by branch | 56,530 |
| Ordered sequences that still permit opposite outputs at the same older input | 35,714,564 |
| Ordered sequences that determine the output before applying the full gate | 274 |
| Ordered sequences that legally determine the output | 0 |

Each of 111 first offers left two old triples that determined the output before the gate. Each of the other 13 left those same two and added two more. The two inherited triples accounted for 248 appearances and the two new ones for 26. All four were already offerable on the original 600-birth stage. Adding any one of them to that stage eliminates at least the following required word on a triple drawn entirely from the earlier inputs.

| Determining triple | Older triple | Missing mixed word |
| --- | --- | --- |
| (8,53,92) | (0,61,69) | 011 |
| (37,84,92) | (0,17,32) | 011 |
| (19,37,92) | (0,4,27) | 011 |
| (19,84,92) | (0,17,32) | 011 |

The last two left 92 ambiguous at the original stage and became determining only after the specified first births. They were already illegal there. Later constraints can only remove states on old distinctions. Even a later knot written directly on the old triple would still require all six mixed words. This proves permanent refusal of these four particular births in every extension of this endpoint under the registered gate. It leaves the rest of the two-birth population and greater depths open. The separate check found a lost word entirely on earlier names in every one of the 26 additional appearances. [Earlier mixed-word checks](../../artifacts/TWO-FREE-BIRTHS-20261204-001/TWO-FREE-BIRTHS-20261204-001-E001_conditioned_pairs/earlier_word_checks.json) · [Original two refusals](../READING-AND-SPACING-20261204-001/decision.md)

## Why the two new triples appeared together

For a fixed earlier input word at which both values of 92 are possible, consider a not-all-equal offer on older names *a* and *b* and on 92. When *a* and *b* agree on the word, the offer retains exactly the opposite value of 92. When they disagree, the offer leaves both values possible. Thus this offer settles all surviving ambiguity exactly when the two older names agree on every ambiguous earlier word. Some previously unambiguous words can disappear altogether, which the whole-stage gate tests separately.

Names 37 and 84 always agreed on the still-ambiguous words. After exactly 13 of the 124 first offers, name 19 also agreed with them on all those words. The two additional determining triples therefore appeared in exactly the same branches. This explanation was examined after seeing the outcome. All four tested pairs were checked against both possible disagreement orientations at the original and all 124 later stages. The census independently covers offers of every other form. The comparison of two states with identical inputs is the literature's functional-dependency test. Growth and the persistent refusal under this gate supply the particular result here. [Explanation and affected branches](explanation.json) · [Fagin on functional dependencies](https://research.ibm.com/publications/horn-clauses-and-database-dependencies)

## Independent check and reproduction

The separate implementation rebuilt and matched 248 old and fresh offer menus, verified 2,281 uses of full disagreement-state certificates across branches, and replayed all 274 refusals. Both implementations found 35,714,838 supported ordered possibilities, including all 56,530 whose second offer became possible only after the first. All 124 production branches returned successfully.

From the repository root, the following commands reproduce the independent enumeration, compare it against the saved per-branch evidence, and check the explanation. The runner's settings and case receipts are in the artifact family.

```bash
study=research/TWO-FREE-BIRTHS-20261204-001
.venv/bin/python -B "$study/independent/replay.py" --verify
.venv/bin/python -B "$study/independent/compare.py"
.venv/bin/python -B "$study/explain.py"
```

**Next step:** Continue — selected: #1.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test indispensable support at bond distance four on an independent grown start | 3/3 — Barrier | 2/3 — Testable | Measure one new controlled binding → exact distance four or exhaustion of its indispensable knots | Selected · awaiting go-ahead |
| 2 | Look for two births that resolve an input jointly | 2/3 — Substantial | 2/3 — Testable | Check complementary removals of states on a fixed input → one legal joint resolution or exhaustion of a specified set of offers | Alternative · deferred |

**STOP** on this endpoint's conditioned search. A new independent start would test whether the finite spacing result extends, using the companion study's deletion and fresh-pair controls. Joint resolution would reopen the search for a second reading if two first and second offers could jointly dispose of an ambiguity that each leaves on its own. The two-state test identifies this prospect. The fixed input here may fail to distinguish other inputs, and a legal joint resolution on one input would still need global verification.

**Corrections:** No earlier reported claim changed.

**Goals:** G18 gains a complete conditional two-birth obstruction. The companion study supplies the G1 separation result. B342 records the distance-four test on an independently grown starting layer, beyond the three histories specified here.

**Assumptions:** A362 fixes the endpoint and A363 fixes the 124 first choices. The census supplies no frequency for other choices.

**Scaffolds:** The earlier input and first reading were selected from the archive. The whole second offer menu, including fresh thirds, was considered at each branch.

**Basket:** The further-reaching first meetings and changes that end a link remain separate questions. The conditioned two-birth study takes the companion study's first direction.
