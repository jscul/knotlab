# Referee report R1: NEWBORN-FACTS-20261209-001

**Verdict: confirmed with fixes.**

Every count I recomputed with my own readers agreed exactly with the study's outputs. That covers the gate, the newborn lemma, the census at both reads, first changes, route classes, the deletion test, standing offers, the compensators and the scaffold arm. The code and the derivations are sound. The reading needs fixing in four places:
- **"Steady" is not resolved.** The quarter share and the per-write declines are point estimates. Their intervals cover no change, a halving of the newborn share, and a halving of either route's rate.
- **Copying is not a property of newborns.** Every kind made in one write by a write holding exactly one of its names was a copy of a kind already there, under both routes. Old writes made more kinds in one write (14 writes) than newborns did (8).
- **"Twins come at the law's own rate" is not a measurement.** It is a derivation, observed once: a single birth. The 62-against-58.2 comparison counts newborns, not twins, and those newborns' sets were kinds at birth only 1 time in 120.
- **"Twins are the one route that compounds" is overclaimed.** A third of the open offer pairs at 650 births sit on one history. Per kind, the offers barely grew.

The prediction tally is off by one: 18 of 26 held in full, not 19.

All my scripts and outputs are in the referee-R1 folder (`reflib.py`, `check_*.py`, `comp_all.py`, `tally.py`, `regrow.py`, `runs/`). I did not import `newborns.py` or `analyze_nb.py`. My census reader samples differently (Glucose, other seeds and other assumption sizes) and uses a different linear hash. My kind grader is written from the definition: exactly 24 words; the missed words a coset of a three-dimensional space that holds no single name's vector; one two-name condition. First changes come from one solver per history with a selector literal per knot, not from prefix solvers. Every run used `.venv/bin/python -B` under `prlimit --as=8589934592`, one core each, with at most four running at once. The longest took 7 minutes (the compensators over all 146 law-A histories).

## Findings

1. **Frozen files and regrowth.** `instrument.md`, `newborns.py`, `analyze_nb.py` and `run.sh` match `frozen.sha256`. I regrew all 146 law-A and 41 walk-law histories with the frozen growers:
   - the fresh births matched the study's `fresh_indices` on all 187;
   - the drawn pair the grower records equals the knot's two old names at every fresh birth;
   - on the 7 census histories, the 150-name read (births, names, knots) matched the rate study's.

2. **The gate refuses a newborn exactly on co-follower pairs (confirmed).** By reading `growth.Held.bad_fan` for t = (a, b, n), n fresh: the first clause needs a held pair (v, n) with v a follower of (a, b), and none exists. For the pairs (a, n) and (b, n), the only follower is the other parent, and `centres[n] = {(a, b)}` cannot meet `centres[a]` or `centres[b]`. So only "a and b share a centre" fires, and `generate` then accepts every fresh offer (`t[-1] >= old_n`).
   - **By computation:** at 6 sampled stages on each of 9 histories (both laws), I offered every held pair a fresh name. `bad_fan` agreed with my own co-follower test on all 23,433 pairs.
   - No fresh birth's pair was refused just before it.
   - The refusal lemma held at every 25th stage of 24 regrown histories: 363,542 pair-stage checks, 36,082 of them refused pairs, no violation. The most followers any refused pair had was one.

3. **The newborn lemma (confirmed).**
   - **Sampled births.** On 72 fresh births (8 per history, 9 histories), I read 432 sets O + {n}, some with a parent in O. 98 of them had a non-trivial f. At every one, the words at the birth equalled f(O, p, q) read just before. On 216 random five-name sets of old names, no word changed at the birth.
   - **Study rows.** The birth equalled f on all 65 of Part 1's rows and on all 56 newborn-begun new kinds in my sample.
   - **Neither parent in S.** On the 29 rows with neither parent in S, O + {p, q} was never an implied knot. The proof is right: if O + {p, q} were an implied knot, O + {q} would be free, so f would hold all 32 words and the birth could not be S's first change.

4. **One-write newborn kinds are stored on their parents (confirmed on all 26).** These are the 7 at 150 names and the 19 new ones, made at 8 births on 5 histories (`runs/onewrite.json`). At each birth the kind's words equal f. Each parent set not containing a parent misses the kind's eight missed words, with the parent in the newborn's place and its value flipped. Each parent set was either the kind or had a constrained part:
   - both parent sets were kinds for 23 kinds (on 7,000,017, 7,000,018 and 7,000,289);
   - both had a constrained part for 7,000,207's two kinds (18 and 22 words);
   - the one first naming (7,000,191) has parent 31 inside O; its other parent set, O + {23}, had 22 words and a constrained part. This matches "cut from a parent's set that had a constrained part".

   Every follower twin was an open standing offer on the pair just before the birth.

