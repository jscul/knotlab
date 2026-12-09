# What do newborns and old writes add, counted by relations?

**Question.** The newborn study counted the five-name kind by sets ([newborn study](../NEWBORN-FACTS-20261209-001/decision.md)). But a kind "a = b (or a ≠ b) forces x ⊕ y ⊕ z", with every part free, sits in a larger structure under its pin (a, b):
- names whose exclusive-or with a is constant on every allowed state with the pin are forced;
- names whose exclusive-or with each other is constant are tied, and fall into classes.

A **relation** is a pin, its relation (= or ≠), and a triple of classes whose parity is forced; its kinds are its member sets with every part free. One relation with classes of k1, k2 and k3 names can hold up to k1·k2·k3 sets, so counting sets counts class sizes as well as facts (the stand-in advisor's point at the newborn study's close). A relation is not one independent fact either: under one pin, relations add like vectors over two values, and one can be the sum of others (the advisor). So the rank per pin is reported beside the count.

This study counts by relation. It asks:
- how many relations hold the kinds at 150 names and at 650 births;
- how many of the new kinds are new relations and how many join a class of an old one;
- which writes first force a new relation's parity and make its first kind: a newborn's birth or an old write;
- where a newborn sits (in the pin, in a class, or not in the kind), and whether what it makes is a copy or a first naming.

## The reader

[relations.py](relations.py) uses the late-kinds study's pin reader (`pin_reader.read_pin`, refereed there), copied only so it also returns each relation's classes. The copy found the same kinds and relations as the original under two pins of history 7,000,312 at 650 births. It is run under every pin of a kind on the stage: the rate study's kinds at 150 names, and at 650 births the newborn study's census (each new kind's pin read from its words) together with the pins of the kinds at 150 names.

**Old or new.** A relation at 650 births is old when some kind at the 150-name read (ended or not) has its pin and one name in each of its classes. Otherwise it is new.

**The first forced birth.** For every relation, the first birth at which its parity is forced on some triple of its classes' names present then, under its pin. A forced parity stays forced, so this is found by bisection.
- It splits "the parity is new" from "an older parity got its first kind".
- It flags a relation whose parity was forced by the 150-name read without a kind.
- The write at that birth is the write that first forced the fact.

**Founders and joins.**
- A new relation's founder is its member made first; among those made first, the one whose first change is earliest.
- New members made later are joins of the new relation.
- New kinds in old relations are joins of old relations.
- Founders come only from the kinds alive at 650 births; the first forced birth checks them.

**Who made it.** The write at a kind's made birth (the newborn study's trajectories) is a newborn's birth or an old write.
- For a birth, the newborn sits in the pin, in a class, or not in the kind.
- What the birth made is a copy or a first naming. A copy is a follower twin or a parent copy, the newborn study's classes: the same set with the newborn replaced by a follower of its pair, or by a parent, was already a kind.

**The 150 relations' fates at 650 births.** Each relation at the 150-name read continues alone, merges with another (classes never split, so two relations can become one when two of their classes tie), or holds no kind at 650 births.

**Pin families** (a cross-check on copies onto new pins). Families are relations sharing one pin name, their relation and their classes' least names, joined transitively. They are reported with and without the relation (=, ≠). They can over-merge through recurring old names and under-merge as least names drift (the advisor), so they are a description, not a unit.

## Forced cells (code checks)

