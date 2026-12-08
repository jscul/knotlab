# Do spare bits decide where depth-two joins form?

**Question.** Depth-two joins that pass the ladder's six tests have appeared on running uppers under the closed rule and the span rule, and none on the open arms read so far. The advisor's reading: what matters is not the rule but the *spare bits* left when a write is made, and the open upper spends them on knots among the originals. Spare bits are the names present minus log₂(4/3) ≈ 0.415 per knot present. Each not-all-equal knot keeps 6 of 8 words, so this is the first-moment count of the random-constraint literature. Another thread finds depth-two joins *ready* on free one-law histories at a rate of about one in a million per write, so the open arm's zero may be a rate rather than an absence. [Missing cells](../MISSING-CELLS-20261208-001/decision.md)

**Step 1: the stored arms by spare bits.** Every stored census whose rows the pairing ladder has read: the two-constituents, running-closings, neighbour-third and missing-cells tapes. For each arm and each band of spare bits (under 8, 8 to 16, 16 to 25, 25 or more), count:
- old writes;
- rows read at nominal depth two, and those with a full panel before the write;
- joins passing all six tests.

[Script](bands.py)

*Decision for step 1.* The open arm's expected joins are the sum over bands of its old writes times the closed arm's joins per old write in that band, on the same lower.
- If that expectation is at least 3 and the open arm has none, spare bits do not explain the arm contrast (Poisson chance of zero under 0.05).
- If it is under 3, the contrast is consistent with spare bits explaining it.

**Step 2: the knob.** The registered draw takes a present name as the old third with chance 9/10 (A428), else the next fresh name. Lowering that chance makes more fresh births, so names, and spare bits, grow faster.
- **Arms.** Open arms (no written rule) at chance 7/10 and 1/2, on the built 94-original lower and the grown 139-original lower.
- **Tapes.** 32 seeds each (1 to 32), 400 births each.
- **Reading.** The frozen reader through the window-saving driver, then the pairing ladder's rerun, with every join rechecked by the separate code.

The generator at 9/10 reproduces the stored open seed-9 tape exactly. [Generator](gen_knob.py) · [Reading](read_knob.py)

*Decision for step 2,* for each lower and chance:
- **Open arm pays.** A join on at least 2 of 32 tapes. Then the open arm pays when spare bits are kept, and the closed rule is not needed (A468 is a scaffold the law can replace).
- **Spare bits add nothing.** No join, while spare bits stay at 25 or more at most of the arm's rows read at nominal depth two. Then spare bits alone do not make joins.
- **Undecided.** Neither of the above.

**Frozen predictions (the advisor's, written at the missing-cells close, before any of this was run).**
- Among stored closed rows, at least half have a full panel where spare bits are 25 or more, and at most 0.15 where they are under 8 (0.7).
- Open 94 at chance 1/2: at most 40 knots wholly on the originals per tape (0.75), and a join on at least 2 of 16 tapes by 300 births (0.5). Here: 32 tapes of 400 births.

**Scaffolds.**
- **The chance itself.** The chances 7/10 and 1/2 are a written change to A428's 9/10, registered as a scaffold.
- **The lowers.** The two lowers are stopped.
- **The reader.** The reader and its stored readings (A464) bound every zero, as before.

**Compute.** 128 runs of one core and 4 GiB, sixteen at a time, about 3 to 6 minutes each, so about 50 minutes in all. A census past 30 minutes is cut and reported as not read past its last window.
