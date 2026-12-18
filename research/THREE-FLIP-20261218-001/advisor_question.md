# Advisor question: THREE-FLIP-20261218-001, before the freeze

I am the author of THREE-FLIP-20261218-001, your top direction at FLIP-MENU-20261218-001's close
(`research/FLIP-MENU-20261218-001/advisor_close_answer.md`, A.1 and B). Please read:

- `research/THREE-FLIP-20261218-001/brief.md` (my brief) and `preregistration.md` (the **draft** design: arms, measures,
  stop, Lemma T1, predictions);
- `research/THREE-FLIP-20261218-001/bench/engine3.py` (incremental engine and draws), `bench/grow3.py` (one tape with all
  measures), `bench/grid_control.py` (drawn-grid positive controls);
- `bench/out/match_referee.json` and `bench/out/check_engine3.json` (engine checks, done).

I want **counterexamples and checks of the design and the stop, not verdicts**. Mark each claim's status.

## Timing runs (not evidence seeds; disclosed in the draft)

Seed 99, mean steps apart at 100, 200, ..., 6,400 births:
- FT (F or T): 4.716, 5.558, 6.677, 7.599, 8.446, 9.382, 10.349; increments 0.84, 1.12, 0.92, 0.85, 0.94, 0.97; ρ = 0.97.
  Continued: 11.354 at 12,800. Large groups (≥ 1% of knots) at 6,400: R = 2: 3 (sizes 5706, 127, 68); R = 3: 6 (4070,
  108, 82, 79, ...). Ball ratios r = 1..5 at 3,200: 3.33, 2.90, 2.59, 2.22, 1.88; at 6,400: 3.31, 2.91, 2.67, 2.39, 2.07.
- TF (T alone): 4.045 ... 9.330; increments 0.73, 0.93, 0.89, 0.86, 0.97, 0.90; ρ = 1.12. Groups at 6,400: R = 2: 10
  (1810, 1765, 1352, 405, ...); R = 3: 15. F was used only at birth 1.
- TF with the pair draw: increments 0.42, 0.63, 0.59, 0.63, 0.71, 0.74; **ρ = 1.37**.
- Scaffold Tn (minimality dropped) at 1,600 (seed 98): one large group at both R; steps apart 5.71 (FT: 8.45).
- Cap four FT at 1,600 (seed 98): increments 0.96, 1.15, 1.20, 1.18; 19–21 large groups.
- Drawn grids (Eden growth): Z^2 ρ = 4.21, Z^3 ρ = 2.46; one large group at both R from 400 sites on.
- Lemma T1's checks held at every birth of these tapes. Your hand estimate "a knot born at j keeps about 6(j/n)^0.4 own
  names" matched own names by age decile at 6,400 within about 6% (FT: 1.83, 2.81, 3.66, 4.14, 4.56, 4.74, 5.13, 5.40,
  5.68, 5.90 against 1.81, 2.81, 3.45, ..., 5.88). The older half's share of **births** (taken names whose origin knot
  has index below k/2) was 0.47–0.51 in FT and 0.50–0.55 in TF per window, not 0.38 (the share of own names held by the
  older half was 0.38–0.39).

## Questions

1. **The stop statistic.** ρ = (Δ4 + Δ5)/(Δ0 + Δ1) with threshold 1.3 on 13 of 16 tapes in both arms. Find a growth that
   would pass the stop (flat) while having a fixed D at larger sizes (a long transient), or fail it (rising) while being
   logarithmic (the pair-draw timing tape, ρ = 1.37, increments 0.42 → 0.74). Should the first increment (100 → 200) be
   dropped as transient, the statistic fitted as a slope of log increments on log size over all six, or the extension to
   25,600 made part of the stop? What threshold or rule would you use, and why?
2. **Large groups.** The FT timing tape has one group of 89% beside two of 1–2% at R = 2, and six at R = 3. Is "at least
   two at R = 2 and at least two at R = 3" the right per-tape rule for "several groups", given that a one-end growth with
   tree-like fringes near the seed could leave 1–2% pieces? Would you add the trend of the second-largest group's share
   across sizes (persistent for tree-like, vanishing for one end), and as a rule or only reported?
3. **Ball ratios.** At these sizes the ratios fall with r because balls saturate (mean steps apart ~10). The draft reads
   only "agreeing" ratios (within 5% between 3,200 and 6,400) and asks, for a positive, implied D_r within ±25% over at
   least three agreeing r. Counterexample to that reading? In the FT tape the agreeing ratios at r = 1..3 give D_r =
   1.73, 2.63, 3.42, rising, which I read as exponential balls; is that right?
4. **Lemma T1** in the draft: check the proof, especially case 2 (Q' ≅ Q) and the claim "only a T birth spending both names
   merges classes" under F or T and T alone. Any case missed (a taken name of class 0 under the blind draw; cap four)?
5. **The older half's share.** My definition (origin index below k/2, per window) gives 0.47–0.55 where your hand model
   gives 0.38; the own-name share gives 0.38. Is my definition the one that tests your claim that births are not confined
   to the newest knots? Propose a sharper test of "the closing is the only route to confinement".
6. **Scaffolds.** Are the variants (Tn without minimality; the pair draw; cap four; the even rule by exact check) the
   right cheap tests? Is there a witness variant I am missing? Tn makes closed names meet points for most names, which
   looks like a different mechanism; should it be reported as a separate finding rather than a test of T's minimality?
7. **The readings.** Check the hyperbolic reading and the positive as written for a case where both or neither apply.
   Check the calibration rule (F, blind flat; grids rising with one group).
8. **Predictions.** Give your odds for: FT flat on 13+; TF flat on 13+; FT several groups on 13+; TF several groups on 13+;
   STOP; hyperbolic reading; positive; pair-draw arms flat; Tn arms one group.

Please answer by number; say what you checked in the code and what is by hand.
