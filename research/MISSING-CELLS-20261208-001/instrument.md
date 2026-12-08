# Does the depth-two join survive a different lower and a different rule?

**Question.** The one depth-two join on a tape's own births that passes all six tests (closed arm, seed 1, birth 96) depends on two scaffolds at once: a built lower of two constituents, and the written rule refusing upper knots wholly on the originals (A468). Does a paid depth-two join appear when either is changed? [Two constituents](../TWO-CONSTITUENTS-20261208-001/decision.md) · [Pairings](../UNPAID-READINGS-20261208-001/finding.md)

**Cells.** Each cell uses the registered A461 draw under A428 and the archived whole-stage gate, starting from the bare lower. [Generator](gen_cells.py)
- **Closed, 47 originals.** One constituent alone: the stopped A454 lower of the running-closings tapes, grown by the law. The closed rule is unchanged.
- **Closed, 139 originals.** The larger stopped A454 lower, also grown by the law, with no built shared original. The closed rule is unchanged.
- **Span, 94 originals.** The built two-constituent lower, refusing only an offer that holds an original of constituent A other than 4 (0 to 46) and an original of constituent B other than 4 (48 to 93). Knots wholly inside one constituent are allowed. This is a second written rule, registered beside A468.
- **More seeds, 94 originals.** Closed and open, seeds 9 to 64, 300 births each, the reach where the two-constituent study's depth-two readings arose (births 96 to 263).

The three cells have 8 tapes each, seeds 1 to 8, 1,000 births. The generator reproduces the stored closed seed-1 tape exactly.

**Reading.** Each tape is read with the frozen reader (A464), through the driver that writes at every window. Then every row read at nominal depth two goes through the frozen pairing ladder (compatible, full panel, table, causes, parents, four-to-three). Every pairing passing all six tests is rechecked with the separate code. [Driver](../TWO-CONSTITUENTS-20261208-001/window_census.py) · [Ladder](../UNPAID-READINGS-20261208-001/pairings.py) · [Recheck](../UNPAID-READINGS-20261208-001/recheck.py)

**Decision.**
- **A cell pays** when it has a pairing that passes all six tests and the recheck; report it with its tape and birth.
- **A cell is closed** when it has no such pairing and fewer than 20 rows of nominal depth two on its eight tapes.
- **Otherwise the cell is undecided.**
- **For the more-seeds arms,** report for each arm the tapes with at least one paid join by 300 births, with an exact 95% interval, and the difference between the arms by Fisher's exact test.

**Frozen prediction (advisor, written at the two-constituents close).**
- No depth-two credit on eight closed tapes over the 47-original lower (0.6).
- The arm refusing only knots that span both constituents is nearer the closed arm than the open (0.55).
- 5 to 40 depth-two credits on 64 closed tapes (0.7).

These were made for the reader's credits; this study also reports them against the paid pairings.

**Compute.** One core and 4 GiB per run, sixteen at a time. A census past 75 minutes is cut, and the tape is reported as not read past its last window. Expected time: 47 originals, about 10 minutes a tape; 139 originals, about 3 minutes per 100 births alone, probably cut near 600 births under load; span, about 15 minutes; the 112 short tapes, 3 to 8 minutes each. The whole batch takes about 90 minutes and is registered as one long-running row.

**Not covered.** Each lower is a single stopped prefix or a single built lower. Neither lower keeps growing while the upper writes. The pairings see only the readings the reader stored. Nothing here gives a rate beyond the more-seeds arms.
