# Referee R1: HEIGHT-BOUND-20261218-001 (the height bound)

**Verdict: no Block.** Lemma H, its three corollaries, and Propositions C and N (i)–(iv) are correct as stated. I
recomputed every number I checked with my own engine, and all of them agree with the study (174 of 174 checkpoint values
on 46 tapes, exactly). Five narrowings, two of them substantive, should be applied before the fragment goes into the
paper:

1. **"At every size" means asymptotically, almost surely, in holder steps.** Lemma H says nothing at any fixed finite
   size, because its constants are random.
2. **The pair draw escapes the C form for every charge rule, not only the frozen one, but nothing shows its growth
   concentrating.** I computed the exact best charge rule at each state (max-flow; the study did not run this). Its
   C\*_n still rises on all 32 pair tapes: medians 1.58 → 2.44 (FTpair) and 1.42 → 2.29 (TFpair) from 400 to 25,600
   births, exponents 0.096 [0.079, 0.114] and 0.115 [0.102, 0.128]. This upholds and strengthens the study's scaffold
   claim. But other measures read the same on the pair arms as on the closed arms:
   - Lemma H's own weaker hypothesis R_n stays flat at about 1, for θ from 1.5 to 8;
   - the charge tree's depth and the holder steps from the seed are no larger than on FT and TF;
   - half the first-name chance lies on 20–25 % of the names at every size;
   - the knots that force C\* sit at middle depths.
   So "the one process whose births concentrate" (paper) and "the kind of concentration growth with a fixed number of
   directions needs" (finding) are not supported. The draw is a lead for the method, not for the growth.
3. **The witness draws do not have a measured linear N_p.** On FTw its exponent is 0.994 [0.992, 0.997], below 1, and
   its C rises. "Rests on a measured linear N_p" overstates this.
4. **The missing-word weights were never grown.** Their condition a < 1/2 is measured on blind tapes, which stand in for
   them. "Every process tried" should not include them.
5. **Small wording and number fixes** (section H).

## Claims and verdicts

| # | Claim | Verdict | Note |
| --- | --- | --- | --- |
| 1a | Lemma H: an exact martingale; h\* ≤ log_θ Z\* + (θ/ln θ)Σ R_j/(j+1) | **Upheld** | Checked line by line (A) |
| 1b | H1: h\* ≤ eC ln n + O(1) once C_n ≤ C; each failed birth costs ≤ ln(1+e) | **Upheld** | The O(1) is random, O_ω(1) |
| 1c | H3: no fixed number of directions "at any size" | **Narrowed** | Asymptotic, almost sure, in holder steps, in the union and in prefixes (B) |
| 1d | The charge link persists under every arm | **Upheld** | Holders are never removed, and the graph counts spent names (C) |
| 2 | Proved at every state, C < 2: F alone, blind, odd-rule law menu, joint-state weights | **Upheld** | No counterexample in exhaustive and random searches (D) |
| 3a | Law's menu under W_0: closed where a full knot exists; two full knots from birth 16 to 25,600 | **Upheld** | Replicated with my own random calls on all 16 samples (E) |
| 3b | Missing-word weights: closed where a < 1/2 | **Upheld as proved; narrowed as a closure** | The condition is measured only on blind tapes (Lemma 5.7 replicated) |
| 4a | Measured: N_p/n 5.0–5.9, exponent within 0.002 (0.006), C 1.07–1.42 | **Upheld, with two limits** | C is measured at checkpoints only; on the witness draws N_p is not linear |
| 4b | The advisor's history: 18 names with a partner after any number of births | **Upheld** | Rebuilt independently at R = 3, 20, 200 and 1,000. Wording: at the end of histories of every length, not along one history |
| 5a | Pair draw, frozen rule: C ~ n^0.38; post-hoc rules ~ n^0.10; holder steps 12.9 and 10.6 | **Upheld** | Reproduced on 16 tapes. The exact best rule also rises, ~ n^0.10 (F) |
| 5b | The escape is about the draw; it is a lead | **Narrowed** | It escapes the C form under every rule, but R, depth, steps and spread show no concentration (F) |
| P | `paper_section.tex` states only what is proved or measured | **Narrowed** | Eight sentences to fix before insertion (H) |

