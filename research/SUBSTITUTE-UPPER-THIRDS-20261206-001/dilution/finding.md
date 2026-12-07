# The lower's neighbourhood thins, the names it pins do not

**On the running upper almost every upper-born name is held by original pins at some complete original input, and about half are held at a single sampled one.** The share of held pairs that touch an original falls from 97% to under 30% on the 47-original lower. So a proof that credited joins stop must use more than pinning. These are computed measurements on five histories under the registered weighting, not frequencies or proofs. [Simulation](sim.py) · [Pinning check](pin.py)

**What was run.** The registered A461 upper starts on the two ready lowers with no upper knots: four seeds for 3,000 accepted births on the 47-original lower, one seed for 2,500 on the 139-original lower. Each raw draw picks a uniform distinct held pair, then a uniform present third with chance 9/10 or the next fresh name. The archived whole-stage gate decides every old offer, keeping the six mixed words of every written triple and all eight of every other triple, and the exact fresh test decides fresh offers. A refused offer leaves the stage unchanged, so the accepted chain is the A461 chain. [Archived generator and gate](../../../experiments/REUSE-GROWN-20261203-001/REUSE-GROWN-20261203-001-E001_free_births/growth.py)

| Lower | Seed | Raw draws | Accepted fresh / old | Final names n | Held pairs P | Pairs touching an original, start → end | Original–upper-born pairs grow like P to the power, from birth 500 / last 500 | Old offers accepted with 0 / 1 / 2 / 3 original names |
|---:|---:|---:|---:|---:|---:|---|---|---|
| 47 | 1 | 11,641 | 1,134 / 1,866 | 1,181 | 5,950 | 97% → 30.3% | 0.68 / 0.58 | 22% / 17% / 10% / 13% |
| 47 | 2 | 11,379 | 1,122 / 1,878 | 1,169 | 5,964 | 98% → 28.5% | 0.66 / 0.55 | 23% / 16% / 11% / 13% |
| 47 | 3 | 12,356 | 1,140 / 1,860 | 1,187 | 5,976 | 97% → 28.7% | 0.65 / 0.51 | 20% / 16% / 8% / 13% |
| 47 | 4 | 11,313 | 1,156 / 1,844 | 1,203 | 5,968 | 97% → 28.1% | 0.67 / 0.53 | 23% / 17% / 9% / 13% |
| 139 | 1 | 9,115 | 912 / 1,588 | 1,051 | 5,204 | 100% → 58.3% | 1.17 / 0.81 | 28% / 24% / 11% / 17% |

The powers fall over the window and do not yet show an asymptote; on 139 originals the pairs of one original and one upper-born name still grow faster than all held pairs. (An earlier draft fitted the originals' total pair count, which counts the nearly fixed pairs of two originals twice; the advisor caught it.) Old offers with original names are accepted less often than all-grown ones, so the gate does not make the originals hubs.

**Pinning.** At each checkpoint, 24 complete original inputs were drawn from allowed states of the whole stage with random-phase Glucose solutions. This sampler is not uniform over the complete originals, and the shares below are under it, and for each one every upper-born name was tested by SAT for a second value. A name is *held by original pins* at an input when every allowed state with that input gives it one value. This is what a paid parent's output and an earning original substitute need.

| Lower | Seed | Accepted births | Upper-born names | Held at one sampled input, mean (min–max) | Held at some input among 24 | Distinct inputs |
|---:|---:|---:|---:|---|---:|---:|
| 47 | 1 | 3,000 | 1,134 | 52% (31–69%) | 97.3% | 24 |
| 47 | 2 | 3,000 | 1,122 | 53% (40–66%) | 97.5% | 24 |
| 47 | 3 | 3,000 | 1,140 | 50% (37–63%) | 97.7% | 24 |
| 47 | 4 | 3,000 | 1,156 | 48% (23–63%) | 96.2% | 24 |
| 139 | 1 | 2,500 | 912 | 59% (50–65%) | 97.8% | 24 |

At 250, 500, 1,000 and 2,000 births the shares are the same within a few points: one input holds 52% to 63% on average and at most 75%, and some input among the 24 holds 96% to 100%. A first pass let Glucose repeat inputs, and at 1,000 births of seed 1 it drew one input 24 times; the independent referee caught this, and the sampler now blocks repeats and redraws. Held pairs touching an original or a held name make up at least 99.9% of all held pairs at every checkpoint. The referee recomputed these shares with two other samplers and found the same ranges. [Per-checkpoint pinning](run_47_s1_b3000_pins.json) · [Runs and offers](run_47_s1_b3000.json)

**What this decides.** If the names the lower pins stayed near the lower, the number of spellings that could close a credited join would grow more slowly than the width, and the first Borel–Cantelli lemma would make credited joins finite on one random upper. That route is closed. A credited join needs much more than pinned names: a prime missing word, individually necessary lower knots, and parent returns. Whether those finer conditions recur at a rate keeping pace with the width is not measured here. The first upper-born substitutes in the archived histories failed because they belonged to the paid parts. On a large running upper most pinned names lie outside any given pair of parts, so the archived 0 of 45 says nothing about them.

**An intuition, not evidence.** Names forced once the originals are fixed are the conditional *backbone* of the literature on random constraint satisfaction (Monasson, Zecchina, Kirkpatrick, Selman and Troyansky, Nature 400, 1999). There a positive fraction of frozen variables appears once a random formula is dense enough. Here the gate keeps every triple free, yet at about five held pairs per name half the upper is fixed once the originals are fixed. The cheapest test of the link is whether the held fraction at one input falls if the old-third chance is lowered so that fewer old knots are written per name.

**Cost.** Each 3,000-birth run took about 300 seconds and each pinning pass under two minutes, one core and a 4 GiB cap each. From the repository root: `prlimit --as=4294967296 -- .venv/bin/python -B research/SUBSTITUTE-UPPER-THIRDS-20261206-001/dilution/sim.py --lower 47 --seed 1 --births 3000 --every 100`, then `pin.py run_47_s1_b3000.json --samples 24` from the same folder.
