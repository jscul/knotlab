# The fourth crossing reads a joint difference

From the seed, the first birth produces the open issue 9–14. The matched Copy and Clear histories both issue D on the same final pair, with names 63–68. Three doubles on D give A, B and C. Each individually admits the same 30 mixed even and 32 mixed odd words in both histories. At the paired A and B, simultaneous odd signs have support only on Copy. The literal table for Copy has 9,121,359,974,400 common exteriors for the 00 and 11 signs. Clear has no such exterior.

The first three crossings of A and B and all three odd readers on their products pay in both histories. The fourth crossing uses names 72 and 78 and always issues 177–182. The ordinary four-payment reader inside that actual six then distinguishes the histories.

| Entrance and treatment | Even and odd missing words on the fourth issue | Conditional price of the fourth crossing | Conditional price of the final reader pair |
| --- | --- | ---: | ---: |
| Open, Copy | 30 and 32 | 1/3,180 | 1/4,420 |
| Open, Clear | 30 and 0 | 1/300 | 0 |
| Isolated even, either matching | 30 and 0 | 1/350 | 0 |

On the open histories the final pair is 182 and 189. It has 65 partners at each payer on Copy, and 11 and 5 on Clear, with 136 eligible names on each branch. A separate literal comparison flipped both proposed letters at a common exterior for every candidate partner of either payer and reproduced both full partner lists. All prices keep every competing part. Cutting the actual open histories at a fixed even or odd entrance exterior also verifies the response. Both fixed exteriors allow the fourth birth. Odd support there requires Copy at the fixed odd entrance.

## Omissions and the unused sibling

Using A and C or B and C gives the same verdicts and prices. Omitting any one of the three intermediate readers lets the fourth issue admit mixed odd words in both histories. The following reader then pays in Clear as well as Copy.

The unused sibling C already distinguishes the histories **before the fourth birth** on a separate copy of the preparation. After the three intermediate readers, C's own odd reader pays in Copy and refuses in Clear. It gives the same verdict after the fourth birth on a fresh copy of the main route. If C is first read odd in Copy, the fourth pair still pays, and its new six is even-only and refuses its own following reader. This is a companion route to the earlier distinction. It also changes what the proposed fourth birth can carry.

The two pairs left in A and B after the fourth birth each pay for a mixed even six on either history. Neither output passes its odd reader. The tested crosses between the two pairs, or from either pair to C, refuse on both histories.

## A second actual use

Repeat the same crossing and reading schedule on the actual fourth issue, starting immediately after it pays. The second fourth birth again pays in both histories. Its reader pays in Copy with conditional price 1/7,526 and refuses in Clear. The direct first reader and this repeated use start from separate copies of the same cut. The finite sequence transmits the same single response while using the actual output of the previous birth.

## Reproduction

```sh
replay=research/OPEN-PRODUCTS-20261219-001/replay
ulimit -v 1048576
for mode in mini pilot main even controls repeat
do
    python3 -B "$replay/run.py" "$mode"
done
```

The one-reader assay took 0.08 seconds and 26,836 KiB. Extending it to three intermediate readers adds eight births and 32 live names. The full Copy pilot took 0.10 seconds and 32,300 KiB. Counting the replayed control branches as full pilot-sized paths projected a few seconds under the same cap. The largest completed process was the control scan at 0.52 seconds and 90,332 KiB peak RSS.

The program uses the accepted canonical missing-word diagram with explicit named variables and the literal two-variable update. The first twelve-name state is also independently enumerated on all 4,096 words and all 66 candidate pairs. The [main](main.json), [even control](even.json), [omissions and companions](controls.json), and [repetition](repeat.json) records include all actual payers, complete menu counts, exact weights, and the engine hashes. These are prescribed finite draws under the free weighting.
