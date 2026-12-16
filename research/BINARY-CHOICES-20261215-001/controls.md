# Is a single question still enough when the law changes?

[Design](principle.md) · [Proof](binary.md) · [Direct checks](direct.json) · [Constant-size checks](constant.json) · [Review](review/foundation.md)

A permitted old filling in the incoming rule can contribute to a missing successor only if **all** the permitted fillings are old missing at that same exterior. At one fresh word this means the incoming relation admits exactly the two even or exactly the two odd payer words. Otherwise that fresh word is unusable. In the receipts −1 in a payer table means unusable. In a question it means the parity is free. Zero means even and one means odd.

## The conflicting settings

Use four fresh letters, in order. For 00xy require input parity x+y modulo two, for 11xy require 1+x+y, and for 01xy and 10xy allow all input pairs. The first two kinds are usable separately. Asking for a **whole even class** on the first two fresh letters requires both 00xy and 11xy at the identical x,y and identical old setting. This would need every payer word missing at that setting, impossible by full erasure. Give 11xy the same demand as 00xy instead. Now the question reduces to whether the old payers admit either complete class, since x+y can be chosen either way. These statements concern testing a successor. A separately specified question need not itself be realizable by payments under that rule.

## Exact controls

[Direct enumeration](direct.py) uses all 742 nonempty missing lists on four names with no one-letter change. For each incoming table, project the allowed relation literally and check all simultaneous questions on the successor, including those with odd or even fixed on any group size at least two. Group words by unchanged letters and tuple of parities to get the actual test sets. Compare the vector of 742 truth values with the proposed earlier question or impossibility. All 61 four-name questions and impossibility give distinct vectors.

At two fresh letters the 742 proper admissible incoming tables give 35 distinct demand profiles. We checked the projection of every table against its representative at all 742 starts. The completely unrestricted incoming table, if permitted, has all words unusable and gives a profile already represented. Then for each representative we used all 61 successor questions. We also checked five growing rules. Their actual allowed lists pass the canonical test. The two offset cases below are the comparison above.

| Fresh names | Rule or profiles | Questions per rule | Starts allowing payment per rule |
| ---: | --- | ---: | ---: |
| 2 | All 35 profiles | 61 | Varies |
| 3 | Odd total | 304 | 418 |
| 4 | Odd total | 1,747 | 418 |
| 4 | Odd or constant | 1,747 | 418 |
| 4 | Offsets agree | 1,747 | 418 |
| 4 | Offsets conflict | 1,747 | 418 |

All **6,994,834** comparisons agree. The twelve-start pilot, 113,124 comparisons, took 0.34 seconds at 15,904 KiB. Direct scaling projected 22 seconds. The full check took 2.96 seconds at 15,860 KiB.

[Constant size](constant.py) starts at the empty question and closes backwards under one further payment, allowing every consistent assignment of names. Separately it grows just the list of individual group sizes and sign modes. Close that list under merging, then form all disjoint combinations. The two procedures use the same one-step reduction and independently check the passage to individual groups. The total number of attainable questions including the empty one is 1, 10, 15, 35 or 40 on respectively 1, 16, 10, 4 or 4 profiles. The three-profile pilot took 0.04 seconds at 13,352 KiB. The 35 profiles projected under a second and took 0.05 seconds at 12,672 KiB. The finite closure is for four living names and two fresh names. The proof covers the unbounded case.

~~~sh
r=research/BINARY-CHOICES-20261215-001
for f in direct constant; do
  prlimit --as=536870912 -- python3 -B "$r/$f.py" | cmp - "$r/$f.json"
done
~~~
