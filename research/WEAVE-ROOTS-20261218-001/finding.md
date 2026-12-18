# Seed and grown roots near closing weight 3.748: the readings stay apart, and the shell size explains most of the gap

## Question

The rough weave grows from one knot under A454's local accretion law with a closing weight λ supplied by hand (scaffold
A457). Near λ = 3.748 the earlier fine-weight study (FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A, the study of 21 fine
weights through sixteen million names) found protected step balls about grown names inside the registered quadratic band,
while the same reading about the seed failed. Two things set the seed apart: its age (it is the oldest region) and the
choice of root (the starting knot, read as one three-name set). This study separates them on new tapes. If the seed-based
and grown-root readings fall into one quadratic band on held-out tapes, that is a candidate for plane-like growth under G1;
if they stay apart, the transition is recorded as a jump.

## Frozen design

The design was frozen at 2026-12-18 03:08:52 UTC, before any study tape was grown
([preregistration](preregistration.md) · [input hashes](frozen.json)). In brief:

- **Growth.** The archived kernel
  `experiments/ROUGH-CLOSING-WEIGHTS-20261206-001A/ROUGH-CLOSING-WEIGHTS-20261206-001A-E001_closing_weights/accretion.cpp`
  (SHA-256 `517daded10be13dc113558695ac2e40cbdfd3f66d38ccc931d18ff62616f4034`) is included unchanged by
  [code/weave_roots.cpp](code/weave_roots.cpp). It uses the same growth loop as `fine_accretion.cpp`
  (SHA-256 `15bb059c…4dda2d`). The new driver adds measurement only. Its registered fields equalled the archived producer's
  output at five weight/seed/size triples ([check](code/check_equality.py)). A plain-Python replay reproduced every added
  measurement at 16,384 names on three separate seeds, including the binned selvage drift against the producer's own write
  menus ([replay](code/verify_small.py)).
- **Weights** 3.747, 3.748 and 3.749. **Tapes**: new seeds from SHA-256 of `WEAVE-ROOTS-20261218-001|accretion|tape_XX`,
  disjoint from every earlier rough-weave seed. Discovery used tapes 00–15. Held-out used tapes 16–63, 48 histories per
  weight. **Checkpoints** were 250,000, 1M, 4M and 16M names.
- **Roots.** Four groups come from the earlier study: the seed set {0,1,2} (SEED_SET), the seed names singly (SEED_SINGLE),
  the registered two hash-ranked grown names (GROWN_HASH) and the deepest name. Seven birth-index epochs E1 = [3,64) …
  E7 = [2²¹,2²⁴) contribute eight roots each. Two late groups take names born after 2²⁰ names: LATE_NARROW, born while the
  selvage was shorter than 128, and LATE_WIDE, born while it was at least 2,048.
- **Reading, unchanged.** α(r) = log₂[(B(2r)−s)/(B(r)−s)] is read only on protected balls: 2r within the eccentricity,
  B(2r) ≤ N/4, and 2r below the distance to the selvage. Each history gives the median over its protected roots, and the
  cell value is the median over histories, with at least eight eligible. The **registered quadratic grade** requires all
  seven distinct registered cells in [5/3, 2.4].
- **Stop rule (3.748).** SEPARATION is called when the paired history difference GROWN_HASH − SEED_SET at
  (16M, 64→128 steps) has |median| ≥ 0.25 and its ≥ 98.33% order interval excludes zero. ONE BAND WITH PLATEAU, the G1
  candidate, needs both groups to pass the grade and also to stay in the band out to 256→512 steps at 16M.
- **Attribution.** Each contrast is paired within a history and pooled over the three weights. SELVAGE is called when
  LATE_NARROW − SEED is MATCHED (interval inside ±0.30) and LATE_WIDE − LATE_NARROW is SEPARATED upward. START is the
  reverse.
- **Covariate.** x = log₂(2r / S̄). S̄ is the mean size of the seed shells (the names at one step count from the seed) over
  the step counts the ball B(2r) spans. The curve was fitted on discovery and sealed before held-out was grown
  ([sealed](results/discovery_sealed.json), SHA-256 `c1cbda23…9b4b`).
