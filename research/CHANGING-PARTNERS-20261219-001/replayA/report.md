# Reached rivals at the class stop

The reached crossing and double histories began with different literal missing tables and different exact draw prices. The same 45 named payments reached the first class stop on the crossing history and remained legal on the double history. At that stop the literal tables, menus and prices were identical. A separate reached comparison had disjoint missing tables under a fixed name correspondence. It survived 48 common payments before a refusal while the class deficit was still positive. [Registered tests](../preregistration.md)

## Crossings and doubles on the same names

From one eight, a first payment and two doubles give two mixed sixes to read odd, leaving the two mixed fours used in the comparison. Two crossings leave the surviving old pairs (7, 8) and (13, 14) separately opposed. Two doubles on the same four payers leave the same named roster, with the two old pair signs jointly admitting 01, 10 and 11. The two neutral 22-name parts are present on both branches. At the 60-name cut, the crossing's missing table was strictly contained in the double's. Of the offered pairs, 68 were common with unequal prices and 52 were offered only on the double history. The first common payment, (7, 8), cost 1/30 on the crossing history and 1/450 on the double history.

On the first schedule the crossing and double tables first agreed on payment 20. The class deficit started at 55, fell to 2 just before payment 45, then reached zero. The exact probability of a class merger at that penultimate cut was 282/3,245. All 60 old names had been spent when stopping, leaving 240 eligible names and 3,684 identically priced pairs. Starting with a specific terminal missing word, the backward calculation independently restored both orientations at each of the 45 payments and ruled out either constant word on each restored issue. Its image was the full product of odd parity classes on 15 old blocks, with 45 free binary choices. Both old tables contained all 35,184,372,088,832 words of that product. No other full product on those same blocks fit either old table. Five more schedules, three placing early crossings first and two using seeded choices from the class-merging offers, also agreed by their first class stop. The seeded choices select test histories and do not sample the registered weighting.

## Disjoint controls

- **Reached.** A separate seed history had a 22-name part of odd parity and another of even parity. Swapping their slots under one fixed comparison of old names made the two reached tables disjoint without changing the initial offers or prices. The 49th proposed payment, (141, 183), had actual price 1/8,840 and refused in the rival. The actual deficit was 20 immediately before the trial. This disjoint rival never reached the tested common stop.
- **Prepared.** Two independent opposed pairs versus two independent equal pairs are supplied missing tables. Both payments work and produce two even sixes versus two odd sixes, with identical immediate menus and prices. Two more common internal payments preserve disjointness. On a separate copy the odd reader of the first issued six works only on the equal-pair branch. The equal-pair preparation lacks reached provenance.

## Minimum odd-charge check

The exact score counted missing words separately for each parity profile. An even-block partition with $k$ blocks contains the whole product at that profile exactly when the count is $2^{N-k}$. For every included partition the score then checked every choice of blocks required even. It exhausted the eight-name seed partitions and used six prescribed slot orders per even block-size partition, with duplicates removed, on the reached 12-, 16- and 20-name cuts. Across 1,188 partitions and 51,984 questions, all 4,317 feasible questions had minimum odd count $n+2$ for $n$ births. The other questions had no complete product. This finite score covers the seed and the listed crossing and doubling prefixes. The 15-block restoration on the 60-name cut supplies a separate larger witness.

## Reproduction

The literal named engine includes all competitors, with uniform eligible first name followed by uniform legal partner. The 12-merger pilot took 0.08 seconds at 27,856 KiB, projecting seconds for the 55 possible mergers. The invariant pilot through twelve names took 0.07 seconds at 23,088 KiB. The full capped processes each took under 0.4 seconds and at most 68,340 KiB. [Named receipts, restoration and score](results.json.gz)

```sh
check=research/CHANGING-PARTNERS-20261219-001/replayA
ulimit -v 1048576
for order in first cross2 cross3 cross4 seed1 seed2
do
    python3 -B "$check/run.py" reached --order "$order"
done
for mode in prepared swapped invariant
do
    python3 -B "$check/run.py" "$mode"
done
```
