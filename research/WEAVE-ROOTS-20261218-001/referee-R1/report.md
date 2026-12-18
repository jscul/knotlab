# Referee report R1: WEAVE-ROOTS-20261218-001

Referee: Claude Code (Opus 5.5), independent of the author. Written 2026-12-17 (PST), i.e. 2026-12-18 UTC.
No commit was made and no file outside `referee-R1/` was edited. Every run used `systemd-run --user --scope -q -p MemoryMax=12G`.
The total compute was about 8 minutes. The largest run regrew all 48 held-out tapes at 3.748 to 16M names in 176 s.

**Overall verdict: CONFIRMED WITH FIXES.** Every number checked under claims 2 to 4 matches my own code, either exactly or
at the finding's rounding. The design was followed and nothing I found changes a frozen verdict. The fixes are three
narrowings of wording and one miscount in the summary handed to me. I also add a selection caveat on the "no plateau" reading.

## What I did

- I read AGENTS.md, the brief, `finding.md`, `preregistration.md`, `frozen.json`, the advisor files, the driver
  `code/weave_roots.cpp`, the archived kernel `accretion.cpp`, the archived producer `fine_accretion.cpp`, `run.py` and
  `check_equality.py`. I also read the earlier registered `analysis.py` of FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A for
  the reading rules.
- I wrote my own reader of `raw/` (`referee-R1/code/refcore.py` and the scripts beside it). It implements the protection
  rule, the per-history median and the sign-test order interval from the preregistration's text, not from the study's
  `analysis.py`. I read the study's `analysis.py` only afterwards, to explain two small count differences. Outputs are in
  `referee-R1/outputs/`.
- **Regrowth.** I rebuilt the archived producer and the driver from source with the frozen g++ 14.2 flags.
  - Tapes 16, 37 and 63 at 3.748, grown to 250,000 and 1M names: the driver equalled the raw rows on all 25 fields. The
    archived producer equalled them on all 17 registered fields, including `write_hash`.
  - Tapes 16 and 40, then **all 48 held-out tapes** at 3.748: the archived producer, grown to 16M, equalled every
    registered field at every checkpoint (250k, 1M, 4M, 16M). These fields include `seed_set`, `grown_names` and
    `root_curves`, which carry the primary reading.
  - **Independent replay of the added fields.** I wrote a numpy replay (`pyreplay.py`) that works from the archived
    producer's written knots (`prefix` mode). It rebuilt the selvage length at every birth (from first and second pair
    occurrences), the steps from the seed, the clearance, the hash-ranked choices (grown pair, epochs, LATE_NARROW,
    LATE_WIDE), the balls to 512 steps and every dyadic field. At **4M on tapes 16 and 40** it matched every added field on
    all 78 roots of each tape. This covers the late groups, which the study's own replay at 16,384 names could not reach.

## Claim 1: freeze before tapes; the driver adds measurement only

**Confirmed, with one caveat on the kind of evidence.**

- All 13 hashes in `frozen.json` match the current files. That includes the kernel `517daded…`, the producer `15bb059c…`,
  `job.py` and the registered `analysis.py`.
- The timing is consistent:
  - The advisor finished at 02:57:15 UTC. Its commit 474f10975e touches only the hivemind.
  - The freeze was at 03:08:52.
  - The discovery manifest starts at 03:08:59, and the first raw file has mtime 03:09.
  - The discovery curve was sealed at 03:17:15 (SHA-256 `c1cbda23…` matches). The held-out run started at 03:17:19.
- **Caveat.** The study folder is uncommitted (`??` in git). The freeze is therefore attested by file mtimes and
  self-recorded hashes, not by a commit. They are consistent, but they are not tamper-evident.
- **Seeds.** None of the 64 tape seeds occurs in any file, gz included, under the ROUGH-* and FIFTH-JOIN-* folders of
  `experiments/`, `artifacts/` or `research/`.
- **The driver.** The archived kernel is `#include`d unchanged, with only `main` renamed. The growth loop is
  `fine_accretion`'s loop. The added code reads only `fresh.size()` and `close.size()` before each write, and pushes the
  selvage length after a write that gave a name. It takes no random draw. The regrowths above show the equality directly.
