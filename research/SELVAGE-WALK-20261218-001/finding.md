# The selvage walk sets most of the rough weave's height near closing weight 3.748; its short-selvage push is far below what growth would need (frozen verdict: not the selvage length alone)

## Question

WEAVE-ROOTS-20261218-001 found that near closing weight 3.748, step-ball readings follow radius against the local shell
size, and that the grown roots' quadratic band is crossed on the way down. The advisor's reading
(`research/MENU-TREE-20261218-001/advisor_close_answer.md`, A.2) is that the selvage walk causes both:
- each write changes the selvage length L by exactly one;
- the drift on short selvages is about 0.005/L, far below the 0.5/L that Lamperti's test needs for the walk to leave short
  selvages;
- if shells are laid in proportion to L, height grows like Σ dn/L.

This study tests that reading on the stored histories. It adds 16 new tapes above the zero-drift weight and a simulated
walk whose drift depends on L alone.

## Design (frozen before any study reading)

- **Preregistration and freeze.** See [preregistration](preregistration.md). The freeze is at 2026-12-18 05:12:27 UTC,
  with input and code hashes in [frozen.json](frozen.json).
- **Advisor.** One consultation before the freeze ([question](advisor/question.md) · [answer](advisor/answer.md)). It
  changed the design materially; the changes are listed in the preregistration's last table. Its main points:
  - the first trajectory entry is the seed knot's 3, so height is compared on increments;
  - the compensator drift includes the push at the floor, so the long-selvage drift b is read from the 4M→16M bins;
  - the zero of the drift is near 3.749, so the weight "at" the zero is chosen by smallest |b̂|, not fixed at 3.748;
  - equal band shares hold in every regime, so height is counted from the shells themselves (γ̂);
  - a synthetic seed from a walk with a drift that depends on L alone decides F9.
- **Data.**

  | Set | Histories | Weights | Status |
  | --- | --- | --- | --- |
  | WEAVE-ROOTS held-out (`../WEAVE-ROOTS-20261218-001/raw/heldout/`) | 48 per weight | 3.747, 3.748, 3.749 | Scored |
  | WEAVE-ROOTS discovery | 16 per weight | 3.747, 3.748, 3.749 | Replication only |
  | New arm, grown after the freeze (`raw/above/`, [manifest](raw/above_manifest.json)) | 16 | 3.754 | Scored |

- **The new arm.** It used the WEAVE-ROOTS driver and the archived kernel unchanged. Seeds come from
  `SELVAGE-WALK-20261218-001|accretion|tape_XX`. It ran 05:12:30–05:13:47 UTC: 16 of 16 cases, at most 17.5 s and 2.5 GiB
  each, with no errors.
- **The walk with a drift that depends on L alone** ([code/lwalk.cpp](code/lwalk.cpp)):
  - each write is ±1, with chance (1 + μ̄_k)/2 of a birth;
  - μ̄_k is the pooled held-out drift for ⌊log₂ L⌋ = k;
  - the floor is at 4;
  - each birth gets the step count 1 + ⌊c·Σ 1/L⌋;
  - 192 synthetic histories per weight (64 at 3.754), plus a variant with the floor at 8;
  - for calibration, 20 replicates from each observed history's L(4M).

  It ran in 85 s.
- **Code.** Analysis: [code/analysis.py](code/analysis.py) (`observe`, `simulate`, `score`). Outputs:
  [results/observed.json](results/observed.json), [results/synthetic.json](results/synthetic.json) and
  [results/results.json](results/results.json) (the frozen scores).
- **Deviations from the frozen procedure:** none. Two exploratory scripts were written after the scores and are labelled
  below: [code/posthoc.py](code/posthoc.py) and [code/posthoc_late_table.py](code/posthoc_late_table.py).

## Results (held-out; file `results/observed.json` unless stated)

### 1. Height grows like Σ dn/L, with one constant at every weight (I-1: held)

Each row reads the increment from 4M to 16M names across histories. c = Δh/ΔT, where ΔT = Σ 4,096/L over the stored
trajectory.

