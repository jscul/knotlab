# Independent replay of a transfer and a third choice

The pilot completed standard OOO with all five separate solo checks,
both trial offers and common-exterior witnesses. It took 0.39 seconds
at 55,192 KiB peak resident memory. At this cost 24 arms would take
about ten seconds. Reused family tables should reduce that cost.
The combined run is capped at 90 seconds and 1 GiB of address space.

## Results

All eight regular histories and both separate sets of eight substitute
histories reach 84 names. \(T\) admits odd support precisely when the
third partner is O, and the solo test agrees. Its comparison exchange
with 31 preserves the relation precisely when the partner is C. The
third choice keeps the full exterior-sector table fixed.

| Continuation | Odd support on P at 52 | Odd support on S at 68 and 84 | Odd support on W at 84 | Both final offers |
| --- | --- | --- | --- | --- |
| Regular | First two OO | First two OO | Every arm | OOO only |
| Upstream substitution (44,52) | Every arm | Every arm | Every arm | Third O, any first two |
| Transfer substitution | First two OO | Every arm | First two OO | OOO only |

Even support survives in every reading. Separate four-payment
records on P, S, T and W give the corresponding odd-support answer
and keep their fourth candidates living. Regular OOO has both the
S–T and W–T offers. Changing just X, just Y or just the third partner
gives COO, OCO or OOC and removes both offers. All 36 slots have the
same offer status in each comparison.

The substituted transfer keeps the same earlier companions and pays
all six P names, just as the regular transfer does. It also keeps the
same trial positions. S by itself loses the ability to distinguish
the earlier preparations, and the full offer still distinguishes
them. In the ordinary transfer, W already has this combination of
an uninformative single test and an informative joint offer. Changing
only the upstream fourth payment can also change the offer without
changing the surviving companion counts. Neither the single S
response nor the counts explain the offer across these comparisons.

### Fixed exterior

At a fixed original exterior of P, the terminal family has four
mixed groups of sizes (5,5,6,6). Its total parity is the entrance
parity of P. With an even entrance, the regular transfer restricts
S to mixed even weights, leaving all mixed W weights possible.
The transfer substitute restricts W to mixed even weights, leaving
all mixed S weights possible. With an odd entrance, all mixed S
and W weights are possible under either transfer. The exact
conditional tables have 80 and 200 weight rows at even and odd
entrance respectively. The receipt includes explicit descendant
fillings keeping all 46 old non-P names fixed for each entrance
supported at the start of the transfer. Separate entrance cases
can require different old exteriors.

A one-letter flip in the transferred family reverses the old P
entrance parity, even if every other descendant is fixed. At a
positive S–T offer, the checked missing words fix all other living
letters, including W. Compare their corresponding exterior sectors:
the input parity of the transferred family and that of the older X/Y
family reverse together while the Q-family sector stays fixed.
The W–T check also uses two actual words and leaves S fixed.
The same witnesses need no reading action and no old P letter
remains available. The comparisons keep the dependence on the
older joint relation and supply no unique claim about how that
relation must be represented.

### Exact pricing

Each named preparation through 36 costs \(1/2180315650867200\)
from the seed. At all 84-name trial cuts every name is eligible.

| Positive trial preparation | Per-payer degrees | Total legal offers | One named pair | Any of the 36 pairs |
| --- | --- | ---: | ---: | ---: |
| Regular OOO | 61, 61 | 2,122 | 1/2562 | 6/427 |
| Upstream substitute, third O | 83, 83 | 3,486 | 1/3486 | 6/581 |
| Transfer substitute, OOO | 61, 61 | 2,122 | 1/2562 | 6/427 |

The two trial columns are the same for S–T and W–T. The following
are examples of complete chronological origin prices after 36,
ending just before either trial.

| Prefix segment | Regular OOO | Upstream substitute with third O | Transfer substitute OOO |
| --- | ---: | ---: | ---: |
| First combination | 1/80920840 | 1/97105008 | 1/80920840 |
| Transfer | 9/1409183776 | 1/1124483360 | 9/2818367552 |
| Two new crossings | 5/14994 | 25/161738 | 5/14994 |
| Third choice and receipt | 9/191330 | 9/375250 | 9/191330 |

The transfer substitute on OOO gives the same named path price
as the regular transfer, with half the chronological origin mass.
The receipt carries all conditional and product prices from 36 and
from the seed, including each solo record and the refused outcomes.
All menu weights sum to one, with zero stop mass at all checked
draws. Departures on the first incompatible draw and the retained
record partition the free weight. No optional test payment is
included in the actual record.

## Exact calculation

The replay starts with the actual named handling of the seed.
At 36, it verifies exact equality with a parity-conditional product
of three families, the X/Y descendants, the Q descendants and the P
descendants, at each old exterior weight tuple. Full mixed classes
within a birth group are retained. Each later payment projects the
two named inputs in their own family and keeps every compatible
sector. A pair in one family is supported by a completed two-letter
flip there. For a cross-family choice, the two local one-letter flips
must lead between the same two exterior-sector states. This gives
every competitor, including offers across the families or between
a family and the old exterior. Prior immutable replay code supplies
the literal local projection and the exact two-order pricing formula.

The complete capped rerun took 6.89 seconds at 66,128 KiB peak
resident memory. The experiment is bounded to these preparations
and these payments.

~~~sh
timeout 30s prlimit --as=536870912 python3 -B research/COMBINE-AGAIN-20261215-001/census/reuse.py --pilot
timeout 90s prlimit --as=1073741824 python3 -B research/COMBINE-AGAIN-20261215-001/census/reuse.py
~~~

[Code](reuse.py) · [Pilot](pilot.json) · [Full receipt](receipt.json)
