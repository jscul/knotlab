# Under the walk law, every attachable finite pattern recurs, and with it paid joins of every finite depth

*Revised after the advisor's check (five changes) and the referee's (R1, confirmed with fixes; [report](referee-R1/report.md)).*

## The law

A stage is a finite set of knots N(a,b,c) (each excludes 000 and 111 on its three names). It is *faithful* when each
written triple admits its six mixed words and each unwritten triple admits all eight. The archived gate of the upper law
admits an offer exactly when the stage with it stays faithful: `bad_fan` (`growth.py` 261–283) refuses only offers whose
result has a certified lost mixed word, for a new name it decides faithfulness given a faithful stage before, and for an
old third the word scan (`growth.py` 111–169, `gate_words.cpp` 83–124) visits every triple and refuses only on an
unsatisfiable call (the advisor's reading; `gate_checks.py` 47–72 asserts the first two points on 1,023 five-name stages and
4,155 offers). A *held pair* lies in some knot; P counts the held pairs; the *partners* of a name are the names sharing a
knot with it, deg(x) their number, so the held pairs are the links of the partner graph and the degrees sum to 2P.

The law's gate is defined as faithfulness of the stage with the offer; the archived code decides the same (above). For a
fresh third this is short: a new name z in one knot (p,q,z) on a faithful stage can lose a word on a triple (u,v,z) only if
fixing u and v forces p = q, and by faithfulness that needs two written knots (u,v,p) and (u,v,q), the fan `bad_fan`
tests.

The **walk law** W(b, s), with b and s in (0, 1) (A477; registered b = 9/10, s = 1/2), starts from the single knot
(0,1,2) and repeats raw draws until one is admitted: draw a held pair π uniformly; with chance b let v₀ be a uniform name
of π, step to a uniform partner, and after each step stop with chance s, the third being the last name reached; otherwise
the third is the next fresh name. The offer is π with its third; it is refused when the third lies in π, the knot is
already written, or the gate refuses it. Both of the weave's births are moves of W: a fresh name on a held pair, and an
A454 close (a walk of one step from the centre to a partner).

The law prescribes nothing: no order, no schedule, no reading. The theorem below is about events of the law, recognised
by an observer who fixes the pattern to look for (its writes, their order, the entrance and the protection); the observer
selects no birth.

## Theorem

Let b, s ∈ (0,1) and let E be the event that the fifth name is born.

1. **Stalling.** W stalls (no offer is ever admitted again) exactly when its first four knots are all four triples on the
   names 0 to 3, that is, when its second and third accepted writes are both old. So P(E) is one minus that chance:
   1 − 486/1175 at b = 9/10, s = 1/2 and 1 − 2/69 at b = s = 1/2 (exact enumeration, `stall_exact.py`; the advisor's closed
   form [2b(2−s) / (2b(2−s) + 5(5−2s)(1−b))] · [b / (b + (4−s)(1−b))] agrees at both points; 818 stalls on 2,000 seeds
   against 827 expected, `stalls_c0.9_s0.5_o1000000.json`). On E the history never stalls.
2. **Recurrence of attachable patterns.** Call a finite sequence H of writes on an entrance pair (y,z) *attachable* when
   (i) every prefix of H is faithful as a stage by itself; (ii) no pair (i,j) of names other than y and z has
   both N(i,j,y) and N(i,j,z) written in H; (iii) each write pays a pair held at its turn in H, or the entrance pair (y,z),
   and has a fresh third or an old
   third reached from a name of its pair by a route of partners through names of H (y and z included). Then, on E, with
   probability one, every attachable pattern is written, in its order and with nothing else touching its names, at
   infinitely many finite times, launched at two fresh names y and z.
3. **Paid joins of every depth.** For every k ≥ 2 the every-depth construction of FIFTH-JOIN-TAIL-20261206-001P (m = 2^(k−2)
   constituents on one shared original, the lower in the rooted order of ALMOST-SURE-JOIN-SUPPLY with local 4 and 33 at y
   and z, then 12m − 2 upper births; 68m − 4 writes) is attachable. So on E, with probability one, simultaneously for every
   k, the stage at infinitely many finite times contains its paid depth-k join, paid on the whole stage at that time in the
   sense of that theorem (its prime lost word on 5m + 2 names, the 4m necessary lower knots, the parent omissions, the
   complete-original sibling and four-to-three, the fixed-original and matched controls), reading as originals the names
   present when the target's last lower knot is written and every later knot as an upper birth (A466's form).

## 1. Where the walk ends

**Lemma 1.** On any stage with P ≥ 1, for every name x and every walk length, the walk ends at x with chance exactly
deg(x)/(2P); hence an old draw names x as its third with chance at most b·deg(x)/(2P), whatever surrounds x.

*Proof.* The start v₀ is x when π is one of the deg(x) held pairs containing x and x is the chosen name: chance
deg(x)/P · 1/2. If v has law deg/(2P), one step to a uniform partner gives x with chance Σ over partners v of x of
deg(v)/(2P) · 1/deg(v) = deg(x)/(2P). Every step keeps the law, and so does any mixture over lengths. ∎

