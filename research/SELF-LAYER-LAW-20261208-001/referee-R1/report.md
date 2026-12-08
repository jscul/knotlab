# Referee report R1: SELF-LAYER-LAW-20261208-001

*Saved by the study's thread from the referee's final message (a background Claude Opus subagent at extra-high effort;
the harness refused its own write of this file), unchanged in substance. Its code (`rlib.py` and the `check_*.py`
scripts) and outputs are in this folder; `rlib.py` imports nothing from the study. The study's code ran only as a black
box in four places: `grow_walk.grow`, the archived gate (`growth.Held`, `bad_fan`, `ModelBank.check`),
`same_payer_replay.sources()` and the stored census and ladder outputs. Every run was capped at 8 GB and four threads.*

## Verdict: confirmed with fixes

No step of the proof fails; each cited earlier result applies as cited; every computed claim reproduced exactly with the
referee's own code. The fixes concern wording and one misused number: 10^(−725), the proof's lower bound a_H, was given as
"the chance per attempt"; a lower bound cannot show the chance is small. An upper bound: a protected depth-two attempt
succeeds with chance at most 10^(−85.7) on any exterior. Beyond the brief, attachability was computed at depth five and
four paid obligations on a walk-law exterior that grows between the pattern's writes; all held.

## 1. The proof

- **Lemma 1: correct.** On 233 stages (prefixes to 14 names of the stored histories) at s = 1/2, 1/7, 9/10, the end law
  from a linear solve over fractions equals deg(x)/(2P) at every name (699 checks).
- **Lemma 2: correct** (draw of t, touch through pair and third, refused draws, frozen quantities, divergent hazard). The
  launch bound checked on the stored histories: the first later write touching a fresh name y is a fresh name on one of y's
  pairs with share 0.155 at 9/10 (1,250 of 8,067; bound 0.069) and 0.636 at 1/2 (5,089 of 8,001; bound 0.4).
- **Section 3: correct.** The fresh-third gate re-derived (a lost word needs two knots (u,v,p), (u,v,q), the fan
  `bad_fan` tests). RANDOM-UPPER-JOIN-001P's connectivity lemma applies (faithful, connected through shared pairs,
  n > 4); checked on 43,559 prefixes with at least five names of all 56 stored histories (available fresh payers connect
  all names), and by brute force on the 470 prefixes with at most 12 names. Below five names the four triples on 0–3 are
  the only stall.
- **Launch: correct.** The offer cannot be refused (a fan would need a second knot on y); z's only knot is (a,y,z).
- **Section 4: correct.** The two-name lemma re-derived; it applies (exterior faithful by restriction, each written triple
  on one side, incidence at the launch and persisting, (ii) on the pattern side). Two small gaps in wording: (a) a pattern
  prefix holding only one of y and z is covered by one-name gluing, not said; (b) in (iii) "a pair held at its turn" must
  include the entrance pair (y,z), which the first write pays and only the exterior holds.
- **Constants: correct.** With |H| = 64, N = 54, L = 4: a_H = 10^(−724.5), matching the advisor's figure.
- **Section 5: correct.**
- **Section 6: correct, computed at depth five too.** `check_depth5.py` rebuilds depth5.json (8 constituents): 446 lower
  knots (56m − 2), 94 upper births (12m − 2, 63 fresh), all 540 prefixes faithful; (ii) holds; every write pays a held
  pair; routes {1: 72, 3: 8, 4: 16, 6: 6, 8: 1}, longest 8, as steps.md predicted.
- **Paid obligations on a walk-law exterior: the citation applies** (ALMOST-SURE's transfer "pointwise for any finite
  exterior with the stated incidences"; RANDOM-UPPER-JOIN's growing exterior). The directed-route check uses the classes
  and cannot be read on a walk-law exterior, but it is not among the theorem's obligations. Computed (`check_paid.py`), on
  the control exterior with the depth-three pattern, once as planted and once with one walk-law exterior write between
  each pair of pattern writes (132 exterior writes, 291 names, 567 knots): before the last write all 4,096 words on the
  twelve axes have a state; after it exactly 001011010110 and its complement are missing; omitting any of the eight causes
  or either parent closing (upper births 10 and 20) returns the word. All held. Sibling, four-to-three, fixed-original and
  matched controls not computed.
- **One small error.** Under "How soon" the expected count is P(E)·a_H(n − 4), or a_H(n − 4) given E (P(E) = 689/1175 at
  9/10).

## 2. The gate claim: holds

Archived gate against brute-force faithfulness, every held pair with every present third and the fresh name: every stage
the law can reach with at most 6 names (1,244 stages, 29,877 offers) and 7 names (45,974 stages, 1,812,906 offers); own
sampler's histories to 11 names (1,101 stages, 55,738 offers) and 12 names (4,455 stages, 292,955 offers); prefixes to 11
names of the 56 stored histories (557 stages, 26,602 offers): 0 disagreements. At large size the same gate against a
SAT-cover check on every planted write (3 × 132 at depth three, 540 at depth five) and 23 random offers: agreed.

## 3. The stall chance: confirmed

Own enumeration: 486/1175 and 2/69, and the advisor's closed form exactly at five more points (1/3,1/5: 45/5332;
7/8,2/3: 392/1147; 3/5,9/10: 495/8878; 1/10,1/10: 10/20881; 99/100,1/7: 3003/3320); the only stalled stage is the four
triples on 0–3. Counts: own sampler 8,291 of 20,000 at 9/10 (expected 8,272.3) and 565 at 1/2 (579.7); study's grower
seeds 0–9,999: 4,168 (4,136.2); by thousands 417, 405, 431, 435, 434, 410, 400, 429, 417, 390 (413.6, sd 15.6); seeds
500–999 gave 178 against 207, offsetting 0–499's excess. A fluctuation, not a fault.