5. **The census (confirmed).** On 5 law-A histories (7,000,018, 7,000,191, 7,000,207, 7,000,289, 7,000,312) and 2 walk-law histories (8,000,281, 8,000,351), my reader found exactly the study's sets at both reads:
   - 85 + 26 kinds at the 150-name read, the same as the rate study's lists;
   - 453 + 77 kinds at 650 births, the same as the study's 150-name kinds less those ended, plus its new kinds;
   - the same classes, and pins agreeing on every kind at 150 that was still a kind at 650 births.

   The two kinds the study says ended (on 7,000,289 and 7,000,191) are not kinds at 650 births. No kind the study calls new was a kind at the 150-name read. My reader made every pair the pin candidate under both values, so a kind first met under another pair's candidate cannot be lost. The pin-free grade is exact: with the global flip, two conditions and every part free, the annihilator must be one two-name and two four-name conditions, so the set is the kind.

6. **First changes, routes and deletions (confirmed).** On 9 histories I recomputed every kind at 150 names (135) and 234 of the 439 new kinds (all of them, or a seeded 40 per history). For each I checked:
   - the first change, the birth at which it was made, and whether the first change was a newborn's birth;
   - the route class: 178 (d), 41 (c2), 6 (c1), 8 (a1), 1 (b);
   - for kinds begun at a newborn, whether a later write holds it;
   - the deletion test.

   I also rechecked all 65 of Part 1's rows: before-state, after-birth words, follower twins, parent copies, weak twins, stored-on-parents at 150 names and at 650 births, kind at 650 births, and later newborns with their sets at birth. **There were 0 disagreements.**

7. **Standing offers (confirmed).**
   - **At the 150-name read,** on 9 histories, I examined 14,392 (kind, name, pair) triples. The study's examined and refused counts, held and admitted pairs, and its list of 34 offers (with refusals) matched exactly.
   - **At 650 births,** on 7,000,207, 7,000,018, 7,000,289 and 7,000,017, I examined 41,124 triples and found 167 offers. These matched exactly, including 7,000,018's 14 open pairs.
   - **The claims hold.** An offer cannot break while its kind is a kind, and words(S) ⊆ f(S − x, p, q) holds for a follower x: a state allowed on S satisfies not-all-equal on (p, q, x).
   - **One caveat.** "An offer breaks when its kind ends" describes the offer, not twin production. f can outlive S, and a newborn then still makes a kind. The instrument's scaffold line admits this.

