# Referee report R1: RELATION-ROUTES-20261209-001

**Verdict: confirmed with fixes.** Every count I could rebuild reproduces exactly, on all 187 holding histories and all 27 unstalled arm histories, with my own exact reader and no disagreement. The newborn lemma holds: I derived it and tested it exactly. Four things need fixing before close:

- One sentence is wrong: the 18 newborn-made copies join 2 relations, not 18.
- The headline understates its own strength. The one "exception" and the two at 150 names are older parities, first forced by old writes and moved onto a pin that holds the newborn. So no new relation's parity, read on old names, was first forced at a fresh birth.
- Three readings overreach: "three quarters of the growth" from a growth ratio of 0.77; "nearly independent" from the rank; and "narrows the newborn study" on beginnings.
- The "702 of 703" is mostly a theorem and should be presented as one.

## How I checked

My readers are in `referee-R1/`. None imports `relations.py`, `analyze_rr.py`, `newborns.py` or `pin_reader.py`. I regrew histories with the frozen growers only.

- **`refrel.py`: an independent exact reader.** It uses another method from the study's.
  - Under a pin (a = 0, b = rel) it builds the span of the allowed states from SAT models. It then certifies the span exactly: every vector of a basis of its annihilator, an exclusive-or of names, is shown unsatisfiable when negated (a chain encoding).
  - From the certified span, every linear fact under the pin reads off columns:
    - a name is forced iff its column is zero;
    - two names are tied iff their columns are equal;
    - a triple's parity is forced iff its three columns sum to zero.
  - The solvers are Glucose 4 and Minisat 2.2; the study used CaDiCaL.
  - My kind test is my own: the 32 words equal {a ⊕ b ≠ rel} ∪ {a ⊕ b = rel, x ⊕ y ⊕ z = a ⊕ c} for one c. Every kind's pin is read from its words.
  - In all, 231,286 (law A) and 14,494 (walk law) SAT checks came back unsatisfiable as certificates.
- **`refcmp.py`: the full re-read.** For all 146 law-A and 41 walk-law histories, at the 150-name read and at 650 births:
  - classes, relations, member kinds and class sizes;
  - old/new flags, ranks and the 150 relations' fates;
  - a comparison with `out/rr_*.json`.
- **`refforced.py` and `refforced_all.py`: births.**
  - The first forced birth F is found by my own bisection. Monotonicity holds because knots are never removed and names only arrive. F is then confirmed directly: forced at F, not at F − 1.
  - The making birth M is the first birth at which some member is a kind. A member's words only shrink and equal the kind's 24 at the read, so "within the 24" is monotone and holds exactly from its making birth.
  - The founder is chosen among the members made at M, by the earliest first change.
  - These were computed for every relation: 703 + 446 law A, 46 + 61 walk law.
- **Newborn checks.**
  - `reflemma.py` gives exact before-and-after spans at 146 (fresh birth, old pin) cases.
  - `refnewborn.py` covers every counted newborn case.
  - `refrepin.py` reads the three newborn-pinned relations on old names.
- **`refarm.py`: all 48 arm histories.** 21 are stalled, as recorded.

## Findings

1. **The unit reproduces exactly (brief 1).** On all 187 histories my reader gives the study's results at both reads with zero disagreements:
   - relation keys (pin, relation, least names of the classes), kinds per relation and class sizes;
   - old/new flags, ranks (law A 1,108 of 1,114, old 410 of 411; walk law 102 of 102, old 56) and fates (407 / 8 / 31; 56 / 0 / 5);
   - pin families (1,100 / 1,093; 98 / 97).

   The census is consistent:
   - all 1,399 stored pins at 150 names equal the pins I read from words;
   - every census kind lies in exactly one relation under its pin, and every member is a census kind;
   - every kind at 150 names recorded as lasting is a kind at 650 births, and every one recorded as ended is not.

   The advisor's record claims that I checked are upheld:
   - 7,000,017's (24, 39, =) holds 7 relations of rank 6;
   - 7,000,312's (25, 37, =; 13, 14, 26) has 24 founders at 576 and 12 joins at 579;
   - 7,000,018's 8 newborn-made kinds join the 33-name class of (2, 10, ≠; 0, 25, 36), which holds 123 kinds;
   - 7,000,207's (22, 42, =) has classes [2, 1, 1] and (22, 122, =) and (22, 133, =) have [1, 1, 1].

