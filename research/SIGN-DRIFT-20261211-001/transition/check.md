# Certified propagation of the frozen clamped phase

**Ordinary C did not show increasing positive target-minus-shuffle drift across 5, 50 and 200 attempts.** This holds for the nearest-law and untaught-feasibility scores, their two matched centerings, and both one and two clamps. The raw nearest-law score can briefly favor the parity target. It also shows a growing next-sign contrast after state-only preparation, when no sign has yet changed. The matched centerings remove that growth under the frozen criterion. [Exact receipts and intervals](results.json)

## Endpoint and next-sign comparisons

Every entry is the average for parity teaching minus the average for all 70 balanced answer tables, including parity. The next-sign column is conditional on choosing the sign branch and includes its rejections and stays. In the two-example arm each displayed length applies to **each** clamp. All six ordered input differences other than equality and complementation, and all four pairs of relative answer errors at each difference, are included.

| Preparation and observable | Clamps | 5 attempts | 50 attempts | 200 attempts |
| --- | ---: | ---: | ---: | ---: |
| C, endpoint nearest-law score | 1 | +0.0178950 | −0.183663 | −0.171621 |
| C, endpoint nearest-law score | 2 | +0.0247868 | −0.178148 | −0.151955 |
| C, next sign, nearest-law score | 1 | +0.00534810 | −0.00361371 | +0.000797083 |
| C, next sign, nearest-law score | 2 | +0.00797875 | −0.00405329 | +0.000566400 |
| State-only, next sign, nearest-law score | 1 | +0.0205280 | +0.0546574 | +0.0547858 |
| State-only, next sign, nearest-law score | 2 | +0.0163082 | +0.0481637 | +0.0481964 |
| C, endpoint untaught feasibility | 1 | −0.0583042 | −0.286314 | −0.302823 |
| C, endpoint untaught feasibility | 2 | −0.0836858 | −0.322823 | −0.312041 |

At length zero the physical law is unchanged by forcing and has zero mean score under the starting measure. State-only motion preserves the law distribution, so every unconditional endpoint score and net change in that arm is exactly zero. It can change the next eligible sign sites and their acceptance chances. Two-clamp C had positive endpoint residuals after matching completion counts at lengths 50 and 200. Both decreased from 50 to 200. Its count-centered nearest-law contrast on the next sign attempt at 200 was about 3.56e−10, above its certified error bound of 6.26e−11. The wider feasibility matching gives other short positive contrasts. None meet the three-length growth rule.

The nearest-set improvement does not persist when the comparator is a fixed counting law paired with its output-flipped opposite. I used all 16 distinct target presentations modulo free-name changes and row inversions, keeping the target presentation fixed while averaging over input labels. All 16 next-sign contrasts favor the paired opposite under that score, for C and state-only, at every displayed one- and two-clamp length. The individual scores coincide at the recorded precision after averaging. For example, after five attempts of C the one-clamp nearest-set contrast is +0.00534810, while each fixed-pair contrast is −0.0115959. [Individual cases and all centered values](results.json)

## What the controls separate

For nearest-set and untaught-feasibility scores, including the centered versions, a shuffle with $w$ wrong answers gives $1-w/4$ times the correct-teaching mean, even with two examples averaged over starting inputs. The balanced multiplicities for $w=0,2,4,6,8$ are 1,16,36,16,1. This identity does not follow for a fixed target presentation. The fixed-pair results above use the full average over inputs for the target and the average over all balanced shuffles. [Symmetry and its limit](../symmetry.md)

Pure filtering creates a growing contrast even with the untaught-input score. On the 512 oriented rest-law presentations, multiply the unit weight by $1+\eta$ whenever the correct answer is feasible at the taught input. With $\eta=1,2,3$, raw nearest-law means are (83/825,83/569,249/1451). Raw untaught-feasibility means are (56/2475,56/1707,56/1451). Reweighting only presentations with the correct answer exclusively feasible also increases both means. Both filters are constant within the matched completion-count and feasibility groups, so all four centered means are exactly zero at every strength. These weights are a control on the observation mechanism with no transition of the learner.

Both centerings permit variation on the full finite carrier. For one example, 318 oriented laws have nonzero count-centered distance and 374 have nonzero count-centered feasibility. Under feasibility matching these counts are 1,034 and 1,514. For two examples the count-centered distance is nonzero on 48 oriented laws at each input difference. The apparent zero for that score on the state-only arm is exact and has a narrower cause. I tested all 8,192 literal states from rest-law classes, under the two final output values at each input difference, and every admissible sign successor of those states. For every two-example difference the count-centered distance vanishes on that whole support, both before and after the sign probe. This covers every state-only trajectory because it stays in the starting law class. Some other centered scores also lose endpoint variation on that support. The full per-difference certificate is in the result.

## Reproduction and error bound

Each row's two canonical literal bits are its second and third literals XOR the first. The grade and eligible sign sites depend only on these bits. The one-clamp kernel holds names 0,1,4,5. A change of clamp permutes the same 65,536 states. The ordinary matrix has 454,044 stored terms. The exact floor, grade-two and grade-four state counts are 881, 5,304 and 13,788. About 0.251 of the initial probability is above that envelope after forcing. It remains in the calculation. The target and opposite rest sets each contain 256 literal patterns. Distances are shortest numbers of the unrestricted one-sign changes to those sets.

A 31-term alternating bound for each of exp(−1) and exp(−2) fixes every proposal's 62-bit downward rounding exactly. Put the unused mass on the stay. A row then differs in L1 by at most $56/2^{62}$. Multiplication accumulates each destination in a 128-bit integer before flooring once. Since the rounded matrix preserves total mass, the observed deficit accounts for the initial rounding loss and all later vector rounding. Add at most $56/2^{62}$ per matrix step. For moments multiply the bound by the corresponding score range and for a contrast add the two bounds. Signs and the growth test use rational comparisons before formatting decimals. The largest target-minus-shuffle next-sign error bound was $6.26\times10^{-11}$.

The independent physical replay checked all three transition rows at seven chosen literal states, with exact dyadic agreement. Its ten overlapping population checkpoints agreed within 1.161e−15, including the two distinct clamp changes. It independently matched the original exclusive-feasibility filter and the two tested full-carrier centering censuses. [Independent comparison](../controls/comparison.json)

```sh
cd research/SIGN-DRIFT-20261211-001/transition
prlimit --as=1073741824 -- c++ -O3 -std=c++20 -Wall -Wextra check.cpp -o .check
/usr/bin/time -f 'pilot %e s, peak %M KiB' prlimit --as=1073741824 -- \
  ./.check --pilot > .pilot.jsonl
/usr/bin/time -f 'full %e s, peak %M KiB' prlimit --as=1073741824 -- \
  ./.check > .full.jsonl
prlimit --as=1073741824 -- python3 -B summarize.py .full.jsonl --output results.json
```

The pilot took 0.09 s and the full transition 2.29 s with a 35,580 KiB peak. The summary took 0.85 s. All 208 frozen case rows were completed. The population is the chosen rest-law weighting on one eight-row carrier. The result concerns physical sign drift within the supplied held examples. It leaves the cost of finding a target, longer sequences of examples, and other learners open.
