# Exact finite controls for shared marks

[The summary implementation](summary.py) and [the literal checker](check.py) compare two calculations on the same physical constraints. The summary enumerates each block’s local words, requiring all incident ports with the same name to take one value. A mark is pinned once, where its distinction is introduced. For a specified marked word the summary collects its allowed port words as a mask. It retains the family of ordinary masks and the family obtained by forgetting each mark in turn. The latter is formed with either one local pin released or one child’s erasure family in use. All children have the same remaining number of levels. The literal checker independently generates one flat Boolean formula and calculates each mask by satisfiability under the retained pins. For the addressed examples it verifies the entire roster against the [archived flat generator](../../../experiments/LEVEL-REACH-20261114-001A/LEVEL-REACH-20261114-001A-E001_level_reach/codex/pattern.py).

The mask bit with index $\sum_i p_i 2^i$ stands for port word $(p_0,p_1,\ldots)$. A zero ordinary mask means some marked word has no extension. A zero erasure mask means some proper projection still excludes a word. A nonzero ordinary mask witnesses coexistence. The cost check compares the entire map of least costs per pair of mask families and endpoint flags with the map found by exhaustive placement of physical marks.

## Addressed not-all-equal laws

Two records from the [archived addressed list](../../DECIDE-SMALL-20261117-001/patterns.jsonl) were replayed at common depths 1–4. The exhaustive comparison covered every choice of up to three marked distinctions at each depth, respectively 8, 64, 576 and 4,992 choices per record. Arbitrary side placements were included. Further four-mark checks used a level-one mark, two level-two marks and a bottom mark. The two endpoint requirements tested at depths 2–4 were level one with the bottom and level one with level two.

| Archived draw | Physical knots at depths 1–4 | Least size at fixed levels 1 and 2, cutoffs 2–4 | Least size from level 1 to bottom, cutoffs 2–4, budget 3 |
| --- | --- | --- | --- |
| 925 · `f0fcdfa991331463` | 1, 7, 19, 43 | 3, 3, 3 | 3, none, none |
| 3506 · `4b6598db322122d0` | 1, 7, 23, 55 | 3, 3, 3 | 3, none, none |

Each fixed-level witness had six allowed words and passed K1–K3 in `knotlab`. The word “none” in the table means there is no bond through the tested budget. Draw 3506 also gives a direct failure of using a free bottom. At cutoff four the four bottom marks `0011, 0100, 1011, 1100` admit exactly the six words with two 1s. Omitting the knots written by bottom blocks releases all 16 words while retaining the knots written by their parents. At cutoff two the corresponding omission releases four of the ten missing words.

## Recursive law and absent reading

The [three-child recursive example](../../../proofs/BRANCH-DEPTH-20261112-001B/BRANCH-DEPTH-20261112-001B-P001_bounded_depth/proof.md) writes `NAE(a,c,y)` and passes `(x,a,c)`, `(y,c,b)` and `(b,y,x)` to its children. Independent expansions agreed through four layers, both with free pending calls and with a replacement not-all-equal rule on each pending call’s ports. At two layers all 232 placements through size three were compared in each version. At three and four layers explicit placements included marks on different calls and root ports passed by identity. With free pending calls, the word relation on `c, 0/x, 00/y` had six words and passed all three canonical tests at both layers. With replacement knots on pending calls the unmarked root mask followed 219, 195, 129, 0. With free pending calls it was 255 at every tested layer.

The [growing and absent examples](../../../proofs/BRANCH-DEPTH-20261112-001A/BRANCH-DEPTH-20261112-001A-P001_forgetting/proof.md) distinguish minimum costs from absence. One tested physical chain writes `NAE(q_i,q_(i+1),z_i)`. For shared ends `q0,z_s`, the exact minima at depths 0 through 4 were 3, 4, 5, 6 and 7. Each finite check included another copy beyond the target. The negative control has a local not-all-equal knot at every tested depth and does not use `q0` in any physical constraint. Any measurement containing `q0` therefore factors into both values of `q0` times the measurement on the other names. This rules out a bond containing `q0` at every depth of that control.

## Losing simplifications

| Control | Exact answer | Answer after the simplification |
| --- | --- | --- |
| Alternative costs alternate between `(1,2)` and `(2,1)` | The minimum is 1 at every height | Taking both suprema first gives 2 |
| Two required factors alternate between `(0,∞)` and `(∞,0)` | The sum is infinite at every height | Each factor separately reaches 0 |
| A coordinate adds 1 each height while another remains infinite | Increasing finite costs and constant absence have different finite support | Both suprema are infinite |
| `t=x` versus `t=x XOR y XOR z`, with child marks `x,y,z` | Both ordinary families are `{1,2}`. Erasure families are `{1,2,3}` and `{3}` | Ordinary families alone identify the two cases |

On adding the parent mark `t`, each example in the last row has eight allowed words. `knotlab` gives K1–K3 `(true,false,true)` for equality and `(true,true,true)` for parity. The arithmetic examples are recurrences with explicit initial values. They test the common-height arithmetic independently of what the addressed law realizes.

## Reproduction

From the repository root, with the existing `.venv` containing NumPy and PySAT, run the pilot before the full check. The limit is 512 MiB of virtual memory. Restricting BLAS to one thread leaves room for the solver and the direct projection in that cap.

```sh
prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tools \
  .venv/bin/python -B research/BOUNDED-REACH-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tools \
  .venv/bin/python -B research/BOUNDED-REACH-20261211-001/controls/check.py
```

The [pilot](pilot.json) took 0.28 s and peaked at 42,860 KiB. The [full run](results.json) took 2.01 s and peaked at 60,348 KiB. These are exact checks on the listed finite systems and cost budgets. Unbounded decision claims require the separate mathematical arguments.
