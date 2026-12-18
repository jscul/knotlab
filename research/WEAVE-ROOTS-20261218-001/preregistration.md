# Preregistration: separating age and root choice near closing weight 3.748

Status: Frozen at 2026-12-18T03:08:52Z, before any study tape was grown. Changes after this line are listed under Deviations in finding.md.

## Question

At closing weight 3.748 (scaffold A457) the earlier fine-weight study found protected step balls about grown names with
exponents 1.812 to 2.395, inside the registered quadratic band, while the same reading about the seed set failed
(1.576 and 0.988 at 32→64 and 64→128 steps on the validation tapes). Two things differ between those roots: the seed is
the oldest region of the weave (its age), and it is the starting knot read as one three-name set (the choice of root).
This study separates the two on new tapes. If the seed-based and grown-root readings fall into one quadratic band on
held-out tapes, that is a candidate for plane-like growth (G1); if they stay apart, the transition is recorded as a jump.

## What is reused unchanged

- **Growth.** `experiments/ROUGH-CLOSING-WEIGHTS-20261206-001A/ROUGH-CLOSING-WEIGHTS-20261206-001A-E001_closing_weights/accretion.cpp`
  (SHA-256 `517daded10be13dc113558695ac2e40cbdfd3f66d38ccc931d18ff62616f4034`, the hash frozen in the earlier contract) is
  included unchanged by the new driver `code/weave_roots.cpp`, exactly as `fine_accretion.cpp`
  (SHA-256 `15bb059cb88216b46e0fde19e7589946421047b5b371d712d3de02d4f24dda2d`) includes it: the weight w/1000 is reduced to
  p/q, `Random(seed)`, `Growth(horizon,false,false)`, `step(rng,p,q)` until the checkpoint, the same peak tracking. The law is
  A454's local accretion with A457's closing weight: each singly held pair offers one fresh name at weight one, each distinct
  eligible old knot is written at weight λ.
- **Registered fields.** The driver prints the registered checkpoint record field for field (seed set, the two grown names of
  lowest fixed SplitMix rank, the deepest name, their full step-ball curves and clearances). Before any study tape, its output
  equalled the output of the rebuilt `fine_accretion` on every registered field at five weight/seed/size triples on a
  separate equality namespace (`WEAVE-ROOTS-20261218-001|equality|a..e`; weights 3.748, 3.747, 3.749, 1, 8; up to 1M names).
- **Validator.** `job.validate` of the earlier experiment (`job.py`, SHA-256 `622c6ade…b7b4`) checks every new row.
- **Reading.** The local exponent, protection rule, per-tape median and order-statistic interval are those of
  `research/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/analysis.py` (SHA-256 `2a9e1dfa…2734`; `root_slopes`, `interval`,
  `grades`), copied into `code/analysis.py` and applied to the added root groups.

## What the driver adds (measurement only; growth consumes no measurement draw)

- The selvage length (the number of singly held pairs, equal to the number of names on the selvage) right after the write that
  gave each name: `selvage_at_birth[v]`; the three seed names get 3.
- Root groups chosen at each checkpoint: the three seed names singly; and eight roots in each of seven fixed birth-index
  epochs E1 = [3,64), E2 = [64,512), E3 = [512,4096), E4 = [4096,32768), E5 = [32768,262144), E6 = [262144,2097152),
  E7 = [2097152,16777216), intersected with the current roster, chosen as the eight names of lowest rank under
  `mix(seed ^ 0x6a09e667f3bcc908 ^ v)` (a new fixed hash; names are numbered in birth order, so v is the birth index). A
  completed epoch keeps the same eight roots at every later size.
- For every added root, and again for the seed set: the step ball to radius 512 (counts at radii 0–16, every power of two
  and the last radius; whether the whole roster was reached), its distance to the nearest selvage name (clearance) and to the
  seed set, and at every power-of-two radius the least and largest birth index in the ball and the least and median
  selvage-at-birth over the ball's names.
