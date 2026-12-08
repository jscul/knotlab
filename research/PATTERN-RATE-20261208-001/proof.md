# Under the walk law every attachable pattern is completed at a positive share of names

*Written on the advisor's corrected plan (thinning, a martingale variance bound, no bound on old writes needed), with the
four mends of its close review and the referee's fixes (R1, confirmed with fixes; [report](referee-R1/report.md)).*

## Setting

The walk law W(b, s) with b, s ∈ (0,1) (A477) and the definitions of SELF-LAYER-LAW-20261208-001 `proof.md`: faithful
stages, held pairs (P of them), partners and deg, attachable patterns H on an entrance pair (y,z), Lemma 2 (the race), the
launch, and E, the event that the fifth name is born. Number names by birth: 0, 1, 2 in the founding knot, then 3, 4, ….

For each name y ≥ 4 the **attempt at y** is the observation of section 4 of that proof, launched at y's birth: its first
race is the launch (the first write touching y must be a fresh name z on a pair of y), and its next |H| races are H's
writes in order, each ending at the first accepted write touching the enrolled names D; the attempt *succeeds* when every
race ends at its prescribed write. Attempts overlap: unlike SELF-LAYER-LAW section 5, an attempt is launched at every
name, whether or not earlier attempts have ended. Let S_n count the names y among 4, …, n − 1 whose attempt succeeds (at
any later time).

## Theorem

For every attachable H there is α_H > 0, depending only on H, b and s, such that on E, almost surely,

  liminf S_n / n ≥ α_H.

So every attachable pattern, those with old writes included, roots a completed protected copy at a positive lower share
of names. No limit of S_n/n is shown (only for the thinned count); copies overlap (a name lies in at most 2^N − 1 attempts), and
each is protected only up to its completion. The joins of every
finite depth are such patterns (SELF-LAYER-LAW, Theorem 3).

## 1. Exact races by thinning

Fix a race with enrolled set D and target T, an event of the draw (the prescribed knot by any held pair of it and any
route, or for the launch either fresh offer on a pair of y). At a raw draw before the race ends let m_T be the raw chance
of T and m_end the raw chance of an accepted draw touching D; both are functions of the stage before the draw (the gate
is deterministic), and T is admitted on every continuation (SELF-LAYER-LAW section 4). Lemma 2 there gives
m_T/m_end ≥ q, where q is the race's bound computed from the degrees of the names of D; these degrees are frozen until the
race ends (y keeps exactly its exterior partners a and c, z keeps exactly a), so q is a constant of the race.

Add to the filtration independent uniform coins, one per attempt and per draw (a draw can be the target of two
attempts at once). If the draw is T, declare the race a *thinned success* when the coin is
below q·m_end/m_T (at most 1), otherwise a thinned failure; any other accepted touching draw is a failure. Then, given
the whole past and that the draw ends the race, the thinned success has chance exactly q. Refused draws change nothing,
since the statement is conditional on the draw ending the race. The exactness holds from any time k inside the race,
not only from its start: P(thinned success | F_k) = q·P(the race ends | F_k) = q, which section 2 uses. Each race ends
almost surely on E (Lemma 2 there), which
the exactness needs: otherwise the chance would only be at most q. A thinned success is a real success, so the real
attempt succeeds with chance at least that of the thinned one.