## A. Lemma H, line by line

- **Step 1.** E[S_{n+1} | F_n] = S_n + θ Σ_v p_n(v) θ^{h(v)} = S_n(1 + θR_n/(n+1)). This is exact. It needs F_n to
  contain the charge rule's earlier coins, and the study defines it so.
- **Step 2.** R_n is F_n-measurable, so E[Z_{n+1} | F_n] = Z_n, and Z_0 = S_0 = 1.
- **Step 3.** Z_n ≤ S_n ≤ Σ_{v≤n} θ^v, a deterministic bound, so Z_n is integrable.
- **Steps 4–5.** Ville's inequality gives P(Z\* ≥ λ) ≤ 1/λ. Then θ^{h\*_n} ≤ S_n ≤ Z\* Π_{j<n}(1 + θR_j/(j+1)), and
  log_θ(1+u) ≤ u/ln θ.
- **The bounds.**
  - R_n ≤ C_n ≤ n+1 holds.
  - θ = e minimizes θ/ln θ.
  - A birth where the bound fails costs log_θ(1 + θR_j/(j+1)) ≤ log_θ(1+θ), which is ln(1+e) ≈ 1.313 at θ = e.
  - Because the bound holds along the path, a history-dependent set of exceptional births, or a random starting birth,
    needs no stopping time. This is a real simplification of BOND-WIDTH's device.
- **The examples.**
  - With C = 1 the bound is the random recursive tree's height constant, e (Devroye 1987; Pittel 1994).
  - The advisor's window process (a parent uniform among the newest (n+1)/C knots) is consistent with the bound. My
    simulation to 20,000 knots, four seeds each, gave h\* = 21–26, 39–42, 71–75 and 124–145 at C = 1, 2, 4, 8. Against
    these, eC ln n is 26.9, 53.8, 107.7 and 215.4, and 2C ln n is 19.8, 39.6, 79.2 and 158.5. So eC is not sharp for
    C > 1, as stated. (`out/smallchk.json`, `lemmaH_window`.)
- **H2.** Σ(log j)^a/j ~ (log n)^{a+1}/(a+1) holds. The exp(c r^{1/(a+1)}) growth example holds.
- **The lower side.** A knot has at most 8(κ−1) neighbours, so h\*_n ≥ (largest holder steps from the seed) ≥
  log(n+1)/log(8κ). This holds.
- **"What a fixed number of directions needs."** The necessary condition Σ_{j<n} R_j/(j+1) ≥ n^{1/D − o(1)} along a
  sequence is right. But it is a condition on **R**: the charge must favour the knots that carry the potential, which
  are the deepest. It is not a condition that the charge sit on "a vanishing share of names". The finding's intuition
  section and the paper fragment (H, item 3) state the second as if it followed.

## B. What H3 excludes, and in which distance

On the event where the hypothesis holds from some birth on:
- **In the union of the knot graphs, for every knot u:** |B_r(u)| > A r^D for all large r, for every A and D, and the
  growth is exponential under H1. The graph is locally finite, at most 8(κ−1) neighbours per knot, so the balls are
  finite.
- **In every prefix:** the diameter of G_n is at most 2h\*_n = O(log n) under H1.

**The distance** is holder steps: moves between knots that share any distinction, spent ones included (glossary,
"Holder step").

**Not excluded:**
- anything at a fixed finite size, since the constants are random;
- polynomial growth in bond distance, which is G1's spacing. The comparison at three holders is unproved, as the study
  says;
- an exponential structure with directions in another sense, such as the owner's hyperbolic reading. It needs at least
  exponential balls, and Lemma H supplies exactly that;
- slower growth inside a part of the knots, or in any other reading of the same history.

"At any size" should read "as the size grows without bound, almost surely". For the measured arms it should add
"provided the measured hypothesis continues".

## C. Persistence under every arm

Every arm only adds holders. Births take available names; the cap stops further takes but never removes a holder.
THREE-FLIP's engine (`engine3.py`, 149–154) and my own engine both join the newborn to every earlier holder of x and y,
spent names included. So the link to any earlier holder of x or y lasts for good under F, FT, TF, FTn, TnF, blind, the
law's menu, every draw, and caps 2 to 4.