- At the last checkpoint, the selvage length at every 4096th birth and its least value in each block of 4096 births.
- Independent replay before any study tape (`code/verify_small.py`): at 20,000 names on three separate seeds
  (`WEAVE-ROOTS-20261218-001|replay|p,q,r`; weights 3.748, 3.747, 1) a plain-Python rebuild from the archived producer's
  chronological roster reproduced every added count, birth span, selvage-at-birth value, epoch selection, clearance and
  distance from the seed (108 roots).
- Added after the advisor's consultation (below), still before any study tape: per ball and power-of-two radius, the least and
  largest step count from the seed set over the ball's names, the number of the ball's names at the root's own step count
  from the seed (its own shell), and the mean seed shell size over the step counts the ball spans; the seed step counts of
  the selvage names (least, quartiles, largest); the writes binned by ⌊log₂ L⌋ before each write, with summed C/L and summed
  conditional selvage change μ = (qL − pC)/(qL + pC) (C = eligible old knots, λ = p/q); the full seed shell vector at the last
  checkpoint; and two late root groups (below). The replay check was extended to all of these, including the binned writes
  against the archived producer's `replay` menus at 16,384 names, and passed; the equality check was rerun and passed.

## Weights, tapes, sizes and split

- **Weights:** 3.747, 3.748, 3.749 (3.748 and its two neighbours on the earlier fine grid). 3.748 reduces to 937/250, its
  neighbours stay over 1000, so the random streams differ from the first write: histories are paired only within a weight
  (different root groups on the same history), never across weights.
- **Tapes:** seed = the big-endian first eight bytes of SHA-256 of `WEAVE-ROOTS-20261218-001|accretion|tape_XX`,
  XX = 00…63. All 64 seeds are distinct and none occurs in any file of `experiments/`, `artifacts/` or `research/` for the
  ROUGH-* and FIFTH-JOIN-* lines (searched, including compressed files). Timing, equality and replay runs used the separate
  namespaces `|timing|`, `|equality|`, `|replay|` and are excluded.
- **Split:** discovery tapes 00–15 (16 tapes), held-out tapes 16–63 (48 tapes). Each tape is grown at all three weights.
  Discovery is used only to check the pipeline, to fit the covariate curve and to nominate a threshold epoch; both are sealed
  in `results/discovery_sealed.json` before any held-out tape is grown. Every grade, contrast and prediction is scored on
  held-out tapes only.
- **Checkpoints:** 250,000, 1,000,000, 4,000,000 and 16,000,000 names (the three seed names included) on every tape.

## Root groups (at each checkpoint)

| Group | Roots | Role |
| --- | --- | --- |
| SEED_SET | {0,1,2} as one set (registered) | seed-based reading of the brief |
| SEED_SINGLE | names 0, 1, 2 each alone; per-history median | set against single root |
| GROWN_HASH | the registered two lowest-hash grown names (birth index nearly uniform on [3,N)) | grown-root reading of the brief |
| DEEPEST | the registered deepest name | reported only |
| E1…E7 | eight roots per birth-index epoch (stated ages) | age profile |
| LATE_NARROW | up to eight names born at or after 2²⁰ names whose selvage length at birth was below 128, lowest rank under salt `0xbb67ae8584caa73a` | late region built while the selvage was short |
| LATE_WIDE | up to eight names born at or after 2²⁰ names whose selvage length at birth was at least 2,048, salt `0x3c6ef372fe94f82a` | late region built while the selvage was long |

The seed region is necessarily built while the selvage is short (it starts at three). LATE_NARROW matches the seed on that
and differs in age and place; LATE_WIDE matches LATE_NARROW in age and differs in selvage length. This 2×2 (early/late ×
short/long selvage, with early/long impossible) replaces the draft contrast of E1 against the seed, which the advisor showed
is no contrast (E1's balls are the seed's balls shifted by a few steps).

## Readings (registered, unchanged)

