# A growth law that adds holders: does it make the tower's first layer, and ever two?

`HOLDER-LAW-20261201-001`, on the coordinator's go-ahead, for G18.

**Background.** With one reading rule (block majorities, strict control, crossing reading; A332, A334), the tower
stands at every height on built stages. With at most two holders a distinction, a strict bound triple exists only on
closed stages, which ordinary growth never makes (`STRICT-CLOSED-20261130-001`, `TWO-STACK-20261130-001`, refereed).
The question here is whether a law that lets a birth hold an old shared distinction, so that holders can exceed two,
makes the first layer from small starts, and ever two.

## The law (register entry added with this note; the advisor's advice, `advisor/answer.md`)

- **QO.** Rule Q verbatim (A235, A236), as in the record's engine `research/ONE-PARENT-REREAD-20261123-001/
  thread_checks/rule_q_engine.py`: a one-parent birth also takes its parent's oldest shared distinction. It was frozen
  on 23 November for another question, so it is not tuned to this one.
- **QN.** The same with the newest shared distinction (the record's convention N).
- **QB.** QO under the arity floor (A130): a join of three or more parents gets only what its arity requires.
- **Supplied by hand:** the restriction to one-parent re-reading, which shared distinction is taken, the lookahead, and
  meetings through distinctions with more than two holders (read from full holdings).

**Controls** (built, run before the freeze). The advisor's five-knot G5, (1,4,7) (2,5,8) (0,4,8) (0,5,7) (0,3,6):
114 allowed states, 2 strict bound triples, every law needed. It is open (0 held three times), so with a third holder a
strict triple need not lie on a closed stage. The six-knot C6: 130 states, 4 strict triples, every law needed.

**Method** (`holder_law.py`). The sample is 1,000 census starts, seed 20261201, each counted once. Each grows up to six
rounds under each form. ONE-RULE's strict search reads every stage of at most 22 distinctions. Recorded per stage:
- strict bound triples, those with every law needed, and those with a birth needed;
- whether two strict bound triples of different rosters share a block, which is the first step toward two layers;
- the most holders of a distinction;
- whether any re-reading birth has occurred.

The denominators are all starts, starts funded at round 1, and starts with a re-reading birth.

## Frozen predictions (the advisor's, weakly held)

- H1. Under each form, no read stage carries a strict bound triple with every law needed.
- H2. Under each form, no read stage carries one with a birth needed.
- H3. No read stage has two strict bound triples sharing a block, so no two layers. Two layers need 27 distinctions,
  above the reading cap, so they are out of reach. The bound given is the advisor's lemma F4: a two-layer hit with
  every law needed has at most 39 distinctions.

**Scaffolds:** the law's three forms (register entry), the census sample, the 22-distinction cap, six rounds.
**Advisor:** consulted before the freeze.
**Compute:** under a second per stage; 12 chunks per form, with a 4G memory cap and a 45-minute stop.

## Deviations (process only; recorded after the freeze)

- The first launch passed relative output paths. The script changes to the repository root for the engine, so no output
  was written. It was relaunched with absolute paths.
- The second launch stopped at its 45-minute limit after 118, 126 and 146 of the 1,000 starts under QO, QN and QB. A
  few stages near 20 distinctions took up to 35 minutes each in the strict search. A third launch adds a 60-second limit
  per stage search; a stage over it is recorded as not read (time). The second launch's outputs are kept in
  `out/first_pass/`.
- The 60-second limit changed which stages counted as read; the reading and the size cap stayed fixed.

## Referee qualifications (added after the run; the text above is frozen)

- "Two strict bound triples of different rosters share a block, which is the first step toward two layers": the
  controls flag one and six such pairs, and none of these seven pairs fits in one disjoint roster, as the crossing
  reading requires. Sharing a block is a weaker flag than a first step toward two layers.
- H3 predicted the absence of a pair of bound triples; the absence of even one is a stronger outcome.
- F4's bounds of 21 and 39 distinctions are unproved (a fresh distinction can gain later holders).
  [Referee report](referee-R1/report.md)