8. **The compensator and the almost-sure statement (confirmed; the comparison is fair).**
   - **The argument is right.** The pair is uniform over held pairs. The fresh third comes with chance 1/10 in both growers. A fresh offer is never a repeat and is refused only on a co-follower pair. Rejected draws leave the stage unchanged. So, given an accepted fresh offer, its pair is uniform over the A admitted pairs. P ≤ 3 × knots = 3 × (births + 1), so the per-draw chances on a held pair sum to infinity on a history that never stalls. Lévy's extension of Borel–Cantelli then gives the stated either/or.
   - **The numbers reproduce on all 187 histories** with my own gate code: all 162 + 22 paying pairs, the 9 open offer pairs, and the per-admitted-pair compensators (largest difference 5 × 10⁻⁵, the study's rounding).
   - **Selection.** Every admitted pair receives newborns at the same chance 1/A, so selecting pairs for having paid cannot favour pairs with a higher intensity. Selection could only act through later newborns on the pair changing whether the earlier kind is finished. They cannot change its words, since a fresh birth changes no word on old names. Empirically the split shows no bias:
     - law A: 42 realized against 41.26 expected from the paying birth to the 150-name read, and 20 against 16.93 after it;
     - walk law: 8 against 8.23, and 4 against 3.86.

     The open-offer comparison (1 against 0.876) selects at the 150-name read on information up to it, so it is clean.
   - **What it tests.** Fair as it is, the comparison checks the law's own arithmetic, which is forced. It says nothing about kinds (finding 9).

9. **"Twins come at the law's own rate" is a derivation, observed once (overclaim).**
   - **The 62 against 58.2 counts newborns, not twins.** Those are later newborns on the paying pairs. Their 120 sets O + {n'} were kinds at birth once (7,000,207's birth 367) and kinds at 650 births 6 times.
   - **The real twin evidence is one birth.** Newborn 209 at birth 592 on 7,000,289 arrived against 0.876 expected. A Poisson count with mean 0.88 is "within the band" for any value from 0 to 3, so that prediction carried almost no risk.
   - **The twins are few births, not many.** The finding counts kinds:
     - the 7 one-write kinds at 150 names came from 3 births on 2 histories (7,000,017 birth 312: 5 kinds; 7,000,207 births 337 and 367);
     - the 18 new twins came from 4 births on 2 histories (7,000,289 birth 592: 10 kinds; 7,000,018 births 526, 544 and 612: 8 kinds).
   - **"It made 5 twin kinds at once" understates.** Birth 592 made ten one-write twin kinds. Five came from offers open at the 150-name read, and five from kinds that formed after it.

10. **Copying belongs to one-name writes, not to newborns (the reading is not supported as a contrast).** I tested every kind made in one write on 17 histories, under both routes and both laws: just before the write, was some set with one of its names replaced by another present name already a kind? (`runs/copies.json`; exact.)
    - **Newborn births:** 8 births made 26 kinds, and 7 of the 8 births (25 kinds) were copies.
    - **Old writes:** 14 writes made 46 kinds (36 + 2 law A, 8 walk law). 7 of the 14 writes (19 kinds) were copies too, with 4 to 31 replacement names each.

    **The predictor is how many names of the kind the write holds.** All 13 writes holding exactly one name of the kind gave copies: 7 births and 6 old writes, including the walk law's 8,000,351 birth 548. Of the 9 writes holding two names, one did (7,000,230, a single copy). The first naming (7,000,191) is a newborn whose knot holds two names of the kind.

    So "alone they almost only copy" is true of newborns. But the same holds for old writes that touch the kind in one name. Old writes also made more kinds in one write than newborns did: 14 writes against 8 under law A and the walk law together, and 3 against 0 under the walk law alone. "A newborn's own contribution … almost never makes a new one" should not be read as a difference between the routes.

11. **The window comparison: fair in construction, unresolved in result (overclaim).**
    - **Construction.** The common horizon, counting a group once, and per-write denominators are right. My own tally from `out/` reproduced every cell. One small asymmetry favours W1: a kind made by the 150-name read is seen even if it ends by 650 births, while a later kind is seen only if it survives to 650 births. About 8% of the kinds at 150 names ended, at similar rates on both routes. This biases W2 down by a few percent on both routes.
    - **Result.** Only 57 and 43 of the 146 histories contribute an event. Bootstrapping over histories (horizon 130):
      - newborn share W1 26% [17, 37], W2 25% [16, 37], difference [−15, +14] points;
      - ratio of W2 to W1 per-write rates: newborns 0.76 [0.40, 1.41], old writes 0.81 [0.52, 1.24].

      Horizon 100 is wider still.
    - **What it supports.** No large change in the newborn share. It does not support "steady", and it does not support "both routes begin fewer per write, by a fifth to a third, at the same pace".
    - **The census disagrees in direction.** The kind shares fall from 28.7% [22.4, 35.0] at 150 names to 21.9% [17.8, 26.0] among new kinds, and by first-change events from 25.0% to 21.0%. The advisor's "below the base" prediction, scored as held, says the share fell. The headline's "steady" picks the window reading and ignores this.

12. **Standing offers "accumulate" mostly on one history (overclaim).** At 150 names, the 9 open pairs (on 7 histories) hold 16, 16, 12, 10, 3, 2, 1, 1 and 1 kinds. "Ten kinds share one offer pair" understates: two pairs on 7,000,017 hold 16 kinds each. At 650 births, 14 of the 41 open pairs are on 7,000,018. Without that history the rise per admitted pair is 1.8-fold, not 2.7-fold; the bootstrap interval for the ratio over histories is [1.2, 8.3]. Per kind, open pairs rose 1.4-fold (0.96-fold without 7,000,018). The offers grow with the kinds. "Twins are the one route that compounds" is not supported.

13. **The arm (tallies confirmed; the comparison is not resolved).** I regrew and read in full:
    - law A at 8/10, seed 7,100,001: 28 kinds;
    - law A at 9/10, seed 7,100,006: 15 kinds;
    - the walk law at 9/10, seed 7,100,000: 18 kinds;
    - plus the stalled law A at 9/10, seed 7,100,000: stalls after 3 births, as recorded.

    The census, first change, made-at, newborn or old write, later write holding the newborn, deletion and class all matched (0 disagreements).

    The arm's kinds are concentrated: 63 of law A at 9/10's 107 kinds are on one history, and 18 of the walk law's 30. A bootstrap over histories puts the share difference between chances 9/10 and 8/10 at [−6, +15] points. So "the share did not move with the chance" should read "not resolved", like the comparison with the holding sample. Every stalled arm history (3, 9 and 9) stalled after 3 births. Saying so would show that the arm's "no selection" still excludes stalls.

14. **The deletion test is partly structural.** "A newborn's birth is needed by about nine in ten of the kinds it begins" is computed correctly: 322 of 361 at 150 names; 526 of 640 new, so 82% there. But for kinds whose later writes never hold the newborn (91 at 150 names, 158 new), removing the birth removes the newborn's only write that changes S. The contrast with old writes (73% needed) is therefore not a measured difference in causal weight. It should be stated as such.

15. **The prediction scoring.** The advisor's table has 26 rows:
    - **18 held in full:** the forced rows; one-write 7 and 0; newborn kinds still kinds; later newborns against the compensator; both admitted rows; the compensators; distinct open pairs; the Poisson band; twins; endings; misses of the read; begun before 150; both share rows; the events share; the walk share; one-write new kinds; route (c).
    - **5 missed outright:** stored on parents; a parent in the kind; O + {q} an implied knot; a later write holding the newborn; refused triples.
    - **4 split:** rows 3, 6, 14 and 20. Row 3 is stored on parents at 150 names and at 650 births; row 6 is 30 and 28 words after the birth; row 14 is open-offer kinds, law A and walk law; row 20 is new kinds per history, law A and walk law.

    The finding's "19 of 26 held" with 8 listed misses adds to 27. It lists three split rows in both lists. It should read "18 of 26 held in full; three more held in part" (or score the halves explicitly).

    The thread's 3 of 6 is right. "At least 60% begun by an old write in every arm" held at exactly 60% (walk law, 18 of 30). Law A's 20.0 new kinds per history is at the range's upper end.

16. **Wording and words.**
    - The instrument's forced cell "the first change holds n" is true for kinds whose first change is a birth of one of their names, which is the definition used. Read as a claim about any kind that holds a newborn, it is false: an old write can be the first change after the birth.
    - "The range's edge" (finding, scoring list) uses a spatial word. "Upper end" would do.
    - The instrument says "is likely a null event" without a weighting. It is a credence, and the instrument is frozen, so I only note it.
    - The finding uses "knot", "kind", "newborn", "pair" and "write" consistently. I found no other spatial words.

## Fixes required

1. **Headline and first bullet:** replace "a steady quarter" with "about a fifth to a quarter (21–29% by the measures used), with no change resolved between 100 names and 650 births". Report the bootstrap intervals over histories for the window shares and per-write rates. Drop "both routes begin fewer … by a fifth to a third, and at the same pace", or say that the intervals include no change.
2. **"Alone they almost only copy":** keep it, but count births, not kinds. 7 of 8 one-write births were copies, on 4 histories, and 3 births made 23 of the 26 kinds. Add that copying belongs to writes holding one name of the kind, whatever their route: 6 of 6 such old writes were copies too, and old writes made kinds in one write more often (14 writes against 8). Remove or qualify "almost never makes a new one" as a contrast with old writes.
3. **"Twins come at the law's own rate":** restate it as forced. Given an open offer whose kind still holds, each newborn on its pair makes a twin, and newborns arrive at Σ1/A. Then say it was observed once, at one birth against 0.88 expected. Move the 62-against-58.2 line to a check of the law's arithmetic, and add that those newborns' sets were kinds at birth 1 time in 120.
4. **"It made 5 twin kinds at once"** and Part 2's sentence: birth 592 on 7,000,289 made ten one-write twin kinds. Five came from offers open at the 150-name read.
5. **"Twins are the one route that compounds"** and "standing offers accumulate faster than admitted pairs": add that 14 of the 41 pairs are on one history (1.8-fold without it), and that per kind the open pairs rose 1.4-fold (0.96-fold without it). Drop "the one route that compounds".
6. **"Ten kinds share one offer pair"** → "the 9 open pairs hold 16, 16, 12, 10, 3, 2, 1, 1 and 1 kinds".
7. **The arm:** "the share did not move with the chance" → "not resolved" (interval [−6, +15] points). Say that 21 of 48 arm histories stalled after 3 births.
8. **The deletion paragraph:** say that the newborn route's "needed" share is partly forced when no later write holds the newborn.
9. **Prediction tally:** "18 of 26 held in full", with the split rows named once.
10. **"The range's edge"** → "the range's upper end".

## What I could not check

- **The census** on the other 180 histories. I read 7 at both reads, 607 kinds at 650 births in all, plus 61 arm kinds.
- **Routes:** 205 of the 439 new kinds on my 9 histories, and the remaining 2,481 new kinds elsewhere.
- **Standing offers at 650 births** beyond 4 histories, and Part 2's twin reads beyond 7,000,289.
- **The arm's other 20 grown histories.**
- **`read_kind_fast` line by line** against the original. I used an independent exact reader instead, which agreed on every set.
- **The stored strengthening trajectories** beyond the 135 kinds at 150 names I recomputed.
- **The advisor's ending rates** (0.18 and 0.30 per e-fold), which I did not recompute.
- **Anything past 650 births, or under other growers or chances** beyond the arm's three. Whether newborns keep producing the kind is, as the advisor warned, not decidable at this size. The study's counts are consistent with a slow decline and with none.