- **Advisor.** One consultation, Opus 5.5 at maximum effort, before the freeze ([question](advisor/question.md) ·
  [answer](advisor/answer.md)). Its main changes were adopted: the late narrow/wide contrast replaced the E1-against-seed
  contrast, the plateau became a condition, x became the primary age variable, and the drift, shell and fill measurements
  were added.

**Deviations from the frozen design:** none. Discovery ran 03:08:59–03:17:06 UTC (48 cases). Held-out ran 03:17:19–03:48:11
(144 cases), with 5,542 summed case-seconds, the longest case 137 s and peak memory 2.61 GiB per case, under a 12 GiB
cap. There were no errors, timeouts or dropped tapes.

## Results (held-out, 48 histories per weight)

All tables: [results/heldout_tables.md](results/heldout_tables.md). Full results: `results/heldout.json.gz`. Raw rows:
`raw/heldout/w<weight>_t<tape>.jsonl.gz`, with a SHA-256 for each case in [raw/heldout_manifest.json](raw/heldout_manifest.json).

### 1. The brief's stop rule: SEPARATION at 3.748

| Group at 3.748 | 1M 16→32 | 1M 32→64 | 4M 16→32 | 4M 32→64 | 4M 64→128 | 16M 32→64 | 16M 64→128 | Grade | 16M 128→256 | 16M 256→512 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| SEED_SET | 1.33 | 1.50 | 1.33 | 1.50 | 1.39 | 1.50 | 1.39 | fail 0/7 | 1.53 | 1.40 |
| GROWN_HASH | 2.31 | 1.91 | 2.38 | 2.20 | 1.97 | 2.36 | 2.20 | **pass 7/7** | 1.74 | 0.91 (28) |
| LATE_NARROW | — | — | 1.38 | 1.27 | 1.29 | 1.25 | 1.27 | fail | 1.32 | 1.45 |
| LATE_WIDE | — | — | 2.44 | 2.40 | 2.33 | 2.37 | 2.32 | fail 3/7 | 2.09 | 0.86 (26) |

The cells are medians over histories. Every cell had at least 47 eligible histories unless a count is shown in parentheses (the late groups had 32 to 44; referee).
The grown pair passed the registered grade again, all seven cells. The seed set failed every cell. The paired difference,
grown minus seed, at 16M was:

| Window | 16→32 | 32→64 | 64→128 (primary) |
| --- | --- | --- | --- |
| Paired difference at 3.748 | 1.10 [0.73, 1.39] | 0.84 [0.35, 1.34] | 0.61 [0.05, 1.09] |

The intervals have ≥ 98.33% coverage. The verdict is **SEPARATION**. At 3.747 the result is also SEPARATION (0.76
[0.34, 1.10]), and there too the grown pair passes all seven cells. At 3.749 it is INCONCLUSIVE (0.39 [−0.10, 0.85]); the
grown pair fails one cell there (4M 64→128 at 1.56).

The plateau failed. The grown reading falls from 2.46 at 16→32 to 2.36, 2.20, 1.74 and **0.91** at 256→512, the last
from 28 eligible histories. The grown pass is therefore a band crossed on the way to chain-like readings. The seed set
reads near 1.4 at every window from 16→32 to 1024→2048: 1.33, 1.50, 1.39, 1.53, 1.40, 1.34, 1.27. Its means run 1.38–1.69
and its pooled ratios 1.53–1.84.

### 2. What sets the seed apart: mostly the selvage length when a region was built

Each contrast below is paired within a history and pooled over the three weights; intervals have ≥ 95% coverage.

| Window at 16M | Late narrow − seed | Late wide − late narrow | Late wide − seed | Verdict |
| --- | --- | --- | --- | --- |
| 32→64 (secondary) | −0.17 [−0.28, −0.05], n = 119, MATCHED | **1.18 [1.13, 1.25]**, SEPARATED | 1.03 [0.86, 1.17] | SELVAGE |
| 64→128 (primary) | −0.14 [−0.37, 0.09], n = 119, UNRESOLVED | **1.04 [0.98, 1.11]**, SEPARATED | 0.91 [0.72, 1.08] | **UNRESOLVED** |

