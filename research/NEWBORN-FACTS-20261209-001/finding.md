# Counted by five-name sets, newborns begin about a fifth to a quarter of the kind's beginnings, with no change resolved as histories grow; a write that makes a kind while holding one of its names copies a kind already there, newborn or not

**A newborn names what its parents already carried, nothing more.** A fresh birth (p, q, n) removes, on a set O + {n}, exactly the words (o, c) at which o forces p = c and q = c. So the newborn's missed words are the common part of the facts on O + {p} and O + {q}, with n in the parent's place and its value flipped, and no word on old names changes. That held on every set read at a newborn's birth: 1,131 under law A and 93 under the walk law (and on the referee's own 432 sets at 72 sampled births).

What this does for the five-name kind, on the rate sample's holding histories (146 law A, 41 walk law), from 150 names to 650 births:
- **Newborns begin about a fifth to a quarter of the kind's beginnings, with no change resolved.**
  - Under law A, 165 of the 661 first-change events at the 150-name read were a newborn's birth (25%; walk law 22 of 75). Among the kinds new by 650 births it was 269 of 1,279 (21%; walk law 23 of 99).
  - By kinds, the share is 28.7% at 150 names (bootstrap interval over histories 22.4–35.0%) and 21.9% among new kinds (17.8–26.0%).
  - Counting only beginnings that finish within 130 births, it is 26% (17–37%) between the 100- and 150-name reads and 25% (16–37%) after.
  - The per-write rates of both routes may fall: the later window's rate over the earlier is 0.76 (0.40–1.41) for newborns and 0.81 (0.52–1.24) for old writes. The intervals include no change.
  - Old writes begin the rest.
  - **These count five-name sets, not relations** (the stand-in advisor's reading, checked on one group). Many sets are one forced parity under one pinned pair, seen through classes of names tied under that pin. The 62 kinds made at birth 576 of 7,000,312 all hold the pin's names 25 and 37. The advisor read them as one relation; they are three (**correction, 2026-12-09, Narrowing**: under the pin (25, 37, =), 26 join the old relation (12, 13, 20), 24 found (13, 14, 26) and 12 found (13, 50, 62); [relation study](../RELATION-ROUTES-20261209-001/finding.md)). Its 8 sets begun at a newborn are newborns joining a class of names in a relation that an old write began. By relation, the newborn share has not been read.
- **A newborn's birth begins a weaker fact, and later writes finish it.** Under law A the birth left 30 words on 239 of 361 kinds, 28 on 67 and 26 on 48. Only 7 were made by the birth alone. Of the rest, 74% had a later write that changed the set and held the newborn.
- **A kind made in one write by a write holding one of its names is a copy of a kind already there, whatever the route** (the referee's test, 17 histories, both laws).
  - **Newborn births:** 8 made kinds in one write, 26 kinds in all, and 7 of the 8 births (25 kinds) were copies: the same set with the newborn replaced by another present name was already a kind. Three births made 23 of the 26 kinds.
  - **Old writes:** 14 made kinds in one write, 46 kinds in all, and 7 of the 14 were copies.
  - **What predicts a copy is how many of the kind's names the write holds.** All 13 writes holding exactly one name gave copies (7 births, 6 old writes). Of the 9 holding two, one did.
  - **The one first naming by a newborn** (7,000,191) holds two names of its kind. It is cut from a parent's set that had a constrained part.
  - So "alone a newborn copies" is true, but it is not a difference between the routes. Old writes made kinds in one write more often (14 writes against 8).
- **Twins come at the rate the law offers newborns: forced, and observed once.**
  - **Forced.** Given a standing offer whose kind still holds, each newborn on its pair makes a twin. Newborns arrive on a pair at its compensator (below).
  - **Observed once.** On the offers open at the 150-name read, one newborn came against 0.88 expected: 209 on (6, 32) at birth 592 of 7,000,289. That birth made ten one-write twin kinds, five of them from offers open at 150 names and five from kinds formed after.
  - **A check of the law's arithmetic, not of twins.** Later newborns landed on the paying pairs 62 times against 58.2 expected (walk law 12 against 12.1). Their sets with the kind's old names were kinds at birth 1 time in 120.
- **Standing offers grow with the kinds.**
  - At 150 names, the 9 open offer pairs hold 16, 16, 12, 10, 3, 2, 1, 1 and 1 kinds.
  - At 650 births there are 41 open pairs, 14 of them on one history (7,000,018).
  - Per admitted pair they rose 2.7-fold, or 1.8-fold without that history (interval over histories 1.2–8.3). Per kind they rose 1.4-fold, or 0.96-fold without it.
  - Twins were 18 of 2,920 new law-A kinds.

**The almost-sure statement** (derived from the gate's code and both growers; checked by the advisor and the referee). Both laws draw a uniform held pair and, with chance 1/10, a fresh third. The gate refuses a newborn on (p, q) exactly when p and q are followers of one held pair, and that refusal is permanent; the referee confirmed it on 23,433 pairs.

So on a history that never stalls, every held pair almost surely either becomes such a co-follower pair or receives infinitely many newborns. The chances form a harmonic series, and Lévy's extension of the Borel–Cantelli lemma applies. The expected count, the compensator, is the sum of 1/A over the fresh births while the pair is admitted, where A is the number of admitted pairs. It grows only like the logarithm of the births: about 0.10 per admitted pair from 150 names to 650 births under law A, and 0.17 under the walk law. The walk law gives the same statement with its own A.

An implied knot is a set the stage constrains as a whole with every part free. All counts are under the rate sample's weighting: these growers at 9/10 from the single knot, on the histories holding the kind at 150 names. Computed, refereed (confirmed with fixes): the referee's own readers reproduced the gate, the lemma, the census at both reads on 7 histories, the first changes and routes of 369 kinds, the standing offers, the compensators on all 187 histories, and the arm's tallies, with no disagreement. [Instrument](instrument.md) · [Analysis](analysis.json) · [Post-run checks](post_checks.json) · [Reader](newborns.py) · [Referee](referee-R1/report.md)

## Part 1: kinds at 150 names begun by a newborn

| | Law A | Walk law |
|---|---:|---:|
| Kinds (histories) | 1,259 (146) | 140 (41) |
| Begun at a newborn's birth | 361 (29%) | 38 (27%) |
| Their newborns / paying pairs | 165 / 162 | 22 / 22 |
| Birth knot holds a parent that is in the kind | 155 (43%) | 30 (79%) |
| Before the birth, O + {p, q}: an implied knot with neither parent in the kind (forced 0) | 0 of 206 | 0 of 8 |
| The same with one parent in the kind | 74 of 155 | 13 of 30 |
| A parent's set O + {p} or O + {q} already a kind | 46 sets | 0 |
| After the birth: 30 / 28 / 26 words / the kind | 239 / 67 / 48 / 7 | 32 / 4 / 2 / 0 |
| Made by the birth alone: follower twins / also parent copies / first namings | 7 / 5 / 0 (3 births) | 0 |
| Weak twins (an earlier newborn on the pair named the same relation on O) | 36 | 1 |
| A later write changing the set held the newborn | 263 of 354 | 25 of 38 |
| Still equal to f(O, p, q) at 150 names / 650 births (a standing offer at its newborn) | 22 / 21 | 0 / 0 |
| Still kinds at 650 births | 334 | 34 |
| Later newborns on the paying pairs / compensator | 62 / 58.2 | 12 / 12.1 |
| Those newborns' sets O + {n'}: a kind at birth / at 650 births | 1 / 6 of 120 | 0 / 0 of 20 |

## Part 2: standing offers

| | Law A | Walk law |
|---|---:|---:|
| (kind, name, pair) triples examined at 150 names; pair refused newborns | 122,887; 11.3% | 15,031; 13.1% |
| Held pairs admitting a newborn: at 150 names / 650 births | 92.1% / 95.0% | 85.6% / 89.2% |
| Offers at 150 names: all / refused by the gate / open (kinds; distinct pairs) | 91 / 29 / 62 (61; 9) | 28 / 28 / 0 |
| Compensator on the open pairs to 650 births / newborns that came | 0.88 / 1 | 0 / 0 |
| Twin kinds made from those offers (each a kind at birth and at 650 births) | 5 | 0 |
| Offers at 650 births: all / refused / open (kinds; distinct pairs) | 399 / 144 / 255 (244; 41) | 63 / 28 / 35 (35; 1) |
| Open offer pairs per admitted pair: 150 names / 650 births | 9.3 × 10⁻⁵ / 2.5 × 10⁻⁴ | 0 / 2.7 × 10⁻⁵ |
| Compensator per admitted pair: 100 to 150 names / 150 names to 650 births | 0.095 / 0.105 | 0.133 / 0.175 |

The gate's refusal lemma (a refused pair's followers lie inside every pair it shares as followers) held on every history at 650 births, and on the referee's 363,542 pair-stage checks. No refused pair had more than one follower.

## Part 3: the kinds new by 650 births

| | Law A | Walk law |
|---|---:|---:|
| Kinds at 150 names / at 650 births | 1,259 / 4,078 | 140 / 297 |
| Kinds at 150 names ended by 650 births (confirmed by direct reads) | 101 | 23 |
| Missed by the 150-name read | 0 | 0 |
| New kinds (per history) | 2,920 (20.0) | 180 (4.4) |
| Begun before the 150-name read | 2,312 (79%) | 137 (76%) |
| (a1) newborn, one write, follower twin | 18 | 0 |
| (a2) newborn, one write, parent copy only | 0 | 0 |
| (b) newborn, one write, first naming | 1 | 0 |
| (c1) begun at a newborn, weak twin of an earlier one | 57 | 4 |
| (c2) begun at a newborn, other | 564 | 31 |
| (d) begun by an old write | 2,280 | 145 |
| Begun at a newborn, all routes | 640 (21.9%) | 35 (19.4%) |
| Begun at a newborn, by first-change events | 269 of 1,279 (21.0%) | 23 of 99 (23%) |
| The same for the kinds at 150 names | 165 of 661 (25.0%) | 22 of 75 (29%) |

**Kinds come in groups made by one write.** Under law A, 335 new kinds were made alone and the rest in groups. The largest groups were 62 kinds at birth 576 of history 7,000,312, and 60 at birth 597 of 7,000,018 and at birth 549 of 7,000,268. Each was an old write, and each group's kinds share two or three names. The walk law's largest group was 34.

**The window comparison** (first-change events of kinds made within a common horizon, counting a group once; intervals by the referee's bootstrap over histories):

| Law A | W1: 100 to 150 names | W2: 150 names to 650 births less the horizon |
|---|---|---|
| Horizon 130 births: events at a newborn / by an old write | 29 / 82 (26%, 17–37%) | 19 / 56 (25%, 16–37%) |
| per fresh birth / per old write | 0.0040 / 0.0066 | 0.0030 / 0.0054 |
| Horizon 100 births: events at a newborn / by an old write | 25 / 62 (29%) | 19 / 44 (30%) |
| per fresh birth / per old write | 0.0034 / 0.0050 | 0.0024 / 0.0033 |

Only 57 and 43 of the 146 histories contribute an event. A kind made by the 150-name read is seen even if it ends by 650 births, while a later kind is seen only if it lasts; that lowers W2 by a few percent on both routes (the referee). The walk law's windows hold 2 to 17 events each, too few to read.

**Does the kind need its first change?** With the first-change write deleted, the kind stays a kind on:
- kinds at 150 names: 39 of 361 begun at a newborn (11%) and 242 of 898 begun by an old write (27%);
- new kinds: 114 of 640 (18%) and 647 of 2,280 (28%).

The newborn side is partly forced. When no later write holds the newborn (91 kinds at 150 names, 158 new), deleting the birth removes the newborn's only write on the set. So the contrast is not a measured difference in how much each route causes. What it does show is that about a quarter of the kinds begun by an old write do not need that write: another write makes the same constraint.

## Part 4: the scaffold arm

Histories from seeds 7,100,000 to 7,100,015, not selected for holding the kind, grown to 650 births:

| | Law A at 8/10 | Law A at 9/10 | Walk law at 9/10 |
|---|---:|---:|---:|
| Histories (stalled, each after 3 births) | 16 (3) | 16 (9) | 16 (9) |
| Holding the kind at 650 births | 12 | 6 | 5 |
| Kinds | 110 | 107 | 30 |
| Begun at a newborn | 17 (15.5%) | 18 (16.8%) | 12 (40%) |
| Made in one write | 0 | 0 | 0 |
| Begun at a newborn, a later change holding it | 14 | 13 | 8 |

The arm's kinds are concentrated: 63 of law A at 9/10's 107 kinds sit on one history, and 18 of the walk law's 30. The difference in the newborn share between the two chances is not resolved (−6 to +15 points). Nor is its difference from the holding sample's share at 650 births (974 of 4,078, 24%). By first-change events the arm's newborn share is 13 of 75 (17%) at 8/10 and 15 of 67 (22%) at 9/10, against the holding sample's 25% at 150 names and 21% after. So the gap by kinds is consistent with groups of kinds rather than with the selection (the advisor's reading). What survives the change of chance and the removal of the selection is that old writes begin most kinds (84%, 83% and 60%).

## The frozen predictions

The advisor's (Opus 5.5 standing in for Fable 5.2), 26 rows. 18 held in full:
- Part 1's forced rows; one-write kinds 7 and 0;
- newborn kinds still kinds at 650 (334);
- later newborns over compensator (1.07);
- admitted shares, both laws, both stages;
- the compensators (0.105, 0.175);
- distinct open pairs (9) and their compensator (0.88);
- realized newborns within the Poisson band (a band that admits 0 to 3, so it carried little risk);
- twins (5, none);
- endings (101, 23);
- misses of the 150 read (0);
- begun before 150 names (79%);
- the newborn share of new kinds below 28% and in 7–25% (21.9%);
- the events share below its base (21.0% against 25.0%);
- the walk law's share (19.4%);
- one-write new kinds (19, none);
- route (c): a later write changing the set holds the newborn (75%).

Four held in part:
- stored on parents (22 at 150 names, against 7–15; 21 at 650 births held);
- the words after the birth (30 words 66% held; 28 words 18.6%, against 20–45%);
- kinds with an open offer (law A 61, against 7–30; the walk law's 0 held);
- new kinds per history (law A 20.0, at the range's upper end; walk law 4.4, against 0.3–4).

Four missed:
- a parent in the kind (43% and 79%, against 8–35% and 5–45%);
- O + {q} an implied knot with a parent in the kind (48% and 43%, against at least 50%);
- a later write changing the set holding the newborn (74%, against at least 80%);
- refused triples (11.3% and 13.1%, against 12–35% and at most 12%).

The thread's own, for the parts added after the advisor's check (3 of 6 held):
- Held: at least 5 of the 7 one-write kinds copies or twins (all 7); the arm's share within 10 points between chances (held, though the interval is wide); old writes begin at least 60% in every arm (84%, 83%, and exactly 60%).
- Missed: open offer pairs per admitted pair fell (they rose); newborn-begun events fell per fresh birth while old-write events did not (both point estimates fell, neither resolved); deleting the first-change write breaks over nine in ten kinds on both routes (11% and 27% survive).

## What this says

- **Counted by five-name sets, newborns begin a fifth to a quarter of the kind's beginnings, and they are not what keeps producing the kind.** Old writes begin the other three quarters, and later writes finish nearly all of the kinds a newborn begins. Whether the newborn share changes as histories grow is not resolved at this size, and by relation (a pinned pair with its classes of tied names) it has not been read.
- **A newborn adds one thing: it names its parents' common fact on a new name.** Alone it makes a kind only by copying one already there, as any write holding a single name of a kind does.
- **The kind keeps being produced, counted by sets.** Kinds rose from 1,259 to 4,078 between 150 names and 650 births on these histories, often many at once by one old write. Groups of sets made by one write may be one relation seen through tied names.
- **Twins add little.** Standing offers grow with the kinds, and a twin comes only at the logarithmic rate the law offers newborns. Twins were 0.6% of new kinds to 650 births.

**Nonclaims.** All counts are of five-name sets, under the rate sample's weighting (holding histories; these growers at 9/10). The arm is small, and its histories still exclude stalls. A kind made and ended between the reads is not seen. "Begun" means the first change, which a quarter of old-write kinds do not need. 650 births is about half an e-fold past the 150-name read, so the counts are consistent with a slow decline and with none (the advisor's warning, and the referee's intervals).

**Scaffolds:**
- **The rate sample's growers, reads and selection** (A347 and the earlier studies' entries). Tested by the arm (another chance, no selection): the old-write majority and the copying of one-write kinds survive; the share's level is not resolved.
- **650 births as the end, and the window comparison's horizons.** Under both horizons (130 and 100) no change in the share is resolved.
- **The first change as the route.** Tested by deleting it: the newborn route's "needed" share is partly forced; a quarter of old-write kinds do not need their first write.
- **Standing offers anchored at a follower of a current kind.** Not tested under another anchoring. Offers that outlive their kind still make kinds (f can outlive S); those are counted only through Part 3's route classes.
