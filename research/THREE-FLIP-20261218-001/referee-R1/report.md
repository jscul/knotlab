# Referee R1: THREE-FLIP-20261218-001 (three-name flips)

**Verdict: no Block.** The engine, Lemma T1, every number I recomputed and the frozen verdict are upheld. My own engine
replays all 64 main tapes pair for pair: FT and TF to 25,600 births, F to 25,600 and blind to 6,400. Its measures match
the raw tapes on every tape and at every size, and coding the preregistered rules myself gives the same cell for every
tape. Before the record is used I recommend four narrowings and one missing citation:

1. **What the increments exclude (claim 2; the GO/STOP).** The study's own controls calibrate β = 1/D only up to D = 4.
   - On the study's grid5, a five-direction Eden cluster reads flat on 9 of 16 tapes at 6,400 (pooled β 0.081).
   - In my controls, Eden clusters on the literature's drawn grids Z^6, Z^7 and Z^8 read flat or falling to 25,600.
     Over all eight doublings, pooled β is 0.040, −0.043 and −0.113, flat on 6, 8 and 8 of 8 tapes.
   - So the increments exclude D ≤ 4 in the frozen window, D ≤ 5 over all eight doublings, and D = 6 only in a post hoc
     window (the last three doublings). They do not exclude D ≥ 7.
   - "The pooled β interval excludes every D ≤ 20 (FT) and ≤ 34 (TF)" and "D = 10 (0.10) lies far outside" are not
     supported. The preregistration's premise "any D ≤ 10 reads rising" fails at these sizes.
   - G1's first benchmark is fourth-power growth, and that is excluded at these sizes. So the obstruction stands for
     the benchmark. The verdict's label should read **"no D ≤ 4 at these sizes (D ≤ 5 over all eight doublings); ends
     undecided"**.
2. **Ends and G1.** "The ends question bears only on the owner's hyperbolic reading, not on a fixed D" is too strong.
   - Several ends would have excluded every fixed D ≥ 2 without β, which is why the frozen STOP asks for them.
   - With the ends undecided, the obstruction to a fixed D rests on the increments alone, and so on the reach in item 1.
3. **The older half (claim 4).** Whether "the advisor's 0.38 is wrong" depends on which holder of a two-holder name
   counts as hosting the birth.
   - On the advisor's own model (taken own names, counted at their one holder) the share measures 0.41 (FT) and 0.43
     (TF). Counting the newest holder gives 0.41 and 0.42.
   - Only the study's choice, the oldest holder, gives 0.48 and 0.50.
   - Its conclusion, that births are not confined to the newest knots, holds under every reading.
4. **Scaffolds (claim 5).**
   - The pair draw does not give "one group": the frozen rule finds one group on 0 of 16 tapes (FTpair) and 1 of 16
     (TFpair). The finding's own phrase, "leans toward one group", is right.
   - TFpair's pooled β 0.061 [0.042, 0.088] lies inside the study's grid5 interval at 6,400 [0.048, 0.115], so "below any
     fixed D ≤ 10" is unsupported.
   - What holds about the model in every arm is "no D ≤ 4".
5. **Citation.** BOND-WIDTH-20261211-001 already proved exponential bond balls and a covering radius that grows like a
   logarithm for named-draw and uniform-pair growth under the six- and eight-place odd rules. That is the mechanism of
   the finding's intuition and of its blind-draw calibration.

