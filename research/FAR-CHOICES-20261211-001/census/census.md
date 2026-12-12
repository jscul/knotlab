# Finite census and matched distant alterations

Every available name can take a one-input birth. A meeting is offered if every missing word of every complete reading gives its two available names opposite letters. A complete reading passes K1–K3 and frees its entire measured list after any one written knot is omitted. The census follows the [frozen comparison](../instrument.md).

## Short histories

| Written knots | Current records up to renaming | Chronological histories up to renaming | Direct truth-table checks |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 1 |
| 2 | 1 | 1 | 1 |
| 3 | 2 | 3 | 2 |
| 4 | 3 | 13 | 3 |
| 5 | 8 | 81 | 8 |
| 6 | 14 | 581 | 14 |
| 7 | 38 | 5,045 | 38 |
| 8 | 88 | 49,781 |  |

All 155 reached records agree with the proposed separating-name test. Set aside just the join recorded for a shared name. Mark the name if its two makers are then disconnected in the auxiliary record. A pair is offered exactly when their makers are joined by an odd sequence of these names. The census counts physical offers individually, with each unordered pair of literal names counted once. Generating the next record can then use one representative per choice of makers because available names of a single maker are interchangeable. Current-record isomorphism forgets birth order. A chronological history preserves it.

Dropping the physical omission requirement leaves the whole family of eligible readings and the physical roster unchanged in all 155 records. At sizes one through seven a direct truth table independently checked every candidate measured list, every erased measured name and every omitted written knot. Size eight used the two previously validated reductions and an independent test of which shared names separately disconnect their makers. The [counts](counts.json) include the width and roster counts by size and literal sequences for two early discriminators.

The first nonadjacent offer includes names `8` and `10` in the four-knot record `(0,1,2,3)`, `(0,4,5,6)`, `(1,7,8,9)`, `(4,10,11,12)`. Its makers are three shared-name steps apart. Append the meeting `(2,7,13,14)` to this record. The same two makers remain three steps apart, the same names remain available, and `(8,10)` is refused. The new knot joins the old pair of makers that shared name `1`, so the three-step sequence between the queried makers now crosses a completed cycle.

## A distant alteration at the same separation

Both larger controls start by growing a single chain by one-input births. Mark one available name at the middle maker and one at each end maker. Those designations are used only to query the actual roster. Both pairs share the same middle name. Each end has the same number of shared-name steps to it. A single literal meeting uses available names of two adjacent makers on one side, far from all three queried makers. It preserves the old shared name between them. Every ordinary shared-name step count between every two original makers remains unchanged.

| View radius | Equal maker separation | Original knots | Distant input pair | Pair that changes from offered to refused | Pair that stays offered |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 7 | 15 | `(11,14)` | `(23,1)` | `(23,43)` |
| 2 | 9 | 19 | `(14,17)` | `(29,1)` | `(29,55)` |

The two radius views in each altered record are isomorphic. The isomorphism fixes the shared middle name and exchanges the two queried end names. The views include the full lists of names at each in-range knot and a count of each name's occurrences in the entire record, including a second occurrence outside the view. All altered makers are farther from the queried makers than the radius. Actually removing the distant written knot restores the refused offer and leaves the other offer in place. This test recomputes availability and all readings for the altered physical record.

On the *same measured list* of each individual complete reading, removing any one written knot frees the list. That fixed-list check is performed separately by literal signed elimination. Each larger record has an available name at every maker. The [hidden-component calculation](../../WORD-GROWTH-20261211-001/proof/readings.md) then also gives omission-free equality on these records. A component that forbids a word and passes K2 must contain every available name and therefore every maker. Reversing the order of the physical record and applying a fresh renaming of all literal names preserves the complete readings when mapped back, the two queries and their decisions.

The controls perform the still-offered long meeting and a subsequent one-input birth on a fresh name it produced. The exact joins of the earlier projected relation with only the new knot carry the chosen reading through both actual moves. The first inherited step can forget either spent name. The earlier measured list retains its exact two missing words after these two births, and all its earlier individual physical omission tests still free that list. Each endpoint of the controls has one balanced allowed state from assigning two 0s and two 1s per knot as it is born. A direct test flips each name alone at that state and preserves every physical knot, covering 53 names at radius one and 65 at radius two.

## Exact checks and bounds

The short generator imports the [published missing-word census](../../WORD-GROWTH-20261211-001/census/census.py) for the complete-reading, hidden-component and literal methods. The auxiliary graph records one link for each shared name and the degree of each written knot determines its available names. Isomorphism is exact minimization within refinement classes. The independent separating-name test recomputes reachability with each shared name individually set aside.

The large controls independently eliminate hidden Boolean names from the signed clauses of the literal four-name not-all-equal relations. The earlier full-omission classification fixes the complete-reading width. They try every measured list of that width containing all available names, verify K1–K3 on the exact projected clauses, and check each physical omission for each passing reading. The [literal data](matched.json) record the views, recodings, missing words, inherited readings and omissions. A four-knot chain and its five-knot successor passed the canonical `knotlab check`, with all nine individual physical omissions checked.

A separate trace always takes a one-input birth on the oldest available name. The trace uses zero meetings, and every name is eventually spent in its infinite continuation since the number of names introduced before it is finite. Every particular offered meeting then expires. This gives a fair order with zero meetings under the continuously-offered-action definition. The finite counts and hand-chosen matched controls carry no estimate of how often such events occur under uniform roster draws.

```sh
ulimit -v 524288
python3 -B research/FAR-CHOICES-20261211-001/census/roster_census.py \
  --max-size 8 --literal-size 7 \
  --output research/FAR-CHOICES-20261211-001/census/counts.json
PYTHONPATH=tools python3 -B research/FAR-CHOICES-20261211-001/census/matched_controls.py \
  --radius 1 --radius 2 --knotlab \
  --output research/FAR-CHOICES-20261211-001/census/matched.json
```

The six-knot pilot took 0.11 seconds. The final short census took 3.02 seconds and used 183,900 KiB at peak under a 512 MiB cap. The radius-zero pilot took 0.09 seconds, and the larger matched controls took 1.36 seconds and used 17,120 KiB at peak.