| λ | Spearman(Δh, ΔT) | Slope of ln Δh on ln ΔT | Median c [IQR] | IQR ln c / IQR ln Δh | c(1M→4M)/c(4M→16M) |
| ---: | ---: | ---: | --- | --- | ---: |
| 3.747 | 1.000 | 1.020 | 0.591 [0.587, 0.596] | 0.015 / 1.49 | 1.005 |
| 3.748 | 0.998 | 1.008 | 0.592 [0.584, 0.606] | 0.036 / 1.89 | 1.003 |
| 3.749 | 0.997 | 1.016 | 0.604 [0.587, 0.631] | 0.072 / 1.32 | 1.014 |
| 3.754 (new) | 0.991 | 0.952 | 0.625 [0.603, 0.653] | 0.081 / 0.51 | 1.019 |

- The same holds over 250k→1M and 1M→4M: Spearman 0.98–1.00, slopes 1.01–1.03, c 0.59–0.61.
- The discovery tapes agree: c 0.59–0.62, Spearman ≥ 0.93.
- Heights differ by a factor of about four across histories (IQR of ln Δh up to 1.9). The clock Σ dn/L accounts for that
  spread to within 1–7% (IQR of ln c).
- c does not depend on the final selvage: |Spearman(c, L(16M))| ≤ 0.27 in every interval.
- **In words:** on average each birth moves the farthest step count of the weave about 0.59/L further from the seed.

### 2. Each frozen shell holds L/c names, L being the selvage length when it was laid (I-2: held)

Height was counted from the shells themselves. Each frozen seed shell was placed at the block where its names were born,
by the midpoint of its cumulative name count.

| λ | γ̂ (H_k/T_k ∝ L^{1−γ}) [95%] | H_k/T_k for bands 2⁹ to 2¹³ | Cumulative names / birth index, at roots |
| ---: | --- | --- | --- |
| 3.747 | 1.006 [1.003, 1.009] | 0.592, 0.589, 0.587, 0.587, 0.591 | 1.0002 [IQR 0.996, 1.006] |
| 3.748 | 1.014 [1.008, 1.017] | 0.593, 0.589, 0.587, 0.587, 0.588 | 1.0001 |
| 3.749 | 1.012 [1.010, 1.014] | 0.595, 0.590, 0.588, 0.589, 0.593 | 1.0003 |
| 3.754 (new) | 1.025 [1.020, 1.033] | 0.600, 0.592, 0.594, 0.585 (2⁹–2¹²) | 1.0001 |

- The fit uses bands ≥ 2⁸. The 2⁸ band reads 0.62–0.64. Bands below 2⁸ read 0.13–1.05 because samples taken every 4,096
  names do not resolve them, as preregistered.
- Roots within factor-eight birth epochs give Spearman(S(h_v), L at birth) = 0.97–0.99 and a median log₂(c·S/L) of −0.04
  to +0.09 (late groups excluded).
- **In words:** the seed shells are the selvage walk read in step count. Within 1–3%, the shell at step count h has L/0.59
  names, L being the selvage length when that shell was laid.

### 3. The drift: zero on short selvages at every weight; a constant b(λ) on long ones

Model 1, μ̄ = a·(ln 2/2^k) + b. The first column uses whole-run bins k ≥ 4. b̂₈ is the 4M→16M drift on bins k ≥ 8, per
write.

| λ | a [95%], whole run | b̂₈ ×10⁻⁴ [95%], 4M→16M | τ = b̂₈²·W | Lamperti crossover (½ − a)/b |
| ---: | --- | --- | ---: | ---: |
| 3.747 | −0.006 [−0.013, 0.001] | +2.21 [1.86, 2.58] | 1.56 | 2,150 |
| 3.748 | +0.001 [−0.007, 0.008] | +0.97 [0.59, 1.33] | 0.30 | 4,600 |
| 3.749 | −0.002 [−0.008, 0.003] | +0.11 [−0.19, 0.41] | 0.004 | — |
| 3.754 (new) | −0.002 [−0.008, 0.005] | −5.02 [−5.51, −4.45] | 8.0 | — |