| Claim | Verdict | Note |
| --- | --- | --- |
| 1. Engine matches the probe on 32 tapes; Lemma T1 proved, 0 violations | **Upheld** | My engine matches the probe and its JSON pair for pair and d for d on 32 tapes; classes, F and T partners at 1,600 states; 32 of 32 steps-apart entries. Proof checked line by line; 0 violations on all 64 replayed tapes (1,331,200 births); brute-force table, 0 disagreements |
| 2. Logarithmic growth; flat 14/16 and 16/16, 16/16 to 25,600; pooled β; Eden controls | **Numbers upheld; reading narrowed (item 1)** | Increments, β, flat counts and pooled β reproduced. The calibrated reach is D ≤ 4 (frozen window) and D ≤ 5 (eight doublings); Z^6–Z^8 read flat |
| 3. Ends rule undecided (FT 12, TF 6); frozen verdict "no fixed D; ends undecided" | **Upheld** | Cells reproduced tape for tape. My own FT sample meets all three group conditions on 8 of the 8 tapes run to 25,600 (20 of 24 with the study's): at the line. Label narrowed (item 1) |
| 4. Older half 0.48/0.50; the advisor's 0.38 wrong | **Narrowed (item 3)** | 0.48/0.50 reproduced. The advisor's own reading gives 0.41/0.43 and the newest holder 0.41/0.42 |
| 5. Scaffolds | **Upheld with narrowings (item 4)** | Six scaffold tapes (cap four, witness draw, pair draw) replayed identically. "Pair draw one group" not supported; scaffold arms (6,400 only) exclude D ≤ 4, not D = 5 |
| 6. Deviations do not change the frozen verdict | **Upheld** | Hashes match FROZEN.txt except the declared summarize3.py; the cells, recomputed with my own code from my own measures, equal summary.json on all 64 tapes |

Code: `referee-R1/code/` imports nothing from the study's `bench/`. `r_match_probe.py` imports the FLIP-MENU referee's
`engine.py` and `r1_probe3.py` only to compare against them. Outputs are in `referee-R1/out/`, with tapes gzipped. Every
run was capped at 8 GB with systemd-run. The longest single job, a 25,600-birth tape, took about 15 minutes under load.

## 1. My engine, and the probe match (`code/r_engine.py`, `code/r_match_probe.py`, `out/r_match_probe.json`)

- **The engine.** It stores no basis.
  - Each knot m carries canon[m], the unique representative of e_m modulo R that is zero at every pivot. A name's class
    key is the XOR of its holders' canon.
  - When a name is spent, its relation reduces to c = XOR of canon over its holders. If c ≠ 0, a pivot bit of c is
    chosen and every knot whose canon holds that bit is updated, by a full scan with no shortcut from Lemma T1.
  - The added relations, restricted to the pivots, form a unit-triangular matrix, so the representatives are unique.
    The partition does not depend on the pivot rule, which is a parameter: highest or lowest bit.
- **Against the probe**, with its own random calls:
  - The 16 F-or-T tapes and 16 blind tapes at 100 births agree pair for pair and d for d. The d histograms equal
    `r1_probe3.json`, and so do the blind short shares.
  - At all 1,600 states before each F-or-T birth, my partition, zero class, rank and every name's F and T partners equal
    the probe's span engine.
  - The lowest-bit pivot gives the same tapes and the same final partitions.
- **Steps apart.** Mean and largest steps apart at 25, 50, 100 and 200 births (seeds 1–4, F-or-T and blind) equal
  `r1_probe3_growth.json` in 32 of 32 entries.

## 2. The exact table by brute force (`code/r_exact_table.py`, `out/r_exact_table.json`)

- **Method.** There is no linear algebra and no count engine.
  - Every word on the available names and every assignment of the spent names is enumerated.
  - A word is allowed when every knot's count of ones is odd (odd rule) or even (even rule; every knot holds eight
    names).
  - Flipping a set keeps the table when the allowed set is invariant under it.
- **States.** 60 per rule, with at most 20 available names, after 0 to 3 births along FT and TF tapes (seeds 1–8) and
  blind tapes (seeds 1–4).
- **Checks, against my class keys:** each single keeps iff its class is 0; each pair keeps iff the classes are equal;
  each triple keeps iff the classes sum to 0; F exact; and T exact (some third available name gives a keeping triple
  with no keeping nonempty proper subset).
- **Result.** 59,664 triple checks and 12,056 pair checks over both rules, **0 disagreements**. The menus are identical
  under the even rule.
- The scope is smaller than the study's rule check, which used the FLIP-MENU referee's count engine to 6 births.

## 3. Lemma T1, line by line

Notation: K knots, R ⊂ F2^K spanned by the spent names' holder vectors, Q = F2^K / R.
- Birth k takes available x ≠ y, with classes a and b, and adds the coordinate e_k.
- x and y get the holder vectors χ(x) + e_k and χ(y) + e_k, and six fresh names get e_k.
- The only vectors added to R are those of the names the birth spends.

- **Case 1 (neither name spent).**
  - R' = R inside F2^(K+1), so Q' = Q ⊕ ⟨e_k⟩ and c rises by one.
  - Q → Q' is injective, so every name not taken keeps its class and no two old classes meet.
  - x, y and the fresh names take a + e_k, b + e_k and e_k. Each has an e_k part, so none equals an old class.
  - "x and y meet again through z": z was not taken, so it keeps a + b. And (a + e_k) + (b + e_k) = a + b, where a + e_k
    and b + e_k are different and nonzero. Correct.
