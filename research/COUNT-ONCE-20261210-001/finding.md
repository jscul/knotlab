# Counting each coherent structure once, stages whose knots all share one name are a minority from 7 names on; from 12 to 30 names the largest family has no common name, and its lead grows with the names

**The question.** The structure (every faithful stage) fixes what can hold together but not how often. The one weighting it supplies by itself is counting each stage once ([order-free study](../ORDER-FREE-20261210-001/decision.md), direction #1). Under that count, which shape do faithful stages take?

**The population.** Faithful stages on n names using every name, any number of knots, labelled, each counted once.

**The shape.**
- **τ** is the fewest names such that every knot holds one of them (the literature's transversal number).
- A **one-name stage** has τ = 1: all its knots hold one common name (the literature's star, named once).
- A **two-name stage** has τ = 2.

## Exact, to 8 names (confirmed by the referee's own census)

| Names | Faithful stages using every name | One-name (τ = 1) | Two-name (τ = 2) | τ ≥ 3 | Single-write |
|---:|---:|---:|---:|---:|---:|
| 4 | 11 | 91% | 9% | 0 | 11 |
| 5 | 195 | 100% | 0 | 0 | 195 |
| 6 | 7,453 | 62% | 38% | 0 | 7,438 |
| 7 | 558,897 | 34% | 65% | 0.5% | 556,272 |
| 8 | 88,625,019 | 17.0% | 72.0% | 10.9% | 87,926,069 |

At 8 names, 35 stages have τ = 4.

**Every one-name stage is faithful and single-write, and their count is exact** (proved by the referee). With the common name y at 0, a state is allowed when its other 0-names hold no knotted pair. That gives each knot its six words and every other three names all eight.
- They number n·g(n−1) − C(n, 2), where g(k) counts the sets of pairs on k names with no idle name (the literature's graphs). The C(n, 2) removes stages counted under two common names.
- By knots: N1(m) = n Σₖ (−1)ᵏ C(n−1, k) C(C(n−1−k, 2), m) − C(n, 2)[m = n − 2]. This was checked at every level at 4 to 8 names.

## Sampled, 12 to 30 names

**The ladder** ([ladder.py](ladder.py)) sizes the family its chain follows by the acceptance-ratio identity N(m+1)/N(m) = (N − m) a(m) / ((m+1) r(m+1)):
- a(m) is the share of unwritten triples that can be added to an even sample of stages with m knots; r(m) is the share of knots that can be removed.
- The base is exact, and the ladder counts single-write stages.
- The referee checked the identity exactly on whole enumerated levels: 12 names at 5 knots (32,501,700 stages), and 9 and 7 names.
- Validation against the census: 19.06 bits against 19.09 at 7 names, and 26.56 against 26.39 (single-write) at 8. At 8 names it switched to one-name stages at 11 knots and then ran up to 1.9 bits low. The exact one-name count beside each level flags such a switch.

| Names | The ladder's family, log2 (three seeds) | The referee's runs, better sampled | One-name stages, log2 (exact) | Lead, bits (records' median) |
|---:|---|---|---:|---:|
| 12 | 66.5, 66.8, 67.1 | 67.4, 67.5, 67.4; second estimator 67.3, 67.4 | 58.6 | 8.2 |
| 15 | 110.1, 109.0, 108.8 | 109.7 | 94.9 | 14.1 |
| 18 | 161.6, 160.9, 160.4 | 160.4, 161.3, 160.4 | 140.2 | 20.7 |
| 21 | 220.9, 220.0, 221.0 | – | 194.4 | 26.5 |
| 24 | 282.7, 282.7, 288.7 | 288.3, 287.1, 287.7 | 257.6 | 25.1 |
| 27 | 353.8, 370.3, 365.1 | about 369 | 329.8 | 35.3 |
| 30 | 449.2, 442.5, 442.4 | 455.7 | 410.9 | 31.6 |

**Every run beats the one-name count.** That holds for every one of the records' seeds and every one of the referee's runs, at every size: by at least 7.9 bits at 12 names and at least 24 at 24 to 30.
- **The lead grows with the names:** about 1.4 bits per name on the records' medians and about 2 on the referee's better-sampled runs (Spearman 0.93 over the seven sizes).
- **Precision.** Up to 21 names the estimates are good to about a bit. From 24 to 30 names they are lower estimates, good to about 10 bits.
  - The seeds part where few adds are possible and each level's chain changes few knots, so errors carry from level to level.
  - The first rung, where few knots are removable, carries up to 2 bits by itself. The referee gives its exact count by formula.
  - More sampling moved every estimate up, not down.

**A second, independent check at 12 names** (the referee's). A chain weighted to visit every knot count equally passes between families and is anchored only on the exact base. It gives:
- τ ≥ 3: 2^67.3 to 2^67.4;
- two-name: 2^60.1 to 2^60.2;
- one-name: 2^58.1 to 2^58.8 (exact 2^58.6).

So at 12 names one-name stages rank third. The ladder's family matches the τ ≥ 3 part of each level within a quarter of a bit.

**Two-name stages, counted directly** (the referee's ladder confined to stages whose knots each hold name 0 or name 1, validated at 8 names within 0.07 bits). All two-name stages number at most 2^60.6 at 12 names and 2^135.7 at 18. That is 7 and 25 bits below the family. At 12 names they outnumber one-name stages; at 18 the bound is below them.

**The largest family has no common name.**
- No two names meet every knot. At 12 names 52% of samples have τ = 3; from 15 names, τ ≥ 4 in 96% of samples; from 21, in all.
- Its busiest name holds a falling share of the knots: 0.41 at 12 names, 0.18 at 30.
- It has about 0.13 n² knots, so each name is in about 0.4 n of them.
- **The global sampler agrees** (30 names, the second half of 400,000 steps from a sparse start): mean 131.6 knots, busiest share 0.16, τ ≥ 4 throughout.

**One-name stages are not a closed trap.** Started among them, the chain leaves within thousands of steps at 12 and 15 names (the referee, four seeds each). At 18 names, two of three seeds left within 341,000 steps. The thread's runs at 16 and 20 names did not leave within 150,000 steps: a statement about run length.

## What this says

- **One-name stages are the most common shape only at 4 to 6 names.** They are 34% at 7 names, 17% at 8, third behind two-name stages at 12, and outnumbered by 2⁸ to 2³⁵ (records' medians) from 12 to 30 names.
- **Counted once, the structure favours stages with no common name.** Their knots spread more evenly over the names as the names grow. Two-name stages, the most common shape at 7 and 8 names, fall behind too.
- **An observation, weaker than first drafted.** log2 of the largest family sits a little above C(n, 2), the log2 of the number of sets of pairs on all n names. The excess grows from about 1 bit at 12 names to about 21 at 30 on the referee's runs. One-name stages count exactly like sets of pairs on the other n − 1 names, so the leading terms of the two counts differ by n − 1 bits.

## Nonclaims

- **Size.** Up to 30 names. The stand-in advisor conjectured the reverse at large sizes, by analogy with a theorem on intersecting families (Balogh, Das, Delcourt, Liu and Sharifzadeh, 2015, cited from memory). Faithful stages need not be intersecting, and the winning family has no common name. Nothing here decides sizes far beyond 30; if the trend continued, the one-name share would tend to 0.
- **What was not counted above 8 names.**
  - Stages holding a self-implying set: 0.2%, 0.47% and 0.79% at 6, 7 and 8 names.
  - Families the ladder's chain never enters.

  Both have τ ≥ 2, so they can only add to the side with no common name.
- **Labelled stages.** Counting up to renaming changes nothing here for families with almost no symmetry.
- **A weighting is still a choice.** Counting each stage once is the weighting the structure supplies by itself, but it is one weighting.

Exact and computed; refereed (confirmed with fixes, which are made here). [Instrument](instrument.md) · [Analysis](analysis.json) · [Census](out/) · [Ladders](runs/files/) · [Referee](referee-R1/report.md)