α(r) = log₂[(B(2r)−s)/(B(r)−s)], s the number of roots. Protected iff 2r ≤ eccentricity (for a truncated ball: 2r ≤ the
radius reached), B(2r) ≤ N/4 and 2r < the distance to the nearest selvage name. Per history: the median over the group's
protected roots; across histories: the median, with the registered `interval()` (most central order interval with ≥ 95%
coverage); at least eight eligible histories per cell. The **registered quadratic grade**: all of the registered eight cells
— (1M, 16→32), (1M, 32→64), (4M, 16→32), (4M, 32→64) and (4M, 32→64), (4M, 64→128), (16M, 32→64), (16M, 64→128) — have
a median in [5/3, 2.4]. On one cohort (4M, 32→64) repeats, so seven distinct cells; the band and the threshold of eight
eligible histories are unchanged. Secondary windows at 16M: 128→256 and 256→512 for every group, and 512→1024, 1024→2048 for
the seed set (from its registered full curve). Beside every median: the mean of the per-history values, the pooled ratio
log₂[Σ(B(2r)−s)/Σ(B(r)−s)] over protected roots, the number of histories individually in the band, the number of protected
roots and their mean selvage length at birth.

## Decision rules (held-out tapes)

**Stop rule of the brief, at 3.748** (also reported at 3.747 and 3.749):
- SEPARATION, if the paired per-history difference GROWN_HASH − SEED_SET at (16M, 64→128) has |median| ≥ 0.25 and an
  order-statistic interval at coverage ≥ 1 − 0.05/3 (a Bonferroni family over the three 16M windows 16→32, 32→64, 64→128;
  the other two are reported) that excludes zero. SEPARATION takes precedence: two readings that each touch the band but
  differ by a resolved quarter are not one band.
- ONE BAND WITH PLATEAU (the G1 candidate), if not separated, both groups pass the registered grade, and both also have all
  five 16M windows 16→32 … 256→512 in the band (adopted from the advisor: at 3.740–3.747 grown readings lie at 2.22–2.43
  while the heights grow at slopes 0.13–0.19, so a band crossed on the way down is not a G1 candidate).
- ONE BAND WITHOUT PLATEAU (recorded, not a candidate), if both pass the grade but the plateau fails.
- INCONCLUSIVE otherwise.
Per the brief: SEPARATION means the transition near 3.748 is recorded as a jump rather than a quadratic regime.

**Attribution: age or root choice**, at (16M, 64→128) primary and (16M, 32→64) secondary, paired within a history, pooled
over the three weights (each weight also reported). A contrast is SEPARATED if |median| ≥ 0.25 and its ≥ 95% interval
excludes zero; MATCHED if its interval lies inside [−0.30, 0.30]; otherwise UNRESOLVED; fewer than eight pairs is UNRESOLVED.
- SELVAGE (age acts only through the selvage length when the region was built): LATE_NARROW − SEED_SET MATCHED and
  LATE_WIDE − LATE_NARROW SEPARATED upward.
- START (the seed region differs at matched selvage length; root choice matters): LATE_NARROW − SEED_SET SEPARATED and
  LATE_WIDE − LATE_NARROW MATCHED.
- BOTH, NEITHER or UNRESOLVED as the two verdicts say. E1…E7 against the seed are reported descriptively only.

**Covariate curve (advisor's primary age variable).** For every distinct single-name root with a protected 16M reading:
x = log₂(2r / S̄), S̄ the mean seed shell size over the seed step counts its ball B(2r) spans (for the seed set S̄ =
B(2r)/(2r+1)). Discovery fits the median α in bins of x of width 0.5 (bins with at least five roots), with and without the
birth epoch as a second key, separately for windows 16→32, 32→64, 64→128, pooled over the three weights; sealed. On held-out:
the median absolute error of each fit, and the seed set's residual α_seed − curve(x_seed) per history (MATCHED/SEPARATED as
above). Also reported: Spearman correlations of α with x, with log₂ of the median selvage-at-birth over B(2r) and with
log₂ of the root's own selvage at birth; the own-shell fill share by bin of x.

**Epochs.** The epoch band: the three 16M windows 16→32, 32→64, 64→128 all in the band (E6 and E7 have no 1M cell, so the
registered seven-cell grade is undefined for them). Discovery nominates, at 3.748, the oldest epoch from which every younger
epoch passes; held-out tests that every epoch from it passes and every older one fails.