The first holder (origin) of a name is always among its holders. I checked the origin of every first name against the
tape: 0 mismatches.

A graph read on available names only would lose links. The study says this, and does not use such a graph.

## D. Propositions C and N, and the search for counterexamples

All checks use my engine (`code/reng.py`) or brute force (`code/smallchk.py`, `out/smallchk.json`).

| Statement | Check | Result |
| --- | --- | --- |
| C(a)–(d) | Algebra; the named and witness draws' first stage in `engine3.py` 381–405 is a uniform name among those with a partner | Correct. (d): p_n(v) ≤ ρ\|A(v)\|/L; 8·33/(32·5) = 1.65 |
| N(i): flip menu, N_p = L | All flip-menu histories through 6 births, one pair per class: 5,743 states at cap 3 and 7,444 at cap 4. That is the paper's 5,744 and 7,445 less the seed. Random histories to 600 births at caps 3, 4 and 5 under named, pair, newest-first and oldest-first draws | 0 states with N_p ≠ L. Every class nonzero, with one holder set |
| N(ii): FT, N_p ≥ 3n+7−Z_n; own names ≥ 4n+8 | Random FT and TF histories to 400 births; an adversarial draw that prefers births spending both names; 16 checkpoints of stored FT tapes | 0 violations. The adversarial draw pushes N_p/n down to 4.0 (closed names up to 0.9n at 400), which fits "a property of the draw" |
| N(iii): odd rule, N_p ≥ L−2 | The exact L1 menu by elimination on the spent names, without using the check basis. 1,800 random states at caps 2, 3 and 4 | 0 failures. The least codimension was 1, and it always equals c from my quotient |
| N(iv): W_0, a full knot, N_p = L | Brute-force tables through 2 births (7 states, 4 with a full knot) | 0 failures. Too small to add evidence; the deduction from Lemma 5.2's first clause is immediate and correct |

## E. Recomputation

**My engine.**
- It is written from the paper's definitions. Classes are kept in a basis of free generators, and the lowest
  generator is eliminated; engine3 uses the highest knot bit.
- Each class carries a linear 64-bit fingerprint, and every fingerprint hit is verified on the exact keys.
- Nothing is imported from `bench/` or `engine3.py`.

**Legality.** It replayed 46 tapes:
- FT and TF s1–s4 to 25,600;
- FTpair and TFpair s1–s8 to 25,600, using the study's regrown tapes;
- F and blind s1–s3 to 25,600;
- FTw, TFw, FTcap4, TFcap4, FTn and TnF s1–s3 to 6,400.

Every birth is legal under its arm's menu. For TF and TnF, I verified by a full scan that T (or Tn) was empty at every F
birth.

**Agreement with engine3.** L, c, the closed names and the holder steps from the seed agree with THREE-FLIP's stored
measures at every checkpoint. My class count differs by one because I count class 0.

**Agreement with the study.** 174 of 174 checkpoint values agree with `bench/out/tape/*.json` (`out/compare.txt`): N_p,
C_named, h\*, holder steps from the seed, closed names, M, C_pair (frozen), and R at θ = 2.

**The summary** (`out/replay_summary.txt`; medians over my tapes):
- N_p/n at 25,600 is 5.497 (FT), 5.455 (TF), 5.581 (F) and 5.584 (blind). The largest C_named from 400 is 1.093
  (FT) and 1.101 (TF).
- h\*/ln n at 25,600 is 2.27 (FT), 2.27 (TF), 2.36 (F), 2.07 (blind), 2.02 (FTpair) and 1.97 (TFpair).

**The law's own samples** (`code/law_ext.py`, `out/law_ext.json`).
- I continued THIRD-KNOT's 16 samples from 100 to 25,600 births with my own random stream.
- States with fewer than two full knots occur only before births 3–16, 35 in all, as the study found. There are none
  after that on any sample.
- At 25,600: C ≤ 1.0754, h\* 22–25, and 8 holder steps from the seed. The study's claim is replicated with independent
  random calls.

