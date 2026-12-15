# Exact anonymous record prices

The independent replay matches every registered price. It replays the named histories from a single seed, then integrates over all competing payments after the observation cut.

| Control | Exact result |
| --- | --- |
| Eight-name rule missing weights \(0,2,6,8\), observed after spending \((1,2)\) | Stops before the second observed payment with \(30/66\). The second uses two outputs of the first with \(36/66\). Those histories stop before a third payment. |
| The two eight-name seeds, both continuing under the rule missing \(2,4,6\) | Both give \(15/66\) for two second payers from the first issue, and \(15/66\) for neither. The event that neither second payer comes from the first issue and both third payers come from the second costs \(5/44\) and \(5/176\). |
| Six-name rule missing \(2,4\), observed after \((1,2),(3,7),(4,5)\) | The second uses two outputs of the first with \(562/3087\) under uniform eligible first name and partner, and \(694/4335\) under uniform legal pair. |

The named short-lived history with a third payment after its stop is rejected. Moving probability between its two records while maintaining total mass one fails the known event-price check. Splitting one true permutation-symmetric group and reversing the resulting group order preserves the complete six-name distributions under both draws. The opposite four-name pure parity seeds have equal \(S,I\) and equal three-payment distributions under their respective laws. The four-name rule missing only weight two stops immediately under repetition. [Full exact distributions](controls.json)

## Calculation

Each surviving issue is stored by its size and its possible numbers of ones. Any permutation inside that issue preserves the past conjunction and its living projection. For every candidate payer type, the four old input settings are checked against the new rule at each possible fresh weight. The projected word is missing exactly if every input setting allowed by the new rule is missing on the old side at the common exterior. A candidate is offered exactly when this gives a nonempty missing relation. This handles rules with only one possible type of complete input pair and therefore also handles stops.

If type \(i,j\) has distinct groups, it stands for \(s_i s_j\) named pairs. If it uses one group twice, it stands for \(\binom{s_i}{2}\). Count partners for each individual name from these complete offers. Under the default draw a named pair costs \((1/k_i+1/k_j)/e\), where \(e\) counts eligible names and \(k_i,k_j\) count their partners. The calculation sums both orientations and retains every eligible group. The alternative rule divides by the complete number of legal named pairs at each draw.

Each record lists a sorted pair of origins per payment. Origin zero covers all names present when observation starts. Positive origin \(j\) means an output of recorded payment \(j\). The calculation never identifies an individual output within its issue, and a stop is appended only if the menu is empty before the horizon. Every menu distribution sums to one, including early stops. Nothing is conditioned on later survival.

## Replay interface

`price_records(arity, missing_weights, history=(), *, continuation=None, horizon=3, draw='name')` returns a dictionary from anonymous tapes to exact `Fraction` probabilities. `history` contains actual ordered pairs of living labels. Seed labels start at 1, and subsequent issue labels are globally consecutive. A specified `continuation=(arity, missing_weights)` starts at the observation cut. The supplied history always uses the seed law. `draw='pair'` selects the alternative pair-uniform control. [Replay implementation](price.py) · [Registered controls](controls.py)

~~~sh
timeout 30s prlimit --as=536870912 python3 -B research/SAME-LAW-ODDS-20261215-001/pricing/controls.py --pilot
timeout 30s prlimit --as=536870912 python3 -B research/SAME-LAW-ODDS-20261215-001/pricing/controls.py
~~~

The two-payment six-name pilot took 0.03 seconds including startup. The complete controls took 0.08 seconds at 15 MiB. These calculations are controls on the pricing method. They do not compare distinct openings of one fixed law at one common rank or extend the target census.
