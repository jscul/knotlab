# Referee report R1: PATTERN-RATE-20261208-001

*Saved by the study's thread from the referee's final message (a background Claude Opus subagent at extra-high effort;
the harness refused its own write), unchanged in substance. Its code (`r_census.py`, `r_decline.py`, `r_ratio.py`,
`r_rules.py`, `r_lawA_step.py`, `r_trend.py`, `r_archived.py`) and outputs are in this folder and import nothing from the
study. The archived gate ran as a black box only in `r_archived.py`, after agreeing with the referee's own enumeration
gate on 10,656 offers. Runs capped at 8 GB and four cores; the two `r_archived.py` runs stopped at their time limits.*

## Verdict: confirmed with fixes

No step of the proof fails: the thinning is exact from any time inside a race, the martingale bound and K ≤ 2^N − 1 hold,
Chebyshev is correctly applied. The law-A remark is a correct proof. Section 4 is correct, its r ≥ 2 counterexample
reproduced on a family every rule can reach. The census recounts exactly in all five arms; the `size_1` control agrees on
96 of 96 stages. The inequality m_T/m_end ≥ q holds on all 81,632 race stages evaluated (smallest margin 1.155·q). Fixes:
the launch decline's explanation is wrong at 9/10; the fourth-race zero's wording; two of the three old-write completions
under the one- and two-step rules are (z,u,v), not the named pattern; "sealed parts" and "every local third rule"; small
errors.

## 1. The proof (sections 1–3): correct

- **Section 1.** m_T and m_end depend only on the stage; T is admitted on every continuation (launch argument; two-name
  lemma). q is the same for every attempt: degrees on D are fixed by H and the race index (asserted on all 81,632 stages:
  2; 3, 2; 4, 3, 2; 5, 4, 2, 2). Exactness holds from any time k inside the race: P(thinned success | F_k) = q·P(race ends
  | F_k) = q; section 2 needs this stronger form, which the proof should state. The threshold q·m_end/m_T ≤ 1 by Lemma 2
  (computed below). Races end almost surely (P grows by at most 2 per accepted write). A draw can be the target of two
  attempts at once: one uniform per attempt and per draw. Nothing uses disjointness.
- **Section 2.** M_y = α_H until y's birth. K ≤ 2^N − 1 correct (following one member of each birth pair reaches y in at
  most N − 1 steps); on stored histories at most 3 attempts enrol one name (bound 15). A fresh birth moves at most 2K
  attempts, an old write 3K; orthogonality and Σ_k E[ΔM_y(k)²] = α_H(1 − α_H) give the bound.
- **Section 3.** Correct; it proves T_n/n → α_H a.s. on E for the thinned count; for the real count only the lower limit.
- **Small errors.** "4,604 of 10,998" counts from name 3 (from name 4: 10,982); "up to 2^N − 1" is a bound: "at most".

## 2. The law-A remark: holds

The fresh offer on (a,y) is admitted during every protected attempt (no fan can form; computed on 100,690 of 100,690
end-stages, 22,544 under law A), ends the race and is never a pattern write. A named old third costs at most 3b/(Pn)
(`growth.py` 254). Given the draw ends the race the target wins with chance at most 3b/((1−b)(y+1)), needing neither the
race's end nor a bound on P; the sum is at most (3b/(1−b))(1 + ln n); Markov along 2^j with monotonicity is correct. The
launch bound 2(1−b)/(2 + bP/n) is correct; it is that bound which needs P = O(n). Law A's zero for old-write patterns is a
proof (by hand, refereed).

## 3. The census

- **Recount: identical** for `census.json` (three arms, every race, outcome and third) and `census_rules.json` (seeds 1,
  3, 16 stalled under both rules at the four triples on 0–3). Old writes a name 1.500/1.491 at 9/10, 0.277/0.298 at 1/2,
  0.668/0.708 under law A.