- **a is zero within ±0.015 at every weight**, 30 to 60 times below Lamperti's ½. The early (0→4M) and late fits agree.
  The discovery tapes give point estimates |a| ≤ 0.03, with every upper bound below 0.05.
- **The advisor's "a ≈ 0.005 at 3.748" is a constant read as a/L.**
  - The fit forced through zero (model 2) gives 0.0059 [−0.0014, 0.013] at 3.748, inside the literal window [0.0025,
    0.01].
  - At 3.754 the same model gives −0.026, because it turns the constant b into a.
- **b falls by about 1.0×10⁻⁴ per 0.001 of weight and crosses zero near 3.749.** Held-out gives +0.1 [−0.2, 0.4]×10⁻⁴;
  discovery gives −0.7 [−1.1, −0.2]×10⁻⁴. The weight "at" the zero is therefore 3.749, as the advisor's correction said.
- **Long-selvage drift is lower late than early** at 3.747 and 3.748: b̂₈ is 3.0 against 2.2, and 1.8 against 1.0
  (×10⁻⁴).
- **The drift depends on C as well as L.** The gap μ̄_k − f(C/L averaged) is 0.62/L in every band and at every weight. It
  implies Var(C | L) ≈ 0.18·L.
  - So at fixed L, 2Lμ varies across states by far more than 1. Lamperti's test applies only to the walk averaged over
    its visits to each L.
  - The measured a ≈ 0 is the sum of two terms of about ±0.62/L. One is the mean excess of eligible closes. The other is
    the convexity of the write chance in C. This is exploratory; it follows from stored sums.
- **Lamperti's test** (recalled, not opened; Lamperti 1960, J. Math. Anal. Appl. 1, 314–330):
  - a walk on the half-line with bounded jumps is recurrent if lim sup 2xμ₁(x)/μ₂(x) < 1, and transient if
    lim inf 2xμ₁/μ₂ > 1;
  - the boundary forms with a 1/ln x margin are later (Menshikov–Asymont–Iasnogorodskii 1995; Menshikov–Popov–Wade 2016);
  - here μ₂ = 1, so a drift a/L would need a > ½, and any constant b > 0 makes the walk transient.

### 4. The three regimes (the advisor's clauses)

| Clause | Rule | Reading | Outcome |
| --- | --- | --- | --- |
| PA · at 3.749, a far below ½ | Upper 95% bound of a < 0.05 | 0.003 | **held** |
| PB · at 3.749, the walk keeps returning to short selvages | ≥ ½ of histories with L(4M) ≥ 1,024 return below 128 after 4M | 23 of 32 (0.72; a walk with no drift gives about 2/3) | **held** |
| PC · below (3.747; b̂₈ > 0, τ = 1.56), the walk runs away and step balls grow exponentially | Late-return fraction below the "at" weight's; median L(16M)/L(4M) ≥ 2.5; seed α(2048→4096) ≥ 2.4 and ≥ α(512→1024) + 0.5 | 0.24 < 0.72 and 2.90: both held. Seed α(2048→4096) 1.28 (36 of 48 eligible) against α(512→1024) 1.31: failed | **failed** (seed subclause) |
| PD · above (3.754), chain-like | b's interval below zero; seed α(4096→8192) in [0.8, 1.25] | b = −5.2 [−5.8, −4.5]×10⁻⁴; α = 0.93 | **held** |

- **The PC failure comes from which histories the rule could read.** A seed window 2048→4096 counts only histories whose
  frozen shells pass 4,096 steps (36 of 48).
  - The 12 excluded have the 12 lowest heights (checked). By I-1, a low height means most births came at long selvages,
    so these are the strongest runaways.
  - In the others, the radii 2048–4096 can lie before the selvage ran away.
- **Post hoc** ([results/posthoc.json](results/posthoc.json)), at each history's largest frozen window: the median seed
  reading at 3.747 is 2.13 (2.23 in the half with the larger final selvage, 1.63 in the other half). This shows faster
  growth at the outer radii where the selvage ran away, but it is not a test of exponential growth.
