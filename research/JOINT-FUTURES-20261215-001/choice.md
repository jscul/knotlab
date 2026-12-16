# One change of partner can preserve or clear a response

In the [fixed comparison](test.md) the minimum is **seven payments**, counting the common output and excluding its subsequent use. The [direct proof](seven.md) explains success and the [independent calculation](replay/README.md) replays the bound. The proposed control clears but has no copying rival.

## The comparison

Begin with one intact six 1–6. Number new sixes consecutively from 7. Positive means some odd word is missing on the issue. At a fixed earlier setting a fresh six has all mixed words of one parity among its missing words. Test both settings independently. The last six will have all mixed words for a positive response, exactly the mixed even words for a negative response, with intervening companions free.

Pay **(1,2), (3,4), (5,6), (7,8)**. Now 13 pays with 9 or with 19. Next pay **(10,25), (11,12)** on both histories. All originals are spent by payment three. On the new 43–48 pay **(43,44), (45,46), (47,49)**. Attempt **(48,55)**. Both candidates still live in every case.

| Earlier odd support | Partner of 13 | Odd support on 43–48 | Can 48 and 55 pay? |
| --- | ---: | --- | --- |
| No | 9 | No | No |
| No | 19 | No | No |
| Yes | 9 | No | No |
| Yes | 19 | Yes | Yes |

Payment with 9 spends the name that could keep the first issue mixed against a particular filling. Payment with 19 leaves it there. Counting which issue has one survivor distinguishes these alternatives. But this count alone cannot distinguish the two outcomes with 19. The intact output suffices for its internal test by [transmission](transmission.md). Clearing is local. With 9, **19–24 actually copy the earlier answer** while 43–48 clear. The family retains a distinguishable trace. Indeed the [complete table](seven.md) requires that third issue even at even entrance, while either parity fits at odd entrance. The total can be fitted on another issue.

## Excluding shorter matches

A clear must exclude odd final words at the odd entrance. If every earlier issue retains two or more names the [mixed-survivor argument](../FAMILY-RESTRICTION-20261215-001/operation.md) allows every mixed final word. Give those survivors mixed words and fit total parity on the next-to-last issue, which retains at least four names. In every backward filling each earlier issue stays mixed and the original odd words all work. Through five payments full turnover leaves at most four fresh payers so no issue can lose five.

[The census](sequences.py) groups schedules by the ordered list of unordered pairs of origins. Groups of sizes a,b give ab choices across groups and a(a−1)/2 within the first. Assign names in order of use within each origin. Any history with that list is related by one permutation per origin. Apply that very permutation to the rival. Neither changed partner can be original because it would survive on one history. The replacement must already exist and remain unused at the end of the first history. Conversely every such replacement keeps all later inputs available. Try each common payer. Changing within a partner's own origin merely permutes two unused names. Include even these changes on the specified control.

The [two questions](products.md) ask first for a missing word and then a whole parity class on the final issue. The latter must be odd since an even class contains constants. Pull both questions back to the original six, where we check both entrances directly. The transmission theorem accounts for every mixed even output.

| Payments | Full turnover by origins | Full turnover by names | Needing two questions | Clears | Changed partner gives copy |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 1 | 90 | 0 | 0 | 0 |
| 4 | 21 | 88,020 | 0 | 0 | 0 |
| 5 | 428 | 47,939,850 | 0 | 0 | 0 |
| 6 | 10,459 | 26,399,520,000 | 530 | 30 | 0 |
| 7 | 315,384 | 16,550,512,697,250 | 45,259 | 1,578 | 120 |

The two full counts include structurally possible sequences that fail permission. The next two columns count origin sequences. The last counts **pairs** of origin sequences, clear first. Of 180 distinct changed-origin alternatives at six and 18,364 at seven, only the latter include matches, representing 1,742,601,600 named comparisons. These counts give no draw weights. [Exact totals](sequences.json). On all 195 prior schedules through four before filtering for turnover, the same 9 copy, 168 set positive and 18 fail. In the proposed control replace payments four through seven with (7,13),(8,14),(9,15),(10,11). Of its 96 literal partner changes, 30 clear, 30 set positive and 36 fail at even entrance. None copy.

## Free prices and controls

[All draws](receipts.json) use the unchanged law from one eight. For positive start pay (1,2) and take 9–14. Both parities occur across old settings. For negative start also pay (3,9),(4,10),(5,11),(6,12),(7,8) and use the released 39–44. Add 8 or 38 to every local name including later issues. These openings establish reachability. Their competitors differ. Within each opening the choices share a prefix and all its competitors.

Draw a uniformly eligible name then a uniform legal partner. With N eligible names, an offered pair of degrees a,b costs (1/a+1/b)/N. Refusal costs zero. Every other offer competes. None of the prefixes stops. For an origin record multiply each named price by the number of slots in that pair of origins. Such a reading knows the opening and when each subsequent group issued.

| Opening | Partner | Fifth named | Fifth by origins | Through seven by origins from opening | Final named given ten |
| --- | ---: | ---: | ---: | ---: | ---: |
| Negative | 9 | 1/504 | 1/21 | 1/346478099968 | 0 |
| Negative | 19 | 1/504 | 1/14 | 1/15460693248 | 0 |
| Positive | 9 | 1/378 | 4/63 | 1/84117116160 | 0 |
| Positive | 19 | 1/378 | 2/21 | 1/14019519360 | 1/1326 |

The choice ties by name. By origins, 24 versus 36 slots give the same 2 to 3 ratio at both openings. Requiring both following payments changes the **origin** ratio. For example, the contribution from 19 is now six times that from 9 at the positive opening. By name they still tie there. At the negative opening the corresponding ratios are 874/39 by origins and 437/117 by name. Positive start with 19 gives 1,326 legal pairs at the last trial and six slots of those origins. The entire successful origin record from the seed, including the first payment, has unconditional probability **1/2387791938520468480**. Each other stated record including final success has probability zero. Departing from a record need not be a refusal. An ordinary process initialized with the very same legal parts at each opening and thereafter adding children to the paying part forever permits every final trial. It misses three refusals. We have not priced every route to such a use.

## Reproduction

The four-payment pilot including the control took 0.02 s and 14,688 KiB. Up to 15 then 21 choices of origins per stage and extra schedules completing turnover later suggested seconds through six. Six took 0.05 s and 14,312 KiB. Allowing 50 times the histories and ten times the per-history work projected under 30 s. Seven took 1.18 s and 14,756 KiB. One receipt took 0.03 s and 15,660 KiB. Six projected under a second and took 0.07 s and 22,376 KiB. No cuts. The [replay](replay/README.md) uses a different elimination method.

~~~sh
r=research/JOINT-FUTURES-20261215-001
prlimit --as=536870912 -- python3 -B "$r/sequences.py" 7 | cmp - "$r/sequences.json"
prlimit --as=536870912 -- python3 -B "$r/receipts.py" | cmp - "$r/receipts.json"
~~~
