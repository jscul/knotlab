# What does the write that first forces a new relation do?

**Question.** The relation study found that an old write first forces every new relation's parity on old names, a theorem of the growth rule ([relation study](../RELATION-ROUTES-20261209-001/decision.md), direction #1, re-rated 3/3 under the owner's grading). Which writes do it, and does one move cover most of them?

**What the question reduces to (the stand-in advisor's check, before the freeze).**
- **The last of several writes.** A founding member S of a new relation (a kind made at the relation's making birth) holds exactly the kind's 24 words from then on. Every word it lost before was one of its 8 losing words under its pin. Every write that removed one removed a word exactly when that word forced the write's three names equal: the strengthening study's single-write mechanism. So the write at the first forced birth is the last of the writes that removed S's losing words, usually 2 to 4 of them. One-write kinds exist too.
- **Not visible in pairs.** Under the pin just before such a write its pairs are free on nearly every relation. If the pinned words were affine, a write with free pairs could never force a parity, so these writes act through the non-affine part, where no column of pair states can name the move. The pair-state reading of the first draft is dropped.
- **The question asked instead:** which writes remove a set's losing words, against writes that do not?

## The reader ([firstforce.py](firstforce.py))

The sample is every new relation at 650 births on the rate sample's holding histories (146 law A, 41 walk law), regrown. For each founding member S, at most 3 a relation, chosen seeded:
- **S's removers:** every write that removed words of S up to its making birth (the strengthening study's trajectory), with the words each removed. Recorded: how many removers there were, and how many words the last one took. Two words means one losing pair was left; eight means the whole parity in one write.
- **For each remover:**
  - which of S's names it holds (a pin name, a name of S's triple, or none);
  - its bond distance from S just before it (0 means it holds one of S's names);
  - whether it is a newborn's second knot with its other two names off that newborn's parents (the resolvent route);
  - whether it holds both pin names. Under an equal pin, a knot on the pinned pair forces its third name; under an unequal pin it cannot force.
- **Matched non-removers:** the 2 old writes just before and the 2 just after the last remover, in birth order, that removed no word of S. They are read the same way at their own birth less one (the advisor's matched control).

## Seen before the freeze (law A, 7,000,017 and 7,000,071; 42 founding members of 25 relations)

- **Removers per set:**

  | Removers | 1 | 2 | 3 | 4 |
  |---|---:|---:|---:|---:|
  | Sets | 8 | 3 | 10 | 21 |

  The last remover took 2 words on 31 sets and all 8 on 8.
- **Distance 0 (the write holds a name of the set):** 55% of last removers (38% by distinct write), against 3% of matched non-removers. No last remover was a fresh birth.
- **Other last-remover flags:** a pin name 26%, both pin names 21% (all on 7,000,071's one-write kinds), a triple name 29%, the resolvent route 24%.
- **Time:** about 4.5 seconds a history.

## Frozen predictions

From the advisor's table, those that still apply to the revised reader (its others were for columns now dropped). Weighting: these growers at 9/10, the holding histories.

| Cell | Law A | Walk law | Credence |
|---|---|---|---|
| Distance 0, last removers, by relation | 38–65% | 30–75% | 0.7 / 0.55 |
| Distance 2 or more, last removers | at most 10% | | 0.7 |
| Resolvent route, last removers (distinct writes) | 12–30% | 0–35% | 0.65 / 0.5 |
| The founder's last remover takes one pair / the whole parity | 60–90% / at most 2% | | 0.6 / 0.8 |

Added by the thread (my credences, written after the pilot):

| Prediction | Credence |
|---|---|
| Distance 0 for last removers at least 5 times the matched non-removers' share, law A | 0.75 |
| Every remover lies within 1 step of its set on at least 90% (law A) | 0.7 |

## Decision

Say what a remover of a set's losing words is, against its neighbours in birth order: how often it holds a name of the set, and of which kind (pin, triple, both pin names), and its distance. Say plainly that the first-forcing write is the last of these removals, and how often one write does it all.

**Stop rule:** if no description covers 60% of law A's last removers by relation, report the table and close. A "never" is unverified until refereed.

**Compute.** About 4.5 seconds a history: 187 histories on 6 processes, a few minutes.
