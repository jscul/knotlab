# Independent checks on the minimum words and two kinds of separation

I reconstructed the reverse-cell quotas from each physical input history. The checker independently forms the complete minimum-support decision diagram by restricting the literal missing relation to the proved minimum weight. It checks equality at every prefix, nesting and width of the intervals, the rank bound on the reduced local factors and the named permission parts. Before every tested payment it computes the old-only daughters from the two local cases and compares their names and old count ranges to the actual result. The physical update, the binary decision-diagram operations and the multiplicities for equivalent choices within an issuer come from the earlier seeding checker. The reverse quotas and the proposed separation test are independently implemented here. [Implementation](check.py) · [Exact results](results.json) · [Two cases](sites.md)

| Birth rank | Physical prefix representatives | Named histories represented | New old-only daughters across representatives |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | — |
| 1 | 1 | 28 | 0 |
| 2 | 3 | 1,848 | 0 |
| 3 | 18 | 221,760 | 0 |
| 4 | 180 | 42,134,400 | 0 |

The following positive controls extend the calculation past the first four births.

- After `(1,2), (3,9), (4,10), (5,11)`, the payment `(6,12)` simultaneously detaches the old pairs `(7,8)` and `(13,14)`. Each pair had old counts zero through two and now has count one. Their union had old counts zero through three.
- Redeem `(7,8)`, then pay `(39,40), (41,42), (45,51)`. The last payment detaches `(43,44)`. Its old count could be zero or one. Its new count is one.
- In the named older-guard control the first nine pairs are `(1,2), (3,9), (4,10), (5,11), (15,16), (17,33), (34,39), (35,40), (41,42)`. Actual payment ten, `(12,21)`, loses `(13,22)`. Payment eleven, `(43,45)`, loses `(57,63)` by detaching the old six 57–62 at its higher count of two. Replace only payment ten by `(58,59)`. Both watches now survive their respective payments. The unchanged eleventh payment still separates a group at its higher count, this time the ten names 57 and 60–68 at count three. Both watched names 57 and 63 lie in that daughter. Thus the same local kind of separation occurs on both tapes and a single earlier change genuinely saves the specified meeting. [Named output](results.json) · [Matched historical criterion](split.md)

The depth-two pilot ran in 0.04 seconds and 17,496 KiB. Depth three with the positive controls took 0.28 seconds and 30,952 KiB. The complete command below ran in 0.92 seconds and 37,708 KiB under the two-GiB limit.

```sh
ulimit -v 2097152
python3 -B research/PRICE-THE-SWITCH-20261215-001/exchange/check.py --depth 4 --panels
```

I also checked the full-word test on a uniform tree. A local placement with both count inequalities and both parity conditions gives at least $q$ disjoint contributions of the bit pair 11. Each uses one 11 port or one 10 port together with one 01 port. The remaining ports sum to 00, so they can all enter one local class. On gluing classes across the old internal links the resulting components contain no cycle, each link subtracts 11, and the leaves of each class sum to 11. Choosing one leaf in each resulting component orients its local classes and realizes a physical minimum at every choice. The earlier minimum-word reconstruction then recovers the whole missing word. On the payer path a one-on-issue minimum has a unique node selecting no old path position. Only a rank-two node with four odd branches, both paid path branches odd, can fail the second inequality there. This proves the selective grouping rule even for a different valid presentation of the same minimum matroid. [Two coordinates](../update/local.md) · [Path update](../update/path.md)
