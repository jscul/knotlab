# Independent fixed inside-family comparison

The pilot completed CCO under both transfers, including all six
separate solo tests and the common-word trial checks. It took
5.38 seconds and peaked at 325,436 KiB under a 512 MiB cap.
A linear estimate for 24 arms is about 65 seconds. Allowing for
the larger supported tables on OO and releasing the prior local
projection caches at each arm gives a working estimate under
three minutes. The full run is capped at four minutes and
1 GiB of address space.

## Exact comparison

All 24 histories reached 80, eight per continuation. All solo
tests agree with the corresponding odd-support readout. The
first three payments and both living final candidates are present
even when a solo test's last payment is refused. Even support
occurs on S, W and T throughout. T has odd support exactly on
third O, and its earlier comparison with 79 preserves the relation
exactly on third C.

| Continuation | Third C | Third O with first two CC, CO or OC | OOO |
| --- | --- | --- | --- |
| Ordinary transfer | Neither offer | W–T only | Both |
| Transfer substitute | Neither offer | S–T only | Both |
| Earlier (44,52) release, ordinary transfer | Neither offer | Both | Both |

For each negative earlier preparation, S gives an even-only
response under the ordinary transfer and W does so under the
substitute. The other issue admits both parities. In the release
control both admit both parities. The two transfer schedules keep
all surviving names identical. After excluding S and W, the
ordinary and substituted histories give each named T slot the
same outside partners. T's full degrees are 5 on third C, 27 on
third O with a negative first pair of choices, and 57 on OOO.
The full T degree and its outside count cannot tell which
marked pair was refused. On a negative earlier answer and
third O, the full exterior report for S and W does distinguish
the histories. The even-only issue has no partner beyond its
birth, and the other has 16 partners outside S, W and T.

At every fixed supporting old exterior, the three local payments
change total family parity from \(b\) to \(1-b\). The last six
admits odd weights only when its old leftover L companions can
be mixed. With an even entrance, the ordinary restriction is
S even and the substitution makes it W even. With odd entrance
the two terminal tables agree. The exact tensor calculation checks
these conditions against every local weight row and retains all
unchanged exterior factors. Each trial reversal flips two names
in the same family and preserves that family's total parity.
For an even entrance and third O, a single full missing word
common to both histories is supplied for each trial. Its reversal
works only with the even-only restriction on the other issue.
For the odd entrance on OOO, the comparison is repeated and its
reversal works on both. Exchanging S and W carries the full
relation across the transfers but carries the named trial to
the other test. The common exterior and fixed names remove a
different older setting as an explanation of the separating word.

## Prices and method

The named price through 36 from the seed is
\(1/2180315650867200\) on each preparation.

| Offered trial | Payer degrees | Probability of one named pair | Probability of any of 36 pairs |
| --- | --- | ---: | ---: |
| Negative earlier answer and third O | 27, 27 | 1/1080 | 1/30 |
| OOO, either transfer | 57, 57 | 1/2280 | 3/190 |
| Release with third O | 79, 79 | 1/3160 | 9/790 |

Every trial cut has 80 eligible names. The receipt includes
outside partner identities, degree histograms, all competitor
counts, named and chronological origin prices and their exact
products from 36 and from the seed. It treats each named or
origin departure as the first failure of that record. There are
zero stops. No solo test is a factor in an actual trial price.

The implementation reuses the immutable three-family product
from [the prior replay](../../COMBINE-AGAIN-20261215-001/census/reuse.py)
through the transfers and then projects the three new named
payments inside the P family. It checks all eligible offers
including cross-family draws while the registered trial uses
two payers from the same family. The full calculation took
87.51 seconds at 301,072 KiB peak resident memory.

~~~sh
timeout 30s prlimit --as=536870912 python3 -B research/FAMILY-RESTRICTION-20261215-001/replay/check.py --pilot
timeout 240s prlimit --as=1073741824 python3 -B research/FAMILY-RESTRICTION-20261215-001/replay/check.py
~~~

[Replay](check.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
