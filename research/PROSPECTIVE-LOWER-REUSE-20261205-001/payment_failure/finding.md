# Why group 6 lost its payment at birth 24

**None of the 22 registered choices of private source could pay for birth 24, (11,22,26), once starting knot (0,11,22) was removed.** All 23 earlier actual births still had their recorded paying pairs in that cut. The table counts every donor immediately before birth 24. [Payment receipt](receipt.json)

| Possible payer for (11,22,26) | Donors intact | Donors after removing (0,11,22) |
|---|---|---|
| (11,22) | Starting knot (0,11,22), index 1 | None |
| (11,26) | None | None |
| (22,26) | None | None |

In the arm with that starting knot omitted, the true forming knot (8,10,18) remains. Each template introduces three fresh private names. Of its four sponsor knots, only the first contains two real names, t and c, and that pair must already be held for the sponsor to be payable. Across all 22 ordered choices there are 11 distinct first pairs. Every t belongs to (8,10,18), which has no name in common with birth 24. The paid and bare cut thus have exactly the same set of real pairs before birth 24. This argument covers every template even if some would fail an earlier gate. [Registered templates](../preregistration.md) · [Enumeration](check.py)

The physical result at birth 62, (5,9,35), stands separately. On (0,8,9,35), each of `0100` and `1011` lost all completions. All 68 complete original inputs supporting `0100` kept a completion with `0101`. The complementary 68 inputs supporting `1011` kept `1010`. One explicit pair on original input `0x30fdd4` differs only at distinction 35. [Input census and states](receipt.json) · [Census replay](survivors.py)

A different control could change the funding outcome only by supplying at least one of the three missing real pairs in an earlier, legally paid knot. That would require its own whole-stage and real-state preservation checks. Choosing another paying alias or another registered sponsor leaves this obstruction in place.
