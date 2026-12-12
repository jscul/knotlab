# Missing-word growth census

The census follows the [frozen instrument](../instrument.md). “With deletion” means that removing any one written knot must free the entire measured list. Every list already has to pass K1–K3, including forgetting any one measured name. Column counts distinguish the current physical record from the chronological sequence that produced it.

## Coverage

| Written knots | Every reading, four names | Every reading, four names, without deletion | Some reading, four names | Some reading, three names |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 |
| 2 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 |
| 3 | 1 / 1 | 1 / 1 | 1 / 1 | 1 / 1 |
| 4 | 1 / 3 | 1 / 3 | 1 / 3 | 1 / 3 |
| 5 | 2 / 9 | 2 / 9 | 3 / 18 | 1 / 3 |
| 6 | 2 / 30 | 2 / 30 | 7 / 99 | 1 / 3 |
| 7 | 3 / 114 | 3 / 114 | 28 / 690 | 1 / 3 |
| 8 | 3 / 480 | 3 / 480 | 109 / 4,155 | 1 / 3 |

Each cell is **current records / chronological histories**, with names considered up to renaming. A current record forgets knot birth order. A chronological history preserves that order. A distinction occurring once can be exchanged with any other available distinction with the same making knot, so a move is determined up to renaming by its one or two making knots. No legal meeting uses two distinctions from one making knot. The literal chronological enumeration independently matches the quotient count at each size.

Every reached record through eight knots has an eligible reading and a legal continuation. For every-four, the first eight width sets are `4`, `6`, `7`, `9`, `10 or 11`, `12 or 13`, `13 or 14`, and `15 or 16`. Both every-four rules produce exactly the same readings and offers over this range. The some-four widths are `4, 6, 7, 8, 9, 10, 11, 12`. The some-three widths are `3, 4, 4, 4, 4, 5, 6, 6`. A complete reading of `n` knots of arity `k` after `m` meetings has width `(k−2)n+2−m`. The [counts](counts.json) include width sets, numbers of readings and the two kinds of legal moves per size.

## Which written knots suffice to decide an offer?

**Every reading, four names.** At each reached record, two available names are offered together exactly when their distinct making knots share a name and have no third knot sharing a name with both. At three written knots, requiring just different making knots or requiring just a shared name already gives a false offer. In the arbitrary four-knot chain in the controls, the two end knots have an offer despite sharing no name.

**Some reading, four names.** Different making knots is already insufficient at five written knots. Use the birth sequence `(0,1,2,3)`, `(0,4,5,6)`, `(1,4,7,8)`, `(2,5,9,10)`, `(3,7,11,12)`. Available names `6` and `8` have different making knots that share name `4`, yet every complete reading's two missing words agree on `6` and `8`. Conversely, at four knots the first four written knots in this sequence offer a pair from the third and fourth making knots, which share no name. Both directions of disagreement with the shared-name test are reached.

**Some reading, three names.** The actual offers equal the different-making-knots rule at each reached record. The control history through nine written knots keeps an inherited binding. It uses three successive meetings after the first one-input birth, then two one-input births followed by two meetings. Only the one-input births increase the width.

Common membership of two names supplies no further criterion. The instrument puts every available name into every candidate list. Already the seed refuses a pair of its names although both belong to its reading.

## First failed inheritance

Start on `(0,1,2,3)` and add `(0,4,5,6)` on one input. Meet on `(1,4)`, then `(2,7)`, then `(5,8)`, adding `(1,4,7,8)`, `(2,7,9,10)`, and `(5,8,11,12)`. The three meetings use the three distinct pairs among the first three making knots. Each pair is opposite in a complete reading immediately before its meeting. To inherit one reading would require a single assignment of two letters to those three making knots in which all three pairs differ.

Direct composition with the new written knot and forgetting one spent name leaves `1, 1, 2, 2, 0` inherited readings in the five prefixes. The same prefixes have `1, 1, 3, 4, 5` complete physical readings. A sixth knot can meet on `(3,9)`, giving eight complete physical readings and still no inherited sequence. The first failure is at five written knots, with two failing chronological histories out of 18. At six, seven and eight knots the counts of failed chronological histories are `18`, `170`, and `1,154` respectively. These counts exhaust the finite range and assign no scheduling weight.

