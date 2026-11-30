# Strict block majorities on closed stages

`STRICT-CLOSED-20261130-001`, on the coordinator's go-ahead, for G18. `ONE-RULE-20261130-001`'s referee proved a
result about strict block majorities: three disjoint blocks of three, no block holding two places of one knot. On a
connected not-all-equal stage with a loose distinction, those majorities always admit 000 and 111. The proof needs the
loose distinction: it is what lets an inclusion-minimal cover of the excluded words fail to close (the referee's
`local_strict_argument.md`, "Why a loose read occurrence is necessary"). Without one the proof says nothing, and the
stock-take's closed six-knot system passes. So the question is about closed stages, and about which growth laws make
them.

## Checks (`strict_closed.py`)

- **S1.** The stock-take's system.
- **S2.** Every connected closed system of six three-place knots, each distinction held by exactly two knots. These are
  the six three-regular graphs on six points with parallel links allowed, read with knots as points.
- **S3.** The stages the two rival laws close from census starts (`CLOSED-BY-CUTS-20261127-001`: 171 under each, 4 to 9
  knots), regrown.
- **S4.** The advisor's ingredient. Take the one-pair class less a knot off the pair, with that knot as a built birth
  (a control). Then grow the same five-knot start under ordinary growth and both rival laws.

The strict search is ONE-RULE's `strict_blocks.py`, which reproduces the stock-take's triple as its positive control.

## Frozen predictions (the advisor's, unverified by it)

- P1. S1: 4 strict bound triples, all needing every law. The 4 were seen before the freeze.
- P2. S2: six classes, with 0, 0, 1, 2, 2 and 3 pairs sharing two distinctions. Strict bound triples exist on exactly
  two of them: the one-pair class (2) and the stock-take's (4), each needing every law.
- P3. S3: none of the stages closed by either rival law carries one.
- P4. S4: the built control gives 2 strict triples, both needing the birth. Growth under the three laws does not close
  the start that way.
- P5 (argument, to be refereed). Merging by ties never fires under not-all-equal with at most two holders and three
  or more places, so it cannot close a stage.

The conclusion follows the coordinator's stop rule: stop at the first strict hit made by a growth law, or at a clean
none.

**Scaffolds:**
- The block size of three.
- The strict control.
- Closed systems of three-place knots at six knots, as the smallest family.
- The census starts and six rounds for growth.

**Advisor:** consulted before the freeze (`advisor/answer.md`).
**Compute:** minutes, under a 4G memory cap.