- **Case 2 (only x spent).**
  - R' = R + ⟨χ(x) + e_k⟩. It is the only vector with an e_k part, so Q → Q' is a bijection: c is unchanged, nothing
    merges, and e_k ≡ a.
  - The fresh names take a. y takes a + b, which is 0 exactly when a = b. Correct.
- **Case 3 (both spent).**
  - R' = R + ⟨χ(x) + e_k, χ(x) + χ(y)⟩, and the second vector is a + b in the old coordinates.
  - If a = b, it lies in R: this is case 2 with y gone.
  - If a ≠ b, Q' = Q / ⟨a + b⟩ and c falls by one. Classes u and u + a + b meet for every u, so every occupied pair
    merges, and the class a + b becomes 0. Under T this is z's class. Correct.
- **Corollaries.**
  - A merge needs case 3 with a ≠ b, and every F birth has a = b. So under F or T, and under T alone, only a T birth
    spending both names merges classes.
  - Closings under F or T (a, b ≠ 0): none in case 1; in case 2, y alone and only when a = b (an F birth); none in case 3
    with a = b; in case 3 with a ≠ b, the class a + b. Exactly the two routes.
  - c starts at 1 (K = 1, R = 0) and moves +1, 0 or −1 as stated, under every menu.
- **Scope of the proof.** It never uses the cap, so cap four is covered. It uses a, b ≠ 0 only in the closing
  corollary, which is correctly restricted to F, T and their unions (the advisor's item 4).
- **A violating birth** would contradict the linear algebra above. None occurs (section 4).

## 4. Every main tape replayed (`code/r_grow.py`, `code/r_analyze.py`, `out/r_analyze.json`)

My engine, with a re-implementation of the study's random calls, regrew FT and TF seeds 1–16 to 25,600, F seeds 1–16
to 25,600 and blind seeds 1–16 to 6,400: 1,331,200 births.

**Tapes and measures.**
- At every birth, the pair, d, source, origins, newest holders, holder counts and names spent equal the study's raw
  tapes.
- At every size, these equal the study's on all 64 tapes: mean and largest steps apart, steps to the seed, the group
  counts with their sizes and removed knots, ratios r = 1..5, the own-name share and c.
- The same holds for six scaffold tapes to 6,400 (FTcap4 s1, TFcap4 s2, FTw s1, TFw s2, FTpair s1, TFpair s2), and for
  FT s3 and TF s5 to 1,600 with the lowest-bit pivot.

**Lemma T1, with my own check** (counted from the partition, not from the engine's moves): **0 violations**.
- At every birth: c's change by case; the fresh names' class, witnessed by an old name of class a; in case 2, the other
  taken name's class, witnessed by an old name of class a + b; in case 3 with a ≠ b, z's class closed; and no other old
  name closed.
- At every birth, the number of old classes lost equals the number of occupied pairs {u, u + a + b}.
  - FT: 13,627 such births to 25,600 and 48,906 merges.
  - TF: 15,736 births and 65,087 merges.
  - Blind: 4,386 births and 46 merges. F: none.
- At 100, 400, 1,600 and 6,400 births on every tape (256 states), the partition recomputed from scratch from the spent
  names alone agrees.

**Numbers reproduced exactly:**
- births by their effect on c to 6,400: FT 66,418 / 32,510 / 3,472, TF 64,625 / 33,733 / 4,042;
- F births in FT: 20,254. TF fell back to F at birth 1 only, on 16 of 16 tapes;
- names closed to 6,400: FT 11,620 = 10,120 (T route) + 1,500 (F route); TF 12,318, all by the T route;
- the d histogram of FT: 37,502 / 41,544 / 13,384 / 6,482 / 2,407 / 1,081;
- short shares 0.47–0.66 and 0.525–0.547 (FT), 0.67–0.78 and 0.617–0.672 (TF);
- the removed balls at 25,600: 105.2 and 581.1 (FT), 122.7 and 737.1 (TF).

**Cells**, from my measures and my own coding of the preregistered rules:
- FT is flat on 14 with several groups on 12 and mixed on 4. TF is flat on 16 with several on 6 and mixed on 10.
- F is flat on 15 with several on 16. Blind is flat on 16 with one group on 16.
- Per-tape β, flatness and group class equal `summary.json` on all 64 tapes, and no tape used the fallback rule.
- Pooled β:
  - FT 0.0209, with interval [−0.006, 0.050] under the study's resampling calls (the tapes in a different order) and
    [−0.006, 0.049] under mine;
  - TF 0.0103 [−0.008, 0.029].
- Over all eight doublings, both arms are flat on 16 of 16.
- **The frozen verdict "no fixed D at these sizes; ends undecided" is reproduced.**

## 5. Independent samples (my own draws; `out/tapes_mine/`, `out/r_analyze_mine.json`)

The named draw with numpy random calls, seeds 101–116, to 6,400 births. FT seeds 101–108 went on to 25,600.

| Arm | Flat | Pooled β [95%] | Mean steps apart at 6,400 | ≥ 2 groups at both R (6,400) | u(3) persists | Several (25,600 run) |
| --- | --- | --- | --- | --- | --- | --- |
| FT (mine) | 16/16 | 0.016 [−0.001, 0.033] | 10.53 (study 10.45) | 16/16 | 16/16 | 8 of 8 |
| TF (mine) | 16/16 | 0.016 [−0.004, 0.035] | 9.29 (study 9.28) | 14/16 | 12/16 | not run |

Lemma T1 had 0 violations, and the partitions from scratch agreed.
- With my FT sample, FT meets the group rule on 20 of 24 tapes run to 25,600, against a line of 13 of 16 (0.81).
  "Undecided" is the right word.
- TF is capped at 12 of 16 by persistence alone.
- The older-half shares agree with the replays' to within 0.01 (section 9).

## 6. The calibration: which numbers of directions the data exclude

My Eden clusters (`code/r_eden.py`) use the study's rule. With its random calls they equal grid2 s3, grid3 s4, grid4 s2
and grid5 s1 measure for measure, and with my own calls they ran on 8 seeds each to 25,600. Increments run from j = 1
(200 → 400) to j = 7 (12,800 → 25,600).

| Growth | Pooled β, j = 1..5 [95%] | Flat to 6,400 | Pooled β, j = 1..7 [95%] | Flat, j = 1..7 | β, j = 5..7 median [range] (post hoc) | Flat, j = 5..7 | Increment j = 1 → 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FT | 0.021 [−0.006, 0.050] | 14/16 | 0.012 [−0.004, 0.030] | 16/16 | −0.012 [−0.060, 0.034] | 16/16 | 0.99 → 1.01 |
| TF | 0.010 [−0.008, 0.029] | 16/16 | 0.010 [0.002, 0.019] | 16/16 | 0.021 [−0.048, 0.138] | 15/16 | 0.85 → 0.90 |
| F | 0.025 [0.007, 0.045] | 15/16 | 0.021 [0.011, 0.031] | 16/16 | 0.010 | 16/16 | 1.43 → 1.56 |
| Z^4 | 0.249 [0.197, 0.309] | 0/8 | 0.251 [0.226, 0.280] | 0/8 | 0.256 [0.212, 0.284] | 0/8 | 0.82 → 2.41 |
| Z^5 | 0.119 [0.051, 0.218] | 3/8 | 0.154 [0.120, 0.202] | 1/8 | 0.193 [0.154, 0.289] | 0/8 | 0.75 → 1.42 |
| Z^6 | −0.034 [−0.076, 0.015] | 7/8 | 0.040 [0.013, 0.070] | 6/8 | 0.192 [0.134, 0.309] | 0/8 | 0.79 → 0.97 |
| Z^7 | −0.121 [−0.162, −0.082] | 8/8 | −0.043 [−0.062, −0.025] | 8/8 | 0.126 [0.040, 0.275] | 3/8 | 0.83 → 0.74 |
| Z^8 | −0.162 [−0.192, −0.133] | 8/8 | −0.113 [−0.150, −0.079] | 8/8 | 0.043 [−0.129, 0.096] | 7/8 | 0.95 → 0.62 |

The study's grid5 (16 tapes) gives 0.081 [0.048, 0.115], flat on 9 of 16 at 6,400, and is flat on 3 of 16 over all eight
doublings. My Z^5 agrees within its scatter.

**What this shows:**
- **β ≈ 1/D only for D ≤ 4.** Z^2 to Z^4 read 0.50, 0.33 and 0.25 as the finding says.
  - From D = 5 the reading falls below 1/D.
  - From D = 6 it is flat or negative to 6,400. Z^7's and Z^8's increments *fall* through most of the range
    (Z^8 0.95 → 0.62).
  - So a fixed number of directions D ≥ 6 produces exactly the "flat" signature at these sizes.
- **What the data exclude, with Eden growth as the calibrating family:**
  - D ≤ 4 in the frozen window. Every main and scaffold arm's pooled interval lies far below Z^4's.
  - D ≤ 5 over all eight doublings, in the main arms only: Z^5 0.154 [0.120, 0.202] against FT 0.012 and TF 0.010.
  - D = 6 only in the post hoc window j = 5..7. There Z^6 is flat on 0 of 8, against FT on 16 and TF on 15.
  - D ≥ 7: not excluded by any window. Z^8 is flat on 7 of 8 even in j = 5..7.
- **The finding's claims.** "Excludes every D ≤ 20 (FT) and ≤ 34 (TF)" (the GO/STOP) and "D = 10 (0.10) lies far
  outside" (Result) read β = 1/D at these sizes, which the study's own grid5 control already contradicts.
- **The absolute scale does not help.** At 25,600, mean steps apart is FT 12.49 against Z^5 13.36, Z^6 12.04, Z^7 11.62
  and Z^8 11.77.
- **For G1.** Its first benchmark is "step balls compatible with fourth-power growth". Fourth power is excluded at these
  sizes, in every arm and on every Z^4 tape, so the G1 conclusion stands for the benchmark. The general "no fixed D"
  does not.

*Intuition (not evidence).* At this scale an Eden cluster on a grid of many directions is nearly a tree: a new site
mostly touches only the site it grew from. Its steps apart then grow like the literature's random recursive tree's,
like a logarithm, until the cluster fills in. The table shows the filling-in under way by 25,600 for D ≤ 6, just starting
for D = 7 and not yet begun for D = 8. The cheapest test is Eden growth on Z^7 to 102,400 with a fixed sample of pairs: its increments should
turn upward.

## 7. Is mean steps apart the right reading?

It is the steadiest reading available. Neither alternative separates better at these sizes.
- **Largest steps apart** is an integer and noisy.
  - FT adds 2.2 to 2.9 per doubling, reaching 30.5 at 25,600, and TF adds 1.75 to 2.3.
  - Z^6 to Z^8 add 1.9 to 3.6, reaching 34.6 to 36.6.
  - No trend separates them.
- **Ball ratios** at 25,600 (r = 1..5):
  - FT 3.22, 2.77, 2.57, 2.42, 2.25;
  - Z^6 4.48, 3.48, 2.84, 2.39, 2.07; Z^7 4.36, 3.56, 2.98, 2.52, 2.16; Z^8 4.06, 3.47, 3.00, 2.58, 2.23.
  - FT's ratio at r = 4 and 5 lies inside the Z^6–Z^8 range. Its slower fall from r = 1 mostly reflects lower degree.
  - The finding is right that the ratios decide nothing here.
- **The common limit.** Every reading looks at distances of about 12 steps (mean) to 30 (largest). At that scale a grid
  cluster of six or more directions is itself nearly a tree, so no reading of these sizes can tell D ≥ 7 from a
  logarithm.
- **More sizes would not settle it.** The advisor's counterexample (a power law overtaking near 10^6 knots) and the
  controls above agree: increments at feasible sizes have a ceiling of about D = 5 or 6 for a fixed number of directions.

## 8. "Ends undecided", and what it means for G1

- **Reproduced.** FT has several groups on 12 of 16 and TF on 6 of 16. With my own FT sample the count is 20 of 24.
- **Trend** (study, confirmed on the replays), from 1,600 to 6,400 to 25,600:
  - u(3) falls 0.70 → 0.61 → 0.47 in FT and 0.69 → 0.50 → 0.37 in TF;
  - u(2) falls 0.42 → 0.27 → 0.17 in FT and 0.25 → 0.09 → 0.06 in TF.
  - The pieces beyond the seed's small balls (105 and 581 knots of 25,601 in FT) are being absorbed, more slowly than
    frozen pieces would be.
  - That leans toward one group at larger sizes, but it is not settled.
- **For G1.**
  - Several ends would have excluded every fixed D ≥ 2 without β. A grid of two or more directions has one end, and the
    frozen STOP needed the groups condition for exactly that reason.
  - With the ends undecided there is no exclusion that does not rest on β. The obstruction to a fixed D rests on the
    increments alone, with the reach of section 6.
  - One end remains possible. If it comes, FT is "flat with one group": the owner's hyperbolic reading, the cell the
    blind draw also occupies.
  - So the finding's sentence "It bears only on the owner's hyperbolic reading, not on a fixed D" needs narrowing. The
    ends would have given a β-free STOP; undecided, they leave G1's obstruction resting on the fourth-power benchmark at
    these sizes.

## 9. The older half (claim 4): which reading of "hosts"

The advisor's text (FLIP-MENU `advisor_close_answer.md`, A.1): "A knot's own names share one class … The named draw
therefore places births in proportion to the names each knot holds … so the older half of the knots hosts about 0.38
of the births." Its model counts a birth on own names at their one holder.

Shares of taken names whose host lies in the older half (knots below k/2), window (3,200, 6,400], my replays:

| Reading of "hosts" | FT | TF | F | Blind |
| --- | --- | --- | --- | --- |
| Origin, the oldest holder (the study's) | 0.481 | 0.500 | 0.470 | 0.468 |
| Newest holder | 0.408 | 0.421 | 0.393 | 0.392 |
| Split equally over holders | 0.445 | 0.460 | 0.431 | 0.430 |
| Own names only, at their one holder (the advisor's model) | 0.412 | 0.429 | 0.394 | 0.392 |
| Share of taken names that are own names | 0.805 | 0.795 | 0.790 | 0.793 |
| Two-holder taken names: origin / newest holder in the older half | 0.764 / 0.394 | 0.773 / 0.387 | 0.755 / 0.388 | 0.760 / 0.391 |

The window (12,800, 25,600] gives the same to within 0.005.

- **Where the gap comes from.** The step from 0.41 to 0.48 is the one fifth of taken names that have two holders. Their
  oldest holder lies in the older half about 0.76 of the time.
- **On its own model** the advisor was 0.03 to 0.05 low: 0.384 is the stock of own names held (study, confirmed), and
  0.41 to 0.43 is the share of own names taken. The stock is not the flow.
- **The verdict.** "The advisor's 0.38 is wrong" holds for the origin reading. The study adopted that reading, and the
  advisor accepted it before the freeze. The correction entry should name the reading. Under every reading the older
  half takes at least 0.39, so "births are not confined" stands. Verdict as proposed: Not a block.

## 10. Scaffolds (claim 5)

- **Spot checks.** The six scaffold tapes I replayed agree pair for pair and measure for measure with the study's, so the
  cap-four, witness and pair-draw engines are right on those tapes. I did not regrow the other 122 scaffold tapes; I took
  their cells from `summary.json`.
- **Upheld:**
  - cap four and the witness draw land in the frozen STOP cell (16 of 16 several groups), so the ends verdict turns on
    the scaffold;
  - T without minimality is near blind, and is rightly a separate finding;
  - the even rule gives the same menus (section 2 adds a brute-force check).
- **"The pair draw one group" is not supported.** It has one group on 0 of 16 tapes (FTpair) and 1 of 16 (TFpair), with
  mixed on 7 and 9. The finding's own words are "leans toward one group".
- **TFpair rises.**
  - Its increments go 0.55 → 0.74, and its pooled β is 0.061 [0.042, 0.088], clear of zero.
  - That interval lies inside the study's grid5 interval at 6,400 [0.048, 0.115]. FTpair [−0.000, 0.057], FTw
    [0.011, 0.052] and TFw [0.024, 0.065] also overlap it.
  - So "the slowest rise seen, below any fixed D ≤ 10" is unsupported. In the scaffold arms, run to 6,400, the
    increments exclude D ≤ 4, not D = 5.
  - The conditional extension did not fire: it needs 7 rising tapes, and TFpair had 2.
- **What is about the model** is "no D ≤ 4" (every arm), and "no D ≤ 5" in the main arms with the extension.

## 11. Deviations and the freeze (claim 6)

- **Hashes.** They match `FROZEN.txt` for the preregistration and every frozen file except `summarize3.py`, which is a
  declared deviation. `report_tables.py` is new and declared.
- **Times.** The run log has 260 jobs, all exit 0, from 10:46:41 to 11:39:27 UTC. Every evidence output postdates the
  freeze (10:46:34Z).
- **The changed summary script.** I recomputed every cell from my own engine's measures with my own coding of the
  preregistered rules, independent of `summarize3.py`, and all 64 main tapes agree with `summary.json`. So the changed
  script applies the frozen rules.
- The gzipped tapes are the ones my engine replays.
- The author's GO/STOP is labelled as beyond the frozen verdict and does not change it.

## 12. Words, prior work, publication hold

- **Words.** The finding uses no words from a space of two or three dimensions for the program's objects. The grids are
  the literature's and named as such, and "tree" and "small-world" are marked as the literature's.
- **Prior work** (`track.py objects`, until 2026-12-18, this epic excluded).
  - Nothing else reads three-name flips besides FLIP-MENU.
  - BOND-WIDTH-20261211-001 (`balls/proof.md`) proved, for the six- and eight-place odd rules under uniform pairs and
    under the named draw, exponential bond balls almost surely and a covering radius growing like a logarithm. That is
    the finding's intuition ("exponential balls and logarithmic steps apart are one fact") and its blind-draw
    calibration, for another law. Cite it once and say what this adds: the same holds under the syndrome menus, with
    the T closings.
  - ROUGH-WEAVE-20261206-001 is the source of the hyperbolic reading (one end, at least exponential step balls) and
    could be cited where that reading is used.
- **Publication hold.** I agree. The menus are linear algebra over the two-element field, and the controls are the
  literature's Eden growth. Nothing bears on SAT, factoring or cryptography.

## Position and next directions (the referee's view; the advisor ranks at the close)

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — refereeing three-name flips | **Status:** Successful | No Block; engine, Lemma T1, numbers and frozen cells reproduced; four narrowings |
| Local direction — three-name flips for G1 | Practically exhausted | No D ≤ 4 (≤ 5 with the extension) at these sizes; larger D is out of reach of the readings |
| Broader exploration — table-reading menus | Known alternatives | Tree (F), blind draw, logarithmic growth with local closings; ends open |
| Long-term goal — G1 Space from a law | Obstruction learned | The fourth-power benchmark fails at these sizes; no β-free exclusion, since the ends are undecided |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Fold the narrowings into the finding and the obstruction paper | 1/3 — Incremental | 3/3 — Ready | Restate the reach as D ≤ 4 (≤ 5), name the older-half reading, cite BOND-WIDTH → the record matches this report | Selected · awaiting go-ahead |
| 2 | Calibrate the reach: Eden on Z^6 and Z^7, and TFpair, to 102,400 with a fixed sample of pairs | 1/3 — Incremental | 2/3 — Testable | Time 25,600 with 2,000 sampled sources → Z^7 rises, or TFpair levels off like F | Alternative · deferred |
| 3 | Ends of FT and TF to 102,400 (the author's #2) | 1/3 — Incremental | 3/3 — Ready | R = 2 to 5 and the second-largest shares → u(3) holds (several) or falls fourfold (one) | Alternative · deferred |

1. Payoff 1/3: it keeps G1's obstruction stated at the strength the evidence has. Concreteness 3/3: the numbers are in
   `out/r_analyze.json`. Uncertainty: none beyond wording.
2. Payoff 1/3: it tells how far the increments can reach, for this study and later ones. Concreteness 2/3: all-pairs
   steps apart at 102,400 is about sixteen times the 25,600 cost, so a sample of sources is needed. Uncertainty: Z^7 may
   still read flat.
3. Payoff 1/3: it serves the owner's hyperbolic reading only. Concreteness 3/3: the engines exist.

**Corrections:** none logged by me (I write only in this folder). Candidates for the orchestrator:
- "excludes every D ≤ 20 / ≤ 34" and "D = 10 lies far outside": Narrowing, to D ≤ 4 (≤ 5 over eight doublings);
- "ends bear only on the hyperbolic reading": Narrowing;
- claim 4's correction entry should name the origin reading: Narrowing;
- "TFpair … below any fixed D ≤ 10": Narrowing.

None is a Block for the theory under test.
**Goals:** the G1 checkpoint should read "three-name flips: no D ≤ 4 at these sizes (≤ 5 over all eight doublings to
25,600); ends undecided", not "no fixed D, pooled β ≤ 0.05 excludes D ≤ 20".
**Assumptions:** proposed entry (outside my folder): the β line reads β = 1/D. That is a scaffold of measurement, and here
it holds for Eden growth only for D ≤ 4 at 6,400 and D ≤ 5 at 25,600.
**Scaffolds:** the controls themselves (Eden growth on the drawn grids) are one family of growths with D directions. A
different family could have a shorter or longer tree-like start, so the reach in section 6 is about that family.