With either “some reading” rule, the three-knot prefix already has no current inherited choice that can receive every legal next pair. The two inherited orientations assign the three making knots `010` and `011`, up to complement. The next pair may use any two makers. The every-four rule has no such obstruction in the census.

## Physical omissions

In the reached every-four history `(0,1,2,3)`, `(0,4,5,6)`, `(1,4,7,8)`, `(2,9,10,11)`, remove the second written knot. Retain the two makers in each queried pair and recompute availability. Pair `(3,9)` remains offered, and previously refused pair `(3,7)` becomes offered. The existing distinction shared by the makers survives in each pair. The omitted knot had supplied a shared name with each maker of `(3,7)`.

The equality of the every-four rules does depend on the reached family. On the arbitrary record `(0,1,6,7)`, `(0,2,8,9)`, `(1,3,4,5)`, `(2,3,4,5)`, the omission requirement leaves no complete reading. Omitting the requirement offers all pairs between the first and second makers. It admits the reading of `(1,2,6,7,8,9)` with missing words `010011` and `101100`. The six-knot arbitrary record in the [controls](controls.json) reverses the effect. Only names `11` and `12` are available, and the six complete readings all make them opposite. The two additional readings without the omission requirement make `11` and `12` agree, so the deletion-free comparison refuses the former offer. In that record, any two written knots share at most one name.

## How the census was checked

In the auxiliary graph, each written knot is a node and each twice-used name is a link between its two makers. A node's degree and the knot arity determine how many names belong only to that maker. Thus relabelling this graph with link multiplicities is equivalent to renaming the written system. Exact minimization over permutations within invariant refinement classes identifies the current records.

For complete readings, the reducer enumerates two-letter assignments to making knots up to global complement. The links with different letters at their makers must form a connected acyclic graph through all written knots (a spanning tree in the literature). Hide those names. Each other name is assigned the letter of its maker or the common letter of its two makers. This is one missing word, and its complement is the other.

For the deletion-free comparison, the second reducer directly enumerates every set of shared names that can be hidden. In a connected acyclic component of hidden names, removing leaf knots successively forces the letter on the remaining hidden name if all other letters at that knot are fixed to the same value. At the end a conflict occurs precisely when each knot's measured letters agree with a local letter and these local letters alternate across all hidden names. A measured name with makers on both letters makes that conflict impossible. A cyclic hidden component always completes. Keep a spanning choice of hidden links with one cycle, fix the other hidden letters, and solve the attached branches toward the cycle. On an even cycle alternate its letters. On an odd cycle use equal consecutive letters at one knot opposite a letter off the cycle at that knot, and alternate everywhere else. There is a letter off the cycle because the arity is at least three. A component forbidding a word on a proper subset of the measured names fails K2. A component strictly smaller than the entire record keeps its prohibition when a written knot outside it is removed, failing the physical omission requirement.

The independent literal method builds the exact binary truth table of the whole written system, existentially forgets each candidate set of names, forgets every measured name in turn for K2, and repeats projections with each written knot omitted. Once a projected table is full, projecting it further stays full. The literal method agreed with both reducers in all 187 variant-and-record cases through eight knots. A separate direct truth-table join checks the inherited reading in the cyclic and ternary controls. The canonical `knotlab check` checks 14 selected readings under forgetting and checks their lists under 66 individual physical omissions.

### Reproduce

```sh
ulimit -v 524288
python3 -B research/WORD-GROWTH-20261211-001/census/census.py \
  --max-size 8 --literal-size 8 \
  --output research/WORD-GROWTH-20261211-001/census/counts.json
PYTHONPATH=tools python3 -B research/WORD-GROWTH-20261211-001/census/controls.py \
  --max-size 8 --knotlab \
  --counts research/WORD-GROWTH-20261211-001/census/counts.json \
  --output research/WORD-GROWTH-20261211-001/census/controls.json
```

The five-knot pilot took 0.05 seconds and the optimized seven-knot pilot took 1.61 seconds. The complete eight-knot census took 62.37 seconds and used 169,956 KiB at peak under a 512 MiB memory cap. The independent chronological and literal controls, including the canonical checks, took 7.32 seconds and used 31,224 KiB at peak. The eight-knot census includes all legal chronological choices of makers. The nine-knot ternary history is a single larger control.