- **One relation per kind.** Every census kind appears under its pin, in exactly one relation, and every relation member is a census kind.
- **No set of old names changes at a fresh birth.** So a kind made at a newborn's birth holds the newborn (never "not in the kind"), and its first change is that birth.
- **The newborn lemma** (the advisor's, derived). Under a pin of old names, a fresh birth adds no forced exclusive-or among old names: any old state with p ≠ q leaves n free. Checked as:
  - a newborn in a class of a kind made at its birth has both parents in that class;
  - no kind is pinned on a parent and the newborn with ≠;
  - **a relation's parity first forced at a newborn's birth has the newborn in its pin.** This one can fail where it matters: a relation whose parity was forced at a birth with the newborn in a class would break the lemma;
  - no relation's parity is first forced after a kind of it exists;
  - no relation at 150 names splits by 650 births.

## Scaffold arm

The newborn study's arm histories (law A at 8/10 and 9/10, the walk law at 9/10; not selected for holding the kind) are read the same way at 650 births. Each relation is founded by its first-made member.

## Seen before the freeze

Law A 7,000,017, 7,000,018, 7,000,191, 7,000,207, 7,000,289 and 7,000,312; walk law 8,000,351; arm law A 9/10 7,100,006 and walk law 7,100,000.
- **No defect** on any check.
- **Law A, six histories:**
  - 173 kinds in 31 relations at 150 names; 594 kinds in 72 relations at 650 births.
  - Growth of relations over growth of kinds: 0.68 (bootstrap over these six, 0.19 to 1.28). The pilot histories are among the most concentrated, so these are not estimates (the advisor).
  - The rank of the 72 relations under their pins is 71: on 7,000,017 one relation is the sum of others.
  - Of the 31 relations at 150 names, 28 continue alone, 2 merged and 1 holds no kind at 650 births.
- **New relations:**
  - 42 of 43 were made, and their parity first forced, by an old write.
  - The one made at a newborn's birth is 7,000,191's first naming, with the newborn in the pin.
  - On every new relation but one, the parity was first forced at the birth that made its first kind. On that one it was already forced by the 150-name read.
- **At 150 names,** 7,000,207's two relations made at a newborn's birth have the newborn in the pin, pins (22, 122) and (22, 133), and are copies.
- **New kinds made at a newborn's birth:** 18, all with the newborn in a class with both parents, all copies (follower twins), joining new and old relations.
- **The group of 62 kinds made at birth 576 of 7,000,312** is not one relation, against the advisor's reading at the newborn study's close. Under the pin (25, 37) it falls in three relations: (13, 14, 26) with 24 founders at 576 (12 more joined at 579; 36 at 650 births), (13, 50, 62) with 12, and joins of the old relation (12, 13, 20).
- **Arm (two histories):** 12 relations, all made by old writes.
- **Speed:** about 4 seconds a history.

## Frozen predictions

The advisor's (Opus 5.5 at maximum effort, standing in for Fable 5.2 and 5.1, both at their usage limit), under the rate sample's weighting (these growers at 9/10; histories holding the kind at 150 names):

| Prediction | Law A | Walk law |
|---|---|---|
| Relations at 150 names | 250–550 (0.7) | 45–95 (0.7) |
| Relations at 650 births | 650–1,250 (0.7) | 80–165 (0.7) |
| Relations grow more slowly than kinds (pooled) | 0.8 | 0.7 |
| Growth of relations over growth of kinds | 0.5–0.9 (0.6) | 0.5–1.0 (0.55) |
| New relations made by old writes | at least 98% (0.9) | all (forced) |
| New relations made at a newborn's birth | 1–6 (0.75) | 0 (forced) |
| Relations at 150 names made at a newborn's birth | 2–7 (0.8) | 0 (forced) |
| New relations begun at a newborn (founder's first change) | 15–30% (0.65) | 10–40% (0.6) |
| New kinds: founders / joins of old / joins of new | 35–60% / 10–30% / 20–45% (0.6 each) | 45–75% / 5–25% / 15–40% (0.5 each) |
| Kinds made at a newborn's birth: class / pin / not in the kind | 12–18 (0.55) / 1–7 (0.55) / 0 (forced) | none |
| Pin families over relations at 650 births | at least 0.95 (0.8) | at least 0.97 (0.85) |
| Newborn-begun new kinds alone in their relation | under 50% (0.8) | under 50% (0.6) |
| The stop rule fires | 0.1 | 0.25 |
| Rank over relations at 650 births | at least 0.9 (0.7) | at least 0.9 (0.75) |
| Parity already forced before the making write (new relations) | 5–30% (0.5) | 0–35% (0.4) |
| Relations at 150: continuing / merged | at least 85% / at most 5% (0.7) | at least 80% / at most 5% (0.6) |

Arm (unselected, stalls excluded): relations 30–70 at 8/10, 15–45 at 9/10 and 6–18 for the walk law (0.6 each). All are made by old writes (forced, since the arm had no one-write kinds). Begun at a newborn: 10–30% for law A (0.6) and 20–60% for the walk law (0.5).

The pilot, seen after these were written, already sits below the advisor's "parity already forced" range (1 of 43). The predictions are frozen as given.

## Decision

Per law:
- the growth of relations against kinds, with its bootstrap interval over histories and without the three histories with the most new kinds;
- the new relations by the write that first forced their parity and by the write that made their first kind;
- the new kinds as founders or joins, by write;
- the newborn's place and copies against first namings;
- the rank and the fates.

Say plainly whether newborns make new relations (first forcing a parity) other than with the newborn in the pin, and whether the kind's growth is mostly new relations or joins.

**The stop rule, in exact terms:** stop if the bootstrap interval of the growth ratio (relations over kinds) includes 1, and most newborn-begun new kinds are the only kind of their relation, counted both by kinds and by relations.

**The windows by relation** (the newborn study's comparison, each relation counted once at its founder's first change) are reported as description only, with their counts. About 20 relations a window cannot resolve a change smaller than about a factor of two (the advisor).

A "never" is unverified until refereed.

**Compute.** About 4 seconds a history: 187 histories and 48 arm histories on 8 processes, a few minutes.