**Selvage walk.** Per weight: the compensator drift 1 − 2Δ(expected closes)/Δ(writes) over 4M→16M per history; the binned
mean C/L and mean μ by ⌊log₂ L⌋; 1/E[C/L | L ≥ 1024] (the weight at which the closing and fresh chances balance at long
selvage); μ at L < 128; the spread of seed step counts over the selvage names.

## Predictions (frozen; held-out; 3.748 unless stated)

Odds are mine after reading the advisor's; where they differ the advisor's are given. Scored mechanically by
`code/evaluate.py`; a reading the data cannot supply is scored "not available".

| # | Prediction | Odds (advisor) |
| --- | --- | --- |
| F1 | SEED_SET fails the registered grade | 0.95 (0.95) |
| F2 | GROWN_HASH passes all seven cells | 0.40 (0.40) |
| F3 | GROWN_HASH − SEED_SET at (16M, 64→128): median ≥ 0.3, interval above zero | 0.90 (0.92) |
| F3b | The stop rule returns SEPARATION | 0.85 |
| F4 | GROWN_HASH median at 16M exceeds its 4M median at each of 16→32, 32→64, 64→128 | 0.60 (0.75) |
| F5 | GROWN_HASH 256→512 at 16M below 5/3 | 0.85 (0.85) |
| F5′ | GROWN_HASH 128→256 at 16M below 5/3 | 0.45 (0.45) |
| F6 | Roots with 2r/S̄ < 0.05 read a pooled median ≥ 2.2 at 32→64 | 0.80 (0.80) |
| F7 | Adding the birth epoch to the x curve improves the held-out median absolute error by < 0.1 at 32→64 and 64→128 | 0.60 (0.60) |
| F8 | The seed set's residual from the x curve at 64→128 has |median| ≤ 0.25 | 0.50 (0.50) |
| F9 | SEED_SET 512→1024 and 1024→2048 medians at 16M each exceed its 64→128 median by ≥ 0.3 | 0.20 (0.75) |
| F10 | SEED_SET mean per-history exponent at (16M, 64→128) exceeds its median by ≥ 0.3 | 0.30 (0.50) |
| F11 | Within a root, α(32→64) − α(64→128) has Spearman > 0.3 with 1/S̄ at radius 128 | 0.50 (0.70) |
| F12 | 1/E[C/L ∣ L ≥ 1024] lies in [3.747, 3.751] at each weight | 0.70 (0.70) |
| F13 | GROWN−SEED, LATE_NARROW−SEED and LATE_WIDE−LATE_NARROW at (16M, 64→128) have the same signs at 3.747 and 3.749 | 0.70 (0.70) |
| P5 | Epoch medians rise with epoch: Spearman ≥ 0.5 at each of the 16M windows 16→32, 32→64, 64→128 | 0.80 (0.80) |
| P6 | α rises with log₂ of the root's selvage at birth: pooled Spearman > 0.2 at each of those windows | 0.85 (0.85) |
| P9 | Median compensator drift 3.747 > 3.748 > 3.749, and positive at 3.747 | 0.80 |
| A1 | Attribution at 64→128: SELVAGE 0.55, START 0.15, BOTH 0.10, NEITHER 0.05, UNRESOLVED 0.15 | — |
| N1 | If discovery nominates a threshold epoch, held-out confirms it | 0.50 |

