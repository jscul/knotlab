# Equal possible words off the chain

Start with names 1 through 6, then meet 5 and 6, making 7 through 10. In A use (1,2) then (7,11). In B use (1,7) then (2,11). The third and fourth knots make 11 through 14 and 15 through 18 in either case. All choices are legal. On the same twelve available names the two projections agree on **every word**. They also have the same 46 offers. Every subsequent common write maintains identical support by taking the same conjunction followed by the same projection. In particular neither a sequence of future legality queries nor the full support can distinguish these histories.

The physical counts differ. Of the 4,096 words, 3,592 are allowed on each roster. Exactly 156 have different numbers of physical completions. The word with ones just on 8, 9, 15 and 16 has nine completions in A and eight in B. There are 21,030 and 20,966 total assignments respectively. Thus the probabilities $9/21030$ and $8/20966$ differ when sampling full physical assignments uniformly. This comparison involves no estimation. It supplies no decision difference between the two equal tables.

[Code](offchain.py) · [Results](results.json) · [Independent check](../audit/review.md). The literal computation enumerates all assignments of the complete roster, counts the extension multiplicities and checks every pair by two missing words. It also runs the canonical forgetting check on each final projection and compares its exact support. Both width-twelve projections passed K1–K3. The two three-knot pilots together took 12.61 seconds. Projecting the general width search by a factor 36 for the extra two letters gave about 454 seconds. The two four-knot checks together took 383.86 seconds with peak memory 19,188 KiB under 384 MiB.

```sh
prlimit --as=402653184 python3 -B research/LEARN-PAIRING-20261211-001/control/offchain.py --pilot
prlimit --as=402653184 python3 -B research/LEARN-PAIRING-20261211-001/control/offchain.py
```
