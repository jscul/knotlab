# Recovering simultaneous translations from one comparison

The first successful thresholds are 11 at period 61, 18 at 73, and 19 at 193. At 73 the threshold also aligns all five classes by an intrinsic midpoint. Every other threshold outside the successful ranges has an explicit symmetry that changes the proposed translation subgroup. [Frozen instrument](../instrument.md) · [All threshold certificates](results.json)

| Period | Compatible words | Alternatives after pairing complements | All successful thresholds | Explicit failures |
| ---: | ---: | ---: | --- | --- |
| 61 | 122 | 61 | 11–29 | 0–10 and 30 |
| 73 | 730 | 365 | 18–35 | 0–17 and 36 |
| 193 | 386 | 193 | 19–95 | 0–18 and 96 |

## Roster and binary reading

The checker writes each modular progression as a literal not-all-equal constraint. One SAT solver blocks the whole rotation class of each found representative. The code checks each generated word on every progression. A second solver blocks individual words and recovers exactly the same sets after identifying global complements. Each of the 61, 73 and 193 cyclic shifts gives a different alternative within its class. The results store a word from each class and a digest of the entire paired roster. [Canonical odd harmonies](../../ODD-FAMILY-20261112-001/odd_family.md) · [Independent enumeration](check.py)

For every integer threshold from zero through half the period rounded down, the recognizer receives only the graph of distinct alternatives whose smaller disagreement count is at most that threshold. It computes degree classes, histograms of common-neighbor counts split by adjacency, and refinements by the numbers of neighbors in the current classes. At successful thresholds a recognized prime class has a nonconstant internal comparison, and marking that class pointwise gives a discrete coloring of the entire graph. The cyclic shifts verified on the complete count matrix act transitively on the recognized class. At each first successful threshold the prime is also the greatest common divisor of the intrinsic final class sizes. Running the recognizer with that inferred number recovers the same class. [Threshold and class-size data](results.json)

At 73 and threshold 18, the 73 recognized alternatives have degree 20 and the other 292 have degree 12. The induced degree on the recognized class is 12. The 292 outside vertices give 146 different raw binary profiles on that class. Individualize each of the 73 core vertices and keep the ordinary outside color. One round of adjacency refinement gives 219 classes, with the outside in pairs. The second gives 365 singletons. The vectors of common-neighbor counts against the core already distinguish all 292 outside vertices directly. Full disagreement counts separately give the same intrinsic split into 73 and 292 and 365 distinct full profiles. [Named refinements and count control](results.json)

At the empty and complete thresholds, swapping two alternatives preserves every binary comparison and conjugates the designated cyclic shifts to a different subgroup. At 73, thresholds 8–10 also admit twin swaps. At thresholds 11–17 reversing only the symmetric rotation class of the supplied roster preserves every edge while reversing the shift on that class alone. The other classes keep their shift direction. This conjugation fails to preserve the simultaneous translation subgroup. The certificates therefore distinguish exact failures from an inconclusive sufficient test. [Explicit permutations](results.json)

## Independent finite symmetry certificate

At the three first successful thresholds, mark one core vertex and one of its core neighbors. Keep the first mark fixed and try every possible image of the second, chosen from the core neighbors of the first. In every case the binary neighbor-count refinement gives singletons on the whole graph. Matching those colors gives at most one candidate for each image. Checking every edge and both marks then exhausts the stabilizer of the first mark. The known cyclic shifts are transitive on its core class. [Two-mark certificates](results.json)

| Period | Candidates for the second image | Candidates extending | Order of the whole graph symmetry group | Multipliers after choosing a core origin |
| ---: | ---: | ---: | ---: | --- |
| 61 | 4 | 4 | 244 | `1, 11, 50, 60` |
| 73 | 12 | 4 | 292 | `1, 27, 46, 72` |
| 193 | 4 | 4 | 772 | `1, 81, 112, 192` |

The shift subgroup of order $p$ is unique in each of these three groups. The number of Sylow $p$-subgroups divides four and is congruent to one modulo $p$. The full-count comparison has the same four extending multipliers in each case, and the binary group already bounds its symmetry group. In the 73 case the multiplier 27 cycles the four outside translation orbits and acts on the common shift by the multiplier 27 on all five classes at once. The subgroup is therefore intrinsic even though none of these readings chooses an origin, a unit, or a handedness. [Full affine extensions and their action on the classes](results.json)

## The midpoint aligns the five classes

At threshold 18 every outside alternative has exactly two neighbors in the recognized core. The two are also its two nearest core alternatives under full counts. Let $u,v$ be that unordered pair. If $g$ is the unique intrinsic translation taking $u$ to $v$, the match is $g^{37}(u)$. Since $2\cdot37\equiv1\pmod{73}$, exchanging $u$ and $v$ gives the same match. The map respects translations and the verified multipliers. Each core member matches one alternative in each outside class, so the binary comparison gives an intrinsic phase alignment across all five. The four outside classes have no distinguished first class or invariant linear order. There is an intrinsic cyclic action, as the multiplier 27 shows. With the phase-zero core member chosen solely for indexing the certificate, the five aligned indices are `36, 113, 146, 221, 298`. [Midpoint certificate](results.json)

Shuffling the alternatives, permuting the columns and independently complementing representatives preserves every comparison under the induced relabeling. Repeating the first-threshold recognizer recovers the same core. The choice to retain that particular threshold is a scaffold. Recovery concerns permutations of the finite roster. Two distinct infinite periodic representatives differ at infinitely many places, so these permutations do not give finite changes at a single infinite solution.

## Reproduction

The period-61 pilot ran in 0.064 s at 27,256 KiB peak. The full thresholds and the two enumeration methods at all three periods ran in 2.964 s at 40,488 KiB peak. Both commands capped address space at 512 MiB. [Pilot](pilot.json) · [Results](results.json)

```sh
prlimit --as=536870912 -- .venv/bin/python -B research/ODD-RECOVERY-20261211-001/symmetry/check.py --pilot
prlimit --as=536870912 -- .venv/bin/python -B research/ODD-RECOVERY-20261211-001/symmetry/check.py
```
