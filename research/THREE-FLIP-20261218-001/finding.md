# THREE-FLIP-20261218-001: under three-name flips holder steps add about one per doubling, so no four directions at these sizes

**Result.** In the menu "F or T", two available names meet in either of two ways. Under F, they have the same nonzero
syndrome. Under T, they have different nonzero syndromes and a third available name has their sum as its syndrome (a
three-name flip, the referee's definition). We grew knots under this menu, and under T alone, from the seed to 25,600
births on 16 tapes each.

**Mean steps apart between knots grows like a logarithm of size.**
- In every doubling from 100 to 25,600 births, it adds 0.95 to 1.03 in FT and 0.85 to 0.90 in TF (arm means).
- The per-tape slope β of the log increments is below the frozen line (0.095, a fixed number of directions D ≈ 10.6)
  on 14 of 16 FT tapes and 16 of 16 TF tapes to 6,400 births.
- Over all eight doublings to 25,600 it is below the line on 16 of 16 in both arms.
- The pooled β is 0.021 (95% interval −0.007 to 0.049) in FT and 0.010 (−0.007 to 0.029) in TF. A fixed number of
  directions D predicts 1/D, so D = 4 (0.25) lies far outside. The referee's controls bound what this excludes: Eden
  growth on the drawn grids Z^6 to Z^8 also reads flat or falling at these sizes, so the data exclude D ≤ 4 in the
  frozen window and D ≤ 5 over all eight doublings, not D = 10 (see "After the referee").
- The controls calibrate the rule. Eden growth on the drawn grids Z^2, Z^3 and Z^4 rises on 16 of 16 tapes (pooled β
  0.50, 0.33, 0.24). Z^5 reads flat at 6,400 on 9 of 16 but rises by 25,600 (median β 0.12), while FT and TF stay at
  0.017 and 0.010.

**The frozen ends rule is undecided.** The rule asks for two or more large groups once the seed's 2-ball and 3-ball are
removed, with the pieces persisting to 25,600.
- FT meets it on 12 of 16 tapes and TF on 6 of 16; 13 were needed. So the frozen verdict is **"no fixed D at these
  sizes; ends undecided"**, not the STOP.
- Beyond the 3-ball, the second-largest group keeps 11–15% of the knots to 25,600, like the tree F's 11%.
- Beyond the 2-ball, the pieces join into one large group on 4 FT tapes and 9 TF tapes by 25,600.

**Births land at all ages.**
- The older half of the knots supplies 0.48 (FT) and 0.50 (TF) of taken names in every window from 100 to 25,600
  births.
- Steps to the seed grow by a constant 0.51 (FT) or 0.45 (TF) per doubling.
- The advisor's hand account of the quotient is exact (Lemma T1, proved; 0 violations on all tapes), with one route to
  closing it missed. Its estimate of 6(j/n)^0.4 own names per knot holds within 8%.
- Flatness holds in every scaffold arm except FTpair (12 of 16, one short of the line) and the separate menu TnF
  (11 of 16); every pooled β is below the line. The ends verdict turns on the scaffold: cap four and the witness draw
  give several groups on 16 of 16.

Evidence class: computation (16 tapes per arm, 260 frozen runs), one lemma proved before the runs (T1), exact checks of
the engine against the referee's code, and an exact-table check of the rule. Not refereed.

## Definitions

- **The variant law, cap three** (THIRD-KNOT-20261218-001).
  - The seed is knot 0 on names 1..8. Birth k places knot k on two available names and the fresh names
    9+6(k−1)..9+6(k−1)+5.
  - A name is available with one or two holders and spent at three.
  - The odd rule is O = {1, 3, 5, 7}.
- **Syndrome class** [x] of an available name: its holder vector in Q = F2^K / R, where R is spanned by the spent names'
  holder vectors (the literature's cokernel of the incidence matrix).
  - Equal classes exactly when equal syndromes; class 0 exactly when syndrome 0 (FLIP-MENU's homology check).
  - c = K − rank R is the number of checks.
- **F** (the flip menu): x and y meet when [x] = [y] ≠ 0.
- **T** (three-name flips, the referee's definition): x and y meet when [x] and [y] are nonzero and different and some
  other available name z has [z] = [x] + [y]. Under O, flipping x, y and z keeps the table iff the three classes sum to 0,
  and no smaller flip inside the three keeps it.
- **Arms**: FT is F or T; TF is T alone, with F only when T is empty; F is F alone; blind allows every pair of available
  names.
- **The named draw**: a name uniformly among names with a partner, then a partner uniformly among its partners. All
  arms use it except the draw scaffolds.
- **A taken pair**: the two names one birth took.
- **d** of a birth: the least number of steps in the knot graph from a holder of x to a holder of y before the birth.
  The knot graph joins knots that share a name with two or more holders. **Short**: d = 1 or 2.
- **Closed name**: an available name of class 0. F, T and their unions never take one.
- **β** of a tape: the least-squares slope of log2 of the increments of mean steps apart per doubling of births, over
  the five doublings from 200→400 to 3,200→6,400.
  - A fixed number D of directions predicts β = 1/D; a logarithm predicts β = 0.
  - **Flat**: β < 0.095, the brief's line at D ≈ 10.6.
- **Large group**: a connected group holding 1% or more of the knots once the knots within R = 2 or 3 steps of the seed
  are removed (the literature's ends of a graph). u(R) is the share of the remaining knots outside the largest group.
- **Several groups**, **one group** and **mixed** are as in the [preregistration](preregistration.md).

## Lemma T1: what one birth does to the quotient (proved before the runs)

Let birth k take x and y with classes a = [x] and b = [y], under any menu and cap.
1. **Neither name spent.** Q gains the newborn's generator e_k, c rises by one, and no class merges. x, y and the fresh
   names take a + e_k, b + e_k and e_k.
2. **Exactly one spent** (x). Its relation a + e_k only expresses e_k, so Q and c are unchanged. The fresh names join
   class a and y takes a + b; when a = b, this closes y.
3. **Both spent.**
   - If a = b (every F birth), the case is as 2.
   - If a ≠ b, Q is divided by a + b and c falls by one. Every occupied pair of classes u and u + a + b merges, and the
     class a + b becomes 0. Under T this closes the witness z's class.

The proof is in the [preregistration](preregistration.md). The advisor checked it by hand
([answer](advisor_answer.md), item 4) and found one route to closing that the draft missed: an F birth spending one
name.

So the advisor's hand account at FLIP-MENU's close (section B) is exact, with that addition:
- Under F or T, and under T alone, **only a T birth spending both names merges classes**.
- Closing has two routes: a T birth spending both names closes a class, and an F birth spending one name closes the
  other.
- c = 1 + (births spending no name) − (births spending both names of different classes).

**Checked at every birth of every tape** (all 1,638,400 births of the main arms and 819,200 of the scaffold arms):
- 0 violations;
- up to 6,400 births, the whole partition of the old names was compared with the predicted merge at each case-3 birth:
  3,472 FT births and 4,042 TF births, 0 disagreements.

## The frozen design and its deviations

The design is [preregistration.md](preregistration.md), frozen at 10:46:34Z before the first evidence run. Its sha256
and the code's hashes are in [`bench/out/FROZEN.txt`](bench/out/FROZEN.txt). It was not committed, so the freeze rests on
that record and the file times.

**Before the freeze:**
- The engine matched the referee's probe exactly ([`bench/out/match_referee.json`](bench/out/match_referee.json)):
  - 16 F-or-T tapes and 16 blind tapes, pair for pair and d for d;
  - 1,616 states, class for class and partner for partner;
  - 32 of 32 steps-apart values, including 2.83, 3.89, 4.74, 5.53.
- It passed the wider checks and the exact-law tests of its rejection draws
  ([`bench/out/check_engine3.json`](bench/out/check_engine3.json)).

**The advisor** (Opus 5.5 at max effort, standing in for Fable 5.2) was consulted once ([question](advisor_question.md),
[answer](advisor_answer.md)). Everything adopted is listed at the end of the preregistration. Its main changes:
- The per-tape rule became β over the last five doublings. Its counterexamples showed the brief's ρ turning on the first
  increment alone.
- The group rule was hardened: the pieces must persist (u(3) at 6,400 at least half its value at 1,600) and recur at
  25,600.
- The ball ratios left the decision cells, because D_r rises toward D even on Z^4.
- grid4 and a witness draw were added.
- The menu without minimality, Tn, became a separate finding.

**Deviations:**
1. `summarize3.py` gained reported fields after the freeze (grid increments, u(R) for the grids). The decision rules are
   unchanged.
2. `report_tables.py` was added after the freeze. It only prints the summary.
3. After the runs, the tape and control outputs were gzipped (178 MB to 38 MB), and `summarize3.py` was taught to read
   `.json.gz`. The summary it writes is byte for byte the same as before the compression.

**Every run as registered:**
- 260 jobs, 16 at a time, each under a cap of 8 GB; all exited 0; 10:46:41 to 11:39:27 UTC
  ([`bench/run_all.sh`](bench/run_all.sh), [`bench/out/run_all.log`](bench/out/run_all.log)).
- The conditional extension of scaffold arms (rising on 7 or more tapes) was not triggered. The most was 5, on TnF.

## Results

Files: [`bench/out/summary.json`](bench/out/summary.json) (every number below; `summarize3.py`),
[`bench/out/report_tables.md`](bench/out/report_tables.md), tapes in `bench/out/grow/` and controls in
`bench/out/grid/` (both as `.json.gz`), the rule check in `bench/out/rule/`.

### Cells (16 tapes each)

| Arm | Flat | Several | One | Mixed | β median [range] | pooled β [95%] | β to 25,600 (median; flat) | Cell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **FT** | **14** | **12** | 0 | 4 | 0.024 [−0.082, 0.148] | 0.021 [−0.007, 0.049] | 0.017; 16 of 16 | flat, groups undecided |
| **TF** | **16** | **6** | 0 | 10 | 0.014 [−0.060, 0.078] | 0.010 [−0.007, 0.029] | 0.010; 16 of 16 | flat, groups undecided |
| F | 15 | 16 | 0 | 0 | 0.029 [−0.035, 0.098] | 0.025 [0.007, 0.044] | 0.026; 16 of 16 | flat, several groups |
| blind | 16 | 0 | 16 | 0 | −0.022 [−0.056, 0.021] | −0.020 [−0.031, −0.009] | −0.019; 16 of 16 | flat, one group |
| grid2 | 0 | 0 | 16 | 0 | 0.502 | 0.502 [0.496, 0.507] | 0.501; 0 | rising, one group |
| grid3 | 0 | 0 | 16 | 0 | 0.323 | 0.327 [0.308, 0.348] | 0.332; 0 | rising, one group |
| grid4 | 0 | 0 | 16 | 0 | 0.243 [0.101, 0.383] | 0.242 [0.203, 0.280] | 0.243; 0 | rising, one group |
| grid5 (reported only) | 9 | 0 | 16 | 0 | 0.082 | 0.081 [0.048, 0.115] | 0.124; 3 of 16 | — |

- **Verdict, as frozen:** calibrated. F is flat and has several groups; grid2–4 rise with one group on 16 of 16.
  - STOP: no. The group condition fails: FT 12, TF 6.
  - Hyperbolic reading: no. No flip tape has one group.
  - Positive: no.
  - **No fixed D at these sizes; ends undecided: yes.**
- The brief's original statistic ρ is below 1.3 on 15 of 16 FT tapes and 16 of 16 TF tapes. The two FT tapes that read
  rising by β (seeds 5 and 6, β 0.112 and 0.148) read flat over all eight doublings (0.070 and 0.083).
- The blind draw lands in "flat, one group", the cell the hyperbolic reading would have used. That cell means "like the
  blind draw".

### Steps apart (arm means)

| Arm | 100 | 400 | 1,600 | 6,400 | 25,600 | increments per doubling, 100 → 25,600 |
| --- | --- | --- | --- | --- | --- | --- |
| FT | 4.48 | 6.44 | 8.41 | 10.45 | 12.49 | 0.97, 0.99, 0.95, 1.02, 1.01, 1.03, 1.02, 1.01 |
| TF | 4.06 | 5.77 | 7.53 | 9.28 | 11.07 | 0.85, 0.85, 0.86, 0.90, 0.89, 0.87, 0.90, 0.90 |
| F | 6.66 | 9.52 | 12.50 | 15.57 | 18.70 | 1.43, 1.43, 1.49, 1.50, 1.53, 1.54, 1.57, 1.56 |
| blind | 3.24 | 4.14 | 5.03 | 5.90 | 6.75 | 0.44, 0.46, 0.44, 0.45, 0.44, 0.43, 0.43, 0.42 |
| grid4 | 5.35 | 7.09 | 9.39 | 12.51 | 16.94 | 0.89, 0.85, 1.05, 1.24, 1.43, 1.69, 2.01, 2.42 |
| grid5 | 5.39 | 7.09 | 8.79 | 10.76 | 13.40 | 0.84, 0.85, 0.85, 0.84, 0.91, 1.06, 1.22, 1.42 |

- From 800→1,600 to 12,800→25,600, grid4's increments nearly double (1.24 to 2.42) and grid5's rise by 69% from their
  start (0.84 to 1.42 over all eight doublings). Over the same doublings FT's go from 1.02 to 1.01.
- The mean steps from the seed grow by 0.49–0.54 per doubling in FT, 0.45–0.46 in TF, 0.74–0.79 in F and 0.31–0.34 in
  blind, flat in every arm.

### Large groups (the frozen rule, and the trend)

| Arm | ≥ 2 at R = 2 and 3 at 6,400 | u(3) persists | ≥ 2 at both R at 25,600 | u(2) at 1,600 / 6,400 / 25,600 | u(3) at 1,600 / 6,400 / 25,600 | second-largest share at R = 3, 1,600 / 6,400 / 25,600 |
| --- | --- | --- | --- | --- | --- | --- |
| FT | 14 | 16 | 12 | 0.42 / 0.27 / 0.17 | 0.70 / 0.61 / 0.47 | 0.11 / 0.13 / 0.12 |
| TF | 11 | 12 | 7 | 0.25 / 0.09 / 0.06 | 0.69 / 0.50 / 0.37 | 0.11 / 0.13 / 0.15 |
| F | 16 | 16 | 16 | 0.73 / 0.73 / 0.73 | 0.82 / 0.82 / 0.82 | 0.11 / 0.11 / 0.11 |
| blind | 0 | 0 | 0 | 0.0004 / 0.0001 / 0.0000 | 0.017 / 0.002 / 0.0001 | 0.0015 / 0.0002 / 0.0000 |

- The failing tapes fail mostly at R = 2: by 25,600 they have one large group there (FT seeds 1, 3, 9, 14; TF on 9
  tapes). TF also fails "u(3) persists" on 4 tapes; seed 11 fails only on that.
- At R = 3, every FT and TF tape keeps 2 to 16 large groups at 25,600.
- The removed balls are small: 105 and 581 knots (FT) and 123 and 737 (TF) of 25,601 at R = 2 and 3.
- *Post hoc reading, not a verdict:* FT and TF sit between the tree F and the blind draw.
  - Beyond the 3-ball, branches keep a fixed share, like F's, which is the mark of several ends.
  - Beyond the 2-ball, cross-links at distance 3 join them, and the share outside the largest group falls slowly. It
    falls about 1.5-fold per two doublings, where frozen pieces would fall fourfold.

### Ball ratios (reported, not decision cells; pooled means)

| Arm | r = 1..5 at 6,400 | r = 1..5 at 25,600 | implied D_r at 6,400 |
| --- | --- | --- | --- |
| FT | 3.21, 2.73, 2.49, 2.27, 2.06 | 3.22, 2.77, 2.57, 2.42, 2.25 | 1.68, 2.48, 3.16, 3.68, 3.97 |
| TF | 3.54, 2.98, 2.66, 2.38, 2.12 | 3.55, 3.03, 2.77, 2.56, 2.36 | 1.83, 2.70, 3.40, 3.89, 4.11 |
| F | 2.27, 1.99, 1.89, 1.83, 1.78 | 2.26, 1.99, 1.88, 1.83, 1.80 | 1.18, 1.70, 2.20, 2.70, 3.17 |
| blind | 4.83, 4.78, 4.44, 3.44, 2.20 | 4.85, 4.90, 4.88, 4.36, 3.23 | — |
| grid4 | 3.83, 2.79, 2.26, 1.94, 1.73 | 4.05, 2.91, 2.34, 2.01, 1.79 | 1.94, 2.54, 2.84, 2.97, 2.99 |
| grid5 | 4.05, 3.06, 2.48, 2.10, 1.83 | 4.41, 3.27, 2.63, 2.23, 1.95 | 2.02, 2.76, 3.16, 3.32, 3.32 |

- On the grids, D_r levels off toward D. In FT and TF it climbs with r and is still climbing with size: the ratio at
  r = 5 went from 1.81 to 2.25 (FT) between 1,600 and 25,600.
- That leans toward balls that grow exponentially in steps apart. As the advisor showed on Z^4, at these radii it does
  not exclude a large D. The decision rests on β.
- Only r = 1 agrees tightly between sizes on every FT and TF tape (r = 2 on 11 and 9 of 16).

### Births by age, and the closing (the advisor's hand claims)

| Measure | FT | TF | F | blind |
| --- | --- | --- | --- | --- |
| Older half's share of taken names, window (n/2, n], n = 100 … 25,600 | 0.476–0.487 | 0.492–0.517 | 0.464–0.479 | 0.466–0.476 |
| Lowest window share on any tape, 400 to 6,400; tapes all ≥ 0.40 | 0.445; 16 | 0.466; 16 | 0.440; 16 | 0.425; 16 |
| Births whose older origin is in the older half | 0.64–0.66 | 0.71–0.73 | 0.46–0.48 | 0.71–0.73 |
| Steps to the seed, knots born in (n/2, n] minus (n/4, n/2], 1,600 → 6,400 → 25,600 | 0.57 → 0.55 → 0.52 | 0.50 → 0.46 → 0.46 | 0.80 → 0.78 → 0.77 | 0.41 → 0.38 → 0.38 |
| Own names, older half's share at 6,400 | 0.384 | 0.384 | 0.390 | 0.390 |
| Own names by age decile, largest deviation from 6((q+0.5)/10)^0.4 | 4.4% | 7.9% | 8.0% | 7.4% |

- **Not confined to the newest knots.** The older half supplies about half of the taken names at every size, and the
  steps-to-seed gap between generations stays flat. The advisor's corrected expectation (about 0.5 for births; its 0.38
  is the own-name share, measured 0.384) holds.
- **The own-name estimate holds.** A fit of own(j, n) = 6(j/n)^γ gives γ = 0.392 (FT) and 0.398 (TF), against the
  advisor's 0.4.
- **The closing** (summed over 16 tapes at 6,400 births):
  - FT closed 11,620 names, 10,120 by T births spending both names and 1,500 by F births spending one. TF closed 12,318,
    all by T.
  - 87% (FT) and 86% (TF) of closed names come from the older half of the knots.
  - But closed names are 2% of the available names. Nonzero names without a partner are 8 of 574,521 in FT and 1,101 of
    572,711 in TF (74% of them old).
  - The older half holds 0.461 (FT) and 0.458 (TF) of the names with a partner. The first stage of the draw follows this
    exactly, and the taken-name shares follow it.
  - So neither closing nor partnerlessness grows enough to confine births. Under TF the second route the advisor
    suspected exists, but it is 0.2% of names.
- **c and merges** (16 tapes to 6,400):
  - FT: births by their effect on c were +1 66,418, 0 32,510, −1 3,472, with mean c 3,935.
  - TF: 64,625, 33,733 and 4,042, with mean c 3,787.
  - Every birth with effect −1 merged old classes, and no other birth did, as Lemma T1 says.
  - F births in FT: 20,254 of 102,400. TF fell back to F only at birth 1 (16 of 16 tapes). TFpair also fell back at
    birth 4 on seeds 8 and 9.

### Short cycles

| | FT | TF | blind |
| --- | --- | --- | --- |
| Short share, births 1–100 | 0.47–0.66 | 0.67–0.78 | 0.33–0.47 |
| Short share, births 1–6,400 | 0.525–0.547 | 0.617–0.672 | 0.020–0.026 |
| Short share among births at d ≥ 1, to 6,400 | 0.82–0.88 | 0.77–0.83 | 0.02–0.03 |
| Births at d = 0 / 1 / 2 / 3 / 4 / ≥ 5, to 6,400 (16 tapes) | 37,502 / 41,544 / 13,384 / 6,482 / 2,407 / 1,081 | 20,019 / 50,155 / 16,296 / 9,608 / 4,226 / 2,096 | 188 / 553 / 1,766 / 5,843 / 15,927 / 78,123 |

Above the blind tape of the same seed on 16 of 16 in both flip arms, in both windows. Three-name flips close short
cycles: most births at d ≥ 1 land one or two steps apart.

### Scaffolds (16 tapes each, to 6,400)

| Arm | Flat | Several | One | pooled β [95%] | steps apart at 6,400 | u(3) at 6,400 | Cell |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FTw (witness draw) | 14 | 16 | 0 | 0.030 [0.011, 0.052] | 10.24 | 0.69 | flat, several groups |
| TFw (witness draw) | 13 | 16 | 0 | 0.044 [0.024, 0.065] | 9.56 | 0.67 | flat, several groups |
| FTpair (pair draw) | 12 | 9 | 0 | 0.027 [−0.000, 0.057] | 8.62 | 0.40 | undecided |
| TFpair (pair draw) | 14 | 6 | 1 | 0.061 [0.042, 0.088] | 7.63 | 0.23 | flat, groups undecided |
| FTcap4 | 16 | 16 | 0 | 0.019 [0.003, 0.036] | 11.52 | 0.88 | flat, several groups |
| TFcap4 | 16 | 16 | 0 | 0.016 [0.001, 0.033] | 11.20 | 0.86 | flat, several groups |
| FTn (no minimality; separate) | 13 | 0 | 16 | 0.043 [−0.010, 0.114] | 6.70 | 0.012 | flat, one group |
| TnF (no minimality; separate) | 11 | 0 | 16 | 0.008 [−0.032, 0.054] | 6.74 | 0.013 | undecided |

**The odd rule.** The exact table (the referee's count engine) was compared at the states after 0 to 6 births of FT and
TF tapes 1–4 ([`bench/out/rule/`](bench/out/rule/)). Under O and under the even rule it gives 0 disagreements:
- 8,968 class triples, each kept by a three-name flip iff its classes sum to 0;
- 2,244 class pairs, F iff equal nonzero classes;
- T exactly as the syndrome rule says.

## Predictions

| # | Prediction (odds) | Outcome |
| --- | --- | --- |
| Advisor, FLIP-MENU close | Increments stay flat (0.9); a fixed D (≤ 0.03); one end (≤ 0.15) | Held; none; no arm has one group |
| Advisor, before the freeze | FT flat 0.9, TF flat 0.85 | Held (14, 16) |
| | FT several 0.3, TF several 0.85 | FT 12: not on 13+; TF 6: failed |
| | STOP 0.2, hyperbolic 0.05, positive 0.02 | None of the three |
| | "No fixed D; ends undecided" the likeliest (about 0.4) | **Held** |
| | Pair-draw arms both flat 0.3 | No (FTpair 12) |
| | Tn arms one group 0.75 | Held (16, 16) |
| | F several 0.85; blind one group 0.8 | Held (16; 16) |
| 1, 2 | FT flat (0.85); TF flat (0.85) | Held |
| 3, 4 | FT several (0.35); TF several (0.8) | Not on 13+ (12); failed (6) |
| 5–8 | STOP 0.3; hyperbolic 0.1; positive 0.02; no fixed D with ends undecided 0.5 | No; no; no; **held** |
| 9 | Both pair-draw arms flat (0.4) | No (12 and 14) |
| 10, 11 | Tn one group (0.75); F several (0.85), blind one group (0.7) | Held; held |
| 12 | Lemma T1's checks at every birth (1.0) | Held (0 violations) |
| 13 | Older half ≥ 0.40 in every window 400–6,400 on 13+ tapes, both arms (0.85) | Held (16, 16) |
| 14 | Steps-to-seed gap changes < 0.15 from 1,600 to 6,400 (0.7) | Held (−0.02, −0.04) |
| 15 | Own names within 15% of the hand estimate (0.8) | Held (within 8%) |
| 16 | Short share above blind's on 15+ of 16, both arms (0.9) | Held (16, 16) |
| 17 | Calibration passes (0.75) | Held |
| 18 | Both witness-draw arms flat (0.4) | Held (14, 13) |
| 19 | Both cap-four arms flat with several groups (0.65) | Held (16, 16) |
| 20 | Even rule: no disagreement (0.99) | Held |

## The stop verdict

**The frozen STOP was not met.** Its increment condition holds in both arms (14 and 16 of 16, 13 needed). Its group
condition fails: FT has several groups on 12 of 16 tapes and TF on 6 of 16. The frozen verdict is **"no fixed D at these
sizes; ends undecided."** The run was calibrated: the tree F reads several, the blind draw reads one group, and grid2–4
read rising with one group.

## Scaffolds: about the model or about the scaffold

- **T's minimality** (Tn, a separate finding). Without minimality a closed name meets almost any name, so closed names
  become meeting points for most names.
  - Steps apart is then 6.7 at 6,400, near the blind draw's 5.9 and far from FT's 10.5.
  - The pieces vanish: one group on 16 of 16 in both arms, u(3) about 0.01.
  - FTn lands in the blind draw's cell. So **minimality is what keeps three-name flips from turning into a near-blind
    draw**: the result for T is about T as defined, and Tn is another menu.
- **T's witness** (the witness draw, which weights each partner by how many three-name flips hold it). Flat on 14 and
  13; several groups on 16 of 16. This is the STOP cell. The draw decides the ends verdict and not the flatness.
- **F's use after birth 1** (TF, T alone). Same cell as FT. F's first birth is forced by the seed's symmetry, so it is
  not a scaffold. **About the model.**
- **The named draw** (the pair draw, a pair uniformly among allowed pairs).
  - FTpair is flat on 12 (one short of the line; pooled β 0.027) and TFpair on 14.
  - TFpair's increments rise slowly (0.55 to 0.74; pooled β 0.061, interval clear of 0 and of 0.095).
  - The groups thin toward one (u(3) 0.40 and 0.23).
  - So the pair draw keeps the growth flat at the line's resolution but moves the ends toward one group (the frozen rule
    finds one group on 0 and 1 of 16 tapes). Its pooled β lies inside grid5's interval at 6,400, so it excludes D ≤ 4,
    not D = 5.
- **The cap of three** (cap four). Flat and several groups on 16 of 16 in both arms. This is the STOP cell.
- **The odd rule** (the even rule). The same menus at every state checked, so the same tapes. **About the model.**
- **Summary.** "Steps apart grows like a logarithm" (no fixed D ≤ 4 at these sizes) is **about the model**. It holds at the 13-tape
  line in FT, TF and every scaffold arm except FTpair (12), and every pooled β lies below 0.095. "Ends undecided" is **about the scaffold
  choice**:
  - cap four and the witness draw give several groups (tree-like);
  - the pair draw leans toward one group;
  - the named draw at cap three is in between.

## What it means for G1

G1 asks for space from a law: a growth whose balls grow like r^D for a fixed D. Three-name flips were the last yes/no
reading of the table found that lets names meet across knots from the seed. They do close short cycles: about three in five
births at d ≥ 1 land one step apart (0.64 in FT, 0.61 in TF). But the closings stay local: a T pair's classes are tied through the spent names that make the quotient (an
intuition, not checked), and births land at all ages.

The growth behaves like the literature's random recursive growth (see the intuition below): steps apart and steps to
the seed grow like a logarithm of size,
with no sign of four or fewer directions to 25,600 births (the controls cannot tell six or more directions from a
logarithm at these sizes). Over the same eight doublings, a Z^4 cluster's
increments grow 2.7-fold (0.89 to 2.42) and a Z^5 cluster's by 69% (0.84 to 1.42). FT's go from 0.97 to 1.01 and TF's
from 0.85 to 0.90.

So for G1 this is an obstruction learned for the reading tested. Every table-reading menu tried so far grows one of
three things:
- a tree of doubled links (F);
- a blind draw (L1, and Tn nearly);
- logarithmic growth thickened by local cycles (F or T, T alone).

What stays open is the ends question. Several ends would have excluded every fixed D without the increments; with the
ends undecided, the obstruction to a fixed D rests on the increments alone, and so on their reach (D ≤ 4 or 5). Under the named
draw at cap three, branches beyond the seed's 3-ball keep a fixed share and those beyond its 2-ball merge slowly. As the
advisor showed, no rule on increments at reachable sizes can exclude a power law that overtakes the logarithm near a
million knots. More sizes would therefore not buy a G1 positive.

## Intuition (not evidence)

- **Exponential balls and logarithmic steps apart are one fact.** If |B(r)| grows like λ^r, mean steps apart over all pairs grows
  like log n / log λ, so a doubling adds ln 2 / ln λ.
  - For the blind draw it matches: λ ≈ 4.9 (its ratios at r = 1–3 at 25,600) predicts 0.436, and it adds 0.42–0.46.
  - For the tree F, the increments exceed ln 2 / ln(ratio at r = 5) by 1.32 times (1.56 against 1.18). A tree's pairs
    meet near a common ancestor, so its steps apart exceed what ball growth about one knot predicts.
  - FT and TF sit between, at 1.19 and 1.11 times (1.01 against 0.85, 0.90 against 0.81).
  - So the excess is another reading of "between the tree and the blind draw". Their ratios at r ≥ 3 are still rising,
    so the factors are provisional.
  - Cheapest test: the same factor at 102,400 births. If the excess comes from tree-likeness, it should fall toward 1
    if FT has one end and stay above 1 if it is tree-like (a guess, unchecked).
- **The literature's random recursive tree.** Births at uniformly spread ages give depth about ln n (0.69 per doubling).
  - F, a tree of hanks of at most three knots, adds 0.74–0.79 steps to the seed per doubling.
  - FT and TF add 0.51 and 0.45: the T closings shorten the depth by about a third but do not change its form.
  - A depletion account fits the own-name exponent. Each birth takes two of about 5.6n available names, so an own name
    survives with chance about (j/n)^(2n/L) = (j/n)^0.36. The fitted 0.39–0.40 is the advisor's 0.4. The gap is the
    partner stage, which does not take names uniformly.

## Publication hold

Nothing here bears on SAT, factoring or cryptography. The menus are linear algebra over the two-element field (syndrome
classes, polynomial and long known), and the growth is a random graph process. No method for any hard problem is
proposed or found.

## Files

- **Design.** [preregistration.md](preregistration.md) (frozen, [`bench/out/FROZEN.txt`](bench/out/FROZEN.txt)) and
  [brief.md](brief.md).
- **Advisor.** [question](advisor_question.md), [answer](advisor_answer.md).
- **Engine and checks.** [`bench/engine3.py`](bench/engine3.py), [`bench/match_referee.py`](bench/match_referee.py),
  [`bench/check_engine3.py`](bench/check_engine3.py).
- **Runs.** [`bench/grow3.py`](bench/grow3.py) (one tape and its measures), [`bench/grid_control.py`](bench/grid_control.py)
  (controls), [`bench/rule_check.py`](bench/rule_check.py) (odd against even rule), [`bench/run_all.sh`](bench/run_all.sh).
- **Summary.** [`bench/summarize3.py`](bench/summarize3.py) → [`bench/out/summary.json`](bench/out/summary.json);
  [`bench/report_tables.py`](bench/report_tables.py) → [`bench/out/report_tables.md`](bench/out/report_tables.md).
- **Raw outputs.** `bench/out/grow/*.json.gz` and `bench/out/grid/*.json.gz` (38 MB in all), `bench/out/rule/`, and logs
  in `bench/out/logs/`.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — three-name flips as a route to a fixed number of directions | **Status:** Failed | Steps apart grow like a logarithm to 25,600 births on all 32 flip tapes; ends undecided |
| Local direction — flip menus read from the table, for G1 | Practically exhausted | F grows doubled links; F or T grows logarithmically; without minimality it is near blind |
| Broader exploration — laws that read their own meetings | Known alternatives | The obstruction paper; G19 (line B544); ends only for the hyperbolic reading |
| Long-term goal — G1 Space from a law | Obstruction learned | Every table-reading menu tested grows a tree, a blind draw, or logarithmic growth |

What the attempt leaves unresolved: whether F or T has several ends or one at the named draw and cap three. Several ends
would exclude every fixed D; one end with flat ball ratios would serve the owner's hyperbolic reading. Flips of every size were not run: by the advisor's standard fact they make x and
y meet within one connected part of the syndrome matroid, so the menu is close to the blind draw minus the closed names
(unchecked).

The author's table below is superseded by the advisor's ranking at the close (in the decision record).

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Write G1's obstruction as one paper: the note, the third holder, the flip menu and three-name flips | 2/3 — Substantial | 3/3 — Ready | Add a three-name section (Lemma T1, the flat increments against the Z^4 and Z^5 controls) → a referee finds a Block, or John declines | Selected · awaiting go-ahead |
| 2 | Ends of F or T for the hyperbolic reading: FT and TF to 102,400 births, R = 2 to 5, second-largest shares | 1/3 — Incremental | 3/3 — Ready | Time one tape, cut to an hour → the R = 3 second-largest share falls fourfold over two doublings (one end) or holds (several) | Alternative · deferred |
| 3 | Leave G1 for G19, line B544 (FOUR-RECEIVERS turnover) | 2/3 — Substantial | 2/3 — Testable | Write its missing decision record from turnover.md | Alternative · deferred |
| 4 | Referee this study | 1/3 — Incremental | 3/3 — Ready | An independent engine replays the 16 FT tapes to 6,400 and the cells → a Block | Alternative · awaiting go-ahead |

1. Payoff 2/3: one statement of G1's wall across four readings of the table. Concreteness 3/3: the lemmas and runs exist
   and need writing. Uncertainty: publication is John's decision.
2. Payoff 1/3: it serves the owner's hyperbolic reading only. Concreteness 3/3: the engine runs 25,600 births in about
   ten minutes under load. Uncertainty: it may stay undecided at 102,400 too.
3. Payoff and Concreteness as the advisor rated it at THIRD-KNOT's close; its current state was not read here.
4. Payoff 1/3: it checks a negative result. Concreteness 3/3: the referee's own engine already matches this one to 200
   births.

These ratings and this order are mine. Under the standing rule the advisor ranks the next directions at the close, so the
orchestrator should put this table to it.

**GO/STOP** (author's assessment, beside the frozen verdict):
- **STOP** for G1 on three-name flips, as a route to a fixed number of directions:
  - the increments are flat in both main arms, in every scaffold and over eight doublings;
  - the increments exclude D ≤ 4 at these sizes (D ≤ 5 over eight doublings), by the referee's controls; G1's first
    benchmark, fourth-power growth, is excluded;
  - another round at feasible sizes would meet the same obstruction.
- **What would reopen it:** a variant of the menu whose increments rise like grid4's.
- **The ends question** remains open for the hyperbolic reading only (direction 2).

**Corrections:** none logged by me (I write only in this folder). One candidate for the orchestrator. The advisor's
hand estimate at FLIP-MENU's close, "the older half of the knots hosts about 0.38 of the births"
(`research/FLIP-MENU-20261218-001/advisor_close_answer.md`, A.1), measures 0.48 (FT) and 0.50 (TF) for taken names. The
0.38 is the older half's share of own names (0.384). Verdict: Not a block. Births are not confined, as claimed. The
advisor withdrew the number itself before the freeze.
**Goals:** G1, a checkpoint to add (by the orchestrator): obstruction learned; three-name flips grow logarithmically to
25,600 births (no fixed D, pooled β ≤ 0.05), ends undecided.
**Assumptions:** proposed scaffold entries, none added (outside this folder):
- T as legality, with minimality;
- the named draw over T;
- the β line at 0.095 and the group rule as measures;
- the Eden clusters on the drawn grids as controls only.
**Scaffolds:**
- *Varied, verdict unchanged:* F's use after birth 1 (TF); the odd rule (even rule, the same menus).
- *Draw:* the witness draw is flat with several groups, and the pair draw is flat on 12 and 14 with groups thinned
  toward one.
- *Cap:* cap four is flat with several groups.
- *Minimality:* dropping it gives a different, near-blind menu.
- "No fixed D" is about the model; "ends undecided" is about the draw and the cap.

## After the referee

[Referee report](referee-R1/report.md): **no Block.** With its own engine (it imports nothing from `bench/`) the referee
matched the FLIP-MENU referee's probe pair for pair and d for d on all 32 tapes, regrew all 64 main tapes exactly
(1,331,200 births) with every measure matching, found 0 disagreements against a brute-force table under the odd and even
rules, checked Lemma T1 line by line (0 violations), and recoded the frozen rules to get the same cell on all 64 tapes. So
the frozen verdict stands. The text above has been revised to take in the points below; where it still differs, this
section holds.

- **What the increments exclude.** The study's controls calibrate β = 1/D only up to D = 4: grid5 reads flat on 9 of 16
  tapes at 6,400, and in the referee's controls Eden growth on Z^6, Z^7 and Z^8 reads flat or falling to 25,600 (pooled β
  0.040, −0.043, −0.113). The data exclude D ≤ 4 in the frozen window and D ≤ 5 over all eight doublings, not more. The
  verdict's label should read **"no D ≤ 4 at these sizes (D ≤ 5 over all eight doublings); ends undecided"**. G1's first
  benchmark, fourth-power growth, is excluded at these sizes.
- **Ends and G1.** Several ends would have excluded every fixed D without the increments, which is why the frozen stop
  asked for them; with the ends undecided, the obstruction to a fixed D rests on the increments alone.
- **The older half.** Which holder of a two-holder name hosts a birth is a choice: the study counts the oldest holder
  (0.48 and 0.50); the advisor's own reading gives 0.41 and 0.43, close to its estimate of 0.38, and the newest holder
  0.41 and 0.42. Births are not confined to the newest knots under any reading, so no correction is owed to the advisor.
- **Scaffolds.** The pair draw does not give "one group" (0 and 1 of 16 tapes by the frozen rule; "leans toward one
  group" is right), and TFpair's pooled β (0.061, interval 0.042 to 0.088) overlaps grid5's interval, so what holds in
  every arm is "no D ≤ 4".
- **Prior work.** BOND-WIDTH-20261211-001 proved exponential balls and a logarithmic covering radius for named-draw and
  uniform-pair growth under the six- and eight-place odd rules: the mechanism of this finding's intuition and of its
  blind-draw calibration.

## After the closing advice

The advisor (Opus 5.5 at max effort, standing in for Fable 5.2; [question](advisor_close_question.md),
[answer](advisor_close_answer.md)), asked about this study and the obstruction paper together, ranked first a bound that
would close the family at every size, not only at the sizes run: BOND-WIDTH-20261211-001's height argument
(`research/BOND-WIDTH-20261211-001/balls/proof.md`, "Paying for the height of a prefix") needs only that each birth stays
linked to an earlier knot and that no knot gets more than C/n of the chance of being charged for the next birth. Here a
newborn shares its first name with that name's first holder for good, and the named draw takes the first name uniformly
among the N_p names with a partner (`bench/engine3.py` 385–405, rejection from a uniform available name), so a knot's chance
is at most 8/N_p. If N_p stays at least cn, every knot is within O(log n) holder steps of the seed almost surely, which
excludes every fixed number of directions. By hand; unverified as a theorem about this growth.

My checks against the records:
- **The draw.** `bench/engine3.py` 393–401 draws a uniform available name and retries until it has a partner: uniform among
  names with a partner, as stated.
- **N_p is linear on every arm measured.** Summing the "with a partner" column of `bench/out/summary.json` over the 16
  tapes: FT 5.53n, 5.50n, 5.50n at 400, 1,600 and 6,400 births (the advisor's numbers); TF 5.48n to 5.46n; F 5.61n to 5.58n;
  the witness draws 5.32n to 5.06n; the pair draws 5.59n to 5.48n; cap four 5.87n (FT) and 5.03n (TF). It is measured only
  to 6,400 births, and for the pair draws the bound needs a different quantity (the largest share of allowed pairs touching
  one knot's names), not yet computed.
- **The cited argument** charges each birth to one maker of its inputs and bounds the depth of the charge tree by
  O(log n) when each knot's charge chance is at most C/(n + 1): read in the record, as the advisor says.
- Its paper checks on "open" in the abstract, the first-page table and section 8, and on "two studies", were made against
  the draft before the author's revision; the revised draft already says three studies and "ends open".
- "Steps apart between knots" in this finding means holder steps (the glossary's "steps apart" counts co-knotted pairs
  between distinctions); the paper uses "holder steps".
- Not checked: that "several ends would have excluded every fixed D" has a calibration at these sizes (the advisor says
  the referee's Eden code computes no groups), and its hand counts of ℓ1 balls of Z^6.