**Lemma 5.7 on blind tapes** (`code/l57.py`). log2 a ≤ −25.1, −115.6, −462.4, −1,865 (s1) and −24.9, −135.2, −458.1,
−1,883 (s2) at 100, 400, 1,600 and 6,400. These lie inside the study's 16-tape ranges, and s2 reproduces its minimum
of −135.24 at 400.

**Eden controls** (`code/eden_ref.py`, own code, four seeds). Exponents of C, 400 to 25,600: 0.48 (Z^2), 0.16–0.19
(Z^4), 0.10–0.12 (Z^5) and 0.025 (Z^8). Exponents of R: 0.37–0.47, 0.14–0.18, 0.075–0.10 and 0.016–0.019. These agree
with the study's table.

**A limit of the measurements.** "Largest C from 400" is a maximum over the checkpoints 100·2^j and 150·2^j (13 per
tape), not over every birth. Only the blind and F tapes (`zcheck.py`) and the full-knot counts are read at every birth.
The study should say this where it reports the largest C.

## F. The pair draw, pressed

**1. The best charge rule (max-flow).**
- **The method** (`code/flow.py`). Lemma H allows any rule that sends the birth to a holder of x or y, chosen from F_n
  and the drawn pair. So at each state the least possible largest chance is T\*/M. T\* is the least knot capacity that
  lets every allowed pair be sent to one of its holders. I found it exactly by max-flow, with pairs grouped by their
  holder sets.
- **The checks.** At FTpair s1, n = 6,400, the assignment at T\* = 209 sends all 440,854 pairs, only to allowed knots,
  with largest load 209. At 208 it is infeasible (`out/verify_flow_FTpair_s1_6400.txt`).

| Arm (16 tapes) | C\* at 400 | 1,600 | 6,400 | 25,600 | exponent from 400 (mean ± 2 s.e.) |
| --- | --- | --- | --- | --- | --- |
| FTpair | 1.58 [1.32, 2.20] | 1.85 [1.61, 2.51] | 2.17 [1.75, 3.03] | 2.44 [2.00, 2.72] | 0.096 [0.079, 0.114]; 16 of 16 > 0 |
| TFpair | 1.42 [1.26, 1.64] | 1.65 [1.47, 2.04] | 2.15 [1.66, 2.70] | 2.29 [1.95, 2.56] | 0.115 [0.102, 0.128]; 16 of 16 > 0 |

- **No rule keeps C bounded at these sizes.** The escape in the C form is about the draw, as the study's scaffold
  section says, though at a rate near the post-hoc rules' (and Eden on Z^5's), not n^0.38.
- **The best rule is about half the post-hoc rules.** The frozen rule's 54–68 at 25,600 is about 25 times the best.
- **What the measured rate would give.** If C\* ≤ A n^δ continued, H2 would give h\* = O(n^δ/δ). That would exclude
  every D < 1/δ: D ≤ 8 on FTpair and D ≤ 7 on TFpair, using the upper ends of the intervals. A logarithmic C\* would
  exclude every D. Both readings are extrapolations.

**2. What forces C\*** (`code/cutset.py`, FTpair s1 at 6,400).
- A minimum cut at T\*−1 names 23 knots born between 0.11n and 0.99n, at depths 5–9 where h\* = 18. They hold 132
  available names in 31 classes, with 4,806 allowed pairs among them, 56 % of all pairs of those names.
- So the excess sits on a dense set of mutually partnered names held by a handful of knots at middle depth. It does not
  sit at the deepest knots, which is where growth with a fixed number of directions would put it.

**3. R_n, Lemma H's own weaker hypothesis.**

| What was read | Result |
| --- | --- |
| R at θ = 2 on 8 tapes per arm (`out/rep`) | Exponent from 400: −0.012 [−0.033, 0.009] (FTpair), 0.010 [−0.010, 0.031] (TFpair) |
| R at θ = 1.5, 2, e, 4, 8 on 4 tapes per arm (`out/rtheta`) | Between 0.53 and 1.27 at every checkpoint, usually below 1 at large θ: the deepest knots are charged less than the average |
| For comparison: Eden's R exponent | 0.075–0.10 on Z^5; 0.049 (the study's) on Z^6 |

