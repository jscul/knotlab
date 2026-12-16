# Independent replay of the 36-name trial

The pilot ran OO in XY order from the seed, pulled back the proposed
trial witnesses and priced both single-issue records. It compared
literal weight tables with the parity-separated menus at the first
two cuts of each single test. It took 0.08 seconds and 26,780 KiB.
The full study has ten named preparations with at most 120 priced
preparation and solo steps. A linear estimate gives about one second,
with allowance for larger exterior tables in the controls. The full
run is capped at 45 seconds and 1 GiB of address space.

## Exact comparison

Even support survives on both issues in every preparation. The table
lists additional odd support and the actual trial in the unchanged
36-name state. Both XY and YX give the listed result for the four main
arms. The separate four-payment tests agree with the odd support
column on each side. Their first three payments are possible in every
case, with both last payers living even on a refusal.

| Preparation | Remaining companions of \(q,p\) | Odd support on U, V | (39,45) | Total offers |
| --- | --- | --- | --- | ---: |
| CC | 1, 1 | No, no | Refused | 306 |
| CO | 1, 2 | No, yes | Refused | 450 |
| OC | 2, 1 | Yes, no | Refused | 450 |
| OO | 2, 2 | Yes, yes | Offered | 630 |
| Paired control | 0, 0 | Yes, yes | Offered | 630 |
| Crossed control | 0, 0 | No, no | Refused | 306 |

The X and Y question swaps preserve the relation precisely for C in
the main arms, independently of the other choice and the order. Both
actual two-payer swaps change the relation in every main preparation.
The different birth orders are matched by the producers of the two
early issues. Both orders leave the main trial on the same named
pair. Every trial has 36 eligible names. In the positive cases the
trial payers each have 35 legal partners, and all 36 slots of the
U–V birth-pair record are offered. The degrees on the refused cases
are (5,5), (5,29) or (29,5).

### Prices

The specified seed-to-20 prefix costs \(1/221760\). Every first and
second early payment costs \(1/190\) and \(1/276\). The next two
named prices depend on the preparation.

| Preparation | \(q\) | \(p\) |
| --- | ---: | ---: |
| CC or CO | 1/378 | 1/400 |
| OC, OO or paired | 1/378 | 1/496 |
| Crossed | 1/14 | 1/16 |

The positive trial costs \(1/630\) for the named pair and \(2/35\)
for the observed pair of births. Keeping one named prefix and one
choice order, the products from 20 are \(1/6194078553600\) and
\(1/172057737600\) respectively. Products from the seed are
\(1/1373598860046336000\) and \(1/38155523890176000\). The refused
trial gives zero for either observation on the other preparations.

The positive single test on CO or OC costs \(1/275952251520\)
for the named tape and \(1/42585224\) for the origin record. On OO
and the paired control, either single test costs \(1/524367043200\)
by name and \(1/80920840\) by origin. The finished tests each have
6,480 interchangeable slot tapes. None of these test payments
contributes a factor to the actual trial. The receipt includes
each step's degree histogram, eligible population, offer count,
named price, origin multiplicity and price. The named and origin
solo departure weights each normalize with their own continuation
price. No step has positive stop mass.

### Mechanism and common setting

Before the receiving payments in the main arms, the surviving old
birth groups are mixed and have odd combined parity. An odd word on
either receiving issue needs both equal fillings of that issue's old
pair at one setting. Its residual companions must be mixed to keep
the original group mixed at both fillings. The two companion counts
give the separate conditions in this family. Their sum predicts the
main trial, while the two one-O arms still give different individual
answers.

The two count controls consume the same four old names. Pairing
within the fours instead makes the receiving issue's odd support
conditional on even parity of the corresponding earlier six.
Crossing the fours twice leaves two separate opposite pairs, so
each receiving issue is even-only. The direct replay checks both
statements on every exterior weight tuple. For the ten histories
there is no reversal of the trial among equal pairs of whole-state
response values. The same check on fixed old exteriors found no
reversal at equal pairs of local responses. These statements concern
the registered histories.

For OO in XY order, the two missing trial words have shared ones
\(\{5,11,17,23,27,33,40,41,46\}\) outside (39,45). They differ only
by adding both trial names. Each trial word pulls back through its
two births at the same old exterior with ones
\(\{5,11,17,23,27,33\}\). Four old pair completions work for each
trial word. The other two trial fillings are admitted at the same
fixed exterior. The paired control supplies a second explicit
witness. A trial permutes freely within U and within V, because the
relation is constant on each weight class of both issues.

The calculation rebuilds the seed history with literal mixed-weight
projection. It checks the 36-name tables against exact parity
factorizations before either separate test. Subsequent internal
payments update the local family at both entrance parities. The
central exterior states retain all competitors. Exact partner counts
give both drawing orientations for every observed pair. Full checks
at initial menus and small solo cuts agree with literal tables.

The final replay took 1.30 seconds at 26,296 KiB peak resident
memory. It uses the immutable [two-choices core](../../TWO-CHOICES-20261215-001/replay/check.py)
for the earlier literal and parity-family operations.

~~~sh
timeout 25s prlimit --as=536870912 python3 -B research/COMBINE-AGAIN-20261215-001/replay/replay.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/COMBINE-AGAIN-20261215-001/replay/replay.py
~~~

[Replay](replay.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
