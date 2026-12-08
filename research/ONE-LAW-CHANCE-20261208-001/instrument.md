# Does one law alone, from one knot, make depth-two joins at a lower old-third chance?

**Question.** Depth-two joins have so far been found on uppers over a *stopped* lower: a built lower, or a lower the law grew and then held still while a different weighting of the upper wrote on it. With the old-third chance lowered from A428's 9/10 to 7/10 or 1/2 (A470), open uppers joined there. Here the stopped lower is removed. One law grows everything from the single knot (0, 1, 2), and the history is read against its own first 100 names, the one-history reading (A466, A467). Does that one law make depth-two joins on its own births at a lower chance? And are such joins about the model or about the weighting? [Spare bits](../SPARE-BITS-20261208-001/decision.md) · [One-history reading](../ONE-HISTORY-DEPTH-20261207-001/finding.md)

**Histories.** Law A is the A461 draw under A428's weighting, with the archived whole-stage gate, from the single knot. It is grown with the old-third chance as its only change. [Grower](grow_chance.py)

| Arm | Chance | Histories |
|---|---|---|
| 9/10 | the registered chance | The eight stored one-history seeds that grow (0, 2, 6, 8, 9, 10, 15, 16), plus the next eight seeds from 17 that grow, by the same rule of taking seeds in order and recording stalls. |
| 1/2 | lowered | Seeds 0 to 15; the pilot had no stall. |
| 3/10 | lowered | Seeds 0 to 15; the pilot had no stall. |

At 9/10 the grower reproduces the stored seed-2 history exactly.

**Reading.**
- **The tape.** Each history is read against its first W = 100 names, with the frozen lower: every knot before name 100 is born. Every later knot is an upper birth, up to the birth that would bring name 500, so each arm is read over the same names. [Converter](mk_tape.py)
- **The readers.** The frozen reader runs through the window-saving driver, then the pairing ladder's rerun (full panel first), then the separate recheck. These are the same instruments as the missing-cells and spare-bits studies.
- **The lower differs by chance.** It is the law's own first 100 names, so its density depends on the chance: 257 knots at 9/10, 150 at 1/2 and 117 at 3/10 in the pilots.

**Decision.**
- **An arm pays** when at least 2 of its 16 histories have a join passing the six tests and the recheck.
- **About the model** when the 9/10 arm pays: the registered law makes the joins.
- **About the weighting (A470)** when the 9/10 arm has none and a lowered arm pays with one-sided Fisher p below 0.05 against it.
- **Otherwise** not separated.

**Frozen prediction (the advisor's, written at the spare-bits close for this direction).** At 3/10, an actual ready write on at least one of three histories (0.5). Here: at least one join among the first three 3/10 histories (seeds 0 to 2). The readiness probe of the other study, also in that prediction, is not part of this instrument.

**Scaffolds.**
- **The chance.** It is A470 in this setting.
- **The reading against the first 100 names** is A466 and A467.
- **The reader and its stored readings** (A464) bound every zero.

**Compute.** 48 censuses at one core and 4 GiB, sixteen at a time, cut at 45 minutes. The 9/10 tapes are the longest, about 1,050 upper births. The whole batch should take about an hour.