2. **The rank is computed right, but it shows less than "nearly independent" (brief 1).**
   - The rank is that of the relations' class-indicator vectors under each pin, which is the rank of their parities modulo ties. My code reproduces it.
   - Two relations under one pin share at most one class, and three cannot sum to zero. So a dependency needs **four or more relations under one pin**.
   - Under law A, 976 of the 1,114 relations sit under pins holding at most three (638, 112 and 38 pins with 1, 2 and 3 relations). Only 26 pins hold four or more, with 138 relations between them. All 6 rank losses are there: rank 132 of 138.
   - Under the walk law no pin holds more than two relations, so 102 of 102 holds automatically.
   - Under the same 837 law-A pins there are 4,138 forced parities on triples of free classes, with or without a kind. The relations are 1,114 of them, and all 4,138 have rank 3,497. So forced parities in general are far from independent.
   - "Nearly independent" should be stated as: within the 26 pins where a dependency can occur, 132 of 138.

3. **The unit is sound, but it is a parity witnessed by a kind, not a parity (brief 1).**
   - Classes are exact ties, and ties never break, so "no relation at 150 names splits" is forced. A relation's parity is one fact modulo its classes.
   - But a relation exists only while some member is a kind. Under the 650 pins, 3,024 forced three-class parities hold no kind.
   - 31 law-A relations at 150 names "hold no kind at 650 births", but their parities still hold.
   - 17 new relations had parities forced before their first kind, 10 of them by the 150-name read.
   - The same fact on old names can appear under several pins (finding 6).
   - So "new relations" counts new kind-witnessed parities. The finding should say that once, where it defines the relation.

4. **Old/new, fates, founders and first forced births reproduce for every relation (brief 2).** For all 703 new and 446 law-A relations at 150 names (walk law: 46 and 61), my F, M, founder's first change, "begun at a newborn" and making write equal the study's.
   - F was confirmed on all 1,256 relations.
   - F = M on 686 of 703 new relations. F < M on 17, 10 of them with F at or before the 150-name read. F > M never occurs.
   - At 150 names, F < M on 18 relations. The finding does not report this.
   - F and M fall at a fresh birth on exactly 1 new relation (7,000,191) and 2 at 150 names (7,000,207), each with the newborn in the pin.
   - The arm has none.
   - **The founder rule is a scaffold that moves the newborn share.** Counting a relation as begun at a newborn when *any* member made at M began there gives 170 of 703 (24%) instead of 142 (20%). At 150 names it gives 133 of 446 instead of 119; under the walk law, 16 instead of 14.

