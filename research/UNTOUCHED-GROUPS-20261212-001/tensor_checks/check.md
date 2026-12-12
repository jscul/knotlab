# Which information survives a change of representation?

The [December release](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/history.md#december-12-2026) explicitly connects its transcendence family to earlier tensor work on algorithms. Its [code calculation](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L7006-L7038) concerns indicator arrays of words obeying linear equations up to a translation. A split places some letters on one side and all remaining ones on the other. The table entry is one precisely when the two parts form one of the listed words. For that class, projection sizes determine its rank. The related state count is classical in coding theory. See the literature's [state space theorem, Theorem 10.2](https://ocw.mit.edu/courses/6-451-principles-of-digital-communication-ii-spring-2005/1b67ae9f5c124c3bd56c8649afa5af47_chap10.pdf#page=5). The [local derivation](../tensors/proof.md) is self-contained. We ask what these counts say about a **subsequent legal birth**.

## Three named letters

Look first at **allowed** lists. Equality allows 000 and 111. Even parity allows 000, 011, 101 and 110. Across every split the ranks are two. The first list has projection sizes two and two, the second two and four. Dividing the product by the respective list length gives two each time. But if we forget one letter, equality still binds the other two. Only the parity example passes the canonical test for a knot.

There is an exact reason even many stronger measures could miss this distinction. Apply the matrix with rows $(1,1),(1,-1)$ separately to each index of the equality array. The entry at word $w$ becomes $1+(-1)^{|w|}$, twice the even-parity array. Over the rationals the matrix is invertible. The support test on named letters does not survive such mixing. This is the parity decomposition checked in the [earlier interference study](../../INTERFERENCE-20261029-001/interference.md). It distinguishes changing the sign of an amplitude in this calculation from simply exchanging a letter's two values.

The single clause allowing all words except 000 is a knot too. It has split rank two but the projection formula outside its stated domain would give $8/7$. The problem appears before any iteration of the rule.

## Now compare actual choices

Here each array instead lists **missing** words. Take the eight-name law and two designed comparison tables. Each corresponding allowed relation passes the canonical test. All 28 first pairs are offered. Each of the 127 nontrivial unordered splits of the missing lists has the same rational rank in all three cases. For smaller sides of size one, two, three and four the ranks are respectively 2, 3, 4 and 4.

| Numbers of ones in a missing word | Missing words | Pairs of words for a specified flip | Bound on complete sets of four | Exact sets by spent parity 0, 1 | Surviving meetings out of 15 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 or 7 | 16 | 2 | 0 | 0, 0 | 0 |
| 3 or 5 | 112 | 50 | 20–24 | 6, 14 | 15 |
| 2, 4 or 6, the actual law | 126 | 62 | 30 | 14, 16 | 15 |

Here the bounds use complementation. At least one letter is outside the two pairs, so each complete set has a distinct complementary set. Thus we round both ends of the interval inwards to even integers. At the actual law the unrounded range is 30–31. For any specified old meeting the next missing list has $32(14)+30(16)=928$ supporting pairs of words out of 1,920 words. The [fourth-birth application](../tensor_replay/check.md) is a different test, using the histories produced by three intervening births.

All rank comparisons are checked by integer row elimination over the rationals. The code tries all 420 ordered ways of assigning disjoint pairs to the two roles in each table. Separately, for a representative spend, it adjoins the physical eight-place relation, tries all four assignments to the hidden names and reads each of the 15 meetings on the remaining six old names. Permutations of the eight old names cover every choice of spent pair. A four-letter control has identical individual projection sets in two cases but zero versus one simultaneous set of four. [Machine-readable checks](results.json)

## Reuse

Run from the source repository root with Python 3. The three-letter pilot took 0.12 seconds. The full check took 0.85 seconds and under 17 MiB with a 512 MiB limit.

    timeout 30s prlimit --as=536870912 -- python3 -B research/UNTOUCHED-GROUPS-20261212-001/tensor_checks/check.py

Use [projections.py](projections.py) with a fixed-parity list of missing words encoded as integers and two disjoint two-place bit masks. MeetingTable.count gives the number of supporting pairs. Given a legal spend, predict returns true for guaranteed survival, false for no witness and None for a case needing joint inspection. In that case simultaneous counts the full sets exactly. Separate different exteriors or include them among the retained places. Do not combine the two entrance parities to manufacture a common setting. These operations assume a table or its projection counts are available. Their cost does not include obtaining a table from an arbitrary formula.

[Independent interval check](interval.py) enumerates all 16 ways to keep a subset of one four-word class, then combines classes without using the proposed bounds. At four, five, six and seven letters the full sets of achievable simultaneous counts agree with the interval on respectively 25, 129, 833 and 6,017 feasible triples of list and pair counts. With complement symmetry at six and eight letters, all 129 and 6,017 feasible triples respectively give exactly the even values predicted. The empty table is included. The pilot through four classes took 0.01 seconds. The check through 16 classes took 0.05 seconds and under 17 MiB.

    timeout 30s prlimit --as=536870912 -- python3 -B research/UNTOUCHED-GROUPS-20261212-001/tensor_checks/interval.py

## What the release establishes here

The [release notes](https://github.com/openai/math/pull/8) describe 27 new challenges on selected statements and say Lean and Comparator were not run during preparation. The [scope for the transcendence family](https://github.com/openai/math/blob/2c4c41bc28c6b9ea621a8ca587988cfff55c269c/lean/docs/382.md) excludes the general tensor bounds and the Mumford–Tate claim from those comparison statements. This record uses no claimed solution of a number-theory problem. It also makes no judgment about later formal checks. The earlier interference study includes a separate [finite replay of the October SAT construction](../../INTERFERENCE-20261029-001/interference.md#what-was-replayed-c). It did not establish an asymptotic running time.