- On these readings the pair arms are not distinguishable from Eden on Z^8 at these sizes, and they are below Z^6.
- The study treats a flat R as "a check of the conclusion". I agree that extrapolating R is weaker than extrapolating
  N_p, since R depends on the realized depths. But it is a valid pathwise bound for the sizes measured, and it reads
  the same on the pair arms as on the named arms (FT's R_named is 1.061 → 1.066).

**4. The depth itself** (medians, 8 tapes, at 400 → 25,600).

| Arm | h\* | Shallowest-holder depth b\* (the least any rule can give) | Holder steps from the seed |
| --- | --- | --- | --- |
| FTpair | 9.5 → 20.5 | 7 → 14 | 7 → 13.5 |
| FT | 12.5 → 23 | 9 → 17.5 | 9 → 17.5 |
| TFpair | 10.5 → 20 | 6 → 11 | 6 → 11 |
| TF | 12 → 23 | 7 → 14 | 7 → 13.5 |

Increments per factor of four are no larger on the pair arms. Nothing in the depth distinguishes them from the closed
arms.

**5. The spread of the chance.**
- Half of the pair draw's first-name chance lies on 24 % of the available names (FTpair) and 20–21 % (TFpair). 90 % lies
  on 75 % and 72 %. Half the frozen charge lies on 28 % and 25 % of the knots.
- These shares are flat from 400 to 25,600 (`out/replay_summary.txt`). The top 1 % of names carry 9–15 %.
- There is a heavy tail of name degrees, up to about 1,560 (FTpair) and 2,190 (TFpair) partners at 25,600, against a
  mean of about 25. There is no vanishing set that takes most births, as the literature's Eden front does.

**6. The heavy class.**
- At 1,600 and 6,400, the class of the heaviest knot's names holds 7–25 names, first held by 2–9 knots: mostly born
  after 0.8n, some old (`out/rtheta`).
- The study's "a class that keeps receiving the fresh names of new knots" is consistent with this. Its lifetime was not
  tracked, as the study says.

**Answer to the brief.**
- The escape in the C form is about the draw, not only the charge rule: no rule keeps C bounded at these sizes.
- But the depth stays as logarithmic-looking as on every closed arm, and R stays flat. So the evidence points to a
  weakness of the uniform (C) form of the method, not to growth that concentrates. The pair draw is open, not a lead
  for G1.

## G. The advisor's history (claim 4)

Rebuilt from its description with my engine and my own T-emptiness test (`advisor_history` in `out/smallchk.json`). At
R = 3, 20, 200 and 1,000, every birth is legal under FT and under TF: two F births, both at states where T is empty.

The end state has:
- N_p = 18 and 5n − 10 closed names;
- c = 1, T empty, and the 18 names held by 3 knots, all 153 pairs F pairs in one class.

The construction is valid. Each moving birth spends the name held twice and moves its partner, keeping three classes.
The two closing births then quotient one class to 0 and merge the other two, as Lemma 7.1 predicts.

Wording: this is "at the end of a legal history of every length n = R + 5", not one history that "keeps" 18 names.

## H. `paper_section.tex`: sentences to fix before insertion

1. **"admit no fixed number of directions … at any size"** and **"One argument reaches every size"**: say "as the size
   grows without bound, almost surely, in holder steps". For FT, TF, cap four and the witness draws, add "provided the
   measured N_p continues".
2. **"it rests on a measured linear N_p for flips of three names, cap four and the draw weighted by witnesses"**: the
   witness draws' N_p exponent is 0.994 [0.992, 0.997] on FTw (16-tape mean), and their C rises (0.0048 [0.0027,
   0.0069]). Say "nearly linear, with a slow measured decline", as the finding's own table does.
3. **"A fixed number of directions needs the opposite: the charge must concentrate on a vanishing share of names"**:
   Lemma 7.2 needs Σ R_j/(j+1) to grow like a power of n, so the charge must favour the deepest knots. The vanishing
   share is the Eden picture, an intuition.
