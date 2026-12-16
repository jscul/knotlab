# Independent parity-separated replay

The BB pilot replays the named preparation from the seed, then prices the first two payments in the common test. It compares the whole compatibility table and all degrees with explicit projected weight tables at both cuts. The pilot took 0.03 seconds including startup at 17 MiB. At most 62 priced transitions and the larger late-cut factors suggest a total of a few seconds. The full calculation is capped at 45 seconds and 1 GiB.

The numbers of local exteriors admitting both equal fillings are 60 on \(q\) alone and 60 on \(p\) alone for AA, versus 96 and 60 for BB. For all four fillings at one exterior, \(J\) has zero witnesses in AA and 12 in BB. The rest of the full relation is retained. The common untouched factors multiply these local counts by the same number. Both named preparations cost \(1/51480\) from 40.

| Record | AA | BB |
| --- | ---: | ---: |
| Four payments on \(C\) alone or \(U\) alone | \(3/62808200\) | \(3/62808200\) |
| Complete \(C\), then take the first three \(U\) payments | \(1/444179590400\) | \(3/7141041107200\) |
| Complete both tests | 0 | \(9/3120634963846400\) |
| Withhold the fourth \(C\) payment, then complete \(U\) | \(3/114031151153920\) | \(3/114031151153920\) |
| Delay the fourth \(C\) payment until just before the \(U\) trial | 0 | \(9/49831613054263040\) |
| Replace \((C_6,F_1)\) with \((C_6,E_2)\), then complete \(U\) | \(1/12999551231546880\) | \(1/12999551231546880\) |

The full origin record is \((C,C),(C,C),(C,1),(C,2),(U,U),(U,U),(U,5),(U,6)\), with subsequent issues numbered chronologically from one. The final candidates \((68,99)\) are living on both sides. AA has them in different parts. BB gives them degree 23 and six slot choices under the same origin record. Both sides have 76 eligible names at the trial. The delayed comparison keeps the same candidate identities by a consistent naming of issued slots. Multiplying by the exact BB preparation price gives \(1/17850031993201408000\) jointly from 40.

Literal projection establishes all permitted sectors at the preparation. An exterior weight tuple and the two issue parities index independent full mixed classes. Each internal join acts within its family table separately at each initial parity. Empty descendant tables remove their corresponding sectors. A reversal between families requires a single-letter change supported in each family and a compatible sector transition. The analogous tests across the exterior and each family retain every competing offer. Literal materialization during the pilot confirms all degrees for the two small cuts. Later degree totals, slot multiplicities, first departures and stops are recorded and check normalization. The unpooled record has exactly one grouped payer type at each positive prefix, so all slot choices are counted and no other matching can evade the refusal. Other records were outside this calculation.

The full replay took 0.05 seconds at 17 MiB. [Code](check.py) · [Exact receipt](check.json)

~~~sh
timeout 25s prlimit --as=536870912 python3 -B research/JOINT-PAYMENT-20261215-001/replay/check.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/JOINT-PAYMENT-20261215-001/replay/check.py
~~~