## 4. The planted control: reproduced

Rebuilt with own code (module 0 in rooted order under its map, separators 54 and 55, module 1, 22 upper births); the 110
lower knots equal the archived lower. All 132 prefixes faithful; (ii) holds; every write pays a held pair counting the
entrance pair; 107 fresh; 25 old with routes {1: 18, 3: 2, 4: 4, 6: 1}. Planted on the study's exterior (seed 1, 9/10, 300
births, launch y = 127 on (11,104), z = 128): every write admitted (own check and archived gate), longest route 6, no
incidence pair. Same on two other exteriors (1/2 seed 3 at 400 births; 9/10 seed 24 at 700 births). Depth five: all 540
writes admitted on the study's exterior, longest route 8.

## 5. The step count: confirmed

69 joins, 53 distinct histories; every table entry agrees (three writes as written 2:1, 3:26, 4:21, 5:5; bound over
orders 1:1, 2:6, 3:32, 4:13, 5:1; with ancestry 3:18, 4:27, 5:8); other old writes mode 3 up to 8 (5,352); depth three's
closing write needs 6. Reading note: counting also old writes after the write whose pair they share moves one join from 3
to 4; counts within four and five unchanged.

## 6. The run: confirmed

The grower reproduces four stored histories knot for knot (seeds 3, 12 at 1/2; 9 at 9/10; 20, a stall). All 32 tapes
rebuilt identically. Every field of cells.json agrees (3,527 and 629 depth-one credits; rows 32 and 1; first failing rungs
as reported on both ladders; 0 passing). The full-panel rung re-derived with own SAT code on every row. Predictions: W1, W2
hold; W3 holds on the rerun ladder the contract names (31/32), 27/32 on the frozen ladder; W4 holds (6).

## 7. Overclaims and words

1. "The chance per attempt is astronomically small (about 10^(−725))" (finding, decision #3(b), contract's reasoning):
   10^(−725) is a lower bound. Upper bound (`check_race_numbers.py`): each fresh pattern write competes with the F other
   fresh offers on held pairs touching D, admitted throughout the race and of equal mass, so it wins with chance at most
   1/(1+F); the product is at most 10^(−85.7) for depth two and 10^(−208.5) for depth three on any exterior. On the
   control exterior exact masses bound depth two between 10^(−209.2) and 10^(−115.8), depth three between 10^(−473.1)
   and 10^(−280.5). With about 400 launches a history the run could not see this pattern; the zero says nothing about
   joins of other ancestry.
2. Missing "almost surely" and E: the G18 entry, its checkpoint row, A477's "Rests on it", finding.md's title.
3. "Every finite pattern that can be attached at two fresh names" reads wider than Theorem 2: say "every attachable
   pattern".
4. The stall excess "left unexplained": it disappears on more seeds (4,168 of 10,000 against 4,136).
5. "Computed to depth three, by hand beyond" can read "computed to depth five (referee)".
6. decision.md G18 row: the law-A comparison is an unchecked hand argument in a verdict cell.
7. Words: unqualified "distance" (finding line 21, steps.md line 24): write "any number of steps", "at the same numbers
   of steps"; "near third" has no native definition: "a third within r steps". "Exterior" is borderline with precedent; no
   words from a space of two or three dimensions for the program's objects.

## Fixes

1. Call 10^(−725) the proof's lower bound a_H; support "far too small" with the upper bound (at most 10^(−85.7) for a
   protected depth-two attempt on any exterior).
2. Proof "How soon": P(E)·a_H(n − 4).
3. Theorem 2 (iii): "a pair held at its turn in H, or the entrance pair (y, z)"; section 4: one-name gluing.
4. "Almost surely, once the fifth name is born" in finding's title, the G18 entry and row, A477's "Rests on it".
5. "Every attachable pattern"; mark the law-A comparison as unchecked.
6. Replace unqualified "distance" and "near third".
7. Stall count: the larger count.
8. Optionally cite this report for depth five and for the four obligations on a growing exterior.

## Not checked

The remaining paid obligations on a walk-law exterior (sibling, four-to-three, fixed-original, matched, signs, payer
retention); the reader, the ladder after the full panel, the recheck and the guard (stored outputs used); the advisor's
fan counterexample and the law-A hand argument; the study's own 20,000-draw check and seeds from 10^6; the closed form for
all (b, s); literature and novelty.
