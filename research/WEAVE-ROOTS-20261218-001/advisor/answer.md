[advisor · models used: claude-opus-5-5 · refused edits: 0 · cost $5.66 · exit 0]
[A colleague's view to check, not a result: verify every claim about code or records, and every 'always', 'never' or 'none exists', before using it.]

# Advisor answer: WEAVE-ROOTS-20261218-001, before the freeze

Answered by Opus 5.5 at max effort, standing in for Fable 5.2. I read the brief, the 001A design, finding and analysis.py, `fine_accretion.cpp`, the archived `accretion.cpp`, `job.py` and grid.md, and searched `decisions.json` by pattern. Nothing was run. I added one standing fact and one consultation entry to `docs/ADVISOR_HIVEMIND.md`; both are `unverified`.

## Checked in the record

- **The selvage is one cycle, and each write moves L by exactly one.**
  - A fresh write turns the singly held pair (a,b) into a–new–b (`accretion.cpp` 127–135).
  - An old write needs a centre whose incident count is odd and at least 3. Its two singly held partners must not be co-knotted and must share no other partner (189–199). The centre's two pairs are replaced by p–q.
  - So L = 2n − knots − 2 (`job.py` 52), and the closes so far number n − L.
- **Your "frozen forever" claim holds.** Closed names take part in no write. Every new pair touches a selvage name or a new name. So, by hand, a ball with 2r below its clearance never changes, and its clearance never falls. The tests 4B(2r) ≤ n and 2r ≤ eccentricity also stay true once met (analysis.py 71–77).
- **The earlier grown pass at 3.748 was decided at the 2.4 edge.**
  - In `decisions.json` (primary, `two`), the discovery (1M, 16→32) grown medians are:

    | Weight | 3.740 | 3.742 | 3.744 | 3.746 | 3.748 | 3.750 | 3.752 | 3.754 | 3.756 | 3.758 | 3.760 |
    |---|---|---|---|---|---|---|---|---|---|---|---|
    | Median | 2.525 | 2.436 | 2.363 | 2.320 | 2.380 | 2.402 | 2.390 | 2.044 | 2.118 | 2.031 | 2.116 |

  - 3.750 failed by 0.002 (2.402).
  - At (4M, 16→32), 3.748 read 2.395 (finding.md 18), passing by 0.005.

## Q1. How the attribution can mislead

1. **E1 against the seed is not a contrast.** At r ≥ 32, E1's balls hold nearly the same names as the seed's ball, shifted by a few steps (E1's seed step counts are not checked; they are in `levels_`, 131–133). This can fail in two directions:
   - If the shift is tiny, "not separated" is automatic, and the rule outputs AGE whatever the cause.
   - If the shift has a consistent sign, 24 of 32 positive differences exclude zero, and the rule outputs ROOT on a mechanical offset.

   Either way, under the drafted rule AGE comes out at about 0.8 for mechanical reasons. Add an effect floor to every "separated", for example |median paired difference| ≥ 0.25.
2. **A grown pass does not show a two-fold growth.** grid.md 40–47, 9–16: at 16M every weight from 3.740 to 3.747 reads grown 2.22–2.43 at 32→64 and 64→128. Yet their heights grow at slopes of only 0.13–0.19.
   - So a weave that is far from two-fold at large scale already lies in the band, or on its upper edge.
   - A ONE BAND result would therefore be a band crossed on the way from a local value near 2.3 down to chain-like readings near 1. It would not be a G1 candidate. Require a plateau instead of a band.
3. **A hand collapse from grid.md (exploratory, `unverified`).** Take S̄ = N/H (the mean seed shell size at 16M) and x = 2r/S̄. The grown readings across 3.740–3.760 and weight 8 then fall roughly on one decreasing curve:

   | x | Grown readings |
   |---|---|
   | ≤ 0.055 | 2.22–2.43 |
   | 0.06–0.15 | 1.93–2.31 |
   | 0.15–0.32 | 1.45–1.97 |
   | 0.34–0.69 | 1.06–1.58 |
   | ≥ 7 | 1.01–1.04 |

   - At equal x, the larger window reads 0.1–0.3 lower, so the collapse is only rough.
   - At 3.748 and 16M the registered windows sit at x ≈ 0.05 and 0.11. As N grows, x falls and the readings drift up toward the 2.4 edge. The pass is not stable in size.
4. **Mixture across tapes.** At 3.748 the 16M selvage ranges from 671 to 11,849 (finding.md 30). Wide tapes reading about 2.3 and small-shell tapes reading about 1.4 can give a median in the band, even if no single tape is in the band at every cell. Report how many tapes are individually in the band.
5. **Median against mean.** Suppose the seed shells form a self-similar two-fold profile (the critical branching case in Q5).
   - Then each tape's seed doubling exponent has the same law at every radius, with mean exactly 2, since E log N(2r) − E log N(r) = log 4.
   - The law can be skewed, so the median can sit well below 2.
   - Report the mean per-tape exponent and the pooled ratio log2[Σₜ(Bₜ(2r)−s) / Σₜ(Bₜ(r)−s)] beside the median.
   - The seed's small-radius readings barely depend on the weight across the fine grid. The 32→64 medians average 1.58 over 3.740–3.749 and 1.36 over 3.750–3.760. So you can pool the stored per-tape seed curves (336 validation tapes) now and see the law's tail before the run.
6. **Selection by protection.** Within an epoch, the protected roots are the older ones with larger shells, and the protected subset changes with the radius. Report the number protected and their mean L at birth in each cell.
7. **Pairing across weights is only nominal.** 3.748 reduces to 937/250 while its neighbours keep /1000. So `below(total)` draws from a different range from the first write onward (119–126), and the histories split at once. Pair only within a weight.
8. **Two smaller points.**
   - "Nominate the youngest epoch that passes" should probably read "oldest", since the oldest passing epoch is the threshold.
   - E6 and E7 have no 1M cell, so the eight-cell grade is undefined for them.

**Better matched contrasts.**
- Matching on seed step count separates nothing if the selvage sits at nearly one step count, because one shell is then built at one time. It does separate if the selvage spans many step counts; check (c) in Q5 says which.
- Matching on L at birth separates age where L revisits a value:
  - Across tapes at one birth index (a 17-fold spread at 16M): regress the reading on log L at birth within each epoch.
  - At late returns of the selvage to small counts (one earlier tape had 61 selvage names at 4M): choose roots born after 1M names with L at birth below 128, by hash, pooled over the three weights.
  - If those roots read like the seed, the cause is the selvage size when the region was built. If they read near 2.3, something about the start matters.

## Q2. Which age variable

- **Primary: x = 2r / S̄_ball.** S̄_ball is the mean seed shell size over the step counts that the 2r-ball spans; for the seed it is B(2r)/(2r+1).
  - It applies to the seed and to grown roots alike.
  - "Root choice" then becomes the seed's residual from the curve fitted on the other roots.
- **Second: L at birth.** Use it if the shells are unclear because the selvage spans many step counts.
- **Birth index: only as a residual after x.** The law reads only the selvage's configuration, and a closed region never changes. So birth index can act only through the selvage when the region was built.
- **v/N: a selection covariate only.** It decides protection and nothing else.

## Q3. The 5-of-7 separation rule

It is not sensible as drafted.
- The seed's seven cells hold three numbers (16→32, 32→64, 64→128), each frozen once the clearance passes 2r.
- A grown root survives a fourfold size step with chance about 1/4.

Instead, count distinct (root, window) readings:
- Run one paired test per window, three in all.
- Use Bonferroni with n = 32: the 9th and 24th order statistics (coverage 0.993), which means at least 24 of 32 differences must be positive. Add the effect floor.
- Alternatively, make (16M, 64→128) primary and the other two windows secondary.

## Q4. Predictions I would freeze (held-out, 3.748 unless stated)

| # | Prediction | Odds |
|---|---|---|
| F1 | SEED_SET fails the registered grade | 0.95 |
| F2 | GROWN_HASH passes all eight cells (two sit within 0.02 of 2.4). Check first on all 32 earlier tapes at 3.748 how close each cell is to an edge. | 0.40 |
| F3 | Paired grown − seed at (16M, 64→128): median ≥ 0.3, interval above zero | 0.92 |
| F4 | At each fixed window, the grown median at 16M exceeds the one at 4M | 0.75 |
| F5 | Grown 256→512 at 16M below 5/3 | 0.85 |
| F5′ | Grown 128→256 at 16M below 5/3 (your P8) | 0.45 |
| F6 | Roots with x < 0.05 read a median ≥ 2.2 at 32→64 (the small-x value is not 2) | 0.8 |
| F7 | Within each window, adding birth index after x improves held-out median absolute error by less than 0.1 | 0.6 |
| F8 | The seed's residual from that curve is within ±0.25 | 0.5 |
| F9 | At 16M the seed's median at 512→1024 and at 1024→2048 exceeds its 64→128 value by ≥ 0.3 | 0.75 |
| F10 | The seed's mean per-tape exponent at 64→128 exceeds its median by ≥ 0.3 | 0.5 |
| F11 | Within a root, the drop α(32→64) − α(64→128) has Spearman correlation > 0.3 with 1/S̄_ball | 0.7 |
| F12 | 1/E[C/L ∣ L ≥ 1,000] lies in [3.747, 3.751] at each weight | 0.7 |
| F13 | Every contrast has the same direction at 3.747 and 3.749 | 0.7 |

Your P5 (epoch medians rise with epoch) I put at 0.8, and your P6 (reading rises with log L at birth) at 0.85. Both are expected from x alone.

## Q5. Cheap checks and known mechanisms

**Checks.** These are driver-only: they make no RNG call, and write_hash guards the growth.
- **(a) Drift against L.** Before each step, add C/L to log2(L) bins. The law's own drift is μ(L) = (1 − λρ)/(1 + λρ), with ρ = C/L.
  - The zero of μ at large L gives the critical weight.
  - The sign of μ at small L settles a fork:
    - μ near zero at small L means a self-similar profile, and the seed's low median is a skewed law (point 5).
    - μ below zero at small L means the start traps the selvage, and the low seed reading is a real chain-like stretch.
  - You can start now: `expected_old_sum` (line 125) in the stored archive gives the mean close chance in each window.
  - By hand: the 16M selvage falls by about 3,930 per 0.001 of weight from 3.740 to 3.747. The drift change alone predicts about 4,270. Extrapolating puts the zero near 3.749, so your three weights straddle it.
- **(b) Selvage record.** Store L every 1,024 writes, L at birth for every name, and the running minimum.
- **(c) Shells and selvage spread.** Store the full seed shell vector; line 32 currently writes only radii up to 16, the powers of two and the last radius. Also store the seed step counts of the selvage names (min, quartiles, max). A spread near L/2 would mean the shells are not simply "the selvage when built".
- **(d) Fill fraction per root.** Record the share of the root's own shell that lies inside its 2r-ball.
  - Your picture predicts the reading drops as this share approaches 1, which for a cycle-like shell happens at x ≈ 0.5.
  - The hand collapse puts the band's lower edge at x ≈ 0.15–0.3, near 2r ≈ 240 ≈ L/24 at 16M. Here L ≈ 5,700, the 16M median selvage at 3.748 (grid.md line 17).
  - If readings fall while the share is still well below 1, then taking in the whole shell is not the mechanism. "Half the selvage length" would then overstate the two-fold range by about ten times.
- **(e) Compute.** BFS for the added roots can stop at step count 2r_max + 1, because protection already implies the eccentricity exceeds 2r.

**Mechanisms.** All are recalled, not opened.
- **Lamperti's time change** (continuous-state branching = a walk run on the clock "population so far"). The selvage walk, run on the clock "names so far", gives the seed shells, provided a shell's size is about the selvage count when it was built (checks c and d). The three drift signs map to the three regimes:
  - Zero drift is critical branching: shells grow linearly in mean, and the seed's mean exponent is 2 at every radius.
  - Positive drift is supercritical, with exponential shells; the weight 1 and 2 controls are in this regime.
  - Negative drift gives bounded shells and chain-like readings, as at weight 8 (1.01–1.04).
- **The literature's causal triangulations** (uniform infinite causal triangulation; Durhuus–Jonsson–Wheater 2010). Each shell is a cycle, shell sizes follow critical branching conditioned to survive, and balls about the root grow like r².
  - With a small ratio of shell size to step count (about 0.18 here), a root sees two-fold readings up to about half its shell, then chain-like readings up to its own step count, then two-fold again.
  - So your chain-like stretch is expected, but only up to 2r ≈ h₀.
- **The literature's peeling of random planar maps does not match.** There the perimeter has heavy negative jumps, which give balls growing like r⁴. Here every write moves L by exactly one.
- **Lamperti's problem** (a walk with drift ≈ a/L) decides whether late small selvage counts keep recurring at the critical weight. Check (a) measures a.

## What a referee presses first

- The band is crossed by a crossover (point 2).
- Medians of skewed exponents (point 5).
- E1 shares its balls with the seed (point 1).

Nothing here bears on SAT, factoring or cryptography.
