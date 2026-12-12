# How much of the first common production comes from coincident returns?

**Counting rule.** At a fixed age, count each birth that is a first common descendant of two freshly released packets from the designated 16-step and 24-step clocks. Give each such distinct birth one count. These are exact counts in the one supplied history. No random draw occurs. This is an inclusive ancestry test. It differs from the [direct meeting of intact packets](../GENERATORS-20261120-001/meeting.md#why-a-later-first-direct-encounter-is-impossible), whose actual members must themselves supply the inputs to the next birth.

Use the [first common birth calculation](rhythm/proof.md). Age is one less than size. At age 96t − 14 the possible packet sizes are exactly
$$
 m = 48(t+r),\qquad n = 48(t-r),\qquad 1-t\le r\le t-1
$$
for positive integer t. Indeed 16 divides m, 24 divides n, their sum is 96t, and both start at the second multiple of their periods. Coincidence means r = 0.

**No double counting across release times.** Fix an earliest birth. In the physical representation it is the union of two packet paths X and Y with m and n members, overlapping on 13. Any other packet path of the first clock in this same union contains at most 13 members of Y. An intersection of two paths in the same tree is connected if nonempty, and the same maximum overlap applies for every choice of exceptional marks and phases. There are only m − 13 members outside Y. So this path has at most m members. The reverse argument bounds the other clock's contribution by n. A second earliest pair would need the same sum and therefore both equalities. The count for fixed lengths already identifies distinct births.

The contributions are
$$
 B_r=(m/16-1)(n/24-1)+1,\qquad
 C_r=B_r(m-12)(n-12).
$$
The aligned pair has the largest single contribution. Indeed $B_0-B_r=6r^2+r>0$ for nonzero integer r, and $(m-12)(n-12)=(48t-12)^2-(48r)^2$. The same conclusion holds for the straight examples alone, numbering $2B_r$.

| Release ages | First common age | Straight | All |
| --- | ---: | ---: | ---: |
| 31 and 47 | 66 | 4 | 1,440 |
| 47 and 47 | 82 | 6 | 3,888 |
| 95 and 95 | 178 | 32 | 112,896 |
| 47 and 143 | 178 | 22 | 52,272 |
| 143 and 47 | 178 | 18 | 42,768 |

At age 82 only coincident fresh releases give a first common birth. At age 178 their share is 112,896 of 207,936, or 196/361. **The share tends to zero** even along the ages where coincidence is possible. For all $|r|\le t/2$, both m and n are between 24t and 72t. For large t, each of these contributions is between two fixed positive multiples of $t^4$. There are at least t such choices. Conversely there are fewer than 2t choices overall, each no larger than the aligned one. Thus the share has order $1/t$. For straight examples alone the same proof uses $t^2$.

In particular, many different release ages can have their first common births at the same later age. This calculation measures the number of ways the two histories contribute. It supplies no rule that chooses a birth because its sources returned together.