- Regions born late, but while the selvage was short, read like the seed or slightly below it.
- Regions born at the same late ages while the selvage was long read about one unit higher.
- The primary verdict is UNRESOLVED only because the interval for late narrow − seed reaches −0.37, past the frozen
  match width of 0.30.
- Every weight separately gives the same signs. Late wide − late narrow is 1.03, 1.04 and 1.08 at 64→128. Late narrow −
  seed is −0.02, −0.14 and −0.33.

The covariate x explains much more of the variation than birth order does. Over 10,817, 10,757 and 10,638 distinct
protected single-name roots at the three windows, the correlations were:

| Window | Spearman(α, x) | Spearman(α, log selvage over the ball) | Spearman(α, log own selvage at birth) |
| --- | ---: | ---: | ---: |
| 16→32 | −0.80 | 0.81 | 0.71 |
| 32→64 | −0.71 | 0.72 | 0.56 |
| 64→128 | −0.57 | 0.59 | 0.36 |

- Readings sit at **2.44, 2.37 and 2.31** (pooled medians at 16→32, 32→64, 64→128) while 2r is below about 1/22 of S̄.
  The windows with 2r/S̄ < 0.05 gave 3,970, 3,201 and 2,348 roots, with intervals ±0.01.
- Readings fall through the band between 2r ≈ S̄/16 and S̄/8. They sit near 1.1–1.2 once 2r exceeds about S̄/4, and
  near 1 beyond about S̄/2.
- In every window the share of the root's own shell inside its ball reaches 1.00 exactly where the reading starts to fall
  (x ≈ −4.5 to −4).
- The sealed discovery curve predicted held-out readings with median absolute errors of 0.20, 0.22 and 0.27. Adding the
  birth epoch improved them by only 0.006, 0.008 and 0.025.

**The seed itself sits above that curve.** Its residual from the sealed curve is **+0.33 [0.23, 0.42]**,
**+0.38 [0.24, 0.53]** and **+0.39 [0.16, 0.55]** at the three windows (144 histories each), so the seed is SEPARATED
upward from other roots of equal x. A post-hoc check, not frozen, places this residual entirely at the start. Seed names
and names born in the first 64 births (E1) are +0.32 to +0.39. Late narrow roots are +0.03 to +0.12. Names born
512–32,767 (E3, E4) read 0.16–0.35 **below** the curve. The ball about the seed set is exactly the union of its first
shells, so its reading measures how shell size grows with step count. At 3.748 the median growth exponent of the seed
shells is 0.41, 0.33, 0.49 and 0.32 over successive factor-two ranges of step counts from 16 to 4,096. The median ratio
S(h)/h falls from 0.88 at h = 64 to 0.03 at h = 4,096. This exploratory count was read from the stored shell vectors.
A shell that grows like h^0.4 gives α ≈ 1.4.

**Epochs.** At 3.748 the epochs do not rise steadily with age. At 16M, 64→128:

| Epoch | E1 | E2 | E3 | E4 | E5 | E6 | E7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reading | 1.38 | 1.11 | 0.84 | 0.72 | 0.99 | 1.68 | 2.28 |

The dip at E3–E4 is the stretch built while the selvage was still short, past the start. Only E6 passed the three-window
epoch band, so discovery nominated no threshold epoch, and that test was not run.

### 3. The selvage walk

| λ | Compensator drift per write, 4M→16M | 1/E[C/L ∣ L ≥ 1024] | Mean drift μ for L ≥ 256 | Median L at 1M / 4M / 16M | Median height at 16M | Height slope 1M→4M / 4M→16M |
| --- | --- | ---: | --- | --- | ---: | --- |
| 3.747 | 2.37 [1.89, 2.96] ×10⁻⁴ | 3.74771 | +1.6 to +3.0 ×10⁻⁴ | 1,210 / 3,853 / 11,362 | 7,119 | 0.34 / 0.24 |
| 3.748 | 1.76 [0.82, 2.25] ×10⁻⁴ | 3.74735 | +0.5 to +2.4 ×10⁻⁴ | 1,178 / 2,623 / 5,759 | 11,832 | 0.42 / 0.35 |
| 3.749 | 0.95 [0.53, 1.84] ×10⁻⁴ | 3.74723 | −0.2 to +0.4 ×10⁻⁴ | 1,154 / 1,816 / 4,010 | 18,244 | 0.65 / 0.61 |

