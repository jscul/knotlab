# The issued six carries the next internal response

The literal replay starts from one eight. After one double, four crossings, and spending one resulting opposed pair, names 39–44 form a separate mixed even six. The other 26 names remain eligible in parts of sizes 24 and 2. The same five ordered payments in the four-slot disjunction, with the registered change of pairing, issue 69–74 on the same last pair. This actual product is the input to the six-slot conjunction. The disjunction stops when its D pays.

| Disjunction matching | Conjunction matching | Missing words on the first product | Missing words on the second product | Last trial inside the second product |
| --- | --- | ---: | ---: | --- |
| Across | Clear | 30 | 30 | Refused |
| Across | Copy | 30 | 30 | Refused |
| Within | Clear | 62 | 30 | Refused |
| Within | Copy | 62 | 62 | Pays |

Here 30 means all mixed even words and 62 means all mixed words. Every designated product pays in every row. The conjunction spends the same six old matching slots on X, Y and Z, anchoring them respectively by A1, C1 and B2. Its common D, names 123–128, is born from A5 and A6. Both forgotten orientations were independently restored through all nine conjunction births on example missing words. The odd-product witness in the successful row restores only odd input words.

The named final D payment of the conjunction has conditional price 1/42 in the first three rows and 1/2,394 in the fourth. The last reader pair is the same in all four rows. It pays with conditional price 1/3,650 in the fourth row and zero in the others, with all 100 eligible names counted at that stage. The records include the exact price from the seed of each complete named route.

Applying a second conjunction to the actual D in each row gives eight complete routes through its designated product. The later reader pays only when the first disjunction was within and both conjunctions were Copy. Its last named pair then has conditional price 1/7,412. This is a second scheduled use of an actual paid product.

## Companion and clearing controls

- On independent copies of the original cut, replacing the first D with either of its intact X or Y companions makes the subsequent reader pay whenever the conjunction is Copy, even after the across disjunction. The intact Y, Z, U and V companions of the second D each pass their own four-payment reader in all four histories. These replacements fail to reproduce the joint response.
- On one copy of the cut, the X–C payment detects whether the first product admits odd words in both Copy and Clear. On a separate copy, three disjoint C–U payments complete exactly when it admits odd words and the conjunction was Clear. In the Copy history with odd input available, the first two C–U payments pay and the third refuses. Together with a refusal test, these two companion reports recover the intended answer without touching the second D. The combination uses a refusal and separate copies of the cut.
- At two supporting fixed exteriors of the first-birth table, the same conjunction and probes give the same results for input signs 0 and 1 individually. These are conditional word sections of the literal table, with actual draw prices taken from the full history. At odd input, every one of the 630 pairs among companions is legal in both branches. This checks one positive companion payment.
- Swapping C1 and C2 in the matching leaves the complete named cut tables equal within each treatment. Omitting either U or V leaves the four reader verdicts unchanged. After seeing that result, omitting both was tested separately. It makes the reader pay in all four histories.
- After the three matched payments in the conjunction, the offered bridge between X3 and Y1 already equalizes the complete named Copy and Clear tables when the disjunction included odd support. The second bridge between X4 and Z1 preserves equality. Continuing from both bridges gives a common refusal in the D reader. With an even-only disjunction output, the first bridge refuses in both arms.

## Reproduction

The replay uses the committed missing-word engine through the [checked replay helpers](../../NEEDED-CHOICES-20261219-001/replay/replay.py). The first twelve-name table is checked independently on all 4,096 words and 66 candidate pairs. Each actual birth uses the full named legal menu. Its price is under uniform eligible first name and uniform legal partner, including every separate competitor. The outputs record all payer names, degrees, exact rational prices, and the engine hashes.

```sh
replay=research/PRODUCT-REUSE-20261219-001/replay
ulimit -v 1048576
for mode in pilot primary fixed bridge repeat
do
    python3 -B "$replay/run.py" "$mode"
done
for case_id in 00 01 10 11
do
    python3 -B "$replay/run.py" companion --case "$case_id"
done
```

The positive pilot included the repeated conjunction and took 0.10 seconds with 29,860 KiB peak RSS. At that time, forty pilot-sized replays projected about four seconds across the separate checks. All recorded processes completed within 0.19 seconds each and used at most 47,640 KiB under the 1 GiB cap. The finite evidence covers the supplied common-payer schedules, the named companion routes and the fixed-exterior controls above.

[Primary traces](primary.json) · [Fixed exterior traces](fixed.json) · [Companion traces](companions.json) · [Bridge traces](bridge.json) · [Repeated conjunctions](repeat.json)