- **Known from the record, not predictions:**
  - at 3.747 the whole-roster Δh(4M→16M)/Δh(1M→4M) is 1.23; exponential balls give about 1, a walk with no drift about
    2.2;
  - at 3.754 the height slope is 0.96.
- **More readings:**
  - late small shells (frozen shells laid after 4M names with < 100 names): medians 0, 1,245, 2,927 and 23,288 at 3.747,
    3.748, 3.749 and 3.754;
  - returns per history: medians 2, 3, 5 and 12.

### 5. The synthetic seed (I-3: failed by the frozen rule; the rule fails under the model itself)

| λ | Window | 64→128 | 128→256 | 256→512 | 512→1024 | 1024→2048 | 2048→4096 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3.747 | observed median (n = 48) | 1.32 | 1.28 | 1.56 | 1.31 | **2.06** | 1.28 |
| | synthetic median (n = 192) | 1.39 | 1.32 | 1.36 | 1.48 | 1.45 | 1.65 |
| 3.748 | observed | 1.39 | 1.53 | 1.40 | 1.34 | 1.29 | 1.19 |
| | synthetic | 1.50 | 1.43 | 1.26 | 1.49 | 1.45 | 1.17 |
| 3.749 | observed | 1.51 | 1.36 | 1.17 | **1.80** | 1.28 | 1.30 |
| | synthetic | 1.29 | 1.32 | 1.46 | 1.28 | 1.27 | 1.36 |

- **The frozen rule** asked for every difference to be within ±0.25. It held at 3.748 and failed at 3.747 (1024→2048:
  −0.61) and at 3.749 (512→1024: −0.53; 256→512: +0.29). The frozen verdict is therefore **NOT L ALONE**.
- **Post hoc, the rule fails under the model itself.** When the "observed" 48 histories are themselves drawn from the
  L-only walk, the same rule fails 76%, 72% and 60% of the time at the three weights. The per-history seed readings are
  heavy-tailed, so medians over 48 histories move by ±0.3. My ±0.25 tolerance was miscalibrated.
- **No window differs.** A rank test per window finds no significant difference: the smallest p is 0.058 (3.747,
  1024→2048), then 0.068 and 0.075, over 18 tests.
- **The synthetic seed shows no rise.** Its median reading stays at 1.26–1.50 out to 2,048 steps, like the observed one.
  Contrary to the advisor's estimate, a walk with a drift that depends on L alone does not predict F9's rise. F9's failure
  is what this walk gives.
- **The floor-8 variant** reads 1.22–1.64, with the same pattern.

### 6. Calibration: is the walk itself set by L alone? (W; reported, not in the stop rule)

Starting from each observed history's L(4M), 20 replicates each ([results/synthetic.json](results/synthetic.json)):

| λ | Late returns, observed / expected [95%] | Median L(16M)/L(4M), observed / simulated [95%] | W |
| ---: | --- | --- | --- |
| 3.747 | 11 / 9.8 [5, 15] | 2.90 / 2.50 [2.20, 3.07] | held |
| 3.748 | **22 / 13.8 [9, 19]** | 1.99 / 1.97 [1.79, 2.82] | **failed** |
| 3.749 | 23 / 18.5 [14, 23] | 2.91 / 2.16 [1.63, 3.02] | held (at the upper bound) |
| 3.754 | 4 / 3.8 [3, 4] | 1.31 / 1.01 [0.50, 2.43] | held |

- **With the late drift table** ([results/posthoc_late_table.json](results/posthoc_late_table.json), post hoc), 3.748
  still gives 22 against 15.5 [10, 21].
- **What this shows.** At 3.747–3.749 the stored walk returns to short selvages and grows somewhat more than a walk that
  knows only L. This matches a drift that also depends on C.
- **The excess is not a per-history drift.** Each history's long-selvage drift over 0→4M and over 4M→16M are not positively
  correlated (Spearman −0.14, −0.37 and −0.10).

### 7. Band shares (reported)

