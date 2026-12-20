# Equal whole counts, different next-draw splits

The primary comparison holds at both checked sizes. The two preparations at each size have the same whole missing-word count and the same current part and holder sizes. Aligning their live names gives identical menus. They give different probabilities for the anonymous increase in the number of complete parts on the next unrestricted draw.

| Scale | Terminal family sizes | Required increase | Largest increase from a terminal draw | Named terminal pairs reaching the threshold | Exact whole-draw probability |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | 11, 1, 6, 6 | 16 | 15 | 0 | 0 |
| 1 | 10, 2, 9, 3 | 16 | 17 | 3,240 | 180/6,149 |
| 2 | 22, 2, 12, 12 | 34 | 32 | 0 | 0 |
| 2 | 20, 4, 18, 6 | 34 | 36 | 12,960 | 2,160/80,647 |

The winning pairs cross the families of sizes (10u) and (9u) in the second preparation. The checker reconstructs the successors for a double in every family, a cross within every family with at least two terminals, and a cross between each pair of families. Every observed increase agrees with zero for a double, (m-1) for a cross within a family of size (m), and (m+n-2) for a cross between two families. Reordering the families by the permutation (3,1,4,2) preserves each type's counts, the full gain distribution, and its price in every checked case.

## Words and weights

Each sign pattern selects one odd terminal in each of either one or three families. Each primary preparation has (24u) patterns of weight one and (564u^3) patterns of weight three. Both admit (191u^2) terminal-holder pairs that can be odd together. A terminal sign of zero has 30 mixed words and a sign of one has 32. Thus the terminal missing count in either primary preparation is

    24u · 32 · 30^(k−1) + 564u³ · 32³ · 30^(k−3),   k = 24u.

The whole count multiplies this by 2^(2+2(k−4)) · 1,729,800^(3(k−4)) for the opposed pairs and reader factors. The full decimal integers are in the results. Relative to all mixed terminal words at odd total, the matched deficits are 14.663485 bits at (k=24) and 36.838368 bits at (k=48). The reference grows exponentially faster than the polynomial number of admitted sign patterns at these fixed family proportions.

The entire eligible roster has (N=76k-276) names. All (6k) terminal names can meet one another, so a specified terminal pair has price (2/[N(6k-1)]). The remaining first-name chances go to the 22-name reader factors and the opposed pairs. After a draw in one of these parts, at most 26 names remain in its descendants and each resulting part needs at least two. The increase is at most 12, below all four thresholds.

## Secondary comparison

| Terminal family sizes | Required increase | Largest terminal increase | Exact whole-draw probability | Terminal deficit in bits |
| --- | ---: | ---: | ---: | ---: |
| 17, 1, 1, 1 | 15 | 16 | 198/2,177 | 13.546224 |
| 5, 5, 5, 5 | 15 | 8 | 0 | 10.651153 |
| 21, 1, 1, 1 | 19 | 20 | 42/473 | 17.445028 |
| 6, 6, 6, 6 | 19 | 10 | 0 | 14.066322 |

These pairs retain equal physical sizes and initial menu counts. Their exact word counts differ, as allowed by the secondary comparison.

## Independent check and scale

The checker enumerates the proved permitted sign patterns. For a payment it admits a new sign pattern only when both old payer orientations are supported with the same remaining letters. A cross requires mixed five-name remainders. A double includes the constant four-name remainders when the paid letters must be opposed. The follow-up menu is reconstructed from compatible reversals of two signs, with actual mixed words supplying the specified flipped letters. The program checks that every component so obtained is complete.

The literal pilot makes the first five births and one real return, then compares the reduced calculation with the literal word engine for all 11 terminal pair types there. Exact word counts, eligible-name prices, and resulting menu counts and part sizes agree. The pilot caught a miscount in the word-weight table before the larger cases ran. The corrected [literal pilot](pilot.json) took 0.18 seconds and 55,940 KiB. The [24-terminal scaling run](scaling.json) used 0.018 seconds of calculation time. Allowing quadratic menu checks on cubic sign counts and including reruns under permutation projected under six seconds for the registered roster. The [registered results](results.json) took 1.37 seconds and 20,904 KiB, under a 1 GiB address-space cap.

```sh
check=research/OPEN-PRODUCTS-20261219-001/split_check
ulimit -v 1048576
python3 -B "$check/run.py" --pilot
python3 -B "$check/run.py" --scaling
python3 -B "$check/run.py"
```

All these prices are conditional on the registered finite preparations. The counted outcome of a free draw uses part numbers alone. The finite census tests the proposed sizes and thresholds.