Let I_y be 1 when every race of the attempt at y is a thinned success. Since each race starts at a stopping time and has
exact chance q_r given everything before, P(I_y = 1 | F at y's birth) = α_H := Π_r q_r exactly, after any past.

## 2. The variance

Let T_n = Σ_{4 ≤ y < n} I_y. Everything below is under the law conditioned on the birth of name 4, a stopping time at which
E is decided (on E every later name is born); the bounds are uniform, so nothing changes. Then E[T_n] = α_H (n − 4).

For each y the martingale M_y(k) = E[I_y | F_k] (k counting raw draws and coins) is constant except at the draws that
resolve one of the attempt's races, by the exactness of section 1. So T_n − α_H(n − 4) = Σ_k Σ_y ΔM_y(k), a sum of
martingale differences D_k = Σ_y ΔM_y(k) over draws k, orthogonal across k. A draw writes one knot of three names, and a
name is enrolled in at most K attempts, where K ≤ 2^N − 1 for patterns of at most N enrolled names: a name is enrolled in
the attempt at y only if it is y or was born on a pair holding a name enrolled there (z's pair (a, y) holds y, though a is
never enrolled), so the roots of its attempts are reached by following either member of each birth pair back at most
N − 1 times, at most 1 + 2 + … + 2^(N−1) roots. A fresh birth touches enrolled sets through its two older names (at most
2K attempts), an old write through three (at most 3K), and by Cauchy–Schwarz D_k² ≤ 3K Σ_y ΔM_y(k)². Hence

  Var(T_n) = Σ_k E[D_k²] ≤ 3K Σ_y Σ_k E[ΔM_y(k)²] = 3K Σ_y Var(I_y) = 3K α_H (1 − α_H)(n − 4).

(Two attempts with disjoint enrolled sets can share a resolving draw: an old write (p, q, y) fails the attempts at p and
at y at once. The bound counts draws, not pairs of attempts, and needs no disjointness.)

## 3. The share

By Chebyshev, P(|T_n − α_H(n − 4)| > εn) ≤ 3Kα_H/(ε²n). Along n_j = j² the bounds are summable, so by Borel–Cantelli
T_{n_j}/n_j → α_H almost surely; T_n is nondecreasing in n and n_{j+1}/n_j → 1, so T_n/n → α_H almost surely on E.
Since S_n ≥ T_n, liminf S_n/n ≥ α_H. ∎

## 4. Which rules for the old third (the scaffold test of A477)

Nothing above uses the walk except through Lemma 2's two inputs, so the theorem holds for a class of rules. Let an old
draw, given its pair, name its third by any rule R (with the fresh branch, the gate and the uniform pair unchanged), and
suppose

- **(R1) local intrusion:** on every stage, an old draw (given the old branch) names a given name x as its third with
  chance at most C·deg(x)/P,
  for a constant C; and
- **(R2) local reach for H:** for each old write of H, given its pair, R names its third with chance at least a constant
  c_t > 0 that depends only on H (frozen during the race).

Then Lemma 2 holds with w(t) = b·c_t for old writes and the touch bound (1 + bC)·Σ_D deg/P, every race has a chance
bounded after any past, and the recurrence theorem and the theorem above hold for every attachable H meeting (R2); the
launch, the gate and sections 1–3 do not depend on R.

- **The walk with any length law giving every length positive chance** meets (R1) with C = 1/2 (its resting law) and (R2)
  for every route inside D: every attachable pattern.
- **A third uniform within one step of the pair** meets (R1) with C = 2 (charge each asking pair to its end c next to x;
  the deg(c) pairs at c each have at least deg(c) − 1 ≥ deg(c)/2 names in reach, so the chance is at most
  Σ_{c next to x} deg(c)·2b/(deg(c)·P) = 2b·deg(x)/P) and (R2) for old writes whose third is one step from its pair: every
  attachable pattern of such writes, not the paid joins, whose thirds lie three or more steps away.
- **A third uniform within r ≥ 2 steps** fails (R1) in a fan of K² pairs two steps from a name (the advisor's
  counterexample; the referee reproduced it on a reachable family, intrusion (m + 1)/4), and (R2) fails for writes on a
  pair holding y or z: the proof does not apply, and the result is open there.
- **Law A, a third uniform over all names,** fails (R2): an old write's chance is b/n, and the remark below gives share
  zero for patterns with an old write.

So the positive lower share is about the class of rules meeting R1 and R2, not about
A477's particular walk; it is lost when the third is drawn uniformly over the whole stage. A census under the two uniform
local rules (`census_rules.json`, 15 histories each at b = 1/2) gives race shares of the walk law's order, the launch
shares level by thirds of the birth index (0.52, 0.50, 0.53 and 0.45, 0.45, 0.47): launch 0.51 and 0.45 (walk 0.64, law A 0.31), u on (y,z) 0.13 and 0.12 (walk 0.18, law A 0.08);
three resolved fourth races ended in an old write inside (the one-step rule: (y,u,v) and (z,u,v); the two-step rule:
(z,u,v), a different pattern), against the walk's 0 of 47, not a significant contrast (Fisher 0.12).

## What the theorem does not say

- **A share of the stage.** S_n counts names whose attempt succeeds at any later time; an attempt can stay open long (on
  the stored histories 4,604 of 10,982 launches from name 4 at b = 1/2 were still open when the history ended). A share of copies
  present at a given stage, a share per knot or a waiting time needs the number of held pairs to stay of the order of the
  names (P = O(n)); the advisor sketched a drift bound for b < 1/3 (by hand, in no proof), and for b ≥ 1/3 it cannot
  follow from faithfulness alone (a stage whose knots all hold one name is faithful and reachable). The stored histories
  have old writes a name 1.50 and 1.49 at names 250 and 500 at 9/10, 0.28 and 0.30 at 1/2.
- **Which patterns are frequent.** α_H is tiny for patterns with old writes (about 4·10^(−6) at b = 1/2 and 4·10^(−8) at
  9/10 for the three-write pattern (y,z,u), (y,z,v), (y,u,v), by the advisor's table), and nothing here ranks patterns.
- **Law A (a remark, the advisor's, refereed: a correct proof).** During a protected attempt the fresh offer on
  (a, y) is always admitted and ends the race; under law A a named old third is drawn with chance at most 3b/(Pn)
  (`growth.py` 254, a uniform present name), so a race for an old write is won with chance at most 3b/((1 − b)n), the
  expected number of the first n names completing a pattern with an old write is at most (3b/(1 − b))(1 + ln n), and
  Markov's inequality along n = 2^j with monotonicity gives share zero almost surely, with no bound on P. For fresh
  patterns under law A the launch bound 2(1 − b)/(2 + bP/n) needs P = O(n), so whether the contrast between the laws is
  exactly the old writes is not shown.
- **Known mathematics.** Thinning, martingale differences and Chebyshev along squares are standard; what is new is the
  exact race chance that the walk's resting law gives (SELF-LAYER-LAW, Lemmas 1–2).