Why my F9 and F10 differ from the advisor's: pooling the stored seed curves of the earlier validation tapes over all fine
weights 3.740–3.760 at 16M (336 tapes; exploratory, not this study's data), the seed median was 1.29–1.41 at every window
from 16→32 to 1024→2048 with no rise, and the mean exceeded the median by 0.15–0.36 (0.21 at 64→128).

## Compute plan and cut rule

Timed on the excluded timing namespace: one 16M case takes 21.8 s at 3.749, 33.9 s at 3.748 and 82.7 s at 3.747 with three
running together, peak 2.72 GiB each. Three workers inside one `systemd-run --user --scope -p MemoryMax=12G` scope. Estimated
wall: discovery 16 tapes ≈ 12 min; held-out 48 tapes ≈ 37 min. If the held-out run passes one hour, it is cut to the
completed prefix of tapes in index order; unfinished tapes are reported as not run. A failed or timed-out case (600 s) is
reported, never imputed.

## Scaffolds

- A457: the closing weights are supplied by hand; nothing in the law selects 3.748. Every result is about these three weights.
- The single seed knot, the tapes, checkpoint sizes, radius windows, the quadratic band and its 20% tolerance (registered
  earlier), the epoch edges, the eight roots per group, the selvage thresholds 128 and 2,048 for the late groups and the
  2²⁰ birth cut, the effect floor 0.25 and match width 0.30, the bin width 0.5 and the truncation of added balls at 512 steps.
- Step balls count co-knotted steps on the meeting pattern, not bond distance read from the allowed states.

## Advisor consultation (one, before the freeze)

Asked of Opus 5.5 at maximum effort (standing in for Fable 5.2) with `/tmp/advisor/ask_opus.sh weave-roots`, ticket
`20261218T023601Z-weave-roots`; question and answer kept in `advisor/`. It read the brief, the earlier design, finding,
analysis code, producer and grid, and ran nothing. What it said, what I checked, and what I adopted:

| Point | Checked | Adopted |
| --- | --- | --- |
| The selvage is one cycle and each write changes its length by exactly one; closed names never change, so a protected ball is frozen | Yes, against `accretion.cpp` (a closed name has no singly held pair, so it is neither a fresh-pair end, a centre nor a partner) | Used to read repeated seed cells as one history |
| The earlier grown pass at 3.748 sat within 0.02 of the 2.4 edge in two cells (2.380, 2.395) | Yes, finding.md gives 2.380 and 2.395 | F2 at 0.40 |
| E1 against the seed is no contrast (E1's balls are the seed's, shifted) and the 5-of-7 rule counts frozen repeats | Agreed | Replaced by the late narrow/wide 2×2, one primary window, an effect floor of 0.25 |
| A grown pass is not two-fold growth: 3.740–3.747 read 2.22–2.43 with height slopes 0.13–0.19 | Yes, grid.md | ONE BAND counts as a G1 candidate only with the plateau |
| Mixtures across tapes; medians of skewed exponents | — | Tapes individually in band, mean and pooled ratio reported |
| Protection selects older roots within an epoch | — | Protected counts and their mean selvage at birth reported |
| Pairing across weights is only nominal (937/250 against /1000) | Yes: gcd(3748,1000) = 4, gcd(3747,1000) = gcd(3749,1000) = 1 | Pair within a weight only |
| "Youngest passing epoch" should be the oldest from which all younger pass; E6, E7 have no 1M cell | Agreed | Epoch band on three 16M windows; nomination as stated |
| Primary age variable x = 2r/S̄; birth index only as a residual | — | Covariate curve fitted on discovery, tested on held-out (F6–F8) |
| Checks: drift against L, selvage record, seed shells and selvage spread, own-shell fill, BFS can stop at 2r_max | — | All added to the driver (driver-only, no random draw; write hash guards growth) |
| Mechanism: Lamperti's time change (branching run on the clock "names so far"): zero drift ⇔ critical branching, quadratic seed balls in mean; positive drift ⇔ exponential; negative ⇔ bounded shells and chain-like readings. The literature's uniform infinite causal triangulation as the matching model; peeling of random planar maps does not match (its perimeter jumps) | Recalled, not opened by the advisor; I have not opened them either | Recorded as an intuition to test (F12, P9, μ at small L), not as evidence |
| Predictions F1–F13 with odds | — | Frozen as above; F9 and F10 at lower odds from the earlier pooled seed curves |

Nothing in the answer bears on SAT, factoring or cryptography. The advisor added one consultation entry to
`docs/ADVISOR_HIVEMIND.md` and committed it itself through the shared script; this study edits no file outside its folder.
