# Ten births retained every source and paid history

Of 384 accepted births after the four selected repeats K, **82** still allowed both original forbidden Q words in all three literal omissions. **Ten** also retained all six lawful comparison histories and used the actual drawn pair in every history. Six of those ten births contained a previously grown holder, giving **24 direct readings**. One of the six introduced a new name, so its four old readings were unchanged by free extension. Across all 24 readings there was **no direct drop from 16 to 14 words**.

| Post-K interval | Births | Births containing an older grown holder | Direct readings | Direct 16→14 readings | Every supporting input survived |
| --- | ---: | ---: | ---: | ---: | ---: |
| All four reached windows | 384 | 302 | 1,768 | 41 | 33 |
| Both Q signs possible with M and K omitted, with D omitted, and with J omitted | 82 | 58 | 336 | 7 | 5 |
| These source conditions, all six histories lawful, actual pair used throughout the final write | 10 | 6 | 24 | 0 | 0 |

The 41 direct losses occurred at 35 distinct births. All seven source-live losses occurred at different births. Four of those seven restored both target signs after reimposing Q in at least one omission. The two source tests for each sign and the actual target test answer different questions. [Counts by birth, reading and omission](counts.json)

| Group | K | Later births with all three raw source conditions | First physical loss of a required Q sign | First lost paid comparison |
| --- | ---: | --- | --- | --- |
| 1 | 30 | 31–74 | 75 in both M/K and J omissions | 41, D omission. Its fresh birth (9,22,36) had no payer in that history |
| 2 | 40 | None | 18 in the D omission, then 40 in the J omission | 25, D omission |
| 4 | 35 | None | 32 in the J omission | 7, M-neutral history. Its K-skipped copy inherits the failure |
| 7 | 38 | 39–76 | 77 in the M/K omission | 23, M-neutral history. Its K-skipped copy inherits the failure |

Groups 1 and 7 passed all three raw conditions **at K**. Only group 1 had all six paid histories still lawful then. Its M-neutral history paid K on (12,23) when the actual draw used (23,30). The actual-pair target test begins strictly after K. The six histories all used the actual drawn pair at each birth from 31 through 40 in group 1. The other four original groups exhausted the search for K and contributed no later window. [Signed raw states by prefix](physical.json.gz) · [Payment histories and their first obstructions](payments.json.gz)

**Actual bypass.** At group 1 birth 69 the target (0,3,8,30) lost 0001 and 1110, and all 32 previously supporting originals per sign survived with 30 reversed. Removing both M and K brought both target words back. They still returned after reimposing Q. Complete restoring states `0x3fef7ca7fe00` and `0x1ffc8a1c29bf` respectively give Q words 0001 and 1110, both allowed by the old exclusion of 0000 and 1111. The J-only omission did not restore either target. By contrast, group 1 birth 51 passed every raw cut and every one of 14 supporting inputs per sign survived. Its D-omission payment had already failed ten births earlier. The four windows thus exposed a raw target bypass and a raw success, while the narrower paid interval contained no qualifying signed target loss. [Exact signed target and same-input receipts](physical.json.gz)

**Archived check.** On the earlier comparison, all 77 physical births from 23 through 99 met the three source conditions and six actual-payer histories. These included 50 direct opportunities, 316 readings, six direct losses and four losses with complete survival. Birth 35 reproduced the J-omission bypass and erased all five previously supporting originals per sign. Birth 99 reproduced the fully exclusive paid case with all 34 originals per sign surviving. [Archived signed states](archived_physical.json.gz) · [Archived and prospective counts](counts.json)

**Replay.** From the repository root run the following with the existing Python environment. The historical 35 pilot took 0.09 s, the sealed physical windows 0.77 s and the combined paid certificate verification 8.54 s. The physical code reads ordered knots and offers from Git. It agrees on the identities, signed input counts, three restoring and exclusive omissions, and full raw verdict of all 41 direct 16→14 readings in the separately issued prospective reports. These are exposure counts on the eight sealed histories and four reached windows.

```sh
d=research/PAIRED-SOURCE-GROWTH-20261205-001/availability
.venv/bin/python -B "$d/physical.py" archived --write "$d/archived_physical.json.gz"
.venv/bin/python -B "$d/physical.py" fresh --write "$d/physical.json.gz"
.venv/bin/python -B "$d/summarize.py"
```