The share of the clock built in each factor-two band of L is near-equal over 2⁴–2¹⁰ at 3.747–3.749: 0.08–0.12 per band
on held-out. It falls off above 2⁸ at 3.754. As the advisor showed, equal shares hold in every regime below its scale, so
they decide nothing. Counted from the shells, the shares below 2⁸ differ from the clock's, because the samples do not
resolve those bands (H_k/T_k is 0.13–1.05 there).

## Predictions

| # | Clause | Odds (mine) | Outcome |
| --- | --- | ---: | --- |
| I-1 | Height grows like Σ dn/L | 0.70 | **held** at all three weights (and at 3.754) |
| I-2 | Shells laid in proportion to L | 0.75 | **held** (γ̂ 1.006–1.014; 1.025 at 3.754) |
| I-3 | Seed shells follow from L alone (±0.25 at five windows) | 0.30 | **failed** at 3.747 and 3.749, held at 3.748; post hoc the rule fails 60–76% under the model |
| PA | a far below ½ at the "at" weight | 0.85 | held |
| PB | Keeps returning at the "at" weight | 0.60 | held (0.72) |
| PC | Below: runaway and exponential balls | 0.45 | failed (seed subclause; the runaway subclauses held) |
| PD | Above: chain-like | 0.80 | held |
| W | Walk set by L alone | 0.55 | held at 3.747, 3.749 and 3.754; failed at 3.748 |

The advisor gave about 0.6 that the mechanism holds.

**Verdict by the frozen rule: NOT L ALONE.** It rests on I-3, which post-hoc checks show was miscalibrated. Read on the
evidence:
- height and shells are set by L within 1–3% (I-1, I-2);
- the seed readings are matched by the walk with a drift that depends on L alone, within its noise;
- the advisor's regime picture holds, except for the exponential-ball subclause, which the rule could only read on
  selected histories;
- the walk itself carries a little more than L (W at 3.748).

The orchestrator must decide whether to take the frozen verdict or the reading. I have not overruled the frozen verdict.

## What it means for G1

- **The height and the seed shells of the rough weave are the selvage walk read in step count.** This holds within a few
  percent, at all four weights. On average each birth moves the farthest step count about 0.59/L further from the seed. A
  shell laid while the selvage had length L holds about L/0.59 names.
- **On short selvages the walk has no push either way.** a is between −0.015 and +0.015 at every weight. A walk needs more
  than ½ to stop returning to short selvages. Shells that grow in proportion to their step count, as balls quadratic about
  the seed would need, need a = 1: a walk conditioned to survive, as in the literature's causal triangulations (named
  once, recalled).
- **The closing weight moves only the long-selvage drift b.** b crosses zero near 3.749:
  - below that, shells run away (fast growth at the outer radii);
  - near it, the walk keeps returning to short selvages, and the seed reads 1.2–1.5 at most radii (one window 1.8);
  - above it, shells stay bounded and the weave reads chain-like (seed 0.93 at 4096→8192).

  No hand-set weight (A457) changes a. So no weight of this law gives quadratic balls about the seed. The grown roots'
  quadratic reading is the local reading below the shell size that WEAVE-ROOTS described.
- **What is missing for G1** is a local law whose short-selvage drift is at least ½/L. Here that drift is the sum of two
  terms of about ±0.62/L that cancel. A law that tilts that balance is the advisor's direction 3. This study does not show
  that one exists.

## Intuition (not evidence)

- **The link.** Under the time change dh = c·dn/L, a ±1 walk with drift a/L + b becomes, in step count, a squared Bessel
  process of dimension 4a with a linear growth term 2b/c. This is the literature's continuous-state branching with
  immigration, and Lamperti's time change, recalled.
  - Dimension 4 (a = 1) is a branching walk conditioned to survive. That is the literature's uniform infinite causal
    triangulation, whose balls about the root grow quadratically.
  - Dimension 2 (a = ½) is exactly Lamperti's threshold.
  - The rough weave sits at dimension about 0: critical branching kept alive only by its floor at L = 4.
- **Why it fits what we see.** In step count, such a walk spends comparable step counts in each factor-two band of shell
  size below its current scale. So its median seed reading stays below 2 at the radii laid before the walk runs away.
