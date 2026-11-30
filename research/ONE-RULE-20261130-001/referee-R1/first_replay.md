# The first bound triple through two rounds

The first sampled start has knots `(0,1,2)`, `(0,3,4)` and `(1,5,6)`. Independent ordinary growth recovers the same ordered supports at rounds 1 and 2. Reading the majorities of `(0,5,6)`, `(1,9,10)` and `(2,3,4)` gives exactly the six not-all-equal words in each round. The complete records agree field for field with the [saved first-hit replay](../post/first_hit.json). The [independent tables](first_replay.json) record word counts, deletion witnesses and locality witnesses. In a witness integer, bit `i` records distinction `i`.

| Check | Round 1 | Round 2 |
| --- | ---: | ---: |
| Distinctions | 15 | 27 |
| Assignments read | 32,768 | 134,217,728 |
| Allowed states | 5,130 | 5,115,636 |
| Word counts from `000` through `111` | `0, 855, 837, 873, 873, 837, 855, 0` | `0, 855117, 833004, 869697, 869697, 833004, 855117, 0` |
| Necessary laws, numbered from zero | `0, 1, 2, 4` | `0, 1, 2, 4` |
| States added for each of `000` and `111` upon deleting each necessary law in turn | `279, 279, 261, 279` | `279288, 276048, 254664, 277668` |
| Comparisons of a block majority with a single knot | 21 | 39 |
| Comparisons in which a knot determines the majority | 0 | 0 |

Each locality comparison has two allowed states that agree on every distinction of the knot and disagree on the block majority. Fixing the values of any one of the four necessary knots loses at least one of the six words for every feasible fixing. For each other knot in either round, every feasible fixing preserves all six words. The three blocks fail the strict test at `(1,5,6)`, `(2,9,10)` and `(0,3,4)`, respectively. [Deletion and locality tables](first_replay.json)

The round 1 catalogue starts from 455 blocks. Of those, 445 pass the single-knot locality test. They yield 1,311,323 disjoint triples. Exactly two exclude `111`, and each has exactly the required six words and needs the same four laws. The other triple reads `(0,9,10)`, `(1,3,4)` and `(2,5,6)`. The independently sorted order, support and deletion results agree with the two saved examples. [Catalogue evidence](first_replay.json) · [Saved first chunk](../out/maj_0.jsonl)

## Four laws suffice

The three starting laws and `(2,9,10)` on the nine read distinctions give the same six words on 162 allowed states, 27 per word. The four laws are sufficient together and necessary separately even in the full rounds. They form the unique smallest subset of the round laws giving the same binding with these blocks fixed, since an omitted necessary law admits a forbidden word even if all other laws are kept. The birth shares distinction `2` with `(0,1,2)`. That knot shares `0` with `(0,3,4)` and `1` with `(1,5,6)`.

Suppose all three majorities are `t`. If distinction `0` takes the opposite value, majority on `(0,5,6)` forces `5` and `6` to be `t`. The law on `(1,5,6)` then forces `1` opposite to `t`. In the same way, `1` opposite to `t` forces `2` opposite to `t`, which in turn forces `0` opposite to `t`. Thus either all or none of `0,1,2` take the value opposite to `t`. Both possibilities violate the first law.

The four laws can be supplied together as eight fixed three-place clauses. Deleting each clause individually allows at least one missing word, and the three majority readings on this fixed system still pass the single-knot test. The canonical checker also reproduces the six-word image directly from the clauses and majority definitions after forgetting the nine input distinctions. Removing the law corresponding to the birth frees all three readings and changes the canonical verdict. This fixed system matches the semantic tests. The grown replay additionally establishes that ordinary growth supplies one of the needed laws on this start. Selection of the three blocks by growth and a further step require their own evidence. [Fixed system and controls](first_replay.json)

## What projection guarantees

Each birth puts a not-all-equal law on older input distinctions and uses at least one fresh distinction of its own. The fresh distinctions of different births are disjoint. Every old state satisfying the chosen old laws can therefore extend through the next round, choosing a fresh value opposite to the old inputs when those inputs are all equal. Any new allowed state restricts to an old allowed state because the old laws remain present. This gives the same projection onto all old distinctions even when an old law is deleted at fixed supports. Deleting a later law also preserves this projection. It follows that the three old majorities have the same image, the four old law deletions have the same effects on that image, and the six new laws cannot become necessary for this image.

There are 729 to 1,296 extensions per assignment of the 15 old distinctions before the old laws are imposed. These counts weight the round 1 assignments to recover the full round 2 word counts and the additional word counts for every single old-law deletion. The counts vary with the assignment, so preservation concerns the set of words. [Extension tables](first_replay.json)

A locality witness at an old knot carries over because both old states extend. At a new knot, a reading of old distinctions is determined by that knot precisely when it is already a function of the birth's old inputs on the old allowed states. Any two old states agreeing there can be given the same fresh values at that birth. The projection result alone therefore leaves the comparisons with newly born knots to check. As a control, on the same start no starting knot determines whether `3` and `5` differ, but the first round's `(3,5,7,8)` does. For the three block majorities all the new-knot comparisons were checked directly. [Locality witnesses and control](first_replay.json)

## Replay

The [script](first_replay.py) reuses the previously independent [growth rule](../../NAE-LAYER-20261127-001/referee-R1/growth_rule.py) and compares the resulting support order with both stored stages of the first-hit record. It uses integer masks to enumerate the full state sets and all one-law deletions, and exact bit sets for the first stage's entire majority catalogue. The timing prefix read 1,048,576 assignments under the same configuration as the full run. Run these commands from the repository root.

```bash
ulimit -v 2097152
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /usr/bin/time -f 'elapsed=%e s peak_rss=%M KiB' .venv/bin/python -B research/ONE-RULE-20261130-001/referee-R1/first_replay.py --pilot
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /usr/bin/time -f 'elapsed=%e s peak_rss=%M KiB' .venv/bin/python -B research/ONE-RULE-20261130-001/referee-R1/first_replay.py > research/ONE-RULE-20261130-001/referee-R1/first_replay.json
```
