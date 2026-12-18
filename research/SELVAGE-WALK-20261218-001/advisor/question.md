# SELVAGE-WALK-20261218-001: holes in the design before I freeze it

I am the author of a short analysis on stored data, briefed in
`research/SELVAGE-WALK-20261218-001/brief.md`. It tests your direction 2 of
`research/MENU-TREE-20261218-001/advisor_close_answer.md` (section A, item 2): the rough weave's
shells near 3.748 are set by the selvage walk. Data: `research/WEAVE-ROOTS-20261218-001/raw/heldout/w<w>_t<tape>.jsonl.gz`
(48 tapes per weight at 3.747, 3.748, 3.749; four rows per file at 250k, 1M, 4M, 16M names). The 16M row stores
`selvage_trajectory_every_4096` (L right after the birth of name 4096·i), `selvage_block_minimum_4096` (exact least L in each
block of 4096 births), `seed_shells` (the full seed shell vector), `drift_bins` (writes, Σ C/L, Σ μ binned by ⌊log₂ L⌋ before
each write; μ = (L − λC)/(L + λC) is the exact conditional change), and every root's birth index, `from_seed` and
`selvage_at_birth`. Height h = `seed_set.eccentricity` at each checkpoint. Driver: `research/WEAVE-ROOTS-20261218-001/code/weave_roots.cpp`.
I have not computed anything on these data yet (I looked at one file's structure: tape 16 at 3.747).

## My draft design

- **R1, height against Σ dn/L.** Per history T(n) = Σ_i Δ_i / L_i over the trajectory (Δ_i = births in block i), c = h/T.
  "Shells set by L" (I-1) holds at a weight if Spearman(h, T) at 16M ≥ 0.8 across 48 histories, the slope of ln h on ln T lies
  in [0.8, 1.25], IQR(ln c) ≤ ½ IQR(ln h), and the medians of c(1M)/c(16M) and c(4M)/c(16M) lie in [0.8, 1.25].
- **R1b, shells against L at birth** (I-2). If dh/dn = c/L then S(h) ≈ L(n_h)/c. For every distinct single-name root born at
  n ≥ 65,536 whose `from_seed` lies below the least selvage step count at 16M (a completed, frozen shell): ρ = c·S(h_v)/L_v.
  Holds if pooled Spearman(S(h_v), L_v) ≥ 0.8 and median log₂ ρ in [−0.5, 0.5].
- **R2, height per factor-two band of L.** share_k = Σ_{L_i ∈ [2^k, 2^{k+1})} (Δ_i/L_i) / T; mean over histories. "Equal" if
  max/min over bands 2⁴…2⁹ ≤ 1.5 (a reflected driftless walk run 3.2×10⁷ writes gives 1.18 by the local-time formula).
  Also the return share: the part of T built at L < 128 after the history first reached L ≥ 1024.
- **R3, drift.** On pooled bins k ≥ 4, x_k = ln 2 / 2^k (mean of 1/L over a bin): model 1 μ̄ = a·x + b (all bins with ≥ 10⁴
  writes), model 2 μ̄ = a·x on 16 ≤ L < 256 (your arithmetic). WLS with bootstrap-over-histories variances; 95% intervals by
  resampling histories. Lamperti crossover L* = (½ − a)/b when b > 0.
- **Regime clauses (yours, unchanged), my operational reading.**
  - At 3.748: a (model 2) in [0.0025, 0.01], upper bound < 0.05; and ≥ 24/48 histories return to L < 128 (block minimum) at
    some birth ≥ 4M after having reached L ≥ 1024.
  - Below, at 3.747: fewer late returns than at 3.748, median L(16M)/L(4M) ≥ 2, and median Δh(4M→16M)/Δh(1M→4M) ≤ 1.25
    (height growing by a fixed amount per fourfold names, as for exponential balls; d-fold power balls give 4^{1/d}).
  - Above: a new arm of 16 tapes at 3.754 (new seed namespace, unchanged driver, ~5 min): b < 0 with interval below zero and
    median height slope 4M→16M ≥ 0.85 (the fine grid's 3.754 gave 1.000 on other tapes).
- **Stop rule (yours):** I-1, I-2 and all regime clauses hold → record the mechanism, park rough weaves for G1. I-1 or I-2
  fails → "the shells are not set by L alone". A regime clause failing with I-1, I-2 holding → reported as such.

## Holes I see — please give counterexamples and checks, not verdicts

1. **Which weight is "at the zero-drift weight"?** The stored drift on long selvages is positive at 3.747 and 3.748 and near
   zero at 3.749 (`results/heldout_tables.md`, "Selvage walk": compensator 2.37, 1.76, 0.95 ×10⁻⁴; bins at L ≥ 256 +1.6…+3.0,
   +0.5…+2.4, −0.2…+0.4 ×10⁻⁴). So 3.748 is below the zero by these readings, yet your clause puts "keeps returning, a ≈ 0.005"
   at 3.748. My reading: μ(L) ≈ a/L + b(λ), with a ≈ 0.005 at all three weights and b(λ) setting the regime; by Lamperti's test
   (2Lμ vs the second moment 1) any b > 0 makes the walk transient beyond L* ≈ (½ − a)/b ≈ 3,800 at 3.748. Is scoring "at" at
   3.748, "below" at 3.747 and "above" at 3.754 a fair reading of your clauses, or should "at" be 3.749?
2. **Equal shares do not discriminate.** A ballistic runaway (L ≈ 2bn) also builds equal height per factor-two band of L (dn/L =
   dL/(2bL)). So equal shares cannot tell returns from runaway; I lean on the return share and the late-return count. Is there
   a sharper reading in the stored data?
3. **F9 as evidence against.** With a ≈ 0.005, the shell walk read in step count is (I think) a squared Bessel process of
   dimension 4a ≈ 0.02 (Lamperti's time change: drift a per unit height, variance ∝ L). Its mean grows linearly but its median
   stays near the floor, so the median seed reading staying near 1.4 (F9 failing) is what a ≈ 0 predicts, and F10's mean−median
   gap too. Is F9 evidence against the mechanism, or only against the a ≈ 1 (survival-conditioned) picture? Check my
   time-change arithmetic.
4. **Lamperti's test as I will state it:** for a walk on the positive integers with bounded jumps, μ₁(x) = E[ΔX | X = x] and
   μ₂(x) = E[ΔX² | X = x], it is recurrent if 2xμ₁(x) ≤ μ₂(x) + O(1/log x)-type margin and transient if 2xμ₁(x) ≥ (1+ε)μ₂(x)
   eventually (Lamperti 1960, J. Math. Anal. Appl. 1). Here μ₂ = 1 exactly. Correct me if the statement is off.
5. **Thresholds.** Are the cut-offs above (0.8, [0.8, 1.25], ½ IQR, 1.5, 24/48, 1.25, 0.85) sensible, and is any reading
   circular (T and h both grow with time; R1b's c comes from R1)?

Nothing here bears on SAT, factoring or cryptography.