- **The odd number c ≈ 0.59.** c is the average advance of the farthest step count per birth, times L. It is the same at
  3.747–3.754. A selvage spread over about 35 step counts suggests that c measures how the selvage's names are spread over
  its step counts.
  - **Cheapest test:** record the mean step count of the selvage names at every birth on one tape, and compare its rate
    with 0.59/L.

## Scaffolds

- **A457, above all.** The closing weights 3.747, 3.748, 3.749 and 3.754 are supplied by hand. The results hold at all
  four: c, γ̂ and a are the same at each. Only b changes with the weight.
- **Inherited:** the single seed knot, the tapes, and the sampling of L every 4,096 names.
- **Mine:** the thresholds 128, 1,024 and 4M for returns; 100 names for a small shell; the bands ≥ 2⁸ for γ̂; the fit bins;
  the frozen-region rules; the ±0.25 tolerance of I-3 (shown miscalibrated); and the ≥ 2.4 and +0.5 of PC's seed subclause.
- **The simulated walk:** a bin-averaged drift that depends on L alone, the floor at 4 (8 tested), a single c per weight,
  and step counts with no spread. The seed readings hold under both floors.
- **Step counts** are counted on the meeting pattern (co-knotted steps), not as bond distance read from the allowed
  states.

## Reproduce

- **Build.**
  - `g++ -std=c++20 -O3 -Wall -Wextra -pedantic ../WEAVE-ROOTS-20261218-001/code/weave_roots.cpp -o <wr>`
  - `g++ -std=c++20 -O3 -march=native -Wall -Wextra -pedantic code/lwalk.cpp -o <lw>`
- **Run**, each under `systemd-run --user --scope -p MemoryMax=12G`:
  - `code/run_above.py <wr>`
  - `code/analysis.py observe`
  - `code/analysis.py simulate <lw>`
  - `code/analysis.py score`
  - `code/posthoc.py <lw>`
  - `code/posthoc_late_table.py <lw>`
- **Cost.** Total compute under five minutes. The simulator output is regenerated from fixed seeds and not stored.

## Publication hold

Nothing here bears on SAT, factoring or cryptography.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: test the selvage-walk reading near 3.748 | **Status:** Partially successful | Height and shells set by L within a few percent; frozen verdict NOT L ALONE rests on a miscalibrated rule |
| Local direction: hand-set closing weights of the rough weave for G1 | Practically exhausted | a ≈ 0 at every weight; λ moves only b |
| Broader exploration: rough-weave laws for G1 | Known alternatives | A law with a short-selvage push ≥ ½/L is the open bridge |
| G1 Space from a law (question 9) | Obstruction learned | Seed balls stay below two-fold at every weight of this law |

The attempt leaves open why c ≈ 0.59, and whether the extra returns at 3.748 come from the drift's dependence on C. The
missing bridge to G1 is a local law whose short-selvage drift is at least ½/L.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The advisor's top direction from its closing answer: the note resting on BEYOND-EIGHT | 2/3 — states one G1 obstruction as a theorem | 3/3 — referee-checked lines exist | Free-fermion proof without proof.md 37–67 → a Block, or those lines needed | Selected · awaiting go-ahead |
| 2 | Advisor's #3: a law that reads its own meetings, aimed at the measured cancellation | 2/3 — the missing push of ½/L | 1/3 — no candidate condition yet | By hand, a closing condition that moves the ±0.62/L balance; measure a on 16 short tapes → a > ½ grows to 4M, or three variants with a ≈ 0 park it | Alternative · deferred |
| 3 | Mean selvage step count per birth on one tape | 1/3 — explains c ≈ 0.59 | 3/3 — measurement only, minutes | Driver records it → rate matches 0.59/L or not | Alternative · deferred |

- **#1.** The advisor ranked it first in its closing answer. This study does not change that ranking, and the orchestrator
  should put any change to the advisor. Concreteness: its lines are referee-checked.
- **#2.** Payoff: it would supply the push that conditioning to survive gives in the literature's model. Concreteness: the
  measured cancellation (±0.62/L) now says how large a change is needed, but locality is untested.
