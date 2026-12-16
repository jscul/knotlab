# How much can ordinary growth explain?

**Starting point.** Use the [registered comparison](principle.md) at 52. The earlier choices spent both companions (CC) or spared both (OO). The first test's fourth payment has occurred. The second issue P still has all six names. In each comparison the two earlier source births X,Y and P are identified by birth. The observer then sees just the unordered birth origins of each payment, in order. No letter, trial forecast, secret old identity or chosen input value is supplied. P is completely replaced by four payments internal to its own family. This is turnover of P, not of every earlier name. Two crossings on X,Y, a choice and a receiving payment make the third input T. C spends one companion of that pair, O spares it. Score the next meeting of T with the last transfer birth S. We include every slot at each birth. One literal pair at the final trial has one thirty-sixth the positive price.

**Alternative.** Give a simpler process exactly the initial list of who can meet whom. Here it is a partition into complete parts. Any pair within a part can pay, its two names leave, its six join that same part and nothing else changes. The rule never sees the original relation. This is sufficient for one source of memory. Whether two descendants belong to the same part can persist indefinitely without either original name. The law cannot split a part. It therefore differs from the logical process, even though some of the observed conditional laws agree. Giving it the same initial permission list supplies the result of past development. We also start it separately at a single complete eight to expose that cost.

**Pricing.** Both processes draw a uniform eligible name and a uniform partner of that name. The unordered pair price is (1/d + 1/e)/N for respective partner counts d and e among N eligible names, zero on a refusal. In a complete part of size s this reduces to 2/[N(s−1)]. Birth groups still interchangeable have m(m−1)/2 slots internally, or mn between sizes m,n. After any such choice a consistent permutation of the survivors and next birth transports one continuation to every other. Multiplying slot totals is exact. Every competitor, including another part acting first, is charged at its first departure from the stated record. All priced stages have zero stop mass. The separate checks of an issue on a copy play no role in this price.

| Earlier choices and third | Sizes at 52 | Chance from 52 of eight preparatory payments by origin, logical | Same, ordinary parts | Next S,T given these payments, logical | Same, ordinary parts |
|---|---|---:|---:|---:|---:|
| CCC | 6,22,24 | 1/1220547852160 | 1/20749313486720 | 0 | 0 |
| CCO | 6,22,24 | 3/1220547852160 | 3/20749313486720 | 0 | 0 |
| OOC | 22,30 | 3/89837094736445056 | 3/89837094736445056 | 0 | 6/427 |
| OOO | 22,30 | 9/89837094736445056 | 9/89837094736445056 | 6/427 | 6/427 |
| Earlier substitute, third C | 52 | 3/2729894062091996800 | 3/2729894062091996800 | 0 | 6/581 |
| Earlier substitute, third O | 52 | 9/2729894062091996800 | 9/2729894062091996800 | 6/581 | 6/581 |

The substitute rows apply to both CC and OO. They change the first test's fourth payment as in the [earlier control](../COMBINE-AGAIN-20261215-001/test.md). Multiply the two entries for each law to get the unconditional chance from that opening of the entire nine-payment record. The positive ordinary OOO record is **27/19180219726231019456 in both laws**. The OOC record is zero in the logical process and 9/19180219726231019456 in the simpler one. With the earlier substitute the ordinary process gives 9/793034225037725070400 on third C and both give 27/793034225037725070400 on third O.

## Where the difference first shows up

* **Inherited refusal.** At CC the original P is already a separate six. Neither process lets its family meet the other source's descendants. This explains why the final refusal by itself is weak evidence for a special transfer. Even the probabilities of getting that far differ. After three internal payments the remaining two P names have only each other in the logical process, so the next pair costs 1/32. In the other process each has 17 partners and that pair costs 1/544.
* **Fresh refusal.** At OO the full list of permitted named pairs agrees at every one of the eight draws under comparison. Both processes pay exactly the same prices for the entire preparation, retain the same payer origins and spend every member of P. On OOO the final menus agree too. On OOC the logical rule instead confines T to its own six. In the simpler process it stays in a part of 62. There is no old order or price difference at the matching openings to use as an explanation. A permanent initial partition cannot predict this loss. The full table matters beyond its present permissions.
* **From one beginning.** Without the handoff of a current menu, the simpler law from one complete eight always has one part. It permits all four trials. On CCC the complete origin record from the beginning has probability 1/214208227320803957766398772086988800 under that law and zero under the logical law. On OOO both are positive, but respectively 9/42841645464160791553279754417397760 and 45/5180811543138653301983644858949632. This rules out a complete explanation by ordinary increasing size with uniform draws. It leaves room for other rules that also create new restrictions.

[Calculation](parts.py) · [All factors](parts.json) · [Referee](review/foundation.md). The file separates a named prefix to 52 (`old_named`, followed by `from8` for the combined event), an origin prefix from the very start (`old_origins`, followed by `from8_origins`), and the conditional comparison starting at 52 (`from52`). It makes no from-eight claim for the process handed the menu. The predecessor switched to origins at 36, so multiply the present logical `from8` by 6480 for its ordinary fourth payment or 5400 on the substitute to recover its convention. The receipt explicitly compares the entire present menu when replaying the stated choices. Observing one draw would not give that menu.

The pilot of ordinary CCO across three processes took 0.04 seconds and 18,784 KiB after normalizing pair formats. Eight cases projected to about 0.32 seconds and under 150 MiB. The extended receipt including full-menu checks and all birth-origin prices took 0.21 seconds and 56,540 KiB with a 512 MiB cap. Run from the repository root with

~~~sh
r=research/FAMILY-RESTRICTION-20261215-001
prlimit --as=536870912 -- python3 -B "$r/parts.py" | cmp - "$r/parts.json"
~~~

The logical calculation uses the [predecessor's exact replay](../COMBINE-AGAIN-20261215-001/method.md). This is a test of a specific alternative, not a derivation of the law or a frequency over unspecified ways to reach the effect.
