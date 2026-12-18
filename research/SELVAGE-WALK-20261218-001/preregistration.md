# Preregistration: is the rough weave's height set by the selvage walk near closing weight 3.748?

Status: FROZEN at the time recorded in `frozen.json`, before any reading below was computed on a study history and before
the new tapes at 3.754 were grown. Changes after the freeze go under "Deviations" in finding.md.

## Question

WEAVE-ROOTS-20261218-001 found that near closing weight 3.748 (scaffold A457), step-ball readings follow radius against
the local shell size, and that the grown roots' quadratic band is crossed on the way down. The advisor reads the cause as
the selvage walk (`research/MENU-TREE-20261218-001/advisor_close_answer.md`, section A, item 2):
- each write changes the selvage length L by exactly one;
- its drift on short selvages is about 0.005/L, far below the 0.5/L that Lamperti's test needs for the walk to leave short
  selvages;
- if shells are laid in proportion to L, height grows like the sum of dn/L.

This study tests that reading on the stored histories, with a small new arm and a simulated walk whose drift depends on
L alone.

## What I had seen before the freeze

- **WEAVE-ROOTS records.** I read its finding, preregistration, referee report, code and tables
  (`results/heldout_tables.md`, including the binned drift by ⌊log₂ L⌋, the compensator drift, and the median heights and
  selvages).
- **The fine-weight grid** of FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A (`grid.md`: height slopes and current selvages
  at 3.740–3.760).
- **One study file's structure:** `raw/heldout/w3747_t16.jsonl.gz`. At 16M names its height is 2,028 and its selvage 21,809.
  Its first trajectory entry is 3.
- **Four timing histories at 3.754**, on the separate namespace `SELVAGE-WALK-20261218-001|timing|a…d`. I used them to time
  the runs and to test the whole pipeline. The test printed their readings: at 3.754, γ̂ ≈ 1.03, seed α(4096→8192)
  ≈ 1.19, and short-selvage a < 0. These four are not study data, and none of them enters any result.
- **No study reading had been computed** before the freeze: T, c, γ̂, the band shares, the returns, the fits of a and b, the
  synthetic seed, the calibration.

## Data

- **Primary.** The 48 held-out histories per weight of WEAVE-ROOTS-20261218-001 at 3.747, 3.748 and 3.749 (tapes 16–63),
  in `research/WEAVE-ROOTS-20261218-001/raw/heldout/`.
- **Replication.** The 16 discovery histories per weight (tapes 00–15). They are reported, not scored.
- **New arm above the zero-drift weight.** 16 new tapes at 3.754.
  - Driver: the WEAVE-ROOTS driver, unchanged. It includes the archived kernel `accretion.cpp` unchanged. Hashes are in
    `frozen.json`.
  - Checkpoints: 250,000, 1M, 4M and 16M names.
  - Seeds: the big-endian first eight bytes of SHA-256 of `SELVAGE-WALK-20261218-001|accretion|tape_XX`, XX = 00…15. This
    namespace is new.
  - Validation: every row passes the archived validator and WEAVE-ROOTS's checks of the added fields
    (`code/run_above.py`).
  - Why the arm: no stored weight lies above the zero of the long-selvage drift. The advisor's third clause needs one.
  - Why 3.754: it is the first fine weight whose validation height slope from 4M to 16M was 1.000 on other tapes.
- **Stored per history.** Each history stores:
  - L_i, the selvage length right after the birth of name 4096·i;
  - m_i, the exact least L over block i;
  - the seed shells S(h), and the least step count of the selvage names (below it every shell is complete and frozen);
  - the drift bins, cumulative from the first write, at every checkpoint: writes, Σ C/L and Σ μ, where μ = (L − λC)/(L + λC)
    is the exact conditional change of L;
  - for every single-name root, its birth index, its step count from the seed and its selvage length at birth.

  Height h(n) is the seed set's eccentricity. Every write is ±1, and the stored walk never returns below L = 4 after its
  first write (bin 1 holds one write per history).

