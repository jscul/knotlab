# THREE-FLIP-20261218-001: preregistration

Frozen: the sha256 of this file and the time are in `bench/out/FROZEN.txt`. Nothing here is committed by the author, so
the freeze rests on that record and on file times.

## The question

FLIP-MENU-20261218-001 closed the flip menu F for G1 (Space from a law): from the seed it grows only doubled links. Its
referee probed **three-name flips** T. The menu "F or T" beat the blind draw's short-cycle share on 16 of 16 tapes at 100
births, and mean steps apart between knots was 2.83, 3.89, 4.74 and 5.53 at 25, 50, 100 and 200 births. The advisor's top
direction at FLIP-MENU's close asks whether this growth settles into a fixed number D of independent directions (the
guide's dimension: balls growing like r^D, lesson 4.6). The alternative is that it stays tree-like or small-world (the
literature's words), with steps apart growing like a logarithm of size.

## Definitions

- **The variant law, cap three** (THIRD-KNOT-20261218-001): the seed is knot 0 on names 1..8; birth k places knot k on two
  available names and the fresh names 9+6(k−1)..9+6(k−1)+5; a name is available with one or two holders and spent at
  three. The odd rule is O = {1, 3, 5, 7}.
- **Syndrome class** [x] of an available name: its holder vector in the quotient Q = F2^K / R, where R is spanned by the
  spent names' holder vectors. Two names have equal classes exactly when they have equal syndromes, and class 0 exactly
  when syndrome 0 (FLIP-MENU's homology check). c = K − rank R is the number of independent checks.
- **F**: x and y meet when [x] = [y] ≠ 0. Then flipping both keeps the table and flipping either alone does not
  (FLIP-MENU F1).
- **T** (the referee's definition): x and y meet when [x] and [y] are nonzero and different and some other available name
  z has [z] = [x] + [y]. Under O, flipping x, y and z keeps the table iff [x] + [y] + [z] = 0 (the referee checked this
  on 808 class triples). The conditions say that no smaller flip inside {x, y, z} keeps it.
- **The named draw**: a name uniformly among the names with a partner, then a partner uniformly among its partners.
- **A taken pair**: the two names one birth took.
- **d** of a birth: the least number of steps in the knot graph from a holder of x to a holder of y before the birth
  (0 when they share a holder). The knot graph joins knots that share a name with two or more holders. **Short**:
  d = 1 or 2.
- **A closed name**: an available name of class 0. F, T and their unions never take a closed name. Under the blind draw
  and Tn a closed name can be taken (advisor, item 4).

## Lemma T1 (proved before the runs; checked by the advisor)

Let birth k take x and y, with classes a = [x] and b = [y] before the birth. Any menu and any cap. Write e_k for the
newborn knot's generator.
1. *Neither name spent.* No relation is added, so Q' = Q ⊕ ⟨e_k⟩ and c rises by one. Every other name keeps its class. x,
   y and the fresh names take a + e_k, b + e_k and e_k. No two classes merge. Under T, x and y meet again through z.
2. *Exactly one name spent* (say x). The one new relation, a + e_k, involves e_k. So e_k ≡ a and Q' ≅ Q: c is unchanged
   and every other name keeps its class. The fresh names take class a, and y takes a + b. When a = b this closes y.
3. *Both spent.* The relations are a + e_k and b + e_k ≡ a + b.
   - If a = b (every F birth), the case is as 2: c is unchanged and nothing merges.
   - If a ≠ b, then Q' = Q / ⟨a + b⟩. c falls by one, every occupied pair of classes u, u + a + b merges, and the class
     a + b becomes 0. Under T this closes the witness z's class.

*Proof.* e_k is a new generator that no earlier relation involves. A birth adds only the relations of the names it spends,
each of which involves e_k. Every name it does not take keeps its holder vector. In case 2, a + e_k only expresses e_k. In
case 3, the second relation reduces to a + b by the first. ∎

**Corollaries.**
- Under F or T, and under T alone, only a T birth that spends both names merges classes.
- Closing has two routes under F or T: a T birth spending both names closes a whole class, and an F birth spending one
  name closes the other (advisor, item 4).
- c = 1 + (births spending no name) − (births spending both names of different classes).

**Checks at every birth** (`grow3.py`, `checks`): c's change in each case; the fresh names' and the other name's classes
in case 2; z's class closed in case 3; no merge of two old classes outside case 3. Up to 6,400 births, case 3 is also
checked by comparing the whole partition of the old names with the predicted merge.

## Engine and its checks (done before this freeze)

- **`bench/engine3.py`**: an incremental engine.
  - Each available name carries the canonical remainder of its holder vector, zero at every pivot.
  - A new relation takes its highest bit as pivot, and only the keys holding that bit move. By Lemma T1 this is O(1) per
    birth, except a birth spending both names of different classes, which scans the classes once.
  - Draws: 'exact' (the referee's random calls) and 'reject' (the same law by rejection).
- **`bench/match_referee.py`** → `bench/out/match_referee.json`: **all match**.
  - The 16 F-or-T tapes and the 16 blind tapes of `r1_probe3.py` at 100 births agree pair for pair and d for d with the
    referee's own loop and with its JSON.
  - At all 1,616 states along the F-or-T tapes, these agree with the referee's span engine: the classes, the rank, every
    name's F and T partners, and the knot graph.
  - The mean steps apart and the largest at 25, 50, 100 and 200 births (seeds 1..4) equal `r1_probe3_growth.json` in all
    32 entries.
- **`bench/check_engine3.py`** → `bench/out/check_engine3.json`.
  - Classes and partners agree with the referee's span engine at sampled states, and d agrees with its breadth-first
    search at every birth. This holds for FT, TF, F, FTn, TnF, blind, the pair draw, the witness draw and cap four.
  - The rejection draws have the exact law. At eight fixed states, 200,000 draws give no pair outside the menu, with
    chi-square z from −0.94 to 1.99. The state at z = 1.99, redrawn 1,000,000 times, gave z = −0.96.
- **Timing** (outputs in scratch, not evidence; seeds 97 to 99 only, none of them an evidence seed):
  - 800 births take under a second.
  - 6,400 births with all measures take 9 to 11 s.
  - 12,800 take about 60 s, and 25,600 about six minutes.
  - No cut is needed.

## Arms (seeds 1 to 16 each, `random.Random(seed)`, rejection draws)

| Arm | Menu | Role | Births |
| --- | --- | --- | --- |
| FT | F or T, named draw | main | 25,600 |
| TF | T alone, named draw; F only when T is empty (each such birth counted) | main | 25,600 |
| F | F alone | calibration (a tree of doubled links, FLIP-MENU F2) | 25,600 |
| blind | every pair of available names, the referee's random calls | calibration; its cell reported | 25,600 |
| grid2, grid3, grid4 | the literature's Eden growth on the drawn grids Z^2, Z^3, Z^4 (`grid_control.py`) | positive controls | 25,600 |
| grid5 | the same on Z^5 | reported only | 25,600 |

**The stop reads sizes 100·2^j for j = 0..6 (100 to 6,400 births).** The group rule also reads 25,600 (below). The
increments at 12,800 and 25,600 are reported as a robustness check only.

## Measures

1. **Mean steps apart** m(n) over all pairs of knots in the knot graph, at each size n.
   - Increments: Δ_j = m(100·2^(j+1)) − m(100·2^j), for j = 0..5.
   - **β**: the least-squares slope of log2 Δ_j on j over j = 1..5. The increment from 100 to 200 is dropped as a
     transient: on all three timing tapes it was the lowest.
   - A fixed D predicts β = 1/D; a logarithm predicts β = 0.
   - Also reported: the brief's ρ = (Δ4 + Δ5)/(Δ0 + Δ1); the pooled β (the slope of the arm-mean increments) with a
     95% interval from 10,000 bootstrap resamples of tapes (seed 0); β over j = 1..7 to 25,600.
2. **The older half's share of births**, over the births k in each window (n/2, n]: the share of taken names whose origin
   has index below k/2 (the origin of a name is the knot it was fresh for; the seed for 1..8).
   - Also, per birth: whether the older of the two origins is in the older half, and whether each taken name's newest
     holder is.
   - Also the mean steps to the seed of the knots born in (n/2, n] minus those born in (n/4, n/2]. A logarithm keeps this
     flat across doublings; confinement makes it grow.
   - Also the share of own names (available, with one holder) held by the older half, and own names by age decile. The
     advisor's hand estimate: a knot born at j keeps about 6(j/n)^0.4 own names.
   - At 400, 1,600 and 6,400 births, each age decile's available names in three columns: closed, nonzero without a
     partner, and with a partner. For the first stage of the draw, the older half's share of x equals its share of the
     third column exactly.
3. **Large groups** (the literature's ends of a graph).
   - Remove the knots within R steps of the seed, for R = 2 and R = 3. A large group is a connected group of the rest
     holding at least 1% of all knots.
   - Reported: the count, the knots removed, the six largest groups, the second-largest group's share, and
     **u(R) = 1 − (largest group)/(knots left)**.
   - Read the count with the removed share in view: the knot graph has degree at most 16 at cap three, so the 2-ball
     holds at most 257 knots and the 3-ball at most 3,857.
4. **Ball ratios** |B(r+1)|/|B(r)| for r = 1..5, with |B(r)| the mean over every knot as centre of the knots within r
   steps.
   - Reported, not decision cells: pooled over tapes, beside grid3, grid4, grid5, F and blind at the same sizes.
   - With them, the implied D_r = ln(ratio_r)/ln(1 + 1/r) and a tight agreement flag: within 2% from 3,200 to 6,400 and
     within 5% from 1,600 to 3,200.
   - D_r rises toward D even on Z^4 (advisor, item 3), so only the trend with size is read.
5. **Short-cycle share** (d = 1 or 2) per tape over births 1 to 6,400 and over the first 100, against the blind tape of the
   same seed. Also the short share among births at d ≥ 1.
6. **Births by their effect on c** (+1, 0, −1), merges of two old classes, and names closed by route (Lemma T1), with F
   births and T births counted.

## The stop and the readings

**Per tape.**
- **Flat** if β < 0.095, which is log2(1.3)/4: the brief's dividing line at D = 10.6, so any D ≤ 10 reads rising.
  **Rising** otherwise.
  - If some Δ_j for j = 1..5 is ≤ 0, the tape is flat iff the mean of Δ4 and Δ5 is below 1.3 times the mean of Δ1
    and Δ2.
- **Several groups** if all three hold:
  - at 6,400, at least two large groups at R = 2 and at least two at R = 3;
  - u(3) at 6,400 is at least half of u(3) at 1,600, so the pieces persist and are not frozen early fragments;
  - at 25,600, at least two large groups at R = 2 and at R = 3, for the arms run that far.
- **One group** if exactly one large group at R = 2 and exactly one at R = 3 at 6,400. **Mixed** otherwise.

**Verdicts** (13 or more of 16 tapes is the line for an arm):
- **STOP (close three-name flips for G1):** FT and TF are each flat on 13 or more and each has several groups on 13 or
  more.
- **Hyperbolic reading** (reported as the owner's hyperbolic reading, not a G1 candidate and not the stop): both arms flat
  on 13 or more, and at least one arm with one group on 13 or more. The ratios are reported beside it. If the blind draw
  lands in the same cell, that is said: the cell then means "like the blind draw".
- **Positive (a G1 candidate, sent to a referee):** an arm rising on 13 or more with one group on 13 or more. The ratios
  and the grids are reported beside it.
- **No fixed D at these sizes; ends undecided:** both arms flat on 13 or more and neither of the two cells above.
- **Otherwise inconclusive**, with the failing cell named.
- **Calibration.** The verdicts stand as stated only if all of these hold; otherwise the result is reported as not
  calibrated, with the failing calibration named:
  - F is flat on 13 or more and has several groups on 13 or more, so the STOP cell is reachable on a known tree;
  - grid2, grid3 and grid4 each rise on 16 of 16 with one group on 16 of 16.
  - Blind's cell is reported.
- **The brief's ρ rule** (ρ < 1.3 on 13 or more in both arms) is reported beside the β rule.

## Scaffolds and their tests (16 tapes each, to 6,400 births)

| Scaffold | Test |
| --- | --- |
| T's minimality | Tn: x and y meet when some available z ∉ {x, y} has [z] = [x] + [y]; arms FTn, TnF. Reported as **a separate finding**, not as a nearby variant of T. A closed name meets any name whose class has another name, so the zero class drives that growth (advisor, item 6). What it tests is whether T's minimality is what keeps closed names out of the menu. |
| T's witness | the witness draw: as the named draw, but the partner y of x is drawn in proportion to the number of flips containing x and y (1 for an F partner, \|[x] + [y]\| for a T partner); arms FTw, TFw |
| F's use after birth 1 | the TF arm itself (T alone shrinks it); fallback births counted |
| The named draw | a pair uniformly among allowed pairs, by rejection over pairs; arms FTpair, TFpair |
| The cap of three | cap four; arms FTcap4, TFcap4 |
| The odd rule | the referee's exact count engine under O and under the even rule {0,2,4,6,8}, at the states after 0 to 6 births of FT and TF tapes 1..4. Checked: every triple of available holder classes is kept by a three-name flip iff its classes sum to 0; F iff equal nonzero classes; T as the syndrome rule. A formality: same syndromes, and consistency is automatic. |

**Conditional extension:** any scaffold arm that is rising on 7 or more tapes is continued to 25,600 births on the same
seeds (the first 6,400 births are identical), and its β over j = 1..7 is reported.

**How a scaffold qualifies the verdict.** A result is **about the model** (the variant law read through three-name flips)
when every non-separate scaffold arm (FTw, TFw, FTpair, TFpair, FTcap4, TFcap4) is in the same cell as its main arm. It is
**about the scaffold** where a variant changes the cell, and the variant is named.
- A scaffold arm reading rising with one group is **a separate lead**, not an overturn of the main verdict.
- A scaffold arm reading rising with several groups qualifies "flat" as a property of the scaffold choice. It does not
  make a positive.

## Predictions

These were made after the timing runs, which are disclosed and are not evidence:
- seed 99 at 6,400 births for FT, TF, F, blind, the pair draw and the witness draw (β = −0.04, 0.002, 0.07, 0.01, 0.07
  and 0.13);
- seed 98 at 1,600 for Tn, cap four and the pair draw;
- the drawn-grid controls at 6,400 (β = 0.54, 0.39, 0.27, 0.10 for Z^2 to Z^5).

| # | Prediction | Advisor, drafted rules | Advisor, final rules | Mine |
| --- | --- | --- | --- | --- |
| 1 | FT flat on 13+ | 0.85 | 0.9 | 0.85 |
| 2 | TF flat on 13+ | 0.7 | 0.85 | 0.85 |
| 3 | FT several groups on 13+ | 0.35 | 0.3 | 0.35 |
| 4 | TF several groups on 13+ | 0.9 | 0.85 | 0.8 |
| 5 | STOP | 0.2 | 0.2 | 0.3 |
| 6 | Hyperbolic reading | 0.02 | 0.05 | 0.1 |
| 7 | Positive | ≤ 0.01 | 0.02 | 0.02 |
| 8 | No fixed D; ends undecided | about 0.4 | — | 0.5 |
| 9 | Both pair-draw arms flat on 13+ | 0.1 | 0.3 | 0.4 |
| 10 | Both Tn arms one group on 13+ | 0.75 | 0.75 | 0.75 |
| 11 | F several groups on 13+; blind one group on 13+ | 0.85; 0.8 | same | 0.85; 0.7 |
| 12 | Lemma T1's checks hold at every birth | — | proof checked | 1.0 |
| 13 | The older half's share of births ≥ 0.40 in every window from (200, 400] to (3,200, 6,400], on 13+ tapes of each flip arm | about 0.5 expected | — | 0.85 |
| 14 | Half-minus-quarter steps to the seed changes by less than 0.15 from 1,600 to 6,400 (arm mean) | flat for a logarithm | — | 0.7 |
| 15 | Own names by decile within 15% of 6((q+0.5)/10)^0.4 for q = 1..9 at 6,400 (arm mean) | the estimate | — | 0.8 |
| 16 | Short share above blind's on 15+ of 16, both flip arms | — | — | 0.9 |
| 17 | Calibration passes | — | — | 0.75 |
| 18 | Both witness-draw arms flat on 13+ | — | — | 0.4 |
| 19 | Both cap-four arms flat with several groups on 13+ | — | — | 0.65 |
| 20 | Even rule: no disagreement | formality | — | 0.99 |

## Advisor before the freeze

Opus 5.5 at max effort, standing in for Fable 5.2: [question](advisor_question.md), [answer](advisor_answer.md). I checked
its checkable claims:
- its counterexample increments (0.94 to 1.06, ρ = 1.10): correct;
- the Z^4 ball counts (9, 41, 129, ...): correct;
- the degree bound of 16 and the ball bounds of 257 and 3,857: correct;
- the second closing route: correct, from engine3's lines;
- the `range(8)` bug in `grow3.py`: real, already fixed before the answer arrived.

**Adopted:**
- the per-tape β rule (dropping the first increment), with ρ reported beside it;
- the hardened group rule, with u(3) persisting and 25,600 counts, and u(R) and the second-largest share reported;
- ball ratios out of the decision cells, reported beside grid3, grid4 and grid5;
- the hyperbolic reading simplified to flat plus one group;
- the calibration fixed (F must read several; grid4 added; blind's cell reported);
- Lemma T1's second closing route and the restriction of "closed for good" to F, T and their unions;
- the merge-every-pair check;
- prediction 13 made one-sided, plus the oldest-origin share, the to-seed difference and the three age columns;
- Tn reported as a separate finding;
- the witness draw added;
- how a scaffold qualifies the verdict.

**Not adopted:** Gromov's four-point δ (optional in its answer; not run).