5. **The newborn lemma is a theorem, and the check that "could fail" is forced by it (brief 3).**
   - *Derivation.* A fresh birth writes (p, q, n). Every allowed old state extends: n = ¬p when p = q, and n takes either value when p ≠ q. So the allowed states projected on old names do not change at all.
   - Under a pin of old names:
     - (i) no fact on old names appears, forced exclusive-ors included;
     - (ii) n is in a forced exclusive-or only if the pin forces p = q. Then n = ¬p, so n is tied to p and q, and every forced parity holding n holds p in its place one birth earlier.
   - So a relation's parity can be first forced at a fresh birth only when the newborn is one of its pin names. Every check in the instrument's list is a consequence:
     - "not in the kind" never happens;
     - a newborn in a class has both parents with it;
     - no (parent, newborn, ≠) kind exists;
     - "F at a newborn ⇒ newborn in the pin".

     These checks can fail only through a code error. The finding should call them derived and checked, not a test that could fail where it matters.
   - *Exact test.* At 146 (fresh birth, old pin) cases (law A 85 and walk law 57 sampled; 4 targeted at the newborn-made kinds' births), the certified span before and after agreed in all 146. The projection on old names was unchanged, and n was tied to p exactly in the 5 cases where the pin forced p = q, and in no fact otherwise.
   - *Consequence for the headline.* "702 of 703 by an old write" is forced except for relations whose younger pin name is born at F. Only 22 of the 703 new relations have a pin name born after the 150-name read, and only 1 relation was forced at that name's birth. The 702 is a theorem plus a count of 1; it is not an independent regularity.

6. **The three relations first forced at a newborn's birth move older parities onto a new pin (new finding; brief 3).**
   - At its birth a newborn n on (p, q) holds only (p, q, n). On old names:
     - a pin (v, n, =) reads as the stage with the knot (p, q, v) written;
     - when v is a parent, it reads as the old pin (p, q, ≠);
     - (p, n, ≠) adds nothing, so it carries no kind.

     That fact on old names does not change at the birth, so it was forced one birth earlier.
   - I read each case on old names (`refrepin.py`, `runs/repin.log`):
     - **7,000,191, (31, 232, =; 15, 18, 29), newborn 232 on (23, 31) at birth 603.** Under the old pin (23, 31, ≠) the parity of (15, 18, 29) was already forced at 602 with singleton classes and *no kind*. It was first forced at **birth 569, an old write** (knot (28, 34, 218)). The newborn gives an old kindless parity its first kind under a pin holding itself. This upholds the advisor's "filter" reading.
     - **7,000,207, (22, 122, =) and (22, 133, =) at births 337 and 367 (parents 5 and 35; 22 is not a parent).** These read on old names as the stage with the unwritten knot (5, 22, 35). The parity of (0, 6, 12) relative to 22 was first forced there at **birth 135, an old write**. Both are follower twins: (0, 6, 12, 22, 42) was a kind at 336, and (0, 6, 12, 22, 122) at 366.

     For both, the confirmation that it was not forced at the birth before passed.
   - So the stronger and correct statement is: **no new relation's parity, read on old names, was first forced at a fresh birth.** In the three newborn-pinned cases the newborn's birth gave an older parity a pin holding itself, and a kind.
   - That the old-name fact was first forced by an old write is measured (3 of 3), not forced: the first birth could in principle be the birth of p, q or v.

7. **"They join 8 new and 10 old relations" is wrong (brief 3).**
   - All 18 class cases are made exactly at the birth (a kind there, not one birth before). In each the newborn is in a class with both parents at that birth, and each is a follower twin and also a parent copy.
   - But they lie in **two relations**:
     - 8 kinds join one new relation, 7,000,018's (2, 10, ≠; 0, 25, 36), at births 526, 544 and 612;
     - 10 kinds join one old relation, 7,000,289's (31, 51, =; 6, 9, 23), at birth 592.
   - The 19th, 7,000,191's, has no twin and no parent copy, as the study says.

8. **The growth ratio and its interval (brief 4).** I reproduce 0.771, with a bootstrap of 0.672–0.883 over 4,000 resamples. A jackknife over histories gives 0.66–0.88. So the interval is a fair statement of the variation over histories of the *pooled* ratio. But the pooled ratio weights histories by their kinds, and it rises steadily as the heaviest histories are removed.

   | Removed (most new kinds) | Law A | Walk law |
   |---|---:|---:|
   | Top 1 | 0.80 | 0.92 |
   | Top 3 | 0.82 | 1.01 |
   | Top 5 | 0.84 | 1.03 |
   | Top 10 | 0.90 | 1.17 |

   - Per history the median ratio is 0.84 (quartiles 0.57–1.00). Under law A, 49 of 144 histories are at or above 1.
   - The gap below 1 is carried by a few histories with very large relations. 7,000,018's new relation holds 123 kinds; 7,000,251's old relation holds 132.
   - The finding should name this weighting and give the trimming sequence or a per-history summary, not only the top-3 trim.
   - Under the walk law, one history carries 29% of the net new kinds and three carry 49%. Its interval (jackknife 0.45–1.13) is honestly reported as including 1.

9. **"Most of the growth is new relations" holds, but not because of 0.77 (brief 6).**
   - A growth ratio of 0.77 says that kinds per relation rose 1.30-fold (2.82 to 3.66). It is not a share.
   - The shares are measured directly:
     - of law A's 2,920 new kinds, 1,670 (57%) found new relations, 455 (16%) join new relations and 795 (27%) join old ones;
     - so 73% of new kinds lie in new relations (walk law 141 of 180, 78%);
     - on a logarithmic scale, relations carry 0.78 of the growth.
   - "So about three quarters of the growth counted by sets is new relations, and the rest is classes growing" mixes these.
     - The 73% includes the classes growing inside new relations.
     - Only founders (57%) are new relations without any class growth.
   - The headline survives on the founders and joins tally, which should replace the reading of the ratio.

10. **The arm reproduces exactly (brief 5).** I checked all 27 unstalled histories, not only 3. Relations, kinds and class sizes agree at 55 / 45 / 13 from 110 / 107 / 30 kinds. The making births and writes agree, as do the begun-at-newborn counts (9 / 11 / 6). Every first forced birth and making birth is an old write.

11. **The prediction scoring is right (brief 6).**
    - The 33 cells are the frozen table without its forced cells and the stop-rule row. Exactly the three named cells missed:
      - law A joins of new relations, 15.6%;
      - walk-law pin families, 98/102 = 0.96;
      - law A parities forced before their first kind, 2.4%.
    - The arm's predictions are not scored. All held: 55 in 30–70, 45 in 15–45 (at its top), 13 in 6–18, and begun at a newborn 16%, 24% and 46%. They should be added.
    - The stop rule did not fire. Law A's "by relations" half was close, though: 69 of 142 (49%).

12. **"This narrows the newborn study" overclaims on beginnings (brief 6).**
    - By relations, the newborn share of beginnings is 20% of new relations and 27% at 150 names. By sets it was 22% and 29%, or 21% and 25% by first-change events.
    - So counting by relations *confirms* the newborn study's share; it does not narrow it. With any founder counted, the share is 24%.
    - "Begin a fact" is also loose. By the lemma, the newborn's birth contributes no part of any parity on old names. What it begins is a drop in the chosen founder set's words.
    - The real narrowing is the one in finding 6: newborns first force no parity on old names. The "one in 703" they "complete" is an older parity, first forced by an old write.

13. **The newborn study's published advisor reading is refuted, and the record needs a correction.**
    - The newborn finding says the 62 kinds made at birth 576 of 7,000,312 are, by the advisor's reading, one relation.
    - Read here, they lie in three relations under (25, 37, =): 26 kinds join the old (12, 13, 20), 24 found (13, 14, 26) and 12 found (13, 50, 62).
    - This study notes it only in the instrument. Since the claim left its session, it should be logged in `docs/CORRECTIONS.md` and reported on the Corrections line. I suggest Narrowing or Not a block, since the reading was marked unverified.

14. **Smaller points.**
    - The windows hold 57 and 33 relations under law A, not "about 20 to 60".
    - "Old writes then finished them" holds for 141 of the 142 newborn-begun new relations; 7,000,191's was made at its own first change.
    - **Wording.** I found no word from a two- or three-dimensional space for the program's objects. "From inside the pin" (title and "What this says") would read more exactly as "with the newborn as a pin name", which the finding uses elsewhere. "Classes filling up" is acceptable.

## Fixes required

1. **The title and the "An old write first forces…" section.** State that no new relation's parity, read on old names, was first forced at a fresh birth. The three newborn-pinned relations (1 new, 2 at 150 names) move older parities onto a pin holding the newborn: those parities were first forced by old writes at 569 and 135. Present "702 of 703" and the "in the pin" check as consequences of the lemma, with the count of relations whose younger pin name was born after the 150-name read (22 of 703).
2. **Replace "They join 8 new and 10 old relations"** with "8 join one new relation (7,000,018's (2, 10, ≠)) and 10 join one old relation (7,000,289's (31, 51, =))".
3. **Replace the reading of 0.77 as "three quarters"** with the tally of founders and joins (57% / 16% / 27%; 73% of new kinds in new relations) and the 1.30-fold rise in kinds per relation. Name the pooled weighting and give the trimming sequence (0.80, 0.82, 0.84, 0.90) or the per-history median (0.84).
4. **Reword "nearly independent"**: a dependency needs four relations under one pin; 26 pins hold four or more (138 relations), and there the rank is 132.
5. **Drop "narrows the newborn study … begin a fifth of new facts".** Say instead that the beginning share is unchanged by relations (20% and 27% against 22% and 29% by sets), with the founder rule's 20–24%. Say the narrowing is that newborns first force no parity on old names.
6. **Say once that a relation is a parity witnessed by a kind.** Under the same pins, 3,024 forced three-class parities hold no kind, and 31 relations at 150 lost their kinds while keeping their parities.
7. **Score the arm's predictions; correct the window sizes; note the 18 relations at 150 names with F < M.**
8. **Log the newborn study's one-relation reading of the 62 kinds as a correction.**
9. **Record the founder rule as a scaffold, tested here**: 142 against 170.

## What I could not check

- **The census itself.** Its completeness (every kind at 150 names and at 650 births) is taken from the rate and newborn studies, which were refereed there. I checked only its consistency with the relations, the pins from words, and the lasting or ended status.
- **The windows by relation.** I did not recompute them; they are description only.
- **The newborn study's first-change trajectories for non-founder kinds.** I recomputed first changes only for the founders at the making birth (1,670 + 856 law A).
- **Copy classes.** Checked only for the 21 newborn-made kinds and relations named here.
- **Whether a moved parity's first forcing on old names is always an old write.** This is not forced by the lemma: it could be the birth of p, q or v. It held on 3 of 3.
- **The bootstrap's coverage under this concentration.** I judged it only by jackknife and trimming, not by simulation.

Readers: `refrel.py`, `refcmp.py`, `refforced.py`, `refforced_all.py`, `reflemma.py`, `refnewborn.py`, `refrepin.py`, `refarm.py`, `tally.py`. Results are in `runs/`: `tally.json`, `full_*.json`, `forced_all_*.json`, `arm_*.json`, `lemma_*.json`, `newborn_A_*.json` and `repin.log`. Every run was single-core under `prlimit --as=8589934592` and finished in under 20 minutes; at most three ran at once. Nothing was committed, and no file outside `referee-R1/` was edited.