- **`size_1` control: agrees on all 96 stages** (16 histories × 2 widths × 3 arms).
- **m_T/m_end ≥ q on stored stages: holds with margin.** m_T exact (walk end law by LU, checked against fractions and
  Lemma 1 to 10^(−16)); m_end bounded above with no gate and below by admitted fresh offers; exact on stages of at most 20
  names with own gate (agreeing with the archived gate on 10,656 offers). Least ratio to q (bound / exact on small
  stages): launch at 1/2 1.155 / 1.540; u 1.516 / 2.043; v 1.991 / 2.664; old (y,u,v) 9.24; at 9/10 1.237 / 2.184,
  1.702 / 3.444, 2.412 / 5.076, 12.07. Exact launch chances on large stages with the archived gate: at 1/2 0.594 to 0.785
  over 42 launches, no trend; at 9/10 (one history) 0.31 at fraction 0.05 falling to 0.146 at 0.8, least 2.11·q.
- **The launch decline.** Quick resolutions do not lean to failure (success by delay level in every arm); in a fixed
  window after birth the shares are level; at matched delay by sixths the 9/10 share falls (0.172 to 0.132) while 1/2,
  law A and the one- and two-step rules have no trend; per history, first two thirds minus last third +0.029 at 1/2
  (t = 1.7), +0.026 at 9/10 (t = 2.6), +0.014 law A (t = 0.9), −0.027 and −0.017 under the local rules. At 9/10 the decline
  is real: the exact per-draw launch chance falls with the stage (0.31 to 0.15) while the no-gate bound stays flat, so the
  gate refuses fewer old offers touching y as the stage grows. The theorem is untouched (q is a lower bound).
- **The fourth-race zero.** The old write wins a fourth race with per-draw chance 0.014–0.026 on all 271 stages, so about
  0.7 to 1.2 successes were expected among 47 resolved races; zero had chance about 0.3–0.5. Say "about one was expected".
- **"Repeats that referee's figures":** the shares agree, the counts differ; say "agrees with".

## 4. Section 4: correct

The class statement holds (only Lemma 2's two inputs use the rule; P(E) depends on the rule and the theorem's "on E"
absorbs it). Walk: C = 1/2 (largest computed intrusion 0.5000 over 36 stages); (R2) needs every route length possible.
Uniform within one step: C = 2 correct (largest computed 0.934); (R2) for thirds that are partners of the pair; c_t
depends on partner sets: "depends only on H". Uniform within r ≥ 2 fails (R1): family (0,i,i+1), (0,i,j), fresh x on
(0,1), all prefixes faithful and reachable; x's intrusion (m+1)/4 under the two-step rule (20.25 at m = 80), 0.9–0.994
one-step, 0.5 walk; for r ≥ 2 (R2) also fails for writes on a pair holding y or z. Law A fails (R2). The joins' thirds lie
three or more steps away (6 and 8 at depths three and five). Old-write completions under the local rules: (y,u,v) once and
(z,u,v) twice (a different pattern); 3 of 48 against the walk's 0 of 47 is not significant (Fisher 0.12). "Behave like the
walk's" is too strong: "race shares of the walk's order".

## 5. Overclaims and words

Finding: the decline's explanation and "in every arm"; "likely whatever the chance"; "repeats"; `size_1` now run; "rules
weighting the third by local partners" reads wider than R1 and R2 (the two-step rule weights by local partners and is not
covered); "any length law giving every length positive chance"; law A's zero now refereed; "computed for depth two (and
three)". Decision: "sealed parts" is undefined ("protected copies"); "every rule meeting R1 and R2"; P = O(n) for b < 1/3 is
a hand sketch; direction #2 largely done; the exact inequality done. Corrections entry: replace "which the end of the
histories alone can make" with the measured result; "in the three arms of the census". Goals entry: "the proved lower
bound α_H is tiny"; "this proof would need". No words from a space of two or three dimensions.

## Not checked

Lemma 2, the two-name lemma and pattern admission beyond this need (cited, refereed); exact m_end on large stages beyond
the launch's first stage and one 9/10 history; the drift sketch; α for joins deeper than three; the census's dispersion by
history; the rule histories regrown; literature.
