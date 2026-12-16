# Independent pooled-origin price replay

The pilot through five preceding-birth draws and three old-only
doubles took 0.07 seconds at 17,352 KiB. There were 456 odd and
111 even live preceding-birth role tapes at step five. In each
of the next three steps a tape has at most three children.
Scaling the pilot by that additional volume and by the increase
in menu probes gives an estimate of a few seconds. The complete
run is limited to 45 seconds and 384 MiB.

## Results at the pooled eighteen

Each named preparation (1,2), (3,4), (5,6) has probability
\(1/61425\). Allowing all initial-name choices for those three
consecutive doubles gives \(2/1365\) at either entrance. Both
openings have one complete part of 18. The following prices are
conditional on the opening.

| Record | All odd | Mixed even |
| --- | ---: | ---: |
| Two old–old payments | 40/77 | 64/119 = 704/1309 |
| Old–old, then seven old and immediately preceding issue | 61379191259136/51946848235573410119 | 0 |
| Nine old–old payments | 224593214713235721344/106914308295704972336275876875 | 3928734670804352/3761465240406680443762125 |

The eight-payment record has 7,140 legal hidden birth-role tapes
and 1,983,411,505,152,000 named placements on the odd entrance.
On mixed even, 150 hidden birth-role tapes survive the first
seven payments. Each of their 450 possible eighth placement
types is refused. The seven-payment prefix has positive price
on both. Its prices are \(107398213632/4774965367733561\) and
\(44136861696/31722819857603875\) respectively.

One odd witness spends three pooled names from each of the
three true older groups. Its named pairs are (7,8), (9,25),
(13,31), (14,37), (15,43), (19,49), (20,55), (21,61).
This one named tape costs \(1/1756053391474227470625\).
The full conditional price above includes all allowed allocations
and their actual competitor counts, not only this allocation.

Nine old doubles give 15 terminal count states at odd and
seven at mixed even. These aggregate 281,400 and 31,920 ordered
hidden birth-role tapes respectively. Since nine doubles spend
all 18 names of O, the tally that retains only the number of O
payers has an identical infinite record on these events. It
begins with nine twos and has zero thereafter. The positive
probability of that tally in both laws applies to this coarser
observer. The explicit eight-payment comparison retains the
immediately preceding birth origin and supplies a different
finite record.

## Backward calculation

A possible pair asks for a whole binary parity class on those
two names at one exterior. The script pulls that product query
back through the named history, then checks it against the
six-name pure entrance. It directly checks the seed test by
enumerating all six-bit words for every pair query at the two
eighteen-name cuts. Using the proved complete-menu property,
one backward probe between representative surviving birth
groups tests whether those groups belong to the same part.
The price of a named pair in a part of size \(m\) is
\(2/[N(m-1)]\), with \(N\) including every living name.

For the preceding-birth record all three original birth groups
remain explicit in the calculation while the observer sees
only O. The first pair takes two slots within one group or
one slot from each of two groups. Each subsequent choice has
one slot in an eligible old group and six interchangeable
slots in the preceding issue. Choices from the same group have
the same continuation under a consistent renaming that fixes
what has already been used. From every accepted prefix, the
code multiplies the named pair price by all its remaining slot
choices. Refused placements contribute zero. A different legal
draw leaves the registered record and is charged to its first
departure. Every checked menu has zero stop mass.

For the old-only records, the six possible unordered pairs
of true old origins give the count state. All such payments
have disjoint inputs and use none of one another's outputs.
Their allowed predicates consequently commute under one matching
of fresh births. Within a count state, any order has the same
next old-pair prices, even when matching the fresh issues
requires permuting their chronological identifiers. No subsequent
draw in this old-only record uses those identifiers. Summing the
incoming probabilities and rebuilding a canonical representative
therefore preserves the complete weight. The receipt preserves
both ordered-origin counts and named placement counts as coverage
checks, separate from probabilities.

The full replay took 0.73 seconds at 44,584 KiB peak resident
memory. It reuses only the accepted backward projection from
[the earlier independent replay](../../FREE-EXPOSURE-20261215-001/replay/check.py).

~~~sh
timeout 30s prlimit --as=402653184 python3 -B research/LOST-ORIGINS-20261215-001/replay/check.py --pilot
timeout 45s prlimit --as=402653184 python3 -B research/LOST-ORIGINS-20261215-001/replay/check.py
~~~

[Replay](check.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
