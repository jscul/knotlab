# At twenty-three knots, at most 1/51,840 of the seed mass can grow forever

From ABC, under the earlier 461-view law with the added singly held (3,3) payment, exactly **1/51,840** of the uniform physical-payment probability still has a legal move at twenty-three knots. Exactly **1/2,160** of the probability that was live at fifteen remains live at twenty-three. Ten live classes remain. Both fractions are upper bounds on endless growth under their respective starting conditions. [Frozen instrument](../ROUGH-WEAVE-20261206-001/instrument.md#b-the-remaining-flat-probability) · [Exact probability receipt](census.json.gz)

| Written knots | Incoming from ABC | Newly stopped from ABC | Still live from ABC | Still live given arrival at this size | Still live given live at 15 | Live classes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 1/24 | 1/36 | 1/72 | 1/3 | 1/3 | 3 |
| 17 | 1/72 | 1/108 | 1/216 | 1/3 | 1/9 | 2 |
| 18 | 1/216 | 1/432 | 1/432 | 1/2 | 1/18 | 2 |
| 19 | 1/432 | 1/648 | 1/1,296 | 1/3 | 1/54 | 2 |
| 20 | 1/1,296 | 0 | 1/1,296 | 1 | 1/54 | 7 |
| 21 | 1/1,296 | 0 | 1/1,296 | 1 | 1/54 | 9 |
| 22 | 1/1,296 | 7/10,368 | 1/10,368 | 1/8 | 1/432 | 10 |
| 23 | 1/10,368 | 1/12,960 | 1/51,840 | 1/5 | 1/2,160 | 10 |

The replay matches every published row up through fifteen. Each of the three live classes at fifteen receives seed mass 1/72. Their legal payment counts are three, one and one. The two single-payment classes both write into the same stopped class at sixteen. All ten live classes at twenty-three descend from the three-payment class. [Published early rows](../RANDOM-ORDER-WEAVE-20261206-001/early_stops.json) · [Mass split by source](reconciliation.json)

The ledger gives one probability slot to each unordered physical paying pair and its prescribed old or fresh third. For example, one sixteen-knot class has four slots for three written outcomes. Pairs (4,8) and (4,14) both write (4,8,14) using an old third. Together they send half that class's incoming mass to the same child. The two exact readers agree on the complete physical menu of every reached class. Their independent incidence classifications agree on every transition. The arithmetic replay reconstructs all 125 transitions between sizes, all 76 first paid predecessors, and every layer's incoming, stopped and live mass. The run classified 77 rosters and checked 1,012 candidate payers through the last menu. It took 1.43 seconds and used about 200 MiB. [Literal menus and transitions](literal_payments.jsonl.gz) · [Independent arithmetic replay](reconciliation.json)

No probability stops at twenty or twenty-one. The changes at twenty-two and twenty-three give no bound on how often comparable losses will recur beyond the measured range. A bound that forces eventual arrest would have to apply again to every future live class reached under it.

To replay without replacing the issued counts, run from the repository root:

```sh
.venv/bin/python -B research/ROUGH-WEAVE-20261206-001B/census.py --out /tmp/rough-weave-survival.json.gz --ledger /tmp/rough-weave-payments.jsonl.gz
.venv/bin/python -B research/ROUGH-WEAVE-20261206-001B/reconcile.py --census /tmp/rough-weave-survival.json.gz --out /tmp/rough-weave-arithmetic.json
```

| Scope | Verdict | Why |
| --- | --- | --- |
| Eight further sizes under the earlier law | **Status:** Successful | Exact mass is carried through twenty-three. |
| Endless growth of the earlier law | Unresolved | Survival is bounded above by 1/51,840 from ABC. |
| Broader exploration — random growth laws | Known alternatives | The separate rule has a different physical menu. |
| G1 Space from a law | Obstruction sharpened | The earlier law leaves very little probability alive by twenty-three. |

**Next step:** Research directions — No next action selected

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- |
| 1 | Prove a recurring chance of a stop | 3/3 — decisive | 1/3 — open | Find a common finite-window bound on every future live class → prove it or exhibit a counterexample | Alternative · deferred |
| 2 | Read the stops as absorbing states | 1/3 — explanatory | 3/3 — explicit | Follow the two single-payment classes to their shared stop → account for the first 2/3 loss | Alternative · deferred |

**STOP.** The eight registered sizes are complete. The chance of endless growth is still unresolved. In the language of Markov chains, the two single-payment classes enter the same absorbing state. Counting both incoming histories explains the loss without making assumptions about the future.

**Corrections:** None.

**Goals:** G1 Space from a law.

**Assumptions:** The earlier enlarged law, and equal probability per legal physical payment at each write.

**Scaffolds:** Uniform draw weights and a finite reading through twenty-three written knots.
