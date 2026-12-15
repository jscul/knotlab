# Both sets of group counts can agree while the next odds differ

Start at the saved 56-name preparation `01`, where the two contributions use the first and second preparation choices, respectively. Compare the following two legal histories of two draws. Both pass the earlier first-use test. The first draw stays whole and issues names 81–86. At draw two, using 81 separates old survivors. Using 27 with the same older partner at that point leaves the old survivors together. The second draw issues names 87–92 in either test. Both histories occur in the bank of 230 successful first-use classes. [Saved preparation and test](../../RENEWED-USE-20261214-001/census/check.md)

| History | First payment | Second payment | Parts after the second payment | Next pairs separating old survivors | Next separation chance |
| --- | --- | --- | --- | ---: | ---: |
| Left | (18,51) | (24,81) | 62 and 2 | 1,166 | 583/976 |
| Right | (24,75) | (18,81) | 62 and 2 | 1,214 | 607/976 |

The same bijection from left to right preserves every current permission, all physical issuing groups, all operational groups, and their intersections. Exchange 19 with 25, 20 with 26, and 52–56 with 76–80 in order. Send 75 to 51 and fix every other available name, including both sets of newly issued names. The two-name part is {19,20} on the left and {25,26} on the right. [Full map and named groups](results.json)

The 62-name part has 1,891 legal pairs, each with weight 2/(64 × 61). The separate pair also competes with its own weight 2/64 and separates no old survivors. Under the map, 868 pairs score in both histories, 298 only on the left, 346 only on the right, and 379 in neither within the 62-name part. The right gains 48 successful pays in total, giving an exact difference of 3/122. [Every changed issuing-group pair](results.json)

## What the group counts leave out

In the 62-name part both histories use the same form of restriction. If the two surviving guard letters differ, either parity of the four participating mixed groups is available. If both guard letters equal *b*, the total parity of those four groups must equal *1−b*. Direct inspection of the 64 possible assignments to the two letters and four parity bits gives 48 assignments in either history. The full missing-word count also agrees, at 735,550,371,763,200,000.

| History | Surviving guard pair in the 62-name part | Groups whose parities enter the guard condition |
| --- | --- | --- |
| Left | 25, 26 | 60–62, 64–68, 70–74, 75–80 |
| Right | 19, 20 | 35–38, 41–44, 46–50, 51–56 |

The map preserves the groups but changes which of them participate in the condition on the matched guard. For example, 27 is outside that condition in both histories. Paying 27 with 35 changes one participating letter only on the right. The two required old completions then force the guard letters to be opposite there. The matched meeting `(6,25)` on the left and `(6,19)` on the right was offered in both and is lost only on the right. Paying 27 with 64 instead forces opposition only on the left and loses the same watched meeting only on that side. These opposed outcomes arise with identical actual payers across each comparison. The distinct probabilities certify distinct complete relations under any renaming. [Exact paired-draw check](check.py)

## Which bank produced the witness

The 36 saved three-payment successes have eight distinct two-payment histories. Adding the first alternatives with paid second draws in the literal and reviewed replays gives 121 distinct histories. This bank yields 555 simultaneous matches. All have exactly equal next separation odds and all 555 are complete logical copies. The matching by group order verifies equality in 490 cases. Aligning the ordered factor descriptions supplies the remaining 65 bijections, each checked again on both groupings. Among the eight actual histories, all 12 qualifying comparisons are copies. The four actual `00` histories have chance 1181/1952 and the two actual histories in each of `01` and `10` have chance 157/244. The initial bank has zero matched noncopies and zero unresolved simultaneous comparisons.

The nominated `00` control starts with `(35,36)` or `(59,60)` and uses `(18,81)` in both. It gives chances 1181/1952 and 607/976. It matches permissions and the physical issuing groups. Its operational sizes differ, including five singles and two triples in the larger part on the first route, and two singles and three triples there on the second route.

The extension reproduces 86, 56, 56 and 32 qualifying first-use classes in `00`, `01`, `10` and `11`, with the saved exact masses. Of these 230 classes, 221 lie outside the initial bank. The `01` difference is between two of those 221 first-use histories. Both first draws and both second draws in the witness are ordinary legal offers in whole parts of 56 and 60, respectively. Each named stem therefore has weight 1/2,725,800 from its prepared start. The comparison does not require the later draw to pass the stronger second-use substitution test. The extension stops at the verified difference, leaving other extension matches unclassified. [Initial and extended coverage](results.json)

## Verification

The main replay compares the physical-incidence calculation, the incremental exact relation and the earlier operational factor calculation. Payers from the same physical issue are interchangeable as long as they remain available, so one representative per issuing-group pair has exact multiplicity. The independent reviewer checked the positive witness at all 1,892 named next draws, verified the bijection on the entire menu and both groupings, and confirmed the watched comparison in each direction. The original factored representation is the one whose mixed groups are matched. The result concerns this specific summary and the exact next-draw event. [Independent code](../review/positive.py) · [Independent counts](../review/positive.json)

The primitive Boolean projection also reproduced both exact missing-word counts. The pilot used 0.16 seconds and 23,644 KiB peak resident memory with a 1 GiB cap. The full reproduction took 6.46 seconds and 29,792 KiB peak resident memory. Reproduce with a fresh destination from the repository root. [Checker](check.py)

```sh
ulimit -v 1048576
python3 -B research/TOUCH-THE-CHANGE-20261214-001/counts/check.py --output /tmp/touch-the-change-counts.json
```