- **Minor.** The preregistration says the replay check ran at 20,000 names in one sentence and at 16,384 in another. The
  frozen `verify_small.py` uses 16,384, the archived replay mode's limit.

## Claim 2: the grade and SEPARATION at 3.748

**Confirmed exactly.** The output is in `outputs/claims23.txt`.

| 3.748, held-out | 1M 16→32 | 1M 32→64 | 4M 16→32 | 4M 32→64 | 4M 64→128 | 16M 32→64 | 16M 64→128 | grade |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| SEED_SET | 1.334 | 1.505 | 1.334 | 1.505 | 1.390 | 1.505 | 1.390 | 0/7 |
| GROWN_HASH | 2.309 | 1.910 (47) | 2.384 | 2.204 | 1.966 (47) | 2.355 | 2.198 | 7/7 |

**Paired grown − seed at 16M (98.33% target; achieved coverage 98.67%, k = 16 of n = 48):**

| Window | Difference [interval] |
| --- | --- |
| 16→32 | 1.101 [0.728, 1.390] |
| 32→64 | 0.841 [0.349, 1.335] |
| 64→128 | **0.609 [0.0509, 1.093]**: SEPARATION |

The other weights also match. At 3.747 the difference is 0.762 [0.335, 1.103], and the grown pair passes 7/7. At 3.749 it
is 0.387 [−0.105, 0.851], and the grown pair fails 4M 64→128 at 1.556.

The windows, roots, protection rule, cells, eligibility floor, Bonferroni family and interval rule all match the frozen
text. The seven cells of SEED_SET are only three distinct readings repeated: a protected ball never changes once its names
are closed. The grown pair repeats less (27 of the 96 grown names are shared between 4M and 16M; 3 histories have the same
pair at 1M and 4M).

### Pressing on the lower bound of 0.05 (`outputs/weak.txt`)

- 34 of the 48 paired differences are positive. The two-sided sign test gives p = 0.0055, or 0.017 after the
  three-window Bonferroni. Wilcoxon gives p = 0.0004.
- The bound holds against dropping tapes. Dropping any one tape, or any two, leaves the 98.33% lower bound at 0.022 or more.
- A seeded bootstrap of the median (seed 20261218) gives a 98.33% percentile interval of [0.085, 1.077].
- The verdict is still marginal in coverage. At 99.45% coverage the lower bound is 0.022. At 99.8% it is −0.013.
- Pooled over the three weights (descriptive only, not registered), the difference is 0.617 [0.306, 0.851], with 104 of
  144 positive.
- **Why the interval is wide.** It comes from the seed. The per-history seed readings at 64→128 run from 0.36 to 3.59, and
  16 of 48 exceed 2.0, because each history has one frozen ball built by its own early selvage walk. The grown readings are
  tight: 46 of 48 lie between 1.35 and 2.53.
- **Conclusion.** SEPARATION is earned under the frozen rule, but by a small margin. The G1 conclusion does not rest on it.
  Without separation the stop rule would return INCONCLUSIVE, not ONE BAND, because the seed set fails every grade cell at
  every weight. The plateau also fails (claim 3).

**Fragility of the grown pass.** The grade uses medians only. Three of the seven grown cells have 95% intervals that cross a
band edge: 4M 16→32 [2.29, 2.41], 16M 32→64 [2.30, 2.41] and 4M 64→128 [1.56, 2.09]. Only 26 to 38 of 48 histories lie in
the band individually. The non-grade cell 16M 16→32 reads **2.459, above the band**.

## Claim 3: 1.74 at 128→256 and 0.91 at 256→512

**Numbers confirmed.** The readings are 1.744 with 48 eligible and 0.912 with 28. Further out, 512→1024 reads 0.490 (20) and
1024→2048 reads 0.394 (15). **The reading is narrowed by a selection effect.**

