# The write that makes a new relation is the last of up to four single-pair removals; writes that remove a set's losing words hold its names about four times as often as the writes beside them, but no name-level pattern covers most of them

**What the study reads.** A founding member of a new relation (a kind made at the relation's making birth) holds exactly the kind's 24 words from then on. Every word it lost before was one of its 8 losing words under its pin, removed in whole complementary pairs by the strengthening study's single-write mechanism (checked by the referee on every founding member). The study reads those removals.
- **The making write and the first-forcing write.** The last removal is the write that makes the relation's first kind. On 686 of law A's 703 new relations (45 of the walk law's 46), that is also the write that first forces the relation's parity.
- **The other 17 (and 1).** There the parity was already forced on another triple of the relation's names, from 1 to 324 births earlier. The making write carries the older parity onto a new class member; on 14 of the 25 founding members involved, the first-forcing write removed no word of the set at all (the referee).

**Up to four single-pair removals.** For 1,157 founding members of law A's 703 new relations (at most 3 a relation, seeded):
- removers per set: 4 for 781 (68%), 3 for 283, 2 for 79, 1 for 14;
- the last remover took one losing pair on 88% and the whole parity on 1.2%.

Uncapped (all 1,670 founding members, the referee):
- 4 removers on 62%;
- the last remover took one pair on 85.6% and the whole parity on 1.5%.

The walk law's 68 founding members (106 uncapped) agree: 4 removers on 33, and the whole parity in one write on 2.

**The writes that remove a set's losing words hold its names about four times as often as the writes beside them.**
- **Every remover against its own neighbours** (the old writes next to it in birth order; the referee's matched comparison):
  - law A: removers hold a name of the set on 46%, their neighbours on 12%, about 3.7 times (bootstrap interval over histories 3.4 to 4.0);
  - walk law: 60% against 19%, about 3.2 times (2.5 to 4.2).
- **The last remover** against the frozen control (the 2 old writes before and the 2 after it in birth order that removed no word of the set): 30% against 7.9%, 3.8 times (3.1 to 4.7); by relation, 30.0% (walk law 39.1%).
- **Which writes hold names gets rarer as the stage grows.** For both removers and their neighbours, holding a name of the set falls as the history grows. First removers (median birth 264) hold one on 68% against 18% of their neighbours; fourth removers (median birth 545) on 25% against 7.7%.
- **Most making writes hold no name of the set: 70% of them.**
- **Steps apart.** Within 1 step of the set lie 93% of all removers, against 80% of their neighbours.
- **A knot holding both pin names** removes words only under an equal pin (860 of 860 such removers, uncapped). There a knot on the pinned pair forces its third name. It makes 14% of law A's removals, against 0.4% of their neighbours.
- **The resolvent route is no mechanism.** A newborn's second knot off its parents is no more common among removers (20%) than among their neighbours (25%).

**No name-level pattern covers most of them.**
- No flag that separates removers from their neighbours covers 60% of law A's last removers. Holding a name of the set covers 30%. Lying within 1 step of the set covers 88% of last removers, but also 74% of the frozen controls.
- So the stop rule fires in its intended sense: among the name-level patterns read, none makes new relations.
- What every remover does share is exact and forced: under the word it removes, its three names are tied equal (the single-write lemma). The stand-in advisor adds by hand that the tie then depends on all five of the set's names, since the kind's losing words are the clauses of an exclusive-or. That is a description of the stage's words, not of the law's draws.

All counts are under the rate sample's weighting: these growers at 9/10, on the histories holding the kind at 150 names. Computed, refereed (confirmed with fixes). The referee's own reader, a forward scan with a different solver, found the same removers, words and features, birth for birth, on every set read. [Instrument](instrument.md) · [Analysis](analysis.json) · [Reader](firstforce.py) · [Referee](referee-R1/report.md)

**Checks.**
- No remover's word stopped at a fresh birth other than a set's own newborn's birth. All 276 law-A and 20 walk-law fresh-birth removers (uncapped) hold the newborn and are the set's first change (the referee, computed). The tally script states this check as a constant, not a count (a defect in the tally; the referee's count stands).
- No relation was forced after its making birth.

## The frozen predictions

Held:
- the resolvent route on 21% of distinct last-remover writes under law A (12–30%) and 5% under the walk law (0–35%);
- the walk law's last removers holding a name of the set, 35% by set and 39% by relation (30–75%);
- every remover within 1 step on at least 90% (93%, the thread's);
- the founder's last remover taking the whole parity, at most 2% (1.2% by set, 0.4% by founder).

The cell for the founder's last remover taking one pair (60–90%) held by set (88%). By founder it is 89.3% to 90.9%, depending on how ties are broken, which is at the range's upper end.

Missed:
- law A's last removers holding a name of the set, 30% against 38–65%;
- 2 or more steps apart, 12% against at most 10%;
- at least 5 times the controls' share, 3.8 times.

## What this says

- **A new relation is made by two to four single-pair removals, and its first-forcing write is the last of them on 98% of relations.** The other 2% carry an older parity onto a new class member.
- **The removals are made by writes holding the set's names about four times as often as the writes around them.** Most still hold none, and no name-level pattern makes them.
- **What they share is a fact of the stage's words:** each ties its three names equal under the word it removes.
- **Reading which draws are tied under a set's last losing words** is the next step towards a law-level count.

**Nonclaims.**
- "Remover" means the write at which a word stops; a word's end needs many knots, and the history's order books it at the last one.
- Founding members are capped at 3 a relation (seeded); the uncapped counts are the referee's.
- The control is matched in birth order only.

**Scaffolds:**
- The rate sample's growers, reads and selection.
- 650 births.
- The founding member as the relation's witness, capped at 3.
- Birth-order neighbours as the matched control.
- Steps apart (co-knotted pairs).