- Each write changes the selvage length L by exactly one.
- At L = 4–7 the mean drift is +0.156, a strong push away from the floor. At L = 8–15 it is +0.005. From L = 16 upward it
  is within a few ×10⁻⁴ of zero.
- At 16M the selvage names span only 31–40 step counts from the seed, against heights of 7,000–18,000. Each shell is
  therefore laid down by the selvage as it passes that step count.
- The weight at which the mean drift vanishes on long selvages lies near 3.749. The ratio 1/E[C/L] sits lower, at
  3.7472–3.7477, because the drift is a convex function of C/L.

### Predictions

The rules are frozen in the preregistration and were scored by [code/evaluate.py](code/evaluate.py); results are in
[results/predictions.json](results/predictions.json).

| # | Prediction (3.748 unless stated) | Odds (advisor) | Outcome |
| --- | --- | --- | --- |
| F1 | Seed set fails the grade | 0.95 (0.95) | held |
| F2 | Grown pair passes all seven cells | 0.40 (0.40) | **held** |
| F3 | Grown − seed at 64→128: median ≥ 0.3, interval above zero | 0.90 (0.92) | held (0.61 [0.05, 1.09]) |
| F3b | Stop rule gives SEPARATION | 0.85 | held |
| F4 | Grown 16M above 4M at 16→32, 32→64, 64→128 | 0.60 (0.75) | held (2.46 vs 2.38; 2.36 vs 2.20; 2.20 vs 1.97) |
| F5 | Grown 256→512 at 16M below 5/3 | 0.85 (0.85) | held (0.91) |
| F5′ | Grown 128→256 at 16M below 5/3 | 0.45 (0.45) | failed (1.74) |
| F6 | Roots with 2r/S̄ < 0.05 read ≥ 2.2 at 32→64 | 0.80 (0.80) | held (2.37) |
| F7 | Birth epoch improves the x curve by < 0.1 | 0.60 (0.60) | held (0.008, 0.025) |
| F8 | Seed residual from the x curve within ±0.25 at 64→128 | 0.50 (0.50) | **failed** (+0.39) |
| F9 | Seed 512→1024 and 1024→2048 exceed its 64→128 by ≥ 0.3 | 0.20 (0.75) | failed (1.34, 1.27 vs 1.39) |
| F10 | Seed mean exceeds median by ≥ 0.3 at 64→128 | 0.30 (0.50) | failed (1.60 vs 1.39) |
| F11 | Drop α(32→64) − α(64→128) rises with 1/S̄ (Spearman > 0.3) | 0.50 (0.70) | failed (−0.15, n = 10,206) |
| F12 | 1/E[C/L ∣ L ≥ 1024] in [3.747, 3.751] at each weight | 0.70 (0.70) | held |
| F13 | Same signs of the three contrasts at 3.747 and 3.749 | 0.70 (0.70) | held |
| P5 | Epoch medians rise with epoch (Spearman ≥ 0.5 at 16, 32, 64) | 0.80 (0.80) | failed (0.86, 0.68, 0.39) |
| P6 | α rises with log own selvage at birth (Spearman > 0.2) | 0.85 (0.85) | held (0.71, 0.56, 0.36) |
| P9 | Compensator drift 3.747 > 3.748 > 3.749, positive at 3.747 | 0.80 | held |
| A1 | Attribution at 64→128: SELVAGE predicted at 0.55 | — | UNRESOLVED (SELVAGE at 32→64) |
| N1 | Nominated threshold epoch confirmed | 0.50 | not run (no nomination) |

## What it means for G1

- **The seed-based and grown-root readings do not fall into one quadratic band.** By the brief's rule, the change near
  3.748 is recorded as a jump in this finite sense. It leaves open whether a narrower regime or an infinite jump lies
  between the sampled weights.
- **The grown reading is real but local.** About any name, a step ball reads 2.3–2.45 while its radius stays below about
  a twentieth of the size of the shells around it. Once the ball takes in the whole shell, the reading falls toward one.
  The grown pair passes at 3.748 and at 3.747, and both fall to about 0.9 by 256→512 steps. A local two-fold reading below
  the shell size is not growth that looks like a space at large radii.