4. **"The uniform pair draw is the one process whose births concentrate"**: not measured. Half the chance lies on a
   fifth to a quarter of the names at every size (F.5). Say instead "whose largest charge share grows faster than 1/n
   under every charge rule (best rule ~ n^0.10, referee); its R, depth and holder steps read like the other arms'".
5. **"its names lie in a class that keeps receiving the fresh names of new knots"**: the lifetime was not tracked. Say
   "its names joined that class at its birth (case 2 of Lemma 7.1)".
6. **"Its holder steps from the seed (12.9 and 10.6 at 25,600) are no larger than on the other arms"**: the blind draw
   (8.0) and the law's samples (8) have fewer. Say "within the range of the other arms".
7. **Prop. 7.5(ii)**, "under F_3 alone": TF uses F where F_3 is empty, and the history needs that, since F_3 alone is
   empty at the seed. Lemma 7.2: write the O(1) as a random constant. "The exact height of the literature's random
   recursive tree": the asymptotic height.
8. **The closing sentence's "every process tried"**: count-weighted growth was not grown. Name the arms. Add the exact
   best-rule result to the pair-draw bullet if the orchestrator adopts it.

The proofs in the fragment (Lemma 7.2, Corollary 7.3, Props. 7.4–7.5) are correct as written, apart from item 7.

## I. `finding.md`: other items

- **"age 0.92n … 0.98n"** is the knot's birth index over n (`summarize.py` 81, 107), so its age is 0.02n to 0.08n. The
  word "recent" is right; "age" is wrong.
- **"Every other arm is closed at every size: proved, or resting on a measured linear N_p"** includes the witness draws
  and the missing-word weights. The finding's own table says "closed at these sizes; a slow trend" and "the condition
  measured on a stand-in". Make the summary match the table.
- **"No rule is provably bounded … an exact max-flow was not computed"**: now computed (F.1). The best constant rises,
  so the stop rule of the study's direction 1 ("bounded on 13 of 16 tapes") reads **not met**, 0 of 32.
- **The proposed correction candidates.** (1) THREE-FLIP's "linearly many names suffice": I agree, a Narrowing. It
  holds also against the best rule, since a linear N_p (5.5n) does not bound C\*. (2) "6/N_p" against 8/N_p: Not a
  block.
- **The stop verdict.** By the ticket's letter the second branch fires for the pair draw under every rule. The finding's
  "a lead for the bound, not yet for G1" is the right reading; the paper and the intuition section should match it.

## J. Words

- "Holder steps" and "directions" are used correctly. "Dimension" appears once and is marked as the literature's, as
  are "front", "drawn grid", "plane-oriented recursive trees" and "hyperbolic".
- **One meaning for each word.** The record uses "depth" (of a knot in the charge tree) and "height" (the bound; the
  largest depth) for the same quantity. Both already carry program meanings: the guide's Chapter 5 "Depth", and
  "height" as a count of layers in the growth records. I suggest marking "height" once as the literature's word for a
  tree's largest depth, and using "depth in the charge tree" for everything else.
- No word names a weighting without saying which ("typical" and "rare" are absent).

## K. Prior work and publication hold

- **Prior work.** `scripts/track.py objects` for charge tree height, height of a prefix, random recursive tree, uniform
  pair draw, names with a partner, and preferential attachment, up to 2026-12-18, excluding this study. The nearest
  records are BOND-WIDTH (cited, with what is added), SIX-CHOICES, EIGHT-MAKERS and FREE-CAUSE. All are about uniform
  pairs at cap two or other place counts. None duplicates the cap-three menus or the pair-draw escape.
- **Novelty.** The normalized potential is cited as the literature's standard device, correctly.
- **Publication hold.** Nothing here bears on SAT, factoring or cryptography. The work is a martingale bound on a random
  recursive process, linear algebra over the two-element field, and a max-flow on at most 1.8 million allowed pairs.

## L. Files and runs

