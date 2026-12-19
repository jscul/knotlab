# Matched choices before turnover

The literal replay reached the same result with one and two switches from the single seed. Each switch takes one distinction from each of four different groups. Both within-side payments and both forms of cross-side payment are legal on the same four distinctions. After the choices, the same complete named menu is available in every matching. Every scheduled payment in the D reading has the same complete menu and price across the matchings. The joint D and E reading refuses only at the last E trial, exactly when at least one earlier matching crossed sides.

| Switches | Menu at the matched cut | Menu before the D trial | E-trial price after only within matchings | E-trial price after any across matching |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,128 pairs among 48 names | 1,770 pairs among 60 names | 1/2,014 | 0 |
| 2 | 2,556 pairs among 72 names | 3,486 pairs among 84 names | 1/3,850 | 0 |

The menus first separate immediately after the D trial pays. The within histories have 216 more offers with one switch and 360 more with two, and the across histories have no additional offer at that stage. By the last E trial the differences are 720 and 1,152 offers. Both branches still have eligible partners for each of the two proposed payers. The difference concerns permission for this pair.

## Missing words and matched controls

At each size there are exactly two named cut tables among the full matchings tested. The two across pairings with one switch give identical whole tables. With two switches all eight variants that cross at least once give identical whole tables on the same living names. Reversing either of the two independent within choices at the all-within setting changes the final permission. The two individual cross histories and the history that crosses twice have equal tables, so this construction retains the common answer about whether any crossing occurred.

Each intact D and E separately has the same 62 projected missing words across branches. The joint projection has 3,844 words and all four signs when all matchings are within. Any across matching leaves 2,820 joint words and the signs 00, 01 and 10. The all-zero and all-one fillings of each residual triple have witnesses in the within history. Both fillings lose every witness in the across history.

| Matching at either tested size | Surviving share of the fixed-total reference | Deficit from that reference in bits |
| --- | ---: | ---: |
| All within | 19,449/30,752 | 0.6609843 |
| At least one across | 6,345/15,376 | 1.2769882 |

The reference gives all words to the two residual triples, gives mixed words to each remaining group, and fixes total parity even. The run verifies the absence of both constant fillings in each group claimed mixed. Absolute exclusion over all living words, recorded separately, is 0.29941 and 0.18817 bits at one switch and 0.08261 and 0.05336 bits at two, in within and across order. These comparisons retain the residual triples.

Using the last surviving name of each group in place of the first reproduces the within and across verdicts, menus by size, and costs. Omitting either quartet leaves the read successful when every remaining matching is within and leaves the final refusal when another matching crosses. Omissions spend fewer distinctions.

## Exact replay

[One-switch results](m1.json) · [Two-switch results](m2.json) · [Pilot](pilot.json)

The seed's first birth is checked by independently enumerating its 4,096 twelve-name words and all 66 candidate pairs. Each later proposed birth compares the exact word update against the entire named legal menu. Every price uses uniform eligible first name then uniform legal partner. The script imports the existing literal engine and its previously checked replay helpers. The results contain the hashes, the actual paying pairs, and the full-menu comparisons.

```sh
cheap=research/NEEDED-CHOICES-20261219-001/cheap_replay
ulimit -v 1048576
python3 -B "$cheap/run.py" 1 --pilot
python3 -B "$cheap/run.py" 1
python3 -B "$cheap/run.py" 2
```

The pilot took 0.08 seconds and 31,160 KiB peak RSS. The six one-switch traces and fifteen two-switch traces took 0.23 and 0.64 seconds, peaking at 70,540 and 117,500 KiB in separate capped processes. The exact evidence covers these two sizes and the supplied D-then-E schedule.
