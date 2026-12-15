# What the changed earlier payments show

[Literal calculation](check.py) · [All 108 shared-payer rivals and the other double](results.json) · [Test fixed before calculation](../instrument.md)

In the opening called 00 the fourth private payment in each contribution leaves two groups of four. Start with 56 available names, an untouched six numbered 27 through 32, and every pair offered. The [calculation](check.py) writes all twelve opening payments from the seed. Each time it conjoins the actual eight-name knot, allowing odd weights and the two constant words, and forgets the two payers. It checks payment by a two-letter change within the missing words. It reads all meetings by testing representative pairs within and across every surviving issue group, verifying that each resulting part is complete. Names still available from a common issuer occur nowhere else, so their permutations preserve the allowed relation. It also tests the named watches directly.

## Two actual uses

1. Pay 35 with 36. This issues 81–86. All 60 names can still meet.
2. Pay 81 with 18. Names 37 and 38 can now meet only one another. In particular 37 has lost 29. With 27 in place of 81 every old survivor stays together. The actual payment issues 87–92.
3. Pay 87 with 75. Names 19 and 20 now leave together. In particular 19 has lost 29. With 27 in place of 87 at this actual prefix, 19 keeps 29 and no old meeting is lost. The actual pattern now has two separate pairs and a part of 64.

These are separate comparisons with the same six. Replacing draw two by 27 with 18 and carrying its 87–92 through the same draw three also keeps 19 with 29. On that replay 27 has already been spent. There is no need to make a second comparison using it. Both 87 with 75 and 19 with 29 were available just before the last draw on both routes. Thus the last loss depends on **which payment made the intervening result** in this fixed history.

For these particular names the probability from 00 is

$$
 \frac1{1540}\frac1{1770}\frac2{64\cdot61}
 =\frac1{5320761600}.
$$

The two names already separate at draw three still compete. This is the mass of one path. [The complete calculation](../census/check.md) counts other paths too.

## Is the earlier loss itself needed?

Keep all later payers and issued names fixed. Compare four choices at draw one. Each first payment has the same price. The entries describe the actual subsequent payments, separately tested against the older six.

| First payment | On draw two | On draw three | Meeting of 19 and 29 |
|---|---|---|---|
| 35 with 36 | 37 and 38 separate from the rest | 19 and 20 separate from the rest | Lost at three |
| 35 with 41 | No separation | 19 and 20 separate from the rest | Lost at three |
| 35 with 76 | 19 and 20 leave even with the substitute | No new separation | Already unavailable |
| 59 with 60 | A different pair leaves | No new separation | Still offered |

The second row is a shortcut. A different payment inside the same contribution avoids the earlier separation and still lets the next payment produce the same later loss. In the third row a cross between contributions makes the loss happen earlier. That is not restoration. In the fourth row the double is now inside the other contribution. The first use still defeats the older substitute, and both original and changed routes have 60 names together after one draw and parts of 62 and two after two. Yet the second use fails. This isolates the effect of where the double was paid from the part sizes and the bare fact of an earlier success.

## All rivals sharing one first payer

A pair keeping exactly one of 35 and 36 gives $2(56-2)=108$ changes to draw one. All first payments are legal. Here each route receives one classification in the order of the availability checks. These are comparisons, with no implied second random drawing of the rival.

| Outcome with the same later pairs | Changes |
|---|---:|
| Reserve touched at draw one | 12 |
| Input to draw two spent | 2 |
| Input to draw three spent | 2 |
| Draw three refused with both inputs present | 4 |
| 19 and 29 already apart before draw three | 54 |
| Same last loss against the substitute without a draw-two loss | 30 |
| Both successful uses again | 4 |

The last four cases concern the separation event. They need not keep the earlier watched pair 37 with 29 intact through draw one. The result about 19 with 29 does use the same names. No unavailable pair counted as a restored meeting. The [mechanism](../mechanism/proof.md) explains why the 30 shortcuts can work. The [independent review](../review/audit.md) checks the scope across all successful classes.

The literal pilot took 0.16 seconds, giving an estimate below 20 seconds for all 108 rivals. The full run including the second contribution took 7.40 seconds and used 193,388 KiB under the following cap. Add the argument pilot for the single history.

~~~sh
prlimit --as=536870912 -- timeout 90s python3 -B research/RENEWED-USE-20261214-001/replay/check.py
~~~
