# Exact physical census of disagreement counts and exchange order

The primary reading of a pair is its allowed disagreement count \(C\) together with the position of its exchange loss in the increasing list of attained loss levels. Pairs with equal losses receive the same index. The index zero denotes the first level without making any statement about its numerical value. All levels refer to the full indexed table, including comparisons between disjoint pairs. The part sizes are checked after an observation match.

## Reached controls

The first ten controls were the equal-size rank-nine collision pairs in the preceding raw count census. All ten already differ in the **ordered list of level multiplicities**, an invariant of any simultaneous map. So do all 30 pairs of physical tree representatives, which comprise 18 unordered pairs of anonymous relations. All 30 remain compatible under \(C\) plus zero flags and separate under \(C\) plus exact numerical \(d\). The full two numerical fractions also separate them.

Counting levels alone separates 22 of the 30 physical pairs. The other eight have the same number of levels. Even the unordered multiset of tie-class sizes separates all 30 of these controls. The first prior example separating the immediate two-payment observation has 33 levels on both sides. Its seventh increasing level comprises 55 pairs on one side and 50 on the other.

The damaging raw count automorphisms at ranks three, four and five no longer match. Their corresponding named pairs have loss ranks \(1\) versus \(3\), \(1\) versus \(5\), and \(1\) versus \(5\), using ranks numbered from zero. The exact multiplicity vectors, simultaneous checks and earlier symmetry pairs are in the control data. [Control records](controls.jsonl) · [Prior collision inventory](../../PAIR-FORECAST-20261215-001/census/collisions-index.json)

The independent control enumerates hidden parity incidences and counts words directly for the selected visible letters. The number of missing words removed by exchanging a pair is the count of missing words disagreeing there minus the count of those words that stay missing after flipping both letters. Missing words with equal letters are unchanged. This computes the numerical numerator of every loss before any ordering. It independently reproduced the entire \(C\) match and both ordered multiplicity vectors of every prior collision, on 30 pairs from 41 physical trees. [Direct control](direct.py)

## Why one compatible map suffices

An automorphism of the complete weak order permutes its pairs and hence induces an increasing bijection of its finite ordered set of tie classes. An increasing bijection of a finite chain is the identity. Thus a symmetry of the primary observation on one state preserves the actual numerical loss \(d\) of every pair in that state. It also preserves the exact \(C\). With the same state's missing total fixed, this preserves the fraction \(u\) of missing words disagreeing on the pair. The established two-fraction inverse implies that every such automorphism preserves the whole named relation. This argument requires no zero marker and uses no known value of the missing total in the observation. [Two-fraction inverse](../../OLD-MEETS-NEW-20261212-001/general/proof.md)

Two compatible maps between two readings differ by an automorphism of one reading. Consequently all compatible maps transport the relation if one does. Conversely, if the exact inverse fails under one compatible map, it fails under all compatible maps. No canonical-label assumption is needed.

A full relation map preserves legal offers and commutes with attaching the same rule and forgetting the two inputs. Keep the map on every surviving name and map the six fresh slots by a common ordering. This carries the whole successor relation, so its raw table and its exchange order also match under that same map. Uniform first-name and uniform legal-partner draws can then be coupled under the evolving map. The coupling gives identical anonymous tapes and spends corresponding opening names together, so it preserves the complete-replacement event and the conditional tape law whenever that event has positive probability. This conclusion concerns the opening ranks whose full relation recovery has been verified and allows arbitrary continuations from them.

## Cover and comparison

The generating cover stores the typed physical incidence tree with each knot labeled by its remaining live count. Living names supplied by the same knot have actual exchange symmetry. Every legal supplying-knot pair is expanded, and isomorphic typed trees are merged by the exact tree code. This is the same complete cover established by the earlier proof. It certifies every reachable opening and every outgoing offer, with the named multiplicity counted on each physical tree representative. These counts are coverage, with no inferred distribution of the representatives. [Physical cover and exact arithmetic](../../TWO-COUNTS-20261212-001/tree/check.md)

The matching code first uses the histogram of the joint pair labels as a necessary filter. Its compact hash only locates candidate representatives. Even a hash collision must pass exact histogram comparison and whole-table matching. The matching quotients by transpositions preserving the actual observed array, an intrinsic relation on its names. Every within-class permutation preserves the whole array and, by the finite-order argument, the primary relation. Exact matching retains class multiplicity, its internal label and all external labels. Row signatures prune candidates and backtracking tests all necessary class placements until a map is found or all fail. Candidate maps are checked against the two exact fractions under the same correspondence.

The primary matcher uses only the complement count \(2^{N-1}-C\) in place of \(C\) and the increasing level indices of \(d\) in place of the numbers themselves. A common-denominator calculation is used internally to order the fractions exactly. The only further use of numerical fractions is the full-relation check after matching. The census stores compact digests and pointers to earlier representatives, keeping only a bounded cache of measured tables.

| Opening rank | Typed trees | Primary reading classes | Classes including part sizes | Anonymous relations | Named legal pairs on representatives |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 1 | 28 |
| 1 | 1 | 1 | 1 | 1 | 66 |
| 2 | 2 | 2 | 2 | 2 | 240 |
| 3 | 6 | 6 | 6 | 6 | 1,140 |
| 4 | 21 | 21 | 21 | 21 | 5,796 |
| 5 | 78 | 78 | 78 | 78 | 28,264 |
| 6 | 304 | 303 | 303 | 303 | 140,456 |
| 7 | 1,239 | 1,221 | 1,221 | 1,221 | 707,434 |
| 8 | 5,254 | 5,074 | 5,074 | 5,074 | 3,610,348 |
| 9 | 22,945 | 21,548 | 21,548 | 21,548 | 18,617,978 |
| 10 | 102,577 | 93,217 | 93,217 | 93,217 | 96,672,772 |

There was no relation collision through rank ten. At the stress rank, 9,360 physical representatives joined an already seen observation class and every such match carried the exact relation. The observed ranks suffice to transport all current offers and the entire marked successor on this finite opening range. The finite census leaves the comparison at higher opening ranks unresolved.

## Reproduction

Run from the repository root.

~~~sh
timeout 30s prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/census/check.py --controls
timeout 30s prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/census/direct.py
timeout 45s prlimit --as=536870912 -- python3 -B research/ORDER-EXCHANGE-20261215-001/census/check.py 7
timeout 100s prlimit --as=1073741824 -- python3 -B research/ORDER-EXCHANGE-20261215-001/census/check.py 9
timeout 225s prlimit --as=1610612736 -- python3 -B research/ORDER-EXCHANGE-20261215-001/census/check.py 10
~~~

The control arithmetic took 0.07 seconds. The independent one-pair pilot took 0.12 seconds and the full independent replay took 2.08 seconds at 23 MiB. The rank-seven pilot took 0.73 seconds at 52 MiB. The full comparison through rank nine took 24.49 seconds at 144 MiB. The rank-ten stress run took 140.40 seconds at 343 MiB and reproduced the exact through-nine prefix. [Through-nine data](through-nine.jsonl) · [Through-ten data](through-ten.jsonl)
