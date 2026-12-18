# Referee report R1: SELVAGE-WALK-20261218-001

Referee: Claude Code (Opus 5.5), independent of the author. Written 2026-12-17 (PST), i.e. 2026-12-18 UTC.
No commit was made and no file outside `referee-R1/` was edited. Every run used `systemd-run --user --scope -q -p MemoryMax=12G`
and finished in under four minutes of wall time (about 12 minutes in all, about 75 CPU-minutes).

**Overall verdict: CONFIRMED WITH FIXES.** Claims 1 and 2 reproduce exactly with my own code. The miscalibration in claim 3
is real, but it does not make the I-3 failure a false fail. The observed differences lie at about the 98th percentile of
the null distribution of the same statistic. So the frozen verdict NOT L ALONE stands, and my checks support it mildly.
Claim 4 needs narrowing on two counts:
- it extrapolates from weights spanning 0.007;
- a is not the only gate: b ≠ 0 decides the long-run growth at every weight except one hand-set weight.

No fix changes a frozen score.

## What I did

- **Read.** AGENTS.md, both briefs, `finding.md`, `preregistration.md`, `frozen.json`, the advisor files, `code/`
  (analysis, lwalk, posthoc, run_above), and WEAVE-ROOTS's finding ("After the referee", "After the closing advice") and
  `heldout_tables.md`.
- **Own code** in `referee-R1/code/`:
  - `load.py` reads the 208 stored histories;
  - `claim1.py` covers height against the clock, three clocks, three cruder proxies and a per-shell check;
  - `claim2.py` and `zero_fit.py` fit the drift;
  - `rwalk.c` is my own L-only walk, written from the preregistration's text, not from `lwalk.cpp`;
  - `calib.py` and `calib2.py` calibrate I-3 and compare heights;
  - `a_sweep.py` reads the seed as a function of a;
  - `probe_weights.py` measures a at four other weights.

  Outputs are in `referee-R1/outputs/`.
- **Freeze.** All 9 hashes in `frozen.json` match the current files. The order of file times (UTC) is consistent:
  - code by 05:10:32;
  - preregistration 05:12:17;
  - freeze 05:12:27;
  - the 3.754 tapes 05:12:43–05:13:47;
  - `observed.json` 05:14:09 and `results.json` 05:15:35;
  - the post-hoc scripts from 05:17:07.

  The folder is uncommitted, so these file times are the only evidence; they are not tamper-evident. The preregistration
  discloses a pre-look at four timing tapes at 3.754 (seed α ≈ 1.19, a < 0). PD's window [0.8, 1.25] was set after that
  look and contains 1.19. The look is disclosed and minor; PD read 0.93.
- **Provenance of the new arm.**
  - The driver, rebuilt from the frozen source, has the frozen binary hash `719b0724…`.
  - The seeds in the manifest equal SHA-256 of the stated namespace.
  - I regrew tapes 0 and 7 at 3.754 to 16M names. Every non-timing field matched at all four checkpoints.

## Claim 1: height increments follow Σ dn/L with one constant

