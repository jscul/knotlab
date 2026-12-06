# One fresh write on six old distinctions

The exact sweep found **zero eligible comparisons**. Every marked old pair began either unbonded or at a finite bond distance of two or three. The registered test required a finite starting bond distance of at least four. The complete roster census and a clause argument give the same boundary. [Registration](preregistration.md) · [Sweep receipt](sweep.json)

## Exact counts

A comparison consists of a labelled old roster, a held pair paying for a faithful fresh write, and an unordered pair disjoint from the payer. On all 1,048,576 labelled old rosters, the sweep reproduced the archived faithfulness counts and tested every subset of the seven-name relation at each lawful write. All 86,625 held extensions preserve the full old relation. Every old state extends by setting the fresh value opposite the first payer. The step check compared all fifteen old pairs on each of the 66,255 lawful writes, including old pairs with no finite sequence of co-knotted pairs. Any sequence between old names through the fresh name can use the existing held pair instead. [Earlier faithfulness audit](../GROWN-RECURSION-20261205-001F/independent/audit.md) · [Sweep code](sweep.cpp)

| Old roster population | Faithful rosters | Held writes | Faithful writes | Marked comparisons | Finite below four | Unbonded | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Six declared names | 8,809 | 86,625 | 66,255 | 397,530 | 365,490 | 32,040 | 0 |
| All six names written | 7,453 | 76,665 | 58,725 | 352,350 | 344,970 | 7,380 | 0 |
| Connected on written names | 8,798 | 86,565 | 66,195 | 397,170 | 365,310 | 31,860 | 0 |
| Reachable from one knot | 7,508 | 75,135 | 55,845 | 335,070 | 307,440 | 27,630 | 0 |
| All six written and reachable | 6,243 | 65,715 | 48,855 | 293,130 | 288,540 | 4,590 | 0 |

Reachability was computed over faithful predecessor rosters. Removing the last law must leave one of its pairs held and the predecessor reachable, with a single knot allowed as the start. A replay assigns each fresh name at its first chronological appearance. The independent check grows its reachability set forward from singletons and constructs roster models by collecting the laws allowed by each complete assignment. Before restricting payers, its 132,135 old-roster pairs comprise 86,625 at distance two, 35,805 at distance three, and 9,705 unbonded. [Independent check](check.py) · [Check receipt](check.json)

## Why the starting distance cannot reach four

Split each written ternary not-all-equal law into its two clauses, each with three names. A missing word on all six names falsifies one clause, whose at most three names already give a missing subword. For a missing word on five names, try both values of the remaining name. If either failure comes from a clause that ignores that name, at most three retained names suffice. Otherwise choose one falsified clause for each value. At most four retained names occur in those two clauses together. Fixing their values prevents both choices of the remaining name, so the corresponding subword is already absent. These five- and six-name projections therefore fail the proper-part requirement for a bond. Every finite bond distance on the old six-name relation is at most three, even if some declared names were unused or if no payer is available. The clause step is one application of Boolean resolution. [Resolution proof in the program](../../proofs/PROOF-SYSTEM-001A/PROOF-SYSTEM-001A-P001_finite_resolution_proof_system_contract/proof.md)

## Controls

The lawful unbonded-to-finite response appeared in 1,080 labelled comparisons, including 360 on rosters reachable from one knot. The shortest reachable replay starts with `(0,1,2)`, writes `(0,1,3)` on `(0,1)`, writes `(0,3,4)` on `(0,3)`, writes `(1,2,5)` on `(1,2)`, and writes `(0,1,6)` on `(0,1)`. Old names `(4,5)` remain three steps apart. They have no common bond before the last write and gain a five-name bond on `(2,3,4,5,6)` when it lands. Its two missing words, in that order, are `00001` and `11110`. The independent replay checks every prefix, the entire old assignment table, each proper projection of the new bond, and each payer. The separate finite-three control remains at three. [Exact chronological controls](check.json)

The parity control reduces a finite bond distance from four to two while preserving the old allowed states. It exercises the shortening detector outside held-pair ternary growth. The faithful-roster refusal control also preserves its old table. Paying `(2,3)` to add `4` loses `001` and `110` on the unwritten triple `(0,1,4)`, so that write fails the enlarged word gate. [Control receipts](check.json)

## Reproduction

The 1,024-roster five-name pilot reproduced the archived F gate counts. The final six-name C++ sweep took 0.12 seconds and 36,968 KiB peak resident memory. The independent Python replay took 31.16 seconds and 26,180 KiB, checking all 13,755 lawful extensions with any pre-unbonded marked pair. The optional CSV held only its header because no eligible row occurred.

```bash
study=research/WEAVE-MEMORY-20261206-001B
g++ -std=c++20 -O3 -Wall -Wextra -Wconversion -pedantic "$study/sweep.cpp" -o /tmp/weave-memory-20261206-b
/tmp/weave-memory-20261206-b 5 > /tmp/weave-memory-20261206-b-pilot.json
/tmp/weave-memory-20261206-b 6 /tmp/weave-memory-20261206-b-eligible.csv > /tmp/weave-memory-20261206-b-sweep.json
python3 -B "$study/check.py" "$study/sweep.json" /tmp/weave-memory-20261206-b-check.json --check-unbonded
PYTHONPATH=tools python3 -B -m knotlab check \
  --cnf '0 1 2;-0 -1 -2;0 1 3;-0 -1 -3;0 3 4;-0 -3 -4;1 2 5;-1 -2 -5;0 1 6;-0 -1 -6' \
  --loops 2 3 4 5 --contact 6 --witnesses 0 1 --json
```

| Scope | Verdict | Why |
| --- | --- | --- |
| Six-name finite shortening | **Status:** Inconclusive for shortening | The required starting bond cannot occur. |
| One fresh write on six old names | Exhausted | Exact census and clause bound agree. |
| Broader old-bond change | Known alternative | Unbonded old pairs can acquire a bond. |
| G1 Space from a law | Obstruction learned | Six old names cannot support the required starting distance. |

**Next step:** Research directions — selected: #1

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Close the registered six-name test | 3/3 — decisive | 3/3 — exact | Bind census and clause bound → stop at exhaustion | Selected · complete |
| 2 | More old distinctions | 2/3 — could separate outcomes | 2/3 — needs a starting population | Price a larger eligible class only if requested → defer here | Alternative · deferred |

**Corrections:** None. The scheduled starting condition is empty on this population.

**Goals:** G1 Space from a law, finite old-bond boundary.

**Assumptions:** The comparison uses the registered labelled old rosters, held-pair law and finite starting threshold.

**Scaffolds:** The parity relation serves as a detector control. The native census starts from the archived labelled roster population.