- **Code** (`code/`):
  - `reng.py`: the engine;
  - `replay.py`: replay and measures;
  - `compare.py` and `summ.py`;
  - `flow.py`, `verify_flow.py`, `flowsumm.py` and `cutset.py`: the best rule;
  - `rtheta.py`;
  - `smallchk.py`: the small sizes, the advisor's history and the Lemma H simulation;
  - `law_ext.py`, `l57.py` and `eden_ref.py`;
  - `run_jobs.sh` and `run_flow.sh`.
- **Outputs** (`out/`):
  - `rep/` (46 replays) and `flow/` (32 best-rule tapes);
  - `rtheta/` and `logs/`;
  - `compare.txt`, `replay_summary.txt` and `flow_summary.txt`;
  - `smallchk.json`, `law_ext.json`, `l57_blind_s*.json` and `eden_ref.json`.
- **The runs.** Every run ran under `systemd-run --user --scope -p MemoryMax=8G`. Each took under 5 minutes, and the
  total was about 25 minutes of wall time.
- **Not run:**
  - the pair arms beyond 25,600;
  - the best rule at every birth, rather than at 4 checkpoints;
  - the scaffold arms beyond 6,400;
  - FT and TF tapes s5–s16, beyond the study's own replay of them;
  - a count-weighted growth.

## Position and next directions

| Scope | Verdict | Why |
| --- | --- | --- |
| This attempt — refereeing the height bound | **Status:** Successful | Proofs upheld; numbers reproduced; five narrowings |
| Local direction — menus read from the table, for G1 | Practically exhausted; the pair draw open | Named-first draws closed; the pair draw escapes the C form under every rule, not the R form |
| Broader exploration — draws whose charge favours the deepest knots | Searching | None in the record; the rough weave's selvage is the only o(n) candidate |
| Long-term goal — G1 Space from a law | Obstruction learned | No fixed number of directions in holder steps, asymptotically, on the closed arms; bond distance not compared |

The pair draw is open because the C form fails there, but nothing measured (R, depth, holder steps, spread) separates it
from the closed arms.

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Bound the densest set of mutually partnered names under the pair draw | 2/3 — Substantial | 2/3 — Testable | Measure the largest minimum-cut density (T\*) and the largest class sizes to 25,600 against log n and n^0.1 → a log n law (prove it: C\* = O(log n), H2 closes every D) or a power | Selected · awaiting go-ahead |
| 2 | Insert the fragment with the eight fixes and have the changed text refereed | 1/3 — Incremental | 3/3 — Ready | Apply section H → a referee's verdict | Alternative · awaiting go-ahead |
| 3 | Grow the pair arms past 25,600 and track R and C\* | 1/3 — Incremental | 2/3 — Testable | 4 tapes to 102,400, timed first → R still flat or rising | Alternative · deferred |

1. **The densest set.** Payoff 2/3: C\* is set by a dense set of about 20 knots (F.2). A logarithmic bound on it
   would close the last arm at every size through Corollary H2, at the cost of a squared logarithm.
   - Concreteness 2/3: `flow.py` and `cutset.py` exist.
   - The main uncertainty is whether the densest set grows like an extreme value or like a power.
   - Bound: under an hour on the stored 32 tapes.
2. **The fragment.** Payoff 1/3: it states the closure in the paper. Concreteness 3/3: the text is written. Publication
   is John's decision.
3. **Larger pair tapes.** Payoff 1/3: a longer reading of the same quantities. Concreteness 2/3: the regrowth cost rises
   with the square of the names, so the run must be timed first.

These ratings are the referee's. The standing rule has the advisor rank the next directions at the close.

**Corrections:** none logged by me (I write only in this folder). The study's two candidates stand (a Narrowing; Not a
block). The narrowings above are to unpublished text and should be applied before commit.

**Goals:** none changed by me. For G1's checkpoint, the orchestrator should record that the pair draw escapes the C form
under every rule (best rule ~ n^0.10) and shows no sign in R or in depth.

**Assumptions:** the study's three proposed entries are sound. The linear-N_p entry should name the witness draws as
the arms where N_p is measured below linear.

**Scaffolds:** the charge rule, varied here to the exact best rule:
- the hypothesis fails for every rule on the pair arms;
- the conclusion (holder steps from the seed) does not depend on the rule;
- for the pair arms it is about the draw.