- **Age matters mainly through the selvage length when a region was built.** Late regions built while the selvage was
  short read like the seed. Late regions built while it was long read about one unit higher.
- **A smaller effect belongs to the start itself.** The seed and the first 64 births read 0.3–0.4 above other roots with
  equally small shells. This follows from the slow growth of the first shells, about h^0.4 over 16–4,096 steps.
- **No candidate for G1's two-fold target follows from these readings at 3.748.**
- **The weight remains a hand-supplied scaffold.** Everything here depends on A457. The weights 3.747–3.749 are chosen by
  hand, and nothing in the law selects them.
- **Readings on the meeting pattern only.** Step balls count co-knotted steps; bond distance read from the allowed
  states was not measured here.

## Intuition (not evidence)

- **The link.** The selvage length is a ±1 walk whose drift the closing weight sets. Each shell is the selvage as it
  passed that step count. This matches the literature's causal triangulations (Durhuus–Jonsson–Wheater, recalled by the
  advisor, not opened here): a stack of cycles whose lengths follow a branching walk, with balls about the root as sums of
  shells. Lamperti's time change links such a walk to a branching process.
- **Where it differs.** In the literature's uniform infinite causal triangulation, the walk is conditioned to survive.
  That acts like a push of about 1/L away from short lengths, and shells then grow in proportion to their step count, so
  balls about the root grow quadratically.
- **What was measured here.** The drift is nearly zero from L = 16 upward, so the walk keeps returning to short
  selvages. Stretches built then read chain-like (E3, E4 and LATE_NARROW), and the first shells grow only like h^0.4. This
  is Lamperti's problem with a ≈ 0 rather than a ≥ 1/2.
- **The cheapest test.** For a driftless walk reflected near 16, each factor-two band of selvage length should build an
  equal share of the height. Count the height built while L lies in each band, using the stored trajectories (selvage
  length every 4,096 births) against the seed shells.

## Reproduce

Build: `g++ -std=c++20 -O3 -Wall -Wextra -pedantic code/weave_roots.cpp -o <bin>`. Checks: `code/check_equality.py` and
`code/verify_small.py`, given the rebuilt `fine_accretion` and `<bin>`. Runs: `code/run.py <bin> discovery|heldout`, under
`systemd-run --user --scope -p MemoryMax=12G`. Analysis: `code/analysis.py discovery`, then `heldout`, then
`code/evaluate.py` and `code/tabulate.py heldout`. Before the last two, and before `code/posthoc.py` (the exploratory
residuals and shell growth), run `gunzip -k results/heldout.json.gz`. The SHA-256 of each uncompressed result is in
`results/SHA256SUMS`. The raw rows take 22 MB in 192 gzip files.

## Publication hold

Nothing here bears on SAT, factoring or cryptography.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt: separate age and root choice at 3.748 | **Status:** Partially successful | Separation held; shell size explains most of the gap; the primary attribution was unresolved |
| Local direction: fine closing weights for a quadratic reading | Practically exhausted at these readings | The grown reading falls to chain-like values at about a twentieth of the shell size |
| Broader exploration: rough weave laws for G1 | Known alternatives | The equal and doubled weights are exponential; the high weights are chain-like |
| G1 Space from a law (question 9) | Obstruction learned | The quadratic reading is local below the shell size; the seed reads about 1.4 out to 2,048 steps |

The attempt leaves unresolved whether the start's +0.3–0.4 residual persists at larger sizes. The missing bridge to G1 is a
law whose selvage walk avoids returning to short lengths without reading a global count.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Test the driftless-walk reading of the shells | 2/3 — decides whether the narrow stretches are the walk's returns | 3/3 — trajectories and shells are stored | Height built per factor-two band of L on the 192 histories → equal shares, or a band that dominates | Selected · awaiting go-ahead |
| 2 | Look for a local law that pushes short selvages to grow | 3/3 — the missing bridge to quadratic balls about the start | 1/3 — no local reading of the global length is known | Search for local configurations correlated with short selvage → a candidate law, or none | Alternative · deferred |
| 3 | Extend the weight grid to 3.750–3.752 on the same instrument | 1/3 — places the zero of the drift | 3/3 — 40-minute run | Binned drift and readings → zero-drift weight, or none | Alternative · deferred |