**Confirmed exactly.** My numbers, 4M→16M, with the block-start clock (the study's):

| λ | Spearman | OLS slope | Theil–Sen slope | median c [IQR] | IQR ln c / IQR ln Δh | c(1M→4M)/c(4M→16M) |
| ---: | ---: | ---: | ---: | --- | --- | ---: |
| 3.747 | 1.000 | 1.020 | 1.004 | 0.591 [0.587, 0.596] | 0.015 / 1.49 | 1.005 |
| 3.748 | 0.998 | 1.008 | 1.006 | 0.592 [0.584, 0.606] | 0.036 / 1.89 | 1.003 |
| 3.749 | 0.997 | 1.016 | 1.013 | 0.604 [0.587, 0.631] | 0.072 / 1.32 | 1.014 |
| 3.754 | 0.991 | **0.952** | 0.955 | 0.625 [0.603, 0.653] | 0.081 / 0.51 | 1.019 |

- **The summary handed to me** says "log-log slope 1.01 to 1.02" at all four weights. At 3.754 the slope is 0.95. The
  finding's table has it right.
- **The harmonic form does the work.** I replaced the clock by cruder proxies. IQR of ln c at 3.747 / 3.748 / 3.749 (the
  harmonic clock gives 0.015 / 0.036 / 0.072):
  - 12M/arithmetic-mean L: 0.54 / 1.15 / 0.62;
  - 12M/geometric-mean L: 0.39 / 0.91 / 0.47;
  - 12M/L(16M): 0.68 / 1.61 / 1.30;
  - the block-minimum clock (an upper bound on Σ 1/L): 0.50 / 1.17 / 0.49, with log slope 0.67–0.69.

  At 3.754 the proxies cannot be told apart (IQR of ln Δh is only 0.51).
- **Interpolation.** A clock that interpolates L linearly between samples is biased low, because 1/L is convex and the walk
  moves about ±90 within a block. It gives c 0.59–0.76. The block-start sample is the unbiased one; the finding uses it.
- **"Each frozen shell holds about L/0.59 names"** is confirmed by an estimator different from γ̂. For each frozen shell I
  took c_history·S(h)/L, with L interpolated at the shell's middle birth index. Medians by band of L:
  - at 3.747, 3.748 and 3.749, bands 2⁸–2¹³: 0.99–1.03;
  - at 3.754, bands 2⁸–2¹²: 1.03–1.09, rising with the band (γ ≈ 1.02, against γ̂ = 1.025).

  The spread per shell is IQR ±5–12%. "Within 1–3%" holds for band medians at 3.747–3.749; at 3.754 it is 3–9%. Bands 2⁶–2⁷
  read 0.48–0.97: they are unresolved, as preregistered.

## Claim 2: a ≈ 0 on short selvages; "0.005" was b; b crosses zero near 3.749

**Numbers confirmed exactly; one wording too strong.**
- **Model 1, whole-run held-out a:**
  - 3.747: −0.0063 [−0.0136, 0.0007];
  - 3.748: +0.0011 [−0.0059, 0.0084];
  - 3.749: −0.0023 [−0.0073, 0.0029];
  - 3.754: −0.0016 [−0.0081, 0.0054].

  The fit is adequate: χ² is 12.7/9, 11.7/8, 6.7/8 and 4.8/6.
- **b̂₈ (4M→16M)**, in units of 10⁻⁴: +2.21 [1.86, 2.57], +0.97 [0.63, 1.37], +0.11 [−0.19, 0.40] and −5.02 [−5.54, −4.49].
  Model 2 at 3.748 gives 0.0059 [−0.0006, 0.0127].
- **Robustness.** I also fitted OLS in place of WLS, 1/(geometric middle) in place of ln 2/2ᵏ, bins 4–9 only, and bins ≥ 5
  only. Whole-run held-out a stays in [−0.011, +0.002]. Every interval over the early, late and whole-run fits lies in
  [−0.035, +0.025].
- **Exception on discovery.** Discovery late at 3.747 gives a = +0.028 [0.0004, 0.043], with a poor fit (χ² 23.3/8). The
  finding's "|a| ≤ 0.03 on discovery" covers it.
- **"Within ±0.015 at every weight"** is true of the whole-run held-out fits and the 3.754 arm. It is not true of every
  split: 3.747's early and late lower bounds are −0.021 and −0.022.
- **"The 0.005 is the constant b read through a fit forced through zero"** (proposed Correction 1) is one reading, not a
  result.
  - If model 1 were exact, model 2 would return 0.0071, of which 0.0060 comes from b.
  - But per bin at 3.748, L·μ̄ is 0.0056 ± 0.0060, 0.0059 ± 0.0066, 0.0069 ± 0.0094 and 0.0055 ± 0.0137 in bins 4–7. Each
    is within one SD of zero, and flat in L, which is the shape of a/L.
  - Model 1's interval for a contains 0.005.
  - The data cannot tell a = 0.005 from a = 0.
  - Split by time, the advisor's arithmetic (writes-weighted L·μ̄ over bins 4–7) is +0.014 early and −0.003 late.

  Proposed wording: "the 0.005 is not resolved from zero (|a| ≤ 0.008 at 95%); the fit with a constant attributes it to
  b ≈ 1.1×10⁻⁴". Verdict: Narrowing, not a block. "Far below ½" holds either way.
- **b crosses zero near 3.749: confirmed.**
  - Interpolating held-out b̂₈ puts the zero at 3.7491. Discovery gives −0.68 [−1.07, −0.23] at 3.749, so the zero lies
    between 3.748 and 3.749.
  - The slope is −1.0×10⁻⁴ per 0.001 on both sides.
  - My probe (below) gives −1.17×10⁻⁴ per 0.001 across 3.700–3.800. b(λ) is close to linear over 3.6–3.9.

## Lamperti's test (from the literature as I know it; papers not opened)

- **Lamperti (1960), J. Math. Anal. Appl. 1, 314–330.** Take X_n ≥ 0 with bounded increments (moment conditions suffice)
  and μ_k(x) = E[(ΔX)^k | X_n = x]. For a process that is not Markov, the conditions are on the moments given the whole
  past, on {X_n = x}. Let μ₂ be bounded away from 0.
  - If 2xμ₁(x) ≤ (1 − ε)μ₂(x) for all large x, X is recurrent: it returns to some bounded set infinitely often.
  - If 2xμ₁(x) ≥ (1 + ε)μ₂(x) for all large x, X is transient.
  - Positive recurrence needs 2xμ₁ + μ₂ ≤ −ε (Lamperti 1963, J. Math. Anal. Appl. 7, 127–145).
  - The cases at the boundary, with 1/ln x margins, are settled by Menshikov–Asymont–Iasnogorodskii (1995) and
    Menshikov–Popov–Wade (2016, ch. 3).

  My recall agrees with the author's statement and citations.
- **Exact check for a ±1 walk** (a birth–death chain with p_x = (1 + μ(x))/2). The chain is recurrent iff
  Σ_x Π_{y≤x} (1 − μ(y))/(1 + μ(y)) = ∞.
  - μ = a/x: the product is about x^(−2a). The walk is recurrent iff a ≤ ½, null recurrent for −½ ≤ a ≤ ½, and positive
    recurrent iff a < −½. **So a drift a/L with a < ½ does give a walk that keeps returning to short selvages.**
  - μ = b > 0: the product is geometric, the walk is transient, and L grows like b per write.
  - b < 0: the walk is positive recurrent, with L of order 1/(2|b|).
  - μ = a/x + b with b ≠ 0: b decides, whatever a is, once L ≫ |a|/|b|. The finding's crossover (½ − a)/b is right.
- **Caveat** (the finding states it): the conditional drift at fixed L depends on C. Its spread, 2Lμ with SD ≈ 1.6√L by the
  finding's Var(C|L) ≈ 0.18L, far exceeds 1, so Lamperti's sufficient condition does not hold pointwise. The test applies
  to the L-only model, not to the weave. The returns themselves (PB) are measured. The model's prediction is checked by W
  and by my height comparison below. Both show the stored walk spending *more* time at short selvages than the model, so
  "keeps returning" is if anything stronger in the weave.
- **The time change in the finding's intuition is correct.** With writes ≈ 2 births, dL = (2a/c + 2bL/c)dh + √(2L/c) dB.
  With L = Z/(2c), Z is a squared Bessel process of dimension 4a with linear term 2b/c.

## Claim 3: frozen verdict NOT L ALONE; post hoc, the I-3 rule is miscalibrated

**Labelling.** The body labels the analysis as post hoc ("Post hoc, the rule fails under the model itself"), the scripts are
named and dated after the scores, and the verdict paragraph says "Verdict by the frozen rule: NOT L ALONE … I have not
overruled the frozen verdict." These meet the requirement. **But four places present the reading as settled:**
- the title;
- the first bullet of "What it means for G1" ("the seed shells … are the selvage walk read in step count");
- the proposed Goals checkpoint;
- the sentence "the seed readings are matched by the walk with a drift that depends on L alone, within its noise".

The frozen verdict literally says the shells are not set by L alone. These four places should carry it, and the last
sentence is not supported (below).

**My calibration** (`calib.py`). I used my own simulator, a pool of 2,400 synthetic histories per weight, and 4,000 trials,
each drawing 48 pseudo-observed and 192 pseudo-synthetic histories without replacement. The drift table and c are recomputed
from the stored data. My pool medians agree with the study's synthetic medians within their noise.

| λ | Frozen rule fails under the model | Null max\|diff\| 50% / 95% | Observed max\|diff\| (vs stored synthetic) | Null P(≥ observed) | vs a pool of 2,400: observed, P |
| ---: | ---: | --- | ---: | ---: | --- |
| 3.747 | 0.66 | 0.29 / 0.52 | 0.606 | **0.018** | 0.486, 0.035 |
| 3.748 | 0.63 | 0.29 / 0.52 | 0.164 | 0.90 | 0.195, 0.74 |
| 3.749 | 0.60 | 0.28 / 0.48 | 0.528 | **0.024** | 0.401, 0.061 |

- **Miscalibration: confirmed.** A ±0.25 tolerance fails 60–66% of the time on histories drawn from the model itself.
  - The finding's 76% and 72% come from splitting one pool of 192 into 48 and 144, which inflates the noise.
  - Write "60–76%" as "about 60–66% (48 against 192 independent histories)".
- **The observed failure is not explained by the miscalibration.**
  - The largest differences at 3.747 and 3.749 lie at the 98th percentile of the null distribution of the frozen statistic.
  - A tolerance with 5% false fails per weight (0.52, 0.52, 0.48) still fails at 3.747 and 3.749.
  - Fisher's combination over the three weights gives p ≈ 0.015 against the stored synthetic and ≈ 0.045 against my pool.
- **Rank tests against the pool** find no single window significant: the smallest p is 0.068–0.089 over 15 window tests,
  uncorrected. The finding's rank-test statement stands.
- **Both large differences have the same sign.** The observed reading is higher than the walk at one window: 2.06 against
  1.45–1.57 at 3.747 (1024→2048), and 1.80 against 1.28–1.40 at 3.749 (512→1024).
- **A scaffold may contribute.** The synthetic gives every name the step count 1 + ⌊cT⌋ with no spread. The stored shells
  scatter by ±5–12% per shell, and the observed α at those windows is more spread (IQR [0.84, 3.48] against [0.87, 2.53] at
  3.747). So part of the tail may be that scaffold, not C.
- **Post hoc (mine): heights.** Medians at 16M, observed against my L-only pool:
  - 3.747: 7,119 against 7,353 (Mann–Whitney p = 0.41);
  - 3.748: 11,832 against 9,109 (p = 0.006);
  - 3.749: 18,244 against 14,239 (p = 0.016).

  The final selvages agree (p = 0.29, 0.54 and 0.75). Height is c·Σ 1/L with the same c, so at 3.748 and 3.749 the stored
  walk spends more births at short selvages than the L-only walk. This is W's direction at 3.748.
- **Reading.**
  - The frozen verdict NOT L ALONE stands, and my checks support it mildly.
  - "The rule was miscalibrated" is true. It does not turn the observed failure into noise: the evidence against L alone
    from the seed readings is weak to moderate (p ≈ 0.02–0.06 at two of three weights), not absent.
  - The finding's other statements on the synthetic seed stand. The L-only walk shows no rise, and F9's flat medians are
    what such a walk gives.

## Claim 4: "No hand-set weight changes a, so this law never gives quadratic seed balls"

**Narrowing needed, on range and on logic.**

1. **Range.** The study measured a only at 3.747, 3.748, 3.749 and 3.754, a span of 0.007 (0.2% of λ). No other record stores
   drift bins (searched). It does not measure at any other weight, so "no hand-set weight changes a" is an extrapolation.
   **My probe** used 16 new tapes per weight with the archived driver (seeds `SELVAGE-WALK-20261218-001|referee-R1|w…|tape_XX`)
   and model 1 on pooled whole-run bins:

   | λ | names | a [95%] | b ×10⁻⁴ | median final L |
   | ---: | ---: | --- | ---: | ---: |
   | 3.600 | 1M | −0.011 [−0.147, 0.139] | +203 | 40,581 |
   | 3.700 | 4M | **+0.094 [0.020, 0.201]** | +65 | 50,536 |
   | 3.800 | 4M | +0.006 [−0.002, 0.016] | −52 | 62 |
   | 3.900 | 1M | −0.012 [−0.028, 0.003] | −144 | 26 |

   a stays far below ½ over 3.6–3.9. It is not shown to be unchanged: at 3.700 it is detectably positive. That value comes
   from early writes only, where b·L dominates, so it may come from b varying with L. Supported: **at every weight measured
   (3.600–3.900, eight weights) a ≤ 0.2, and |a| ≤ 0.015 at six of them.** Weights outside 3.6–3.9 (the record's controls 1,
   2 and 8) are untested.
2. **Logic.** a is not the only gate.
   - In the walk picture, any b ≠ 0 eventually decides the growth, whatever a is: exponential balls for b > 0, chain-like
     for b < 0. b = 0 only at one hand-set weight near 3.749 (A457). That is the stronger reason no weight gives quadratic
     balls, and it does not need a.
   - At that weight, quadratic seed balls would need a > 0 in scaling (squared Bessel of dimension 4a > 0: mean shell grows
     ∝ step count for any a > 0). Readings near 2 need a of order ½–1.
   - My sweep (`a_sweep.py`; b = 0, floor 4, c = 0.59, 16M names, 240 histories each; median over histories at windows
     64–1024) gives:
     - a = 0: 1.24–1.39;
     - a = 0.1: 1.46–1.67;
     - a = 0.25: 1.64–1.73;
     - a = 0.5: 1.75–1.96;
     - a = 1: 1.83–2.11.
   - So "shells that grow in proportion to their step count … need a = 1" is imprecise. On average they need only a > 0
     (with b = 0). a = 1 is the survival-conditioned case. a > ½ is the threshold for leaving short selvages.
   - "What is missing for G1 is a local law whose short-selvage drift is at least ½/L" is incomplete. Such a law also needs
     b = 0 without a hand-set weight. Otherwise b wins beyond L ≈ (½ − a)/|b|.
3. **Proposed wording.** "At every closing weight measured (3.600–3.900), a ≤ 0.2; b vanishes only at a hand-set weight
   near 3.749. Away from it the long-run growth is exponential or chain-like whatever a is. At it, a ≈ 0 gives seed readings
   of about 1.3 (median over histories) at radii 16–4096. Quadratic seed balls in this picture need b = 0 natively and a of
   order ½–1."

## Fixes requested in finding.md (wording; no frozen score changes)

1. Carry the frozen verdict NOT L ALONE into the title or subtitle, the G1 section's first bullet and the Goals line. Drop
   "matched … within its noise". Replace it with the calibrated result: miscalibrated, but the observed differences are at
   about the 98th percentile of the null at 3.747 and 3.749.
2. "60–76%" → "about 60–66% with independent draws" (or state the 48-against-144 split).
3. Correction (1): "not resolved from zero; attributed to b by the fit with a constant", not "is the constant b".
4. "a is zero within ±0.015 at every weight" → "on the whole-run held-out fits at 3.747–3.754"; note the early and late
   lower bounds of −0.02 at 3.747.
5. Claim 4 and "need a = 1" / "at least ½/L": as above.
6. "Within 1–3%" for shells: band medians at 3.747–3.749; 3–9% at 3.754.

## Prior work and publication hold

- **Prior work.** I ran `track.py objects` with five queries (selvage walk drift Lamperti; selvage length recurrence
  returns; height Σ dn/L selvage clock; squared Bessel shell walk; seed shells L/c), until 2026-12-18, excluding this study.
  - The nearest records are WEAVE-ROOTS-20261218-001 (this study's source) and ROUGH-CLOSING-WEIGHTS-20261206-001.
  - ROUGH-CLOSING-WEIGHTS proved arbitrarily large selvage peaks almost surely at every weight, and measured the 3.60–3.90
    grid with the change between 3.74 and 3.76. Its intermediate exponent was left unresolved.
  - No earlier record fits a selvage drift, applies Lamperti's test, or reads height as Σ dn/L. Apart from WEAVE-ROOTS's
    advisor note, "Lamperti" appears only in WEAVE-ROOTS and MENU-TREE advisor files.
  - The claims are new to the record.
- **Publication hold.** Nothing here bears on SAT, factoring or cryptography. It is a near-critical random walk read in step
  counts.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This referee check — SELVAGE-WALK claims 1–4 | **Status:** Successful | Claims 1–2 reproduced exactly; claim 3's miscalibration confirmed but the I-3 failure stands; claim 4 narrowed |
| Local direction — hand-set closing weights for G1 | Practically exhausted | b ≠ 0 except at one tuned weight; a ≤ 0.2 over 3.6–3.9 |
| Broader exploration — rough-weave laws for G1 | Known alternatives | Needs b = 0 natively and a of order ½–1 |
| G1 Space from a law (question 9) | Obstruction learned | Height and shells follow the selvage walk; its zero of b is tuned |

Untested: weights outside 3.6–3.9, and whether the seed-reading tail at 3.747 and 3.749 is C or the no-spread scaffold.
The missing bridge is a local law whose long-selvage drift vanishes without a hand-set weight, with a short-selvage push of
order ½/L or more.

**Next step:** Research directions — selected: #1 (the advisor's top direction, as in the finding. The orchestrator follows
the advisor's ranking; #2 and #3 are a referee's suggestions.)

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | The note resting on BEYOND-EIGHT (advisor's top, finding's #1) | 2/3 — one G1 obstruction as a theorem | 3/3 — referee-checked lines | As in the finding | Selected · awaiting go-ahead |
| 2 | A law whose zero of b is not tuned | 3/3 — the actual two conditions for quadratic seed balls | 1/3 — no candidate law | By hand, a closing condition; measure a and b on 16 short tapes at two settings of its parameter → b's zero moves with the setting (tuned; park), or b stays ≈ 0 (native) | Alternative · deferred |
| 3 | Step-count spread in the L-only seed | 1/3 — decides whether the I-3 tail is C or a scaffold | 3/3 — minutes, stored scatter | Add per-shell spread from the stored c·S/L scatter → null P at 3.747/3.749 rises above 0.1 (scaffold) or stays near 0.02 (C matters) | Alternative · deferred |

- **#1.** The advisor ranked it first. This check does not bear on it.
- **#2.** It replaces "a ≥ ½" with the full condition. Its uncertainty is whether any local condition moves b's zero.
- **#3.** Cheap. It settles how much weight the frozen I-3 failure carries.

**Corrections:** Proposed, not written in docs/CORRECTIONS.md (the brief limits my edits to this folder). Log each one if it
has left its session.
- (a) "Seed readings matched by the L-only walk within its noise" → the observed differences are at the 98th percentile of
  the null. Verdict: Narrowing, not a block.
- (b) "Fails 60–76%" → about 60–66% with independent draws. Not a block.
- (c) The finding's own Correction (1) → "not resolved from zero". Narrowing, not a block.
- (d) Claim 4, "need a = 1" and "at least ½/L" → range and the b = 0 condition. Narrowing, not a block.
- (e) The hand-off summary's "slope 1.01–1.02 at all four weights" → 0.95 at 3.754. Not a block.

**Goals:** G1. The finding's proposed checkpoint should read:
- height follows Σ dn/L (c 0.59–0.62) and shells L/c at 3.747–3.754;
- a ≤ 0.2 at 3.6–3.9 (referee probe);
- b's zero is tuned (A457);
- seed readings sit slightly above the L-only walk at 3.747 and 3.749, and the frozen NOT L ALONE stands;
- quadratic seed balls would need b = 0 natively and a of order ½–1.

**Assumptions:** No new entry from me. The finding's proposed entry on Lamperti should say that the test applies to the
L-only model, not to the weave. The stored walk visits short selvages more than the model at 3.748–3.749 (W; my height
comparison).

**Scaffolds:** My checks add:
- the probe weights 3.600, 3.700, 3.800 and 3.900 (A457, hand-set) and 16 short tapes each;
- my L-only simulator, which shares the study's scaffolds: drift averaged per bin, floor 4, one c per weight, no spread in
  step counts;
- the sweep's per-bin drift a·ln 2/2ᵏ with c = 0.59.

Claim 1 was tested under three alternative clocks; only the harmonic one holds.

## Files

- Report: `research/SELVAGE-WALK-20261218-001/referee-R1/report.md`.
- Code: `research/SELVAGE-WALK-20261218-001/referee-R1/code/` — `load.py` (run first; writes `outputs/cache.pkl`, 40 MB,
  removed after use), `claim1.py`, `claim2.py`, `zero_fit.py`, `rwalk.c`, `calib.py`, `calib2.py`, `a_sweep.py`,
  `probe_weights.py`.
- Build:
  - `gcc -O3 -march=native -o outputs/rwalk code/rwalk.c -lm`;
  - `g++ -std=c++20 -O3 -Wall -Wextra -pedantic research/WEAVE-ROOTS-20261218-001/code/weave_roots.cpp -o outputs/weave_roots`.

  Both binaries were removed after use (regenerable).
- Outputs: `claim1.json`, `claim2.json`, `calib.json`, `calib2.json`, `a_sweep.json`, `probe_3700_3800.json`,
  `probe_3600_3900.json`, `probe_drift_bins.json`. The last is the drift bins of the 64 probe tapes. The raw tapes were
  removed; they regrow from the stated seeds in about four minutes.