## Readings (`code/analysis.py observe`)

- **R1 · Height increments against clock increments.**
  - The clock: ΔT(a→b) = Σ_i (names of block i inside [a, b)) / L_i. Block 0 is dropped: its sample is the seed knot's 3,
    an offset of about 1,200 (the advisor's correction).
  - Per history, take Δh and ΔT for 250k→1M, 1M→4M and 4M→16M, and c = Δh/ΔT.
  - Per weight, at 4M→16M:
    - Spearman(Δh, ΔT) across histories;
    - the slope of ln Δh on ln ΔT;
    - IQR(ln c) against IQR(ln Δh);
    - Spearman(c, L(16M)).
  - The median over histories of c(1M→4M)/c(4M→16M).
- **R1b · Shells against the selvage at birth, on roots.** Roots born at n ≥ 65,536 whose step count lies in the frozen
  region give ρ = c·S(h_v)/L_v, with c the history's own 4M→16M value. This is reported by factor-eight epochs of birth
  index only. The late groups are excluded, because they are selected on L_v.
- **Mapping check.** The cumulative names up to a root's step count, Σ_{h ≤ h_v} S(h), against its birth index v, as a
  median ratio.
- **I-2 reading · γ̂, height counted from the shells themselves.**
  - Each frozen shell h is placed at the block of the midpoint of its cumulative name range. It is counted in the band
    ⌊log₂ L⌋ of that block's sample.
  - Per band, H_k is the number of such shells, pooled over the histories of a weight. T_k is the clock over the same
    blocks (block 0 excluded).
  - If dh = c·dn/L^γ, then H_k/T_k ∝ L^{1−γ}. So γ̂ = 1 − the slope of ln(H_k/T_k) on ln(2^k·√2).
  - The fit uses bands k ≥ 8 with ≥ 200 pooled shells. Finer bands are not resolved by samples taken every 4,096 names,
    because the walk moves about ±90 within a block.
  - 95% interval: 2,000 resamples of histories (seed 20261218).
- **R2 · Band shares.** The share of the clock in each band, the height counted from shells in each band, and H_k/T_k per
  band are all reported. All three regimes give equal shares in the bands below their scale, so shares are reported and not
  scored.
- **Returns.**
  - Among histories with L(4M) ≥ 1,024: whether some block starting at or after 4M names has m_i < 128 (a late return).
  - The number of returns per history: blocks with m_i < 128 after an earlier sample ≥ 1,024, re-armed by the next such
    sample.
  - Late small shells: frozen shells laid after 4M names with fewer than 100 names.
- **Seed readings from the shells.** α(r) = log₂[(B(2r) − 3)/(B(r) − 3)] with B(r) = Σ_{h ≤ r} S(h). The seed-set ball is
  exactly the union of its first shells. The readings are taken at r = 16, 32, …, 8192, only where 2r lies below the least
  selvage step count (frozen). Per weight: median and mean over histories.
- **R3 · Drift.** Bins are pooled over the histories of a weight, separately for the whole run, for 0→4M, and for 4M→16M
  (cumulative bins differenced).
  - Model 1: μ̄_k = a·x_k + b, with x_k = ln 2/2^k, on bins k ≥ 4 with ≥ 10⁴ writes and ≥ 8 contributing histories.
  - Model 2: μ̄_k = a·x_k on bins 4–7.
  - Both are weighted least squares with 1/variance weights from 2,000 resamples of histories, and 95% intervals from
    refitting each resample.
  - b̂₈ is the writes-weighted mean μ̄ over bins k ≥ 8, the plain long-selvage drift, with its resampled 95% interval.
  - τ = b̂₈²·W, with W the median writes of a whole history. Only for τ ≳ 1 can the drift outrun the walk's spread within
    the run.
  - The gap μ̄_k − f(ρ̄_k), with f(ρ) = (1 − λρ)/(1 + λρ), is reported. It is about λ²·Var(C | L)/(4L²) and shows that μ
    depends on C as well as L.
  - The compensator drift of WEAVE-ROOTS is not used. It includes the push at the floor: a reflected walk with no drift
    gives 0.94×10⁻⁴, the value recorded at 3.749.

## The walk with a drift that depends on L alone (`code/lwalk.cpp`, `analysis.py simulate`)

- **The walk.** Each write is a birth (L + 1) with chance (1 + μ̄_k)/2 and otherwise a close (L − 1). At L ≤ 4 the write is
  a birth.
- **Drift table.** μ̄_k is the whole-run pooled held-out bin of the weight. A bin with < 10⁴ writes takes the nearest lower
  qualifying bin.
- **Synthetic histories, from scratch.** 4 per observed history (192 per weight; 64 at 3.754), each to 16M names.
  - Each birth gets the step count 1 + ⌊c·T⌋, with T = Σ 1/L over births and c the weight's median 4M→16M value from R1.
  - They are sampled exactly like the driver: every 4,096 names, with exact block minima.
  - Readings: the seed readings α(r), with the frozen region taken as 2r ≤ h − 40; late returns; L ratios; late small
    shells.
- **Floor variant.** The same, with the floor at L ≤ 8. This is reported as a sensitivity check.
- **Calibration from each observed history's L(4M).** 20 replicates of the 12M births from 4M to 16M.
  - Expected number of late returns among histories with L(4M) ≥ 1,024, with its 95% range from the Poisson-binomial law.
  - The median of L(16M)/L(4M), with a 95% range from resampling one replicate per history.

## Lamperti's test (recalled, not opened)

- **Lamperti (1960, J. Math. Anal. Appl. 1, 314–330).** For a process on the half-line with bounded jumps, let
  μ₁(x) = E[ΔX | X = x] and μ₂(x) = E[ΔX² | X = x], with μ₂ bounded below. The process is recurrent if
  lim sup 2xμ₁(x)/μ₂(x) < 1 and transient if lim inf 2xμ₁(x)/μ₂(x) > 1.
- **The boundary forms** with a (1 ± θ)/ln x margin are later (Menshikov–Asymont–Iasnogorodskii 1995; Menshikov–Popov–Wade
  2016, chapter 3).
- **Positive recurrence** needs 2xμ₁ ≤ −(1 + ε)μ₂ (Lamperti 1963).
- **Here.** μ₂ = 1 exactly, so a drift a/L leaves short selvages only for a > ½. That is the same threshold as a Bessel
  process of dimension 1 + 2a crossing dimension 2. Under the time change dh = c·dn/L, the shell walk is a squared Bessel
  process of dimension 4a (dimension 2 at a = ½; 4 at a = 1, the survival-conditioned case).
- **A constant drift b > 0** makes the walk transient whatever a is.
- **Assumption, written down.** The test bounds the drift given the whole past, which here depends on C as well as L. It
  applies only to the walk averaged over its visits to each L. That assumes C/L settles faster than L moves. The
  calibration tests it.

## Predictions (the advisor's clauses) and how each is scored on held-out histories (`analysis.py score`)

- **The advisor's odds.** It gives about 0.6 that the mechanism holds, and names the failure of F9 as the evidence against
  it.
- **The advisor's revised view in this consultation.** The walk with no drift predicts a rise of 0.2–0.45 in the seed
  reading from r ≈ 100 to r ≈ 2,200, which the record does not show.
- **Which weight is "at".** The weight at the zero of the long-selvage drift is the one of 3.747, 3.748 and 3.749 with the
  smallest |b̂₈| (late bins).
  - This departs from the brief's literal "at 3.748". The stored bins put the zero near 3.749, and the advisor called "at
    3.748" a slip in its closing answer.
  - The literal reading at 3.748 is reported alongside.

| # | Clause | Rule | My odds |
| --- | --- | --- | --- |
| I-1 | Height grows like Σ dn/L | At each of 3.747, 3.748, 3.749, at 4M→16M: Spearman(Δh, ΔT) ≥ 0.8; slope of ln Δh on ln ΔT in [0.8, 1.25]; IQR(ln c) ≤ ½ IQR(ln Δh); median c(1M→4M)/c(4M→16M) in [0.8, 1.25] | 0.70 |
| I-2 | Shells are laid in proportion to L | γ̂ in [0.8, 1.25] at each of the three weights | 0.75 |
| I-3 | The seed's shells follow from L alone | The synthetic (floor 4) median seed reading lies within ±0.25 of the observed median at each window 64→128, 128→256, 256→512, 512→1024, 1024→2048, at each of the three weights | 0.30 |
| PA | At the "at" weight, a is far below ½ | Upper end of model 1's 95% interval for a (whole-run bins) < 0.05 | 0.85 |
| PB | At the "at" weight, the walk keeps returning to short selvages | ≥ ½ of the histories with L(4M) ≥ 1,024 have a late return (a walk with no drift gives about 2/3) | 0.60 |
| PC | Below the zero-drift weight, the walk runs away and step balls grow exponentially | At every weight with b̂₈'s interval above zero and τ ≥ 1 (none qualifying: not testable, so the clause does not hold): its late-return fraction is lower than the "at" weight's; median L(16M)/L(4M) ≥ 2.5 (a walk with no drift gives 2); median seed α(2048→4096) ≥ 2.4 and ≥ α(512→1024) + 0.5 | 0.45 |
| PD | Above it (3.754), the weave reads chain-like | Model 1 b (4M→16M bins, k ≥ 4) has its 95% interval below zero, and median seed α(4096→8192) in [0.8, 1.25] | 0.80 |
| W | The walk is set by L alone (Lamperti's premise; reported, not in the stop rule) | At each weight, the observed late returns and median L(16M)/L(4M) lie inside the calibration's 95% ranges | 0.55 |

**Reported, not scored:**
- Model 2's a at 3.748 against [0.0025, 0.01] (the literal "a ≈ 0.005"). The advisor showed that model 2, forced through
  zero, turns a constant b into a.
- Model 1 fits on the 0→4M and 4M→16M bins separately.
- The floor-8 synthetic.
- **Known, not predictions:** Δh ratio and height slopes. The record's slopes give a Δh ratio of about 1.05 at 3.747, and
  `grid.md` gives a slope of 1.000 at 3.754.

## Stop rule (the advisor's, as written) and my reading of it

"Stop if both hold: record the mechanism and park rough weaves for G1." Its clauses are:
- below the zero-drift weight, the walk runs away and step balls grow exponentially;
- at that weight, the walk keeps returning to short selvages (a ≈ 0.005, against Lamperti's ½);
- above it, the weave reads chain-like.

"Stop if either fails: the shells are not set by L alone; report it."

My reading, fixed here:
- **STOP-PARK** if I-1, I-2 and I-3 hold at all three weights (the shells are set by L alone) and PA, PB, PC and PD hold.
- **NOT L ALONE** if any of I-1, I-2 or I-3 fails at any of the three weights.
- **L-SET, CLAUSE FAILED** if I-1 to I-3 hold but a regime clause fails. The failing clause is named, and the decision to
  park is left to the orchestrator.

## Compute plan

| Step | Measured or estimated cost |
| --- | --- |
| One 16M case at 3.754 | 17.4 s and 2.66 GiB (timing namespace) |
| The 16 new cases, three at a time | About two minutes |
| One synthetic history of 16M names | About 0.2 s |
| 20 calibration replicates of 12M births | About 0.4 s |
| The whole simulation (1,280 synthetic histories and 3,840 replicates), six at a time | About two minutes |
| The readings over 208 stored files | About a minute |

Everything runs under `systemd-run --user --scope -p MemoryMax=12G`. A failed case is reported, never imputed. The raw
simulator output is not kept; it is regenerated from the stated seeds.

## Scaffolds

- **A457:** the closing weights 3.747, 3.748, 3.749 and 3.754 are supplied by hand; nothing in the law selects them.
- **Fixed by the earlier studies:** the single seed knot, the tapes, the checkpoints, and the sampling of L every 4,096
  names.
- **Readings:**
  - the thresholds 128 and 1,024 and the 4M cut for a return, and 100 names for a small shell;
  - the bands used for γ̂ (k ≥ 8, ≥ 200 shells), the fit bins and the even-spread x_k;
  - the 65,536-birth cut for roots;
  - the frozen-region rules (least selvage step count; h − 40 for the synthetic);
  - every numerical cut-off in the rules above.
- **The simulated walk:**
  - bin-averaged drift as a function of L alone;
  - the floor at 4 (8 as the variant);
  - a single c per weight;
  - step counts 1 + ⌊c·T⌋ with no spread.
- **Step counts** are counted on the meeting pattern (co-knotted steps), not as bond distance read from the allowed
  states.

## Advisor consultation (one, before the freeze)

| | |
| --- | --- |
| Advisor | Opus 5.5 at maximum effort, standing in for Fable 5.2 |
| Command | `/tmp/advisor/ask_opus.sh selvage-walk` |
| Ticket | `20261218T043901Z-selvage-walk` |
| Answer | `/tmp/advisor/20261218T043901Z-selvage-walk.answer.md`, copied to `advisor/answer.md` |
| Question | Copied to `advisor/question.md` |

It ran nothing. What it said, what I checked, and what I adopted:

| Point | Checked | Adopted |
| --- | --- | --- |
| The first trajectory entry is the seed knot's 3, a common offset in T | Yes: the driver gives names 0–2 the value 3, and the stored entry is 3 | Block 0 dropped; R1 on increments |
| The compensator drift includes the push at the floor; at 3.749 it equals a reflected walk with no drift (0.94×10⁻⁴) | Bins are cumulative from the first write (driver code); the arithmetic is not checked | b taken from the 4M→16M differenced bins; compensator not used |
| The zero of the drift is near 3.749, not 3.748; "at 3.748" was a slip | The record's bins agree | "At" weight chosen by smallest \|b̂₈\|; literal 3.748 reported |
| a ≈ 0.005 holds only at 3.748; the record supports \|a\| ≲ 0.04 | The record's L·μ̄ agree | a reported at every weight |
| Equal shares hold in all three regimes; height must be counted from the shells | Agreed | γ̂ from frozen shells; shares only reported |
| Late small shells and a calibration of the walk from L(4M) are sharper | — | Both added |
| Bands 2⁴–2⁶ are not resolved by the 4,096-name samples | Agreed | γ̂ on bands ≥ 2⁸ |
| F9: the walk with no drift and the floor push predict a rise of 0.2–0.45 in the seed reading; the record shows none; a synthetic seed decides | Its arithmetic is not checked | I-3 added to "shells set by L", with a synthetic seed from the walk with a drift that depends on L alone |
| Lamperti's statement, the boundary forms and the attribution | Recalled by both of us, not opened | Stated as above |
| Lamperti needs the drift given the past; μ depends on C | Agreed | Written as an assumption; the gap μ̄ − f(ρ̄) reported; calibration W |
| R1b pooled is confounded with age, and the late groups are selected on L | Agreed | R1b only by epoch, late groups excluded |
| Model 2 turns b into a; score only model 1's bound | Agreed | PA on model 1 |
| 24/48 late returns would fail under the model itself; condition on L(4M) ≥ 1,024; L ratio ≥ 2 is met with no drift | Agreed | PB at the "at" weight, conditioned; PC uses ≥ 2.5 |
| The Δh ratio at 3.747 and the slope at 3.754 are already in the record | Yes | Labelled as known |
| "Chain-like" only at radii above about S̄/2 | — | PD read at 4096→8192 |

Nothing here bears on SAT, factoring or cryptography.
