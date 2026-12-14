# Fourteen additional reached kinds and a 20–22–24 continuation

There are **14 new full marked types** beyond the previous 112. Twelve
act on twenty names, one on twenty-two and one on twenty-four. Each
has a named route from the eight-name seed through birth 35. Each was
reopened as the sole source for the first three whole-family services.
Only type 113 gives a positive fresh-copy mean at these ranks, equal
to $1/11704$ at service 3. The [merged ledger](reachable.json) can be
loaded by the [earlier catalogue reader](../../OFFERED-RETURNS-20261214-001/roster/fresh.py).

## The fifth family service from birth 35

This calculation covers all allocations to the opposite pair and the
sixteen, with the original eligible-first-name weighting. Intermediate
reached losses may have any width. At service five the search scores
widths 20, 22 and 24. A prefix with no defined omission of any reached
source cannot create a later reached birth. A second exclusion uses the
fact that after one service a daughter part has at most four more names
than its acting parent. At the last service every other acting width
lies outside the measured event. The probability accounting includes
all those excluded branches without renormalizing. [Original register and criterion](../instrument.md) · [Search and named records](discover.py) · [Fifth-service ledger](service-five.json)

| Acting width | Named service-5 payments checked | Mass of reached losses | New types |
| ---: | ---: | ---: | ---: |
| 20 | 843,885,000 | $66496/908306685$ | 5 |
| 22 | 192,265,920 | $3392/54759159$ | 0 |
| 24 | 352,107,000 | $5504/3187041$ | 0 |

The named counts are the multiplicities of 6,384 tested final pair
representatives. As in the earlier census, a name permutation used for
branching preserves the actual and every still-defined omitted relation.
The physical test keeps each other named birth. An unavailable input, a
refused retained payment and a legal replay with no restoration are
distinct outcomes. For every recorded causal link, at least one named
surviving pair is offered before and after the later payment on that
single omission. Matching a type requires one permutation of the full
prepayment table and its marked paid pair. [Earlier matching and weighting proof](../../OFFERED-RETURNS-20261214-001/roster/check.md)

The five new IDs 112–116 leave sizes $6+18$, $12+12$, or $2+22$.
All five were reopened for three services across all their resulting
parts. In the three $2+22$ cases, the checked payments at widths 22
and 24 with a defined source omission lost zero surviving meetings.
Type 113 gave eleven width-20 types at its third service, six of
which were new. The fixed-rank counts were repeated from each of the
eleven newly found sources 112–122, with every resulting part charged.
The positive type-113 copy has a named physical first-return control.
The other ten have exact zero means through service 3. [Restart and continuation ledger, with all eleven means](reopened.json)

## Three named releases and their whole-table checks

The twenty-name release begins in the independent mixed-even six
issued from the earlier type 18. The two terminal sixes can exchange
a single odd parity when the old guard permits it. The final payment
makes both terminal sixes independently even and leaves a twelve.
A shorter, separate named route to 22 advances one of the three
initial sixes into a ten before paying across the two other sixes.
A separate route to 24 makes four mixed sixes with exactly one odd.
The code checks the whole missing tables of these three sources
against their stated predicates and uses raw physical omissions on
the named tapes from the seed. [Two-terminal release](../../OFFERED-RETURNS-20261214-001/returns/wide.md) · [Four-six release](../../OFFERED-RETURNS-20261214-001/positive/proof.md) · [Named implementations](releases.py)

| Type | Width | Family service from 35 | Resulting sizes | Earlier service whose omission restores the displayed watch |
| ---: | ---: | ---: | --- | --- |
| 123 | 20 | 23 | $6+6+12$ | 0 and 4, separately |
| 124 | 22 | 6 | $10+16$ | 0 |
| 125 | 24 | 12 | $6+6+16$ | 0 |

All three have zero fresh-copy means through three services. A simple
capacity check also excludes a mean greater than one through service 5
for every new type, and through service 6 for the 22- and 24-name
types. If $v$ is the whole size after a payment and $p$ is the
probability that the first family service touches its receipt, then
$m_X(n)\le(1-p)\lfloor(v+4n)/v\rfloor$. Touching that receipt at the
first service makes the sole earlier omission undefined before any
new loss can depend on it. The counted fresh families are disjoint
and use $v$ names each. The exact first-service probabilities are
in the merged ledger.

## One tape through 20, 22 and 24

Use one of the two sixes released by type 123. Make three disjoint
doubles, advance the third receipt by a double, then pay across the
first two receipts. This is type 124 by a full marked-table match.
Its ten completes the three-double preparation and the four-six
construction before paying the marked pair for type 125. All sibling
receipts, births and names are retained in the omission comparisons.

| Acting width | Absolute birth | Watched survivor pair | Actual lost meetings | Earlier omission that restores the watch |
| ---: | ---: | --- | ---: | --- |
| 22 | 63 | $(358,371)$ | 100 | Birth 58 |
| 24 | 73 | $(388,394)$ | 156 | Birth 58 or birth 63, separately |
| 24 with a receipt double inserted after 63 | 74 | $(388,394)$ | 156 | Birth 63 |

The inserted double pays $(351,352)$ from the receipt at 58, so that
omission stops at absolute birth 64 with precisely those two
unavailable inputs. Every later input and output name is held fixed.
The held-tape check therefore distinguishes the continuous later
link from the direct shortcut available on the unretired tape.

After birth 74 the receipts from the 22- and 24-name payments lie in
different sixteens. A further double in an independent six keeps both
receipts available and keeps the displayed restoration on the
22 omission. As a separate next-service control, a double on the
newest receipt changes its sixteen to one whole twenty and loses
zero surviving meetings. All 15 such pairs are equivalent. They
compete with the other 105 pairs in their sixteen and all pairs
in the other parts of the 88-name family, so their total share is
$(16/88)(15/120)=1/44$. The ledger includes the actual before and
after sizes, both omission statuses and the exact probabilities for
the named paths. [Physical controls and full pair matches](chain.py) · [Chain ledger](chain.json)

## Reproduce

The service-5 pilot on the first pair $(202,203)$ took 11.03 s.
All seven first-pair orbits took 29.56 s at about 111 MiB. Reopening
and the first three means took about 13 s below 177 MiB. The
three prepared releases and the merged ledger took 14.39 s at
about 817 MiB. The continuous-tape pilot took 3.67 s and the
full check 37.01 s below 67 MiB. Every run used a 1 GiB cap.

~~~sh
set -eo pipefail
part=research/AFTER-TWENTY-20261214-001/reached
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 210s \
  .venv/bin/python -B "$part/discover.py" --raw | cmp - "$part/service-five.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 200s \
  .venv/bin/python -B "$part/reopen.py" --follow 3 --fresh 3 --raw --fresh-discovered \
  | cmp - "$part/reopened.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 150s \
  .venv/bin/python -B "$part/releases.py" --input "$part/reopened.json" --fresh 3 \
  | cmp - "$part/reachable.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 110s \
  .venv/bin/python -B "$part/chain.py" | cmp - "$part/chain.json"
prlimit --as=1073741824 -- env PYTHONPATH=tools timeout 95s \
  .venv/bin/python -B "$part/validate.py" --replay
~~~
