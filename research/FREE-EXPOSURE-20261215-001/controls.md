# Exposure or permanent loss with identical first offers

[Registered comparison](principle.md) · [Calculation](controls.py) · [Exact checks](controls.json) · [Review](review/foundation.md)

## A possibility that need never be seen

Take six binary names and remove exactly the words
\[
        (a,a,b,b,0,1)\quad\text{or}\quad (0,1,0,1,c,c)
\]
for all binary a,b,c. In the second relation put **111101** back among the allowed words. Neither missing list contains two words differing at one letter. Each has missing and allowed words. Both pass K1–K3 on the allowed set. They are prepared relations.

The two groups of missing words differ from each other in precisely three places, whatever the free letters. Thus no pair of payers uses one word from each. In both starts the only available pairs are (1,2),(3,4),(5,6). A uniform eligible first name then uniform legal partner gives each chance 1/3. Make a free draw on the larger missing list and compare at a fixed matching.

* If (5,6) pays first, only the second group contributes. Both new relations have the same missing list, 0101 on the four survivors together with every mixed odd word on the new six. **All** subsequent prices and permissions agree.
* If (1,2) pays first, only the first group contributes. The old pair (3,4) is still 00 or 11 in the larger missing list but only 00 in the rival. In both the last two old letters are fixed 01 and the new issue may be any odd word. Thus (3,4) is now an independently payable pair only in the first history. The reply when (3,4) paid first exchanges these roles.

On the latter histories the two possibilities for (3,4) remain a separate factor until they pay. No payment elsewhere changes that factor. At most 10+4j names are eligible j further payments later. The chance of spending that pair if still present is at least 2/(10+4j). The sum diverges, so the chance of waiting forever is zero by multiplying the complementary bounds. Immediately after the first payment the exact chance is 1/4, since eight names are eligible there. That pair is ineligible in the rival, which has only six eligible names. Therefore **permanent agreement has chance 1/3, eventual exposure 2/3**. The chance of exposure already by the second draw is 1/6. Neither difference of laws nor possibility of a test forces eventual use in general.

The comparison has fixed letters in some missing sections and can leave old names permanently ineligible. This is a counterexample on general supplied starts. It does not purport to spend every supplied name or to arise from an unprepared eight.

## Positive-probability turnover cuts

On the [pure entrance comparison](exposure.md) use m initial names and pay the original pairs consecutively, producing six fresh names at each payment. The same initial names are spent at every listed cut. The probabilities in the table include every choice of two remaining originals at each payment but no interleaving. Every order gives this preparation up to one consistent renaming within origins. Each timing includes all competing offers.

| m | Chance from mixed even | Chance from all odd | Part sizes now, even | Part sizes now, odd |
| ---: | ---: | ---: | --- | --- |
| 4 | 1/4 | 1/28 | 6,6 | 12 |
| 6 | 2/1365 | 2/1365 | 18 | 18 |
| 8 | 1/16720 | 1/16720 | 24 | 24 |

At six initial names pay (1,2),(3,4),(5,6), then (7,13). Pair (8,19) costs **1/231** at odd and zero at even. Pair (8,14) costs 1/231 at odd and 1/165 at even. An observer who retains origins can distinguish the third issue from the second. If all 18 origins are pooled at turnover, both subsequent two-payment records are simply two earlier payers twice. This removes the certificate from that record. It does not prove that every longer erased observation has identical probability. At eight a third similar cross realizes the difference. The literal prices appear in the receipt.

The control including m=4 took 0.18 seconds and 15,656 KiB. Allowing for the additional canonical checks and sizes, the extended calculation was expected to take seconds. It took 0.71 seconds and 16,860 KiB. Run from the root.

~~~sh
r=research/FREE-EXPOSURE-20261215-001
prlimit --as=536870912 -- python3 -B "$r/controls.py" | cmp - "$r/controls.json"
~~~
