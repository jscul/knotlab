# Exact E8 tracking controls

The tracked rule and the physical projection agree on every missing word and every offered pair in eight specified legal histories. The runs check 59 prefix occurrences, including 27 distinct physical rosters, and compare 20,006 pair entries. The longest history has thirteen knots and 56 available names. These cases test the update formulas and deterministic counts. They establish no sampling frequencies or asymptotic rate.

## Two computations

On the physical route, use the published decision-diagram projection. Each written eight-name knot allows the odd totals and both constants. Conjoin the physical relations and existentially hide each name used twice. The complement of the result is the full set of missing words. For each candidate pair, traverse the two complementary assignments to the pair, requiring the same assignments to all other available names. This recovers the menu from the literal missing set. As small controls, explicit assignment enumeration verifies all 4,352 visible words at one and two knots. Physically appending each of the 94 possible next knots in those two rosters also recovers their menus. Eleven single-knot omissions from the paired-release roster each make the original available names free. [Projection code](../../LIVE-READING-20261211-001/replay/diagram.py)

On the tracking route, store the arbitrary Boolean predicate `B` as an exact table on the untracked names and one whole-collection parity per tracked collection. A word is missing when `B` holds, every group is mixed, and each marked released pair is mixed. Compare the compiled missing formula with the physical projection by equality of their reduced diagram roots. Independently compute the tracked menu from the predicate table and the group memberships. The table reaches sixteen arguments.

The following changes are checked at every write. Here `W` sums group size minus two, `g` counts tracked names, `z` counts untracked names, `P` counts marked released pairs, `K` counts collections, and `d` counts newly released pairs at the write.

| Inputs | ΔW | Δg | Δz | ΔP | ΔK |
|---|---:|---:|---:|---:|---:|
| Same group of size `s` | `6−s` | `6−s` | `s−2` | 0 | 1 if the old collection survives, 0 otherwise |
| Different groups in one collection | 2 | `4−2d` | 0 | `d` | 0 |
| Different collections | 2 | `4−2d` | 0 | `d` | −1 |
| A group and one untracked name | 3 | `5−2d` | −1 | `d` | 0 |
| Two untracked names | 4 | 6 | −2 | 0 | 1 |
| The two names of one marked released pair | 4 | 6 | 0 | −1 | 1 |

All six input types occur. Same-group writes cover sizes three through six and both survival and removal of the previous collection. A write across different collections can release a pair and a write across groups of one collection can release two. Each write adds four available names. The prefix checks include exact telescoping identities for `W` and `z`, the bound on merger count, the within-group and released-pair offer count, and the quadratic upper bound on the sum of the squared tracked name counts by collection. A same-group write preserves total `W=7` while lowering the largest collection's contribution from seven to four. A thirteen-knot continuation has one collection with group sizes three, three, and five. That collection has eleven names and contributes five to `W`, so the positive excess of `g` over `2W` can occur in a legal history.

## How the missing set factors

Factorization at a specified set of names is tested by intersecting the two existential margins of the **missing** set, one on those names and one on the rest. Equality with the missing set establishes the factorization. The direct allowed projection onto the small factor names is free in the positive controls.

At four knots in the paired-release history, the two tracked collections have names `9–13` and `20–25`. Multiplying the missing margins across the second collection admits the spurious missing word `00001000010001000001`. Keeping only the XOR of the two collection parities similarly admits `00001000010000000001`. It has the same untracked letters and total collection parity as a missing word, and passes the mixed-group tests. Both words are actually allowed. The order of bits in these words is `3,4,5,6,7,9,10,11,12,13,16,17,18,19,20,21,22,23,24,25`.

At eight knots in that history, one write releases `(12,13)` and `(24,25)`. Each factors and has exactly the two mixed words in its missing margin. A later two-untracked write and a subsequent merger preserve both pairs. The physical trial write using `(12,24)` yields a free relation at eight knots and again at nine. After spending `(12,13)`, the fresh six `62–67` factors with weights two and four in its missing margin, and a trial crossing `(24,62)` still yields a free relation.

In the untracked-release history, at six knots the two seed names `(6,7)` already form an exact mixed factor while still in `z`. The marked released pair in that roster is `(12,13)`. Spending `(6,7)` follows the two-untracked rule and introduces its own mixed even six. A separate control writes within a tracked three. Its one leftover cannot be mixed, and the new six again factors with weights two and four.

## Reproduction

Run from the repository root. The capped pilot took 0.05 seconds and 17,780 KiB peak resident memory. The full run took 1.27 seconds and 65,768 KiB peak resident memory. The recorded histories share prefixes, and the run is a finite control on selected histories.

```bash
prlimit --as=402653184 python3 -B research/RANDOM-WIDTH-20261211-001/controls/check.py --pilot
prlimit --as=402653184 python3 -B research/RANDOM-WIDTH-20261211-001/controls/check.py --output research/RANDOM-WIDTH-20261211-001/controls/results.json
```

The [results](results.json) contain the chronological knot lists, menu and missing-set counts, tracked groups and predicate sizes, count changes, and counterexample words.
