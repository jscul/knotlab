# Lean proofs

Seven single-file proofs in core Lean 4: no Mathlib, no imports. The toolchain
is pinned in [lean-toolchain](lean-toolchain) (Lean 4.32.2). With
[elan](https://github.com/leanprover/elan) installed, run from this folder:

```bash
python3 check.py
```

It compiles each file and prints the axioms each main theorem depends on. All
of them use only `propext` and `Quot.sound`, plus `Classical.choice` in five
files. No file contains `sorry`.

| File | What it proves | See |
| --- | --- | --- |
| [ForgettingKernel.lean](ForgettingKernel.lean) | The knot test with erasure read as forgetting, on three variables. The atom and parity are knots; a common hub and loops tied directly are not. A knot implies no clause on fewer than all its variables. A majority-closed relation whose pairs are free is full, so no 2-CNF defines a knot. Chains of three-literal clauses with witnesses define parity on any number of variables. | [INTUITIONS 2.1](../INTUITIONS.md#21-the-knot-test), [3.2](../INTUITIONS.md#32-two-place-rules-cannot-make-a-knot-a-three-place-rule-can) |
| [KnotKernel.lean](KnotKernel.lean) | The earlier "absence" reading of the test, in which only the atom is a knot. The witness chain of three-literal clauses defines the atom on any number of loops. It also diagnoses relations that earlier versions of the program wrongly accepted. | [INTUITIONS 3.2](../INTUITIONS.md#32-two-place-rules-cannot-make-a-knot-a-three-place-rule-can) |
| [CompetitionKernel.lean](CompetitionKernel.lean) | Under competition (least-violation states), pairwise rules make exactly the four not-all-equal knots on three variables and none on four or more. With hidden variables they make every relation on three variables that allows some state. Under conjunction they make no knot. | [INTUITIONS 4.3](../INTUITIONS.md#43-knots-from-competing-pairs) |
| [RingKernel.lean](RingKernel.lean) | The ring theorem: a ring of knots excludes a pattern exactly when every transfer is a permutation and an odd number swap. Only parity has all its transfers permutations. | [INTUITIONS 4.4](../INTUITIONS.md#44-which-knots-remember-a-loop) |
| [TowerKernel.lean](TowerKernel.lean) | Strict towers grown from one knot, at every height. The towers have laws NAE(A[p], B[p], C[q]) on words of h letters, a pattern allowing each letter pair. Every set of such laws passes the registered gate (read here on any stage; a stage of another shape is refused), so the gate keeps every birth. If the pattern's laws are connected by shared slots, growth restricted to the tower can reach every law from any founder and never stalls early. If the pattern binds its top, each crossing is bound by its own lower copy and the top takes exactly the six unequal words; with two C slots for each A slot every law is needed at the top. Among held-pair births inside the tower, those reachable from one founder are exactly the laws sharing its A and B. This holds for the built six-law tower, the second six-law class and all 27 patterns of this shape with two choices per slot; in 3 of the 27 a slot is held by no law and the top reading uses values no law holds. | [INTUITIONS 12.3](../INTUITIONS.md#123-whether-it-happens-again-one-pattern-up) |
| [RefusalKernel.lean](RefusalKernel.lean) | Where the registered gate refuses. From a start missing a member of a finite self-forcing set of three-group laws, every order of single births reaching the set has a refused stage, under any proposal, even with outside knots of other shapes; the eight laws across two distinctions of each group are such a set. Thus the pair-grown seven-law pattern T7 and the seven-law control N7 cannot grow whole from one knot at heights three and above under that rule (with two births per reading T7's height-3 tower does grow; any fixed number fails at some height). Separately, among tower laws only, held-pair births from one law keep the founder's first-letter part, given part labels. A single knot is kept, as a control. | [INTUITIONS 12.3](../INTUITIONS.md#123-whether-it-happens-again-one-pattern-up) |
| [LoopNerve.lean](LoopNerve.lean) | Loops with permutation contact. The shape of the loops that can be switched on together is the nerve of the holonomies' fixed-point sets, and every simplicial complex is such a nerve. Free contact binds no loops. A knot among k loops needs k + 1 witness values. | [INTUITIONS 3.4](../INTUITIONS.md#34-holes-and-knots), [4.5](../INTUITIONS.md#45-what-networks-of-loops-remember) |

The statements are finite or are proved for every length by induction. The
uniform arguments that extend the three-variable statements to all relations
(Schaefer 1978; Baker and Pixley 1975) are cited in
[INTUITIONS.md](../INTUITIONS.md), not formalized.