This is the resting law of the simple walk on the partner graph (the literature's). Under law A the third is uniform over
all n names, so a particular old write costs about 1/(Pn) per draw and falls as the history grows; under a third uniform
within r ≥ 2 steps the chance that outside draws land on a fresh name has no bound (the advisor's fan of K² pairs two
steps from it). Lemma 1 makes the chance of reaching a name depend only on its own partners.

## 2. The race

Fix a stopping time, a finite set D of present names and an offer t. A write *touches* D when its knot contains a name of
D; until the first accepted touching write the partners of every name of D are unchanged.

**Lemma 2.** Suppose t touches D, and either t is fresh and its pair π meets D, or t is old with pair π and its third z is
reached by a route v₀ ∈ π, v₁, …, v_ℓ = z of partners whose names v₀, …, v_{ℓ−1} lie in D. Let

  w(t) = 1 − b for a fresh t,  w(t) = b · ½ · s(1 − s)^(ℓ−1) · Π_{i<ℓ} 1/deg(v_i) for an old t,

computed at the stopping time. If t is admitted on every continuation until the first accepted touching write, then that
write is t with conditional chance at least

  w(t) / ((1 + b/2) · Σ_{x∈D} deg(x)),

and it occurs in finite time almost surely.

*Proof.* At each raw draw before the first accepted touching write, the draw is t with chance at least w(t)/P (pair π,
then the fresh branch, or the route), and t is accepted whenever drawn. The draw touches D with chance at most Σ_D deg/P
through its pair (each name of D lies in deg(x) held pairs) plus Σ_D b·deg/(2P) through its third (Lemma 1); an accepted
touch is at most a raw touch, and refused draws change nothing touching D. Every quantity in the ratio is frozen until a
touch and P cancels, so at every raw draw the chance of t, given that the draw ends the race, is at least the ratio. The
race ends: P grows by at most 3 per accepted write, so after k raw draws the chance of drawing t is at least
w(t)/(P₀ + 3k), whose sum diverges. ∎

Protection alone cannot supply the admission hypothesis (no fixed number of steps decides an old offer, as the
RANDOM-UPPER-JOIN referee found); in section 4 it comes from the two-name lemma.

## 3. Stalling and launches

*Stalling.* For n > 4 names, on a faithful stage connected through shared pairs, the held pairs admitting a fresh name
form a connected graph on all names (RANDOM-UPPER-JOIN-20261206-001P, "A physical race as the upper grows"; its referee
enumerated the 180 five-name rosters). W's stages are faithful and connected (every write pays a held pair), so once the
fifth name exists each raw draw is an admitted fresh birth with chance at least (1 − b)(n − 1)/P, the history never stalls
and fresh births occur infinitely often almost surely. Below five names the only stage with no admitted offer is the four
triples on 0 to 3 (exact enumeration of every stage reachable within four writes, `stall_exact.py`).

*Launch.* At each fresh birth y, on a pair (a,c): deg(y) = 2, and by Lemma 2 with D = {y} and t the fresh birth on (a,y)
or on (c,y) (their weights add), the first write touching y is a fresh name z on a pair of y with chance at least
2(1−b)/((1 + b/2)·2) = (1−b)/(1 + b/2). Such an offer is admitted: a fresh knot on (a,y) loses a word only through two
old knots (u,v,a) and (u,v,y), and y lies in one knot. At the launch the exterior's knots on y are (a,c,y) and the knot of
z, which is z's only knot; so no pair of other names has both N(i,j,y) and N(i,j,z) written in the exterior, the entrance
pair (y,z) is held once there, and deg(y) = 3, deg(z) = 2.

## 4. Growing an attachable pattern after a launch

Enrol every pattern name at its birth into D (D starts as {y, z}). The attempt ends at its first accepted write touching
D that is not the next pattern write (failure) or at the pattern's last write (success).

*The gate admits each pattern write, whatever the exterior.* At each step the stage is the exterior (every knot not in the
pattern) and the pattern prefix, meeting at y and z only, every written triple belonging to one side. The pattern prefix
is faithful by (i). The exterior is faithful: it restricts the faithful stage, and a triple of exterior names has the same
written status in both. Its incidence condition at (y,z) holds at the launch and persists, since an exterior write on y or
z ends the attempt (it also follows from faithfulness of the whole stage once the pattern writes a knot N(y,z,·), as in
RANDOM-UPPER-JOIN marked/protected_price.md). The pattern's incidence condition is (ii). The two-name lemma
(ALMOST-SURE-JOIN-SUPPLY ambient/extension.md, "Combining two faithful rosters along a pair"), which uses two faithful
sides sharing exactly two names and the incidence on each and nothing of A454, makes the union with the next pattern write
faithful, so the gate admits it on every continuation. A prefix whose knots hold only one of y and z is covered the same
way by gluing along one name.

*Each race has a chance bounded below.* For each pattern write Lemma 2 applies with the current D by (iii). With L the
longest route and N the number of pattern names, every degree on a route is at most N + 2 (y and z have the exterior
partners a and c) and Σ_D deg ≤ 6(|H| + 2), so each race succeeds with chance at least
c_H = min(1 − b, b/2 · s(1−s)^(L−1) · (N + 2)^(−L)) / ((1 + b/2) · 6(|H| + 2)), uniformly in the past, and the attempt
succeeds with chance at least a_H = (1−b)/(1+b/2) · c_H^|H| > 0 after any past.

## 5. Infinitely many

Launches are defined at stopping times of the law itself (each fresh birth, after the previous attempt has ended). On E
every attempt starts and ends in finite time almost surely. For a fixed attachable H, by iterated conditional expectation
the chance that the next q attempts all fail is at most (1 − a_H)^q given the past; letting q grow, after every attempt
index, the event that E holds and only finitely many attempts succeed has chance zero (the bounded-chance case of the
conditional Borel–Cantelli lemma, as in ALMOST-SURE section 4). Interleaving a countable list of patterns and intersecting
gives all of them at once. ∎ (Part 2.)

## 6. The joins (part 3)

*Attachable.* (i) The rooted order of each constituent is a stand-alone A454 history from (4,32,33) (FIFTH-JOIN-TAIL-
20261206-001C growth_interface.md), faithful at every prefix by the three-class proof for A454 stages
(ROUGH-WEAVE-20261206-001 referee/retirement.md 11–13); the separator rows and the upper births keep every prefix faithful
by FIFTH-JOIN-TAIL sections 2–3. (ii) is the construction's entry fact at local 4 and 33 (ambient/extension.md, "Direct
attachment on the registered entry pair"). (iii) Lower fresh births and upper fresh births pay held pairs; lower closes are
one-step walks; upper old writes reach their thirds inside the pattern, which is connected through pairs at every prefix.

*Paid on the whole stage.* At success the stage is the exterior and the pattern sharing y and z, with an exterior that has
grown between the pattern's writes. The two-name lemma gives admission; the paid obligations need its second statement,
that every state of either side extends across the shared pair, applied at every true, cut, restored and matched prefix
as in ALMOST-SURE-JOIN-SUPPLY ambient/extension.md ("The actual paid obligations"), with outside births replayed in the
comparison arms as in RANDOM-UPPER-JOIN marked/protected_price.md (15–17), which uses the lemma through an exterior that
grows between upper births and is no longer an A454 lower. That argument uses the exterior's faithfulness and the incidence
condition only; it was computed there for an A454 exterior and is not computed here on a walk-law exterior (the planted
control checks admission, not the obligations). The originals are the names present when the pattern's last lower knot is
written; every later knot, the exterior's included, is an upper birth.

*Planted control* (computed, `planted_control.json`). On a walk-law stage (b = 9/10, seed 1, 300 births, 127 names),
launched at fresh y = 127 on (11,104) and z = 128 on (11,127): no exterior pair breaks the incidence condition; all 132
writes of the depth-three pattern (110 lower in the rooted order, 22 upper) pay held pairs and are admitted by the archived
gate on the whole stage; the 25 old writes reach their thirds by routes through pattern names, the longest of 6 partners.

## What the theorem does not say

- **No preference for joins.** Every attachable pattern recurs; the joins are one corollary. Nothing is said about joins
  of other ancestry, or about how often any pattern occurs.
- **How soon.** a_H is a lower bound (about 10^(−725) for depth two at the registered weighting); it cannot show that the
  chance is small. The referee's upper bound does: each fresh pattern write competes with the other admitted fresh offers
  on held pairs touching D, so a protected depth-two attempt succeeds with chance at most 10^(−85.7) on any exterior
  (10^(−208.5) at depth three), and with about 400 launches a history a finite run is not expected to show this pattern.
  No almost-sure rate per birth and no waiting time follows. In expectation, launching at every fresh name, the expected
  number of the first n names launching a completed copy is at least P(E)·a_H(n − 4), or a_H(n − 4) given E.
- **Depths computed.** Attachability is computed for depth three (the planted control) and depth five (the referee) and
  cited for every depth from FIFTH-JOIN-TAIL; the stall lemma for five names or more is cited from RANDOM-UPPER-JOIN and
  checked by the referee on 43,559 stored prefixes. Four paid obligations (the lost word and its complement on a full
  panel, the eight causes, the two parent closings) were computed by the referee on a walk-law exterior growing between
  the pattern's writes; the sibling, four-to-three, fixed-original and matched controls were not.
- **Permanence.** A join paid at its observation time may stop being paid after later exterior writes on its names.
- **The weighting.** The proof holds for every b and s in (0,1) (and any walk-length law giving every length positive
  chance); it is about the class, not the registered choice. It does not hold as written for law A (each needed old third
  costs about 1/n, and RANDOM-UPPER-JOIN bounds designated successes on a stopped lower by order n^(−(4m−1))) or for a
  third uniform within r ≥ 2 steps.
- **Known mathematics.** Lemma 1 is the resting law of the simple walk on a finite graph; section 5 is the conditional
  Borel–Cantelli lemma. What is new against ALMOST-SURE-JOIN-SUPPLY (upper prescribed) and RANDOM-UPPER-JOIN (upper drawn
  by A461 on a stopped lower, finitely many designated successes) is one law drawing lower and upper alike, with a chance per
  attempt bounded after every past.
