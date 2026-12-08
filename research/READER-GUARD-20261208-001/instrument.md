# The reader guard: definition

Written with `guard.py`, before its run on all items. Its controls were run first: the one-law credit at birth 545 must be refused, and the archived join and the join at birth 96 accepted.

**Population.** Every reader credit at depth two or more in the stored censuses of the running-closings, neighbour-third, two-constituents, missing-cells, spare-bits and one-law studies, and every join counted through the pairing ladder in those studies.

**A part.** For each item, its parents are the earlier census closings whose output is one of the write's operands and whose omission alone brings the word back. Each parent (a, b, out) at birth p must pass four tests:
- neither a nor b is read directly on the item's panel;
- a and b are forced equal by the panel on the stage before the write;
- each of a and b is unforced by omitting one of the item's lower causes, and the two sides' causes are disjoint, two on each side;
- a minimal set of panel originals forcing a and b before p, with out, is a full panel before p and loses exactly its word and complement at p.

An item is valid when it has exactly one such parent per operand and both pass.

**One layer up.** Every pair of joins on one tape is merged on their stored readings and tested for a full panel, and if full, for a depth-three write. Every later old write holding a join's output is tested with the join's reading as a part (`layer_up.py`).

**Decision.** A counted join that fails is a correction to the count. A reader credit that fails is a correction to any record citing it as a depth-two witness.
