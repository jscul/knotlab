# Independent parity-kernel replay

The timed pilot followed the released even source through both
rounds, all fork offers and the full observer. It took 0.12
seconds and peaked at 18,196 KiB under a 512 MiB cap. Eight
registered preparations and somewhat larger positive-entrance
tables give an estimate of a few seconds. The full run is
limited to 45 seconds and 1 GiB of address space.

## Exact result

At a fixed entrance setting the six has all mixed words of its
one entrance parity. The complete local relation was projected
for each of the two input parities. A cross copies odd availability.
A within-first-six choice gives both parities at either entrance.
For a scope that admits the intact source with odd availability \(u\),
the next availability is \(u\lor w\), with \(w=1\) for the within
choice. An even entrance followed by two crosses leaves a negative
response. The other seven registered paths have a positive response.
The law refuses the last trial on just that negative path after the
same first three payments and with both final candidates living.

The released even opening is reached at named price
\(1/162807321600\). Its initial menu divides into complete parts
of sizes 2, 24 and 6. On the coupled control, reached at
\(1/28\), the whole menu has one part of 12. Thus the two
openings already differ in the whole menu and the position of
the source. Rates in the two settings include these different
competitors.

| Opening and path | Final candidates | Their degrees | All offers at trial | One named pair | Origin event |
| --- | --- | --- | ---: | ---: | ---: |
| Released, cross/cross | (92,99) | 11, 5 | 598 | 0 | 0 |
| Released, cross/within | (92,99) | 33, 33 | 958 | 1/1254 | 1/209 |
| Released, within/cross or within/within | (92,99) | 49, 49 | 1,502 | 1/1862 | 3/931 |
| Coupled, all four paths | (62,69) | 55, 55 | 1,540 | 1/1540 | 3/770 |

All 76 or 56 names respectively are eligible at these trials.
Positive observer origin events have six slots. The released
trial part sizes are respectively (2,24,16,16,12,6),
(2,24,16,34) and (2,24,50), and the coupled trial retains one
part of 56 for all four paths. The receipt includes each full
part membership and all one-step named and origin prices,
including the seed prefix, both rounds, the common observer
prefix, the trial, and products. All stops have mass zero.

## Unconditioned fork prices and relative odds

The three named fork offers tie at each cut. Their shared
named prices are:

| Opening | First fork | Second after cross | Second after within |
| --- | ---: | ---: | ---: |
| Released even | 1/260 | 1/364 | 1/812 |
| Coupled positive | 1/190 | 1/630 | 1/630 |

The across-origin offer has 36 slots. The two within-origin
offers each have 15, with both orientations already included.
Conditioning on the across pair and one named within pair gives
cross probability \(1/2\). Conditioning on the across origin
and one designated within origin gives \(12/17\). If both
within origins count, the cross probability is \(6/11\).
These prices are set before any later success condition. They
do not give the probability of reaching the comparison by
other histories. At the fork the complete local relation is
symmetric under exchanging the first two issues, at each
entrance parity and each exterior. Therefore these named and
relative odds are unchanged by any other exterior relation
that supplies the stated mixed-six entrance sections. Absolute
prices can depend on that relation through the eligible
population and the common payer degree.

## Method and comparison instructions

Start with literal projection from the eight-name seed. At each
opening, removing the intact source leaves a weight table
conditioned on its parity, and reconstructing the full openings
verifies equality. At each later four-payment boundary the new
intact issue again has an unrestricted mixed class conditional
on its parity. Project its surviving companions into a factor
with the two adjoining parity variables. Freeze that factor
and apply the same calculation to the new source. Exact equality
is checked for all local weight rows in both input parities.
Thus the same support update composes for any finite number of
prescribed rounds. Companion settings in the frozen factors
still have to agree when testing a later two-name reversal.

To find a legal pair the code compares any two complete parity
assignments. Unchanged factors must have a common row, and
each affected factor must support precisely its requested one-
or two-letter change. Whole-menu components are checked to be
complete, of fixed parity, and exact independent factors of the
missing relation. The latter follows from equality of the full
cardinality with the product of projection cardinalities,
calculated by finite inclusion and exclusion over the parity
assignments. This supports permanence under subsequent
payments. Every nonmatching offer is charged to the first
departure from the specified record.

To compare separate implementations, match the two opening
keys and the four paths by their chronological choices. Match
each row on *pair* and *issued_start*, then compare *eligible*,
*degrees*, *all_offers*, *slots*, *named* and *origin*. *parts*
gives the named memberships in the same row. Each round's
*fork.choices* gives the two named within offers and the across
offer at that cut, with the complete corresponding origin prices.
*observer* gives the common three and the final trial.

The final capped replay took 0.46 seconds at 18,336 KiB peak
resident memory. It borrows only the immutable local literal
projection from [the preceding four-payment census](../../FAMILY-RESTRICTION-20261215-001/census/census.py).

~~~sh
timeout 30s prlimit --as=536870912 python3 -B research/ANCESTRAL-USE-20261215-001/replay/check.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/ANCESTRAL-USE-20261215-001/replay/check.py
~~~

[Replay](check.py) · [Pilot](pilot.json) · [Full receipt](receipt.json)