- **#1.** Payoff 2/3: it turns the Lamperti intuition into a test of why the start is narrow. Concreteness 3/3: the data
  already exist. Its link to G1: it says whether quadratic balls about the start need a push away from short selvages.
  Bound: analysis only, under ten minutes. Nothing has been done on it yet.
- **#2.** Payoff 3/3: it would supply what conditioning to survive does in the literature's model. Concreteness 1/3:
  locality is the obstacle.
- **#3.** Payoff 1/3: it only refines a tuned weight.

The advisor ranked no next directions in this single consultation, so the orchestrator should put this ranking to the
advisor before acting on it.

**STOP** for this line at these readings. Settled: on new held-out tapes, the seed-based and grown-root readings stay
apart at 3.748. Most of the gap follows the shell size around each root. Open: whether the start's residual and the
narrow stretches come from the walk's returns (#1), and whether any local law avoids them (#2).

**Corrections:** None. The earlier records report the grown-root quadratic pass as a finite reading and claim no
plane-like growth. This study narrows how that pass should be read; whether to log a Narrowing in docs/CORRECTIONS.md is
for the orchestrator.

**Goals:** G1 checkpoint, not written here (the brief limits edits to this folder). At 3.748 the grown quadratic reading
is local below the shell size, and the seed reads about 1.4 out to 2,048 steps. The study recorded the separation as a
finite jump.

**Assumptions:** Proposed new entry (not written): "the step-ball reading about a root is governed by 2r relative to the
local shell size". Its challenge is the seed's +0.39 residual. A454 and A457 hold unchanged.

**Scaffolds:** A457's hand-supplied weights (3.747, 3.748, 3.749) come first. The rest are the single seed knot, the
tapes and checkpoints, the windows, the registered band, the epoch edges, the late-group thresholds (2²⁰ births; 128 and
2,048), the effect floor of 0.25 and match width of 0.30, the x bins and the 512-step truncation. The main results hold at
all three weights.

## After the referee

[Referee report](referee-R1/report.md): **confirmed with fixes; no frozen verdict changes.** The referee matched every
number of claims 2 to 4 with its own code, regrew all 48 held-out tapes at 3.748 to 16M names with the archived producer
(every registered field matched at every checkpoint), and checked all 13 frozen hashes and the order of the timestamps (file
times, since the folder was uncommitted). Fixes, which override the text above where they differ:

- **The prediction tally** is 12 held, 6 failed, A1 unresolved and N1 not run (not 13 and 7).
- **SEPARATION is marginal.** The interval's lower bound is 0.05 (0.022 or more after dropping any one or two tapes; 34 of
  48 differences positive, sign test p = 0.0055), and it reaches zero at 99.8% coverage. The conclusion for G1 does not rest
  on it: the seed fails every cell at every weight.
- **"The seed reads about 1.4"** is the median over histories of each history's median over its roots; the pooled ratio of
  ball sizes lies in the band at four windows.
- **At 256→512 the grown reading is selected:** the rule keeping balls within a quarter of the weave excludes 51 of 96
  grown roots, keeping those built at shorter selvage; within each remaining root the fall is real (93% fall). At 3.747 that
  reading is 1.02, not about 0.9.
- **"Explains"** for the shell-size result is descriptive: the ratio of radius to shell size is built partly from the same
  ball.

The referee agrees that the grown reading's band is crossed on the way down and that nothing here is a G1 candidate.

## After the closing advice

The advisor (Opus 5.5 at max effort) checked the finding against its records ([answer](advisor_close_answer.md), section C):
"the seed fails every cell" holds under the registered grade, which takes medians; under pooled ratios the seed lies in the
band at four windows. The selvage drift at 3.748 is about 0.005/L on short selvages (L·μ from `results/heldout_tables.md`),
against the 0.5/L a recurrence test (Lamperti's, recalled) would need for the walk to leave short selvages; this is
arithmetic on the record and is the advisor's reading of why the shells stop growing. Its reading that new shells at 3.748
should grow exponentially past the measured sizes is unverified.