- At 256→512 (16M, 3.748), 51 of the 96 grown roots are excluded by the B(2r) ≤ N/4 rule and 3 by clearance (`outputs/decline.txt`).
- The 42 roots that remain are those whose balls grow slowly. Their median selvage at birth is 1,527, against 4,710 for
  the excluded roots, and their median clearance is 5,838.
- **The fall is real for those roots.** Within each root the reading goes 2.45 → 2.29 → 2.08 → 1.27 → 0.93 from 16→32 to
  256→512. The median change from 64→128 to 256→512 is −1.15, and 93% of those changes are negative. The other weights
  agree: 3.747 gives −0.97 (83% negative) and 3.749 gives −0.88 (93%).
- The excluded roots still read 2.13 at 128→256. They cannot be read at 256→512 at 16M.
- So the 256→512 median is a reading about roots built at shorter selvage. It is not a reading about the grown pair as drawn.
- The pooled shell-size curve covers all roots, and it supports the same fall for everyone once 2r passes about S̄/16.

## "A band crossed on the way down"

**Right, as a description of these readings at these sizes, with the caveat above.**

- At 16M the grown readings start above the band (2.46 at 16→32). They pass through it (2.36, 2.20, 1.74) and leave it
  below (0.91, 0.49, 0.39).
- Within root, they fall wherever a root can be read.
- Pooled over all roots, the reading falls exactly where the root's own shell is fully inside the ball. The fill reaches
  1.00 at x ≈ −4.5 to −4, the same place the reading starts to fall (`outputs/claim4c.txt`).
- F4 held: the 16M readings exceed the 4M ones at the same windows. This fits a crossing that moves outward as the shells
  widen with size.
- The registered pass is the stretch of windows (16 to 128) that happens to lie inside the band, given shells of about
  10³ to 10⁴ names at these sizes.

## Claim 4: attribution and shell size

**Confirmed** (`outputs/claim4*.txt`).

| Contrast, pooled, 95% | 32→64 | 64→128 |
| --- | --- | --- |
| Late narrow − seed (n = 119) | −0.169 [−0.279, −0.054], MATCHED | −0.136 [−0.365, 0.090], UNRESOLVED |
| Late wide − late narrow | 1.176 [1.126, 1.245] | 1.041 [0.977, 1.106] |
| Late wide − seed | 1.031 [0.855, 1.170] | 0.908 [0.719, 1.084] |

- **By weight.** Late wide − late narrow at 64→128 is 1.03, 1.04 and 1.08 across the three weights. Late narrow − seed is
  −0.02, −0.14 and −0.33.
- **Spearman.** α against x gives −0.798, −0.707 and −0.570. α against log selvage over the ball gives 0.806, 0.725 and
  0.595. α against log own selvage at birth gives 0.707, 0.562 and 0.357.
- **Small 2r/S̄.** Roots with 2r/S̄ < 0.05 number 3,970, 3,201 and 2,348, with medians 2.443, 2.368 and 2.306.
- **The sealed curve** matches my refit on discovery at every bin when the deepest name is left out. Its held-out median
  absolute errors are 0.195, 0.217 and 0.275. Adding the epoch improves them by 0.006, 0.008 and 0.027.
- **Seed residual** against the sealed curve (nearest bin): +0.328 [0.226, 0.415], +0.384 [0.235, 0.535] and **+0.385
  [0.157, 0.551]**.
- **Epochs** at 3.748, 64→128: 1.38, 1.11, 0.84, 0.72, 0.99, 1.68, 2.28.
- **The post-hoc counts** are confirmed: shell exponents 0.41, 0.33, 0.49 and 0.32, and S(h)/h of 0.88 at h = 64 and 0.03
  at h = 4,096.
- **The selvage walk table** is confirmed: the compensator drifts, 1/E[C/L | L ≥ 1024] of 3.74771, 3.74735 and 3.74723,
  and μ = +0.156 at L = 4–7.

**Small count differences, both explained.**

- The study's "every distinct single-name root" leaves out the deepest name. With it included, n rises by 82 and the
  correlations move by at most 0.004.
