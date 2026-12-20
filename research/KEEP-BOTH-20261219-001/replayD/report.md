# Two retained issues and later keep or erase

The exact replay checked all four settings of the two matched choices, with 1 for the within matching. All scheduled payments through the two retained issues V and W paid. The first return used both choices in one round. A second return spent the actual V and W together with no added choice. An independent route divided the two choices between the rounds. Swapping V and W in the second return gave the same verdicts. [Registered comparison](../further.md)

| Continuation from the two-issue cut | 00 | 01 | 10 | 11 |
| --- | --- | --- | --- | --- |
| V or W read odd on a separate copy | Pays | Pays | Pays | Pays |
| V and W read odd in sequence, in either order | Refuses | Pays | Pays | Pays |
| V or W pays directly with either mark of unit 1 | Refuses | Refuses | Pays | Pays |
| V or W pays directly with either mark of unit 2 | Refuses | Pays | Refuses | Pays |
| Direct payment between the two units' first marks | Refuses | Refuses | Refuses | Pays |

The projected actual words agreed with $v+w=1+e_1+e_2$ modulo two, where $e_i=1+l_i+m_i$ modulo two and the within matching alone permits $e_i=1$. At the first cut the projected word counts were 17,694,720 in 00, 24,344,064 in each singleton setting, and 33,481,728 in 11. A direct V–W payment also paid in every setting. Reading V odd before W is issued made W's odd reader pay exactly in 01, 10 and 11. With both issues withheld, the immediate menu among the remaining names was identical in 00, 01 and 10. Withholding either one left the other able to meet the chosen marks. The direct payment between marks remained a named bypass in 11.

## Replacement of all live names at the first cut

For every setting, the neutral second return consumed the old V and W. Eight doubles consumed the four old marked fours. A further 72 payments spent the old reader names and both released sixes. After those 94 payments none of the 172 names live at the first cut remained. Each of the eight storage sixes then underwent the earlier two-output integer return, for another 152 payments. The final 1,156 eligible names split into 53 to 55 separate parts. The exact projection on the new pair and the sixteen storage sixes had 128, 144, 144 and 162 sign rows, respectively. Actual word counts matched the mixed-word counts in all four settings. Each unit's storage sixes could have at most one odd sign, with exactly one required in an across unit. Both retained issues again met each tested storage mark exactly for its within setting. Both odd readers in sequence paid exactly for the disjunction. For a singleton, the second reader's final pair had price 1/38,480 under the usual weighting.

## Independent treatments on the earlier F

The four treatment settings used the same first two surviving slots of each L and M four, with the first payer matched across keep and erase. The 32 histories all issued the same actual G, names 339 through 344 from pair 295 and 296. Let $b_i$ be true when the old matching was within and the later treatment used doubles. F met the treatment product X of unit $i$ exactly when $b_i$ held. On Copy, G met either treatment product X or Y of unit $i$ exactly when $b_i$ held, and G read odd exactly when any $b_i$ held. On Clear those G trials all refused. B3 met X exactly when $b_i$ held on either branch, a bypass after the new preparation. For each treatment the immediate menu with F withheld agreed between 00 and both singleton settings. In old 11, treatment 10, G's direct pair with the surviving X had Copy price 1/6,612, and B3's same test on Clear cost 1/5,916. Both cuts had 232 eligible names. In that setting, placing the treatments before the earlier F birth gave the same whole missing table after renaming the newly issued sixes by role. The draw prices depended on the order.

## Reproduction and scope

The replay checks the seed against twelve-name enumeration. Draw prices use a uniform eligible first name and then a uniform legal partner, including all separated parts. The receipt checker independently checks the named rosters and recorded prices and scores the truth tables. The pair, treatment and one-storage pilots used 0.27, 0.22 and 0.63 seconds, with peak resident memory of 56,652, 61,320 and 109,528 KiB. These timings projected seconds per case for the full replay. The runs used a 1 GiB cap. The largest full process finished in 1.74 seconds and used 169,312 KiB. [Receipts, counts and timings](results.json.gz) · [Receipt checker](verify.py)

```sh
check=research/KEEP-BOTH-20261219-001/replayD
ulimit -v 1048576
for bits in 00 01 10 11
do
    python3 -B "$check/run.py" pair --case "$bits"
    python3 -B "$check/run.py" treatment --case "$bits"
    python3 -B "$check/run.py" turnover --case "$bits"
done
python3 -B "$check/run.py" commute
python3 -B "$check/verify.py"
```

These are finite prescribed continuations from the seed. The omission controls concern immediate named menus. The replay leaves the general classification of positive lists and the unrestricted repetition probability to separate checks.
