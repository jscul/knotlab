# Independent replay from a released even six

The pilot replayed one complete order, the joint payment, the
substitute and the trial after the substitute. This included
backward menus in the released family and in the full global
state. It took 0.06 seconds at 17,316 KiB. Five orders suggest
about 0.3 seconds. The full run is limited to 30 seconds and
384 MiB of address space.

Adding the separate reader on the paid issue, the substitute
issue and both released issues took 0.10 seconds at 17,584 KiB
in the same pilot. The expanded five-order estimate is under a
second at the same cap.

## The finite five-order comparison

The named seed prefix to the separate E=39–44 has price
\(1/162807321600\), or \(3/134596\) as an origin record. E is
an independent mixed-even six. The other parts have sizes
2 and 24. The first four local payments spend all six original
E names, and local 25–30 becomes another independent mixed-even
six. The following four crosses give the intended four intact
groups and two separate opposite pairs. The local part sizes
are then 2, 2, 6 and 28.

The common preparation reaches the trial cut with local parts
of sizes 2, 2, 2, 2, 6 and 80 in all five orders. Both
literal and origin preparation prices agree. Every one of the
94 local names is eligible, and the consecutive global history
has 120 eligible names. The four doubled inputs are ordered
as follows.

| Inputs to the four doubles, in order | Joint (41,53) | Substitute (80,86) | Joint after substitute |
| --- | --- | --- | --- |
| 31, 37, 43, 49 | Offered | Offered | Offered |
| 37, 31, 43, 49 | Refused | Offered | Refused |
| 31, 37, 49, 43 | Refused | Offered | Refused |
| 37, 31, 49, 43 | Refused | Offered | Refused |
| 31, 49, 43, 37 | Offered | Offered | Offered |

The same words with all other letters fixed test the two
equal and two opposite payer orientations. In the successful
orders, both classes have a witness. For the equal class
start with the two remaining older pairs mixed and give
each paid slot zero. The two flips would make their pairs
constant. Both linked intact sixes can be chosen mixed even,
so the flips are allowed together. If either selected
original group was already isolated by the preceding outside
single, its opposite pair cannot make that change. The
affine test checks this using the same older word on all
five orders. Both old payers are alive even in the refused
orders. No new issue is written on refusal.

## Products and controls

The joint payment releases exactly 61–66 and 73–78 as
independent mixed-even sixes. Both previously belonged to
the 80-name part and supported odd words there. Neither
is the actual new issue, 139–144. The remaining main
part has 72 names. On separate copies, the ordinary
four-payment reader completes on 139–144 and refuses on
each released six after a common legal three-payment prefix
with live trial names. The separate even sixes retain their
mixed words with fixed even parity, and no outsider can
join either six.

The substitute releases neither six and keeps the same
trial inputs alive, with the same trial status on all five
orders. Its own new 139–144 also has odd support and passes
the separate reader, including on the three orders that
refuse the real trial. The isolated response of the issue
therefore cannot distinguish these two uses. Exchanging
the old parents of the two successfully released issues
gives different full missing relations just before the
trial. The receipt supplies actual words distinguishing
each direction. After the two successful alternatives, the
full relations agree under the identity on all living names.
This equality follows from the complete affine conditions,
with no remaining conditional constant tests.

## Exact draw prices

| Payment when offered | Local named | Local origin | Consecutive global named | Consecutive global origin |
| --- | ---: | ---: | ---: | ---: |
| (41,53) | 1/3713 | 4/3713 | 1/4740 | 1/1185 |
| (80,86) | 1/3713 | 25/3713 | 1/4740 | 5/948 |
| (41,53) after (80,86) | 1/4067 | 4/4067 | 1/5146 | 2/2573 |

The exact conditional prefixes, products from the original
eight, all degrees, numbers of offered pairs and origin-slot
multiplicities are in the receipt. Every eligible-name
denominator includes the other parts for the consecutive
global prices. No checked step has stop mass.

Each product from the original eight includes the six
payments that release E, the eight replacement and collection
payments after E, and the remaining payments for the chosen
order and trial. The eight-payment factor is
\(1/6877037084037120000\) by name and \(1/9826584768\) by origin
under consecutive global draws. The replay checks each
assembled product against multiplication of the individual
draw factors on the complete path.

The local rate is the rate of the next draw within the
descendants of E. At a fixed local cut with \(s\) live
names the next global draw acts there with probability
\(s/N\). All living names are eligible. Outside actions
preserve the local complete parts, and \(N\) increases by
four at each intervening payment. The chance of avoiding the
local family forever is zero since the sum of \(s/N\) over
such delays diverges. Conditioned on the next local draw,
the part degrees and eligible local denominator are those
used in the local prices. The consecutive global product
instead charges every intervening draw to the stated exact
path or to leaving that path.

## Independent method

Pulling the free two-name query backward gives actual pair
permissions, and querying a whole intact six tests its odd
support. The complete-part theorem and interchangeable
surviving slots give the whole competitor counts. The replay
also translates each local ordered payment to the actual
global name and checks the same offer, degree and exact
price under the full global tape. The common-setting and
full-relation checks eliminate the hidden orientations as
binary affine variables. They compare the exact allowed
weights under each survivor-parity condition and check the
specified old equal and opposite fillings on fixed exteriors.

The final five-order run took 0.24 seconds at 17,996 KiB.
The checks above are for this finite construction.

~~~sh
timeout 30s prlimit --as=402653184 python3 -B research/ISSUE-SIZE-20261216-001/replay/check.py --pilot
timeout 30s prlimit --as=402653184 python3 -B research/ISSUE-SIZE-20261216-001/replay/check.py
~~~

[Replay](check.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