- My first dedupe dropped 13 deepest names that are also E1 roots.
- The curve falls back to the nearest bin for x outside the fitted bins. That fallback is in the frozen code, not stated in
  the preregistration, and it affects at most two histories.

**Notes on reading claim 4.**

- **x is not independent of the ball.** S̄ is built from the span of step counts that B(2r) covers, so the correlation is
  partly geometric. "Explains" should be read as descriptive, not causal.
- **The exponent is a median.** The "h^0.4 shells give α ≈ 1.4" link rests on a median over a broad spread. The
  per-history least-squares slopes of log shell size over 16–4,096 have median 0.17 and interquartile range −0.06 to 0.61
  at 3.748. The finding labels this count exploratory, which is right.

## Claim 5: tally and post-hoc labels

**Narrowed.**

- `results/predictions.json` scores 12 held: F1, F2, F3, F3b, F4, F5, F6, F7, F12, F13, P6 and P9.
- It scores 6 failed: F5′, F8, F9, F10, F11 and P5.
- A1 is UNRESOLVED (SELVAGE was predicted). N1 was not run.
- **So the tally is 12 held, 7 not held (6 failed plus A1) and 1 not run, not "13 held, 7 failed".** The finding itself
  states no tally. The miscount is in the summary I was given.
- I recomputed F4, F5, F5′, F6, F7, F8, F9, F10, F11 (Spearman −0.16; n differs, the verdict does not), F12, F13 and P5, and
  every outcome agrees.
- **Post-hoc labels are correct.** The residual by group and the shell growth are marked "post-hoc, not frozen" and
  "exploratory". `posthoc.py` and `tabulate.py` post-date the freeze and are not in `frozen.json`. The Intuition section is
  marked as intuition, and its literature is marked as recalled, not opened.

## Fixes requested in finding.md (wording only; no verdict changes)

1. The table note says "at least 47 eligible histories unless a count is shown". That is false for LATE_NARROW (32 at 4M,
   42 at 16M) and LATE_WIDE at 4M (42–44). Show those counts.
2. Name the weighting wherever "the seed reads about 1.4" appears, including in What it means for G1 and in the STOP
   paragraph. It is the median over histories. The seed's pooled ratios at 3.748 16M are 1.53, 1.73, 1.65, 1.71, 1.84,
   1.64 and 1.70, so four windows lie inside the band under that weighting.
3. "Both fall to about 0.9 by 256→512" holds at 3.748 (0.91). At 3.747 the reading is 1.02, from 24 eligible histories.
4. State the N/4 selection on the 256→512 reading, and the within-root decline that survives it.

## Is anything here a G1 candidate?

**No.**

- The frozen G1 outcome, ONE BAND WITH PLATEAU, is excluded twice. First, the seed set fails every cell at all three
  weights, and its readings are frozen and cannot change with size. Second, the grown reading leaves the band below 5/3 at
  256→512 within every root that can be read.
- G1's random-weave benchmark asks for step balls compatible with fourth-power growth (A453). Nothing here comes near four.
- **The one lead** (not a candidate) is the local reading below the shell size. At fixed small x, the reading drifts down
  with the window: at x ≈ −7 it is 2.45, 2.38 and 2.32 at r = 16, 32 and 64.
  - Whether it settles at 2 in wide shells is untested here.
  - A rough extrapolation by hand puts r near 2,000 for a reading of 2. That would need shells of hundreds of thousands of
    names, far beyond these sizes.
  - Everything here stays under A457: the weights are supplied by hand.

## Prior work and publication hold

- **Prior work.** I ran `track.py objects` with four queries (step balls, seed and grown roots, quadratic band, closing
  weight; selvage walk and shells; 3.748; local reading below shell size). The nearest records are
  FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001 (grown-root near-misses at 3.748 and 3.752) and ROUGH-CLOSING-WEIGHTS-20261206-001
  (proved: arbitrarily large selvage peaks almost surely, and one end). No earlier record attributes the seed/grown gap to
  shell size or to the selvage walk. The finding's claims are new to the record.
