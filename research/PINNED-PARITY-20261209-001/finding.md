# Under one pinned pair, 56 three-name parities are held by the whole set only: the five-name parity-check kind, counted exactly

**On all 16 histories, some pinned pair of the first hundred names forces a parity wider than single names and tied pairs: 2,610 of the 158,400 pins (1.6% under the uniform weighting over pins of names 0 to 99).** Most of these are made of smaller facts, but not all.
- **The exceptions.** 56 pinned parities, on 45 pins, are held by the whole set only: "a = b (or a ≠ b) forces x ⊕ y ⊕ z" with every four-name part free.
  - They are 219 distinct five-name sets, since a tied class lets several names stand for one.
  - 52 are under law A, on 7 of its 8 histories; 4 are under the walk law, on 3 of its 8.
- **Their kind.** All 219 read as the five-name form of the parity-check kind (affine missed words; groups 1, 1, 1, 2; check weight 4). The kinds study met that form once by sampling (open 94 seed 11); here it is counted exactly in one window at one read. Its other three checks are a six-name form (groups 1, 1, 2, 2), which a single pin cannot show.
- **None was made by one write.** Each was assembled over 2 to 4 births, 5 to 463 births apart. The completing knot holds a name of the set in 70 of the 219.

All of this is computed with no reader, refereed (confirmed with fixes). The referee recomputed the forced space under all 158,400 pins with its own code, matched every pin, and enumerated every choice of names. [Instrument](instrument.md) · [Deviation](deviation.md) · [Analysis](analysis.json) · [Census](pinned.py) · [Referee](referee-R1/report.md)

**The census at name 200, every pair of names 0 to 99, pinned equal and unequal.** V, W, the extra dimension and the least width are exact for every pin read. The set counts are of *graded* sets: the least name of each tied class, at most four parities per pin (151 least-width parities were left ungraded).

| | Law A | Walk law |
|---|---:|---:|
| Histories with a positive pin | 8 of 8 | 8 of 8 |
| Positive pins (of 79,200) | 1,738 | 872 |
| Under a = b / under a ≠ b | 980 / 758 | 516 / 356 |
| Extra dimension 1 / 2 / 3 or more | 1,147 / 287 / 304 | 776 / 79 / 17 |
| Least width 3 / 4 / 5 or more | 788 / 775 / 175 | 491 / 338 / 43 |
| Graded sets | 2,294 | 900 |
| Implied by their parts | 1,963 | 853 |
| Not implied by their parts | 331 | 47 |
| Every part free (graded) | 29 | 4 |
| Pinned parities held by the whole only (every choice enumerated) | 52 (212 sets) | 4 (7 sets) |

- **A width-w parity under a pin is a fact on w + 2 names.** Least widths run from 3 to 10 under law A and 3 to 8 under the walk law. The largest extra dimension on one pin is 16.
- **Implied by its parts, by size.**
  - On six or more names nearly every graded set is implied by its parts: 1,637 of 1,655.
  - On five names, 360 of 1,539 graded sets (23%) are not. Over every choice of names for the width-3 parities, 2,374 of 4,580 (52%) are not.
  - A set "implied by its parts" misses exactly the words its parts already miss, as in the advisor's control stage, where a one-of-three count under the pin comes from one-pair parts.
- **The held-by-the-whole sets.** Each misses 8 words on five names: the pinned pair's sign together with the wrong parity on the other three. Every four-name and three-name part has all its words.
  - Law A seed 0: (2, 8, 9, 12, 59), pinned 2 = 59, its pairs falling at births 133, 133, 133 and 278.
  - Law A seed 0: (5, 7, 12, 17, 70), pinned 5 ≠ 12, at births 211, 246, 366 and 405.
- **By history** (the 56 pinned parities):
  - Law A: seed 0 13, seed 2 10, seed 6 8, seed 8 8, seed 15 5, seed 10 4, seed 16 4, seed 9 0.
  - Walk law: seed 7 2, seed 1 1, seed 9 1, the rest 0.

**Checks.**
- **Brute force.** On 1,523 pins of random small stages, the forced space equals the one computed from every state ([control](control_bruteforce.py), rerun at the close for the record).
- **Forced names.** Under a = b they were exactly a, b and the thirds of the knots on (a, b); under a ≠ b, a and b only. There were 0 mismatches over 158,400 pins.
- **Negative control.** On all 2,610 positive pins, dropping the knots that hold no forced name leaves no wider parity.
- **Positive control.** The advisor's eight-knot stage reads extra 1, width 3, implied by its parts.
- **A latent defect.** The script's grouping of tied names (`analyse()`) reduces on the leading bit against a basis not kept fully reduced, so it can split tied names. The referee showed it never acted here, since no least width of 2 appears and its own canonical recomputation matches every pin. It must be fixed before the script is reused.

**The advisor's frozen predictions.**

| Prediction | Credence | Outcome |
|---|---:|---|
| Control faithful and every write legal; reads e = 1, width 3 | 0.85; 0.95 | hold (before the freeze) |
| Some pin with e > 0 on at least 1 / at least 8 of 16 histories | 0.80 / 0.50 | holds (16 of 16) |
| If any, the least width found is 3 | 0.85 | holds |
| Some pin whose least width is exactly 4 | 0.25 | holds (1,113) |
| Every least-width set is implied by its parts | 0.93 | fails (378 graded sets are not) |
| A set of width 3 or more with every part free | 0.04 | holds (56 parities, 219 sets) |
| Largest e on any pin is at most 3 | 0.65 | fails (16) |
| More positive pins under a = b than under a ≠ b | 0.65 | holds (1,496 against 1,114) |
| All assertions hold | 0.95 | holds |

**Not shown.**
- **Name 600.** This was cut for time, recorded before the last four jobs finished.
- **Pins outside names 0 to 99.**
- **The least set of knots each fact needs.** The referee traced only when each missed pair first falls.

**Cost.** 16 jobs at name 200, each 3,200 to 7,800 seconds, run in parallel: about 24 core-hours, two hours and ten minutes of wall time. The timing run had suggested 7 minutes a job, because positive pins, each graded and controlled, were far commoner than in its sample.
