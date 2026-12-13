# Exact counts for the delayed renewal schedules

The synchronized schedule has 26,732 available names after the sixteenth cleanup, or 30,944 with the extra 39 opening births. The count is the same on the two proposed histories. Moving half of each dated batch one occasion earlier reduces the largest occasion cost through report 128 from 42,889 to 2,968 births without the extra opening, and from 54,310 to 3,673 with it. [Exact counts](control.json) · [Schedules and bounds](../cost/optimal.md)

## Counting first cleanup and dated work

Write $m_n=\max(0,\lfloor(n-2)/2\rfloor)$, $\delta_n=m_n-m_{n-1}$, and $q_n=(n+m_n)\bmod2$. With sender depths 4 and 7, comparison $n$ uses $C_n=33(1+\delta_n)+2\mathbf1_{n>1}+13$ births before cleanup. The 13 include the two early doubles and the two growing strings. The two extra incoming births account for using the prior helpers and preparing both old receivers. The protected count at the new cut is $L_n=87+6(n-m_n)+3q_n$. The 87 consists of seven old receiver letters, the two grown groups of sizes 22 and 34, two reserves and two helpers. The other protected names are pending receipts and the optional new triple. [Physical prescription](../lasting/renewal.md)

The first cleanup at $n$ takes $I_n=L_{n-1}+4C_n+\delta_n-L_n$ currently available names, with $L_0=40$ or $196$. The $+\delta_n$ accounts for the one name the extra comparison removes from an old dated sender. Its remaining five stay with the old date. This cleanup produces one new odd list at each $n>1$. That list uses one new name within its replacement, so the first-cleanup birth count is $(I_n+\mathbf1_{n>1})/2$. The resulting counts are 64 at $n=1$, or 142 with the enlarged opening. At later cuts they are 92 or 95 without a delayed read and 163 with one. Keeping the rapid schedule's odd-report triple rule would leave an odd number of loose names at report four. [Checked recurrences](control.json)

One dated six becomes a five at its designated read. The group count stays the same. Both a five and a six take three births to replace, so a batch of $G_i$ groups adds $3G_i$ births and $3G_i$ new dated groups at $2i+2$. For the split schedule each batch is divided between $2i+1$ and $2i+2$. The checker assigns fives to the early half first for bookkeeping. Either group size takes the same three births and adds the same twelve names. The independent width check sums six names per idle group, subtracts the number of fives, and adds the protected count. It agrees with adding four names per birth through report 128 for each schedule and both openings. The rapid schedule turns all eligible groups at each cleanup and pays the corresponding extra input cost for every retained odd list. [Checker](check.py)

| Opening | Schedule | Before public payment 16 | After cleanup 16 | Cumulative births |
| --- | --- | ---: | ---: | ---: |
| Ordinary | Synchronized | 24,972 | 26,732 | 6,681 |
| Ordinary | Split | 27,216 | 30,116 | 7,527 |
| Ordinary | Rapid | 3,271,550,808 | 9,814,652,184 | 2,453,663,044 |
| Extra 39 births | Synchronized | 29,184 | 30,944 | 7,734 |
| Extra 39 births | Split | 32,472 | 36,416 | 9,102 |
| Extra 39 births | Rapid | 5,509,980,300 | 16,529,940,660 | 4,132,485,163 |

## Same late inventory, different future reports

Use raw ones at 10 and 11 on one history, and 12 and 13 on the other. The public one is at 10 on the first history and 12 on the second. All earlier histories through nine agree. The older donors used during occasions 10–16 are reports 4–7, whose values agree. No collection first dated during occasions 10–16 can turn again or supply a delayed input by cut 16. [Matched histories](control.json)

Starting with the [ordinary marked comparison inventory](../../COMBINE-CHOICES-20261212-001/memory/proof.md), the checker retires the old receiver contributions and includes the remaining helper fours, both sender families, the detached twelve, the ordinary eleven and the protected receipt. Each of the seven new batches is then counted by its local parity predicates after first cleanup. The summed multisets agree, including two replacements of tens, seven ordinary fives, one active sender of depth seven and one separate sender of depth four. This compares the compressed predicates supplied by the local formulas. The earlier common history and the equal older deliveries account for the remaining inventory. [Grouped counts](control.json) · [Receiver and turnover identities](../lasting/renewal.md)

With later raw inputs all zero, reports 17–22 are `000001` and `000000`. The replay of the public recurrence also realizes all 512 assignments of the nine pending reports at cut 16. Their zero-input futures through report 34 are all distinct. [Future responses](control.json)

## Reproduction

```sh
set -eo pipefail
part=research/MOVE-CHOICES-20261212-001/size_check
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  python3 -B "$part/check.py" --pilot >/dev/null
/usr/bin/time -f '%e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  python3 -B "$part/check.py" | cmp - "$part/control.json"
```

The five-occasion pilot took 0.02 seconds at 14,128 KiB peak RSS. The full check took 0.03 seconds at 14,536 KiB under the same 512 MiB cap.
