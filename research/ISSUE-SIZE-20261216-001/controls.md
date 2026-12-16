# Three issue sizes on exactly the same observation

Start at four names. The missing table is a complete parity class, either even or odd. Record the **origins** of the two payers at each step. Use 0 for the initial four and j for the group issued at step j.

$$
 (0,0),\ (1,1),\ (1,2),\ (0,0),\ (4,4),\ (4,5).
$$

This is a payment record, with the two parents unordered. It leaves every original name spent at the fourth payment. Its probabilities include the possibility of every departure, including intervening activity anywhere. Within each origin all still living slots are exchangeable.

| New names | First five, either | All six, even | All six, odd | Last price, even | Last price, odd |
| --- | --- | --- | --- | --- | --- |
| 4 | 4/525 | 32/18375 | 0 | 8/35 | 0 |
| 6 | 3/23408 | 3/269192 | 3/269192 | 2/23 | 2/23 |
| 8 | 16/200475 | 256/37488825 | 256/37488825 | 16/187 | 16/187 |

Here the last price is conditional on the corresponding five. Identifying the first old pair reduces the whole probability by six in every case, since it determines the second old pair too. Fixing individual new slots further reduces it. The [receipt](facts.json) lists all three readings. At issue size four before the last choice there are fourteen eligible names. On even, each of the two trial names has five partners. Eight pairs of the specified origins can pay. On odd they are still alive with one and three partners respectively, but cannot pay together. Across the full roster there are 43 and 35 offers respectively. The draw uses the eligible first name uniformly, followed by a uniform legal partner, counting both orders. It is generally unequal across offers.

The [forward check](control.py) spends the two names by testing **all** old completions allowed by the addition for each possible new weight at each common surviving setting. It computes the menu independently from two-letter differences in the missing table. K1–K3 on the two entrances and the three finite additions passed the canonical check via the allowed words. The five finite inputs have nonempty missing and allowed sets, with no single-letter change staying in the missing set. No infinite-source assumption is involved.

One two-sided replay with the largest issues took 0.02 s. With its ten-letter canonical check the pilot took 5.53 s and 17,064 KiB. Budget at five such checks was about 28 s plus 0.06 s for three pairs of replays. The full check took 5.89 s and 16,988 KiB. From the repository root run `python3 -B research/ISSUE-SIZE-20261216-001/control.py`. The differences between the three rows involve different rates of population growth. The matched comparisons are within each row. A tie on one record never suffices for agreement on an unbounded observation.
