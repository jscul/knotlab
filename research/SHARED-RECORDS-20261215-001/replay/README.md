# Independent backward replay of the four doubles

The pilot ran the full first permutation, including its four
single-output probes, two-output joint and single trials, and
the discharge. It took 0.05 seconds at 16,428 KiB. Linear
scaling to 24 permutations gives about 1.2 seconds. The full
run is capped at 30 seconds and 384 MiB.

## The 24 orders

The seven-payment seed preparation costs \(1/1617653547417600\)
by name and \(25/12382832\) by origin. All 24 four-double orders
and eight shortening singles are legal. Their named and origin
prices agree step by step. While the doubles are in progress,
the part comparison transports each older six to the one serving
that rank in the other tape. It fixes the output identities by
rank. During shortening, the menus match on the literal names.
At the comparison cut all histories have parts of 2, 2 and 80.

Spending any of 51, 57, 63 and 69 with outsider 117 costs
\(1/3318\) by name or \(6/553\) by origin. With the same new
outsider 123, precisely the older pair associated with that
issue loses its outside offers. All other older probes cost
\(1/3564\) by name. The 24 assignments give 24 different
labelled refusal matrices. A deterministic predictor given this
matched present data needs at least 24 distinguishable values
of additional information on this comparison family, or five
bits in a fixed-length binary code. The conclusion uses the
specified name equivalences and no prior record that would
already determine the double parents.

## Joint trial and separate tests

The two paid uses (51,117) and (63,123) cost \(1/11825352\)
by name or \(2/18249\) by origin from the common 84-name cut.
They give parts of sizes 2, 2, 2, 2 and 84 on every choice
of the two independent swaps.

| Swap in the first pair | Swap in the second pair | Joint (37,49) | Separate named sequence |
| --- | --- | --- | --- |
| No | No | Pays | Both pay |
| No | Yes | Refused | Second refused on (49,135) |
| Yes | No | Refused | First refused on (37,129) |
| Yes | Yes | Refused | First refused on (37,129) |

All candidates for the joint trial and the first refusal are
living. Independently probing (37,129) and (49,129) at the
common two-use cut yields the two restrictions separately.
The joint trial costs \(1/3818\) by name or \(2/1909\) by
origin when offered. The paid separate sequence costs
\(1/3818\) then \(1/3888\) by name, or \(6/1909\) then
\(1/324\) by origin. With both paid uses and the later test
included, the named and origin prices from the common cut are
\(1/45149193936\) and \(4/34837341\) for the joint path,
and \(1/175540066023168\) and \(1/940608207\) for the
separate path.

Two separate restrictions suffice. The joint pair can meet
exactly when both names remain in the same large part.
The checked simpler rule starts from the ordinary parts,
keeps the indicated old-pair association, and detaches
the counterpart after each registered outside single. It
reproduces the named and origin prices, permissions and
resulting parts for these trial and discharge paths.

## Discharge

The four consecutive singles on 51, 57, 63 and 69, at each
step with the least newly issued outside name, cost
\(1/184208711258880\) by name or \(9/987057995\) by origin
from the common cut. Both are constant across all 24 orders.
The fully labelled missing relations after discharge agree.
The exact formula has six separate opposite pairs (the
two earlier releases and all four older remainders), and
all other groups mixed with the fixed total parity of the
88-name part. No earlier association remains in those
relations. All checked draws have zero stop mass.

## Method

The reached preparation supplies four intact sixes within a
mixed collection and two already separate pairs. After a
double, the surviving old group must mix whenever its new
issue is odd. Two outside singles shorten that requirement
to the remaining pair. An outside single of the associated
issue varies its old letter in both completions, making its
prior parity vary. The old pair must then be opposite and
becomes independent. Conversely an outside single of a
remaining old pair requires its associated issue to be
even, so that issue becomes independent. These conditional
mixing tests are pointwise at the same surviving letters.
In the registered schedule the outside chain uses mixed
spare remainders and keeps all unrelated roles available.

The implementation asks backward whole-parity queries for
actual offers, using the complete-part theorem and symmetry
of the live slots from each birth. Every draw is priced over
all named parts. The discharge check separately writes every
spent letter as an affine expression in the survivor parities
and the free hidden payer orientations. It then eliminates
the hidden letters in the all-zero and all-one test for each
birth. This gives a symbolic predicate for all missing
words, including both of the constants on each survivor
group. The normal forms agree under identity of the
surviving names across all 24 histories. It does not require
expanding the 100-name word tables.

The full replay took 0.37 seconds at 19,424 KiB.

~~~sh
timeout 30s prlimit --as=402653184 python3 -B research/SHARED-RECORDS-20261215-001/replay/check.py --pilot
timeout 30s prlimit --as=402653184 python3 -B research/SHARED-RECORDS-20261215-001/replay/check.py
~~~

[Replay](check.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