- **Publication hold.** Nothing here bears on SAT, factoring or cryptography. It is a near-critical growth law read by step
  balls.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This referee check — WEAVE-ROOTS claims 1–5 | **Status:** Successful | Recomputed and regrown; confirmed with four wording fixes and one miscount |
| Local direction — fine closing weights for a quadratic reading | Practically exhausted | Seed fails at every weight; the grown reading falls within root |
| Broader exploration — rough-weave laws for G1 | Known alternatives | Selvage walk read; no law yet keeps shells wide |
| G1 Space from a law (question 9) | Obstruction learned | Two-fold reading is local below the shell size |

The check leaves untested whether the local reading at fixed small x settles at 2 at sizes far beyond reach. The missing
bridge is the one the finding names: a local law whose selvage walk avoids returning to short lengths.

**Next step:** Research directions — selected: #1 (a referee's suggestion. The advisor ranks the directions at the close,
and the orchestrator follows its ranking.)

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Height share by selvage band (finding's #1) | 2/3 — tests the walk reading of narrow stretches | 3/3 — trajectories and shells stored | Height built per factor-two band of L → equal shares, or one band dominates | Selected · awaiting go-ahead |
| 2 | Fixed-x trend of the local reading | 1/3 — a lead, not a candidate | 2/3 — stored data; larger shells out of reach | α against r at fixed x < −5 → a limit, or no trend | Alternative · deferred |
| 3 | Seed under three weightings in finding.md | 1/3 — wording only | 3/3 — numbers above | Add median, mean and pooled → done | Alternative · awaiting go-ahead |

- **#1.** It moves the reading of why the start is narrow, and its data exist. Its uncertainty is the walk's reflection
  near 16. It is analysis only and takes minutes.
- **#2.** It would show whether the local reading drifts toward 2. Only three windows fit at these sizes.
- **#3.** It removes an unnamed weighting from the finding.

**Corrections:**

- (a) The tally "13 held, 7 failed" in the hand-off summary should read 12 held, 7 not held (6 failed plus A1
  unresolved), 1 not run. If that summary has left the session, log it. Verdict: Not a block.
- (b) The eligibility note in finding.md is false for the late groups. Verdict: Not a block.
- Neither is in docs/CORRECTIONS.md yet. The brief limits my edits to this folder.

**Goals:** G1, no change from this check. It confirms the finding's checkpoint, "two-fold reading local below the shell
size; the seed reads about 1.4 (median over histories) out to 2,048 steps".

**Assumptions:** No new entry. A457 holds. The finding's proposed entry ("the step-ball reading about a root is governed by
2r relative to the local shell size") should add that x is built partly from the same ball.

**Scaffolds:** None added by this check. Results rest on A457's weights and on the frozen windows, the N/4 and clearance
protection, the order-interval rule and its coverage, and the hash-ranked roots. All were checked as frozen.

## Files

- Report: `research/WEAVE-ROOTS-20261218-001/referee-R1/report.md`.
- Referee code: `research/WEAVE-ROOTS-20261218-001/referee-R1/code/`. `refcore.py` is the reader. `claims23.py`,
  `weak.py`, `claim4*.py`, `decline.py`, `inband.py`, `f1011.py`, `shells.py`, `walk.py`, `seedmeans.py` and `pooled.py`
  are the checks. `regrow_compare.py`, `regrow16.py`, `regrow_all.py` and `pyreplay.py` are the regrowths.
- **Rebuilding the binaries.** The regrowth scripts expect the two binaries in a `bin/` folder beside them. Build them with:
  - `g++ -std=c++20 -O3 -Wall -Wextra -pedantic research/WEAVE-ROOTS-20261218-001/code/weave_roots.cpp -o bin/weave_roots`
  - `g++ -std=c++20 -O3 -Wall -Wextra -pedantic experiments/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A/FIFTH-JOIN-AND-CRITICAL-WEIGHT-20261206-001A-E001_fine_weights/fine_accretion.cpp -o bin/fine_accretion`
- Outputs: `research/WEAVE-ROOTS-20261218-001/referee-R1/outputs/`.
