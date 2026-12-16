# Independent full fifth-draw replay

The pilot rebuilt both actual openings, computed all pure-local
marks and checked ten grouped fifth choices with the literal
suffix. Those choices covered internal, outside and mixed
payments, including success and living refusal. It took 1.42
seconds and 40,996 KiB. The full pass has a few hundred groups
before the offer screen. An estimate allowing forty times the
pilot work gives below a minute. The run has a 180-second
limit and a 1-GiB address-space cap. Large reusable projection
caches are released every 32 representatives.

## The unrestricted fifth draw

The 56 living names are eligible on both histories. The clear
opening has complete parts of sizes 34, 16 and 6, with partner
counts 33, 15 and 5. The copy opening has one complete part of
56. There are 696 and 1,540 legal unordered pairs respectively.
The exact named preparation prices from the seed are
\(1/3750610588477432410931200000\) and
\(1/1515996799862578180498391040000\).

| Quantity | Clear | Copy |
| --- | ---: | ---: |
| Offered internal pairs | 135 | 231 |
| Outside-only offers | 561 | 561 |
| Mixed old-outside and internal offers | 0 | 748 |
| Admitted fifth pairs permitting the entire named suffix | 622 | 1,226 |
| Fifth draw spends a sixth payer | 29 | 109 |
| Fifth draw spends a seventh payer after the sixth was feasible | 25 | 105 |
| Fifth draw leads to refusal on the final living pair | 20 | 100 |
| Probability of an internal fifth draw | 11/28 | 3/20 |
| Probability of picking any fifth pair that permits the suffix | 173/210 | 613/770 |

Every offered outside-only pair permits the suffix. The 748
new mixed outside/internal choices include 544 successes, 68
living refusals and 136 collisions. At the fixed match sending
clear name 27 to copy name 17 and fixing all other names, all
696 shared offers have identical support classifications.
There are 844 new offers and none lost. The additional 96
internal offers contain 60 successes. The proposed B–C origin
has 30 offers on copy and zero on clear. The copy probability of
that origin is \(3/154\), and its 24 successes have selection
mass \(6/385\). The A–B origin costs \(5/84\) on clear and
\(5/308\) on copy, with no later success on either history. The
receipt also splits the remaining origins and old-outside choices.

The named pair (64,69) is absent on clear and finishes on copy.
The named pair (58,64) is offered on both, with a live refusal
at (98,105) on either. The named (69,70) bypass finishes on both.
All first departures, spent-input endings, refusals and true
stops are recorded distinctly. No checked draw stops.

## Fixed effects of fifth choices

| Mark and weighting | Clear | Copy |
| --- | ---: | ---: |
| Pure-odd success mark, full draw | 13/60 | 11/140 |
| Pure-odd success mark, condition on an internal fifth | 91/165 | 11/21 |
| Pure-odd success mark, reprice by internal eligible names and partners | 91/165 | 11/21 |
| Both-entrances success mark, full draw | 13/60 | 61/1540 |
| Both-entrances success mark, condition on an internal fifth | 91/165 | 61/231 |
| Both-entrances success mark, reprice internally | 91/165 | 61/231 |

The pure-odd mark has 61 shared choices and 60 new ones. On copy
their separate full masses are \(61/1540\) and \(3/77\).
The both-entrances mark has only the 61 shared choices.
Conditioning the original draw on one of the 696 common offers
gives \(13/60\) and \(61/696\) for either mark. Giving both
histories just the matched common menu and repricing gives
\(13/60\) on both. The clear internal menu is separate from
the 34 other names, and the copy menu is complete. These two
menu facts explain why internal conditioning and internal
repricing agree in this specific comparison. Equal internal
group sizes alone give neither menu.

The actual probability of drawing a fifth pair and then all six
fixed named suffix pairs is \(59/26752048299325440000\) on clear
and \(27619035099999997253/24815903498568606528773028705945600000\)
on copy. Both sums include all outside fifth choices. The
corresponding probabilities for the permanent-parts process are
\(47/20807148677253120000\) and \(13/2825080679641651200000\).
That process agrees on every first-offer price because it is
given the whole initial menu. It offers the final trial after
the shared (58,64), where the logical record refuses despite
both names still living. It therefore cannot match the
completion support from that fifth selection alone.

## Exact method and reproduction

The previous literal seed coordinates are replayed through the
seven accepted payments. At the fifth cut, the older exterior
and the local family have independently enumerable weight
tables conditional on the transferred parity. Every subsequent
internal or outside doubling or cross in its own factor is
projected by the four hidden fillings of the original law.
When a fifth payment combines one older name and one local
name, each remaining factor must support both fillings of its
removed letter. If the zero fillings require entrance parities
\(a,b\), the required parity of the new issue is \(1+a+b\)
modulo two. The dropped-letter intersections implement this
common-setting requirement. The new mixed six supplies the
connection between the two shortened factors. The sixth and
seventh issues can likewise retain an exact parity condition
without expanding the rest of the relation. A legal competitor
on any two names is a two-letter reversal witnessed in one
consistent pair of parity assignments. All other factors keep
identical rows throughout that reversal.

Representative fifth pairs are grouped by birth group and
by the four already living suffix inputs kept individually
fixed. Each named fifth is listed among its aliases, and its
selection price is checked against its representative. For
each submitted record the subsequent names are literal. The
two-orientation probability is recomputed at every subsequent
cut with all eligible competitors. The pure-entrance marks
come from the independent affine completion calculation, and
its legal and successful internal choices agree with the
literal full-draw support on both actual arms.

The full capped run took 14.03 seconds at 81,988 KiB peak
resident memory.

~~~sh
timeout 45s prlimit --as=536870912 python3 -B research/BINARY-CHOICES-20261215-001/replay/check.py --pilot
timeout 180s prlimit --as=1073741824 python3 -B research/BINARY-CHOICES-20261215-001/replay/check.py
~~~

[Code](check.py) · [Pilot](pilot.json) · [Exact receipts](receipt.json)