- **#3.** Cheap. It only explains a constant.

**STOP** for this line at these readings. Settled: height and shells follow Σ dn/L, and a ≈ 0 at every weight. Open:
whether any local law changes a.

**Corrections:** Proposed for `docs/CORRECTIONS.md`; not written, because the brief limits edits to this folder.
- **(1) Narrowing, not a block.** WEAVE-ROOTS `finding.md`, "After the closing advice", says the drift at 3.748 is "about
  0.005/L on short selvages". The 0.005 is the constant b = 1.1×10⁻⁴ read through a fit forced through zero. With b
  fitted, a = 0.001 [−0.007, 0.008], and |a| < 0.015 at every weight. The conclusion "far below ½" is strengthened.
- **(2) Narrowing.** WEAVE-ROOTS's compensator-drift column (P9) mostly reads the push at the floor, not the long-selvage
  drift. By the advisor's arithmetic, a reflected walk with no drift gives 0.94×10⁻⁴, while 3.749's late-bin b is
  +0.1 [−0.2, 0.4]×10⁻⁴. P9's ordering still holds for b.

**Goals:** G1 checkpoint proposed, not written. The rough weave's seed shells are the selvage walk read in step count. Its
short-selvage drift is zero at every hand-set weight, so no weight gives quadratic seed balls. This is an obstruction
learned.

**Assumptions:** Proposed, not written:
- a new entry: "Lamperti's test is applied to the walk averaged over its visits to each L (μ depends on C; Var(C | L)
  ≈ 0.18 L)". Status: Under challenge (W failed at 3.748).
- WEAVE-ROOTS's proposed entry, "the reading about a root is governed by 2r against the local shell size", gains a
  mechanism: shell size = L/0.59.

A454 and A457 are unchanged.

**Scaffolds:** A457's hand-set weights come first. Then the walk with a drift that depends on L alone (bin averages, floor
4, one c), the return and band thresholds, and the I-3 tolerance, which was shown miscalibrated. Every main reading holds
at all four weights and under both floors.

## After the referee

[Referee report](referee-R1/report.md): **confirmed with fixes; no frozen score changes.** All 9 hashes match and the file
times are in order (the folder was uncommitted); two 3.754 tapes regrown matched every field but timing. Fixes, which override
the text above where they differ:

- **The frozen verdict stands: NOT L ALONE.** The I-3 rule is miscalibrated (it fails 60 to 66% of the time on the referee's
  own draws from the L-only walk, not 76%), but the observed differences sit at about the 98th percentile of that null
  (p 0.018 and 0.024), so even a 5% tolerance fails at 3.747 and 3.749. "Matched within its noise" is not supported. Post hoc,
  observed heights exceed the L-only walk's at 3.748 and 3.749 (p 0.006 and 0.016). The title's reading and the G1 section
  are subject to this: the selvage walk explains most of the height and the shells, not all of it.
- **Claim 1 holds** (c = 0.591, 0.592, 0.604, 0.625; the sum of 1/L does the work, other stand-ins do far worse; c·S/L of
  0.99 to 1.03, and 1.03 to 1.09 at 3.754), but the log-log slope at 3.754 is 0.95, not 1.01 to 1.02.
- **Claim 2 holds, but "the 0.005 is b" is too strong:** the short-selvage values sit within one standard deviation of zero,
  so the data cannot tell a = 0.005 from a = 0. Both are far below the 1/2 of Lamperti's test (a drift a/L keeps returning
  for a at most 1/2; a constant drift b > 0 is transient and b < 0 positive recurrent whatever a is; the test fits the
  L-only model, not the weave itself).
- **Claim 4 is an extrapolation.** It rests on a span of 0.007 in weight; a probe at 3.6 to 3.9 gives a at most 0.2, with
  a = 0.09 [0.02, 0.20] at 3.700. Since any nonzero b decides growth whatever a is, quadratic seed balls would need b = 0
  without a hand-set weight; "no hand-set weight changes a" is narrowed to "within the measured weights a stays far below
  1/2".
