# Which group to use, from the current knots alone

**Claim.** The preference `read` in [the executable rule](read.py) gives two comparisons on the [registered histories](../instrument.md). It takes twelve births without an interruption and eight to eleven further births with one. At each report the two groups were made by the latest two births. Both reports allow all 36 meetings in one preparation and refuse them all in the other. The choices of physical pairs and the comparison groups are identical in both histories. The preference is supplied.

**Nearest result.** The [earlier return](../../UNANNOUNCED-BIRTH-20261212-001/selection/proof.md) reads the entire preparation and can restore the same answer from any intact group of six. Here we see only the part grown from the supplied last six, and have to keep two answers different. The [transmission calculation](../transmission/proof.md) gives the legality and the different answers for the physical choices below. This proof shows how to choose without access to those answers, the old preparation or the time of the interruption.

## Which names each knot used

Retain the starting six Q as one group. Retain all eight names of every knot made inside this part. Its earlier outside knots are invisible. Count a name as available precisely when it occurs once. The only row of size six identifies Q. This boundary is part of the given input.

Starting with Q known, include each other knot that shares two names with known knots, marking the two suppliers. Include ties together. A knot whose two names came from one supplier is a double child of that supplier. A knot that used one name from each of two suppliers is a cross child of both.

To prove the procedure, take any realizing history. The known collection contains the suppliers of every known birth. No remaining knot can have supplied a known one. Hence every incidence from a remaining knot into the known collection is one of its two inputs. The earliest remaining knot has both of them there. Every knot accepted in the same inspection has both there too. This proves the assertion by induction, without reading the realizing history. The suppliers are determined even when the order of two births is lost.

Let $D(X)$ and $C(X)$ be the sets of double and cross children of group $X$. Child counts refer to actual knots, never to permutations of available names. Choose **all** pairs on the indicated suppliers. The membership and intersection tests below commute with every renaming of the rows and of the names. No internal label, order of names within a row or ordering of simultaneous choices is an input.

## First obtain the group that carries the difference

Read $d=|D(Q)|$ and $s=|C(Q)|$.

| Present children of Q | Choice |
| --- | --- |
| None | Double on Q |
| One double U, fewer than two crosses | Cross Q with U |
| One double, two crosses | Double on the last two names of Q |
| Two doubles, no cross | Cross Q with either double child |
| Two doubles, one or two crosses | Use the unique double child S that has no cross child in common with Q |

The last row identifies the source for the next step. It does not consume two more Q names. Earlier rows preserve the four ordinary choices whenever their physical prefixes are present.

There is only one possible first choice of suppliers. After that first double the extra birth can affect Q, the other groups, or both. A birth using no Q name leaves these counts unchanged. U still has enough names for the remaining ordinary crosses, since even using two extra names there leaves at least two after both crosses. If the interruption uses just one Q name, it counts as a cross. The second such use may meet the first cross output instead of U. At least one cross then connects Q with U. The other double child made on the last Q pair has no such common child. After two single uses, no single use of Q is legal in both histories.

The other possibility is a second double on Q while three or four names remain. If it comes when three remain there is already a cross with the first double. If it comes when four remain, both doubles are fresh and exchangeable. The rule crosses Q with either one. Exactly one double child now has a cross child in common with Q. For a fixed choice of used double, this is the **same unordered record** as making its cross first and the other double second, down to every shared name. The unused double carries the difference in both orders. We never have to say which birth intervened.

All later births take names from S and its descendants only. They do not use Q or the other double on Q. Thus the initial test continues to identify S in every later record. In particular, a later birth on S cannot create a second cross child shared with Q. The extra birth may itself have supplied S. No report uses S itself.

## Make the comparisons on later groups

Start with $P=S$. The following rules depend only on children in the current collection.

1. If P has no children, double on P to make L.
2. With one double child L, cross P with L if P has no cross child yet. If it has one such child I, cross P with **I**. With two cross children, double on P's last pair.
3. With two double and two cross children, the double child L has exactly one cross child in common with P. Call the other double child V. The cross child of P that is not a child of L is W. These tests distinguish W and V individually, even after V has supplied further names.
4. If V has children, continue the inspection at V. If it has none, report W and V. At the first completed group, $P=S$, also double on V to continue. At the second, stop.

The two cross children in an ordinary opening could exchange. Here the first has supplied the second. This is why the second cross uses I. At every completion, W and V are consecutive new sixes whose names have not been spent. The next four births all use V or its descendants. They include no older partner and use no name from W. Once V supplies its first double, the earlier report condition is false. Inspection passes to V without a saved flag. Thus the same rule identifies the right choices on all reachable records, even if a different hidden interruption produced one of them. It may inspect the whole internal collection. There is no assertion of a fixed inspection radius.

The [calculation of admissible pairs](../transmission/proof.md#four-births-per-fresh-report) shows why each report is a new test. Immediately before the second cross, all 91 pairs of the current fourteen names in this group and its descendants are legal in both preparations. That cross separates the last pair of P from the other names in the first preparation. The last double on P moves the difference to V. Repeating inside V makes the division again. A mere reinspection of two already separate groups could not pass this control.

## Counts from the actual interruption

| Extra birth just before choice | Named choices on a representative prefix | Classes | Births after interruption through the second report |
| ---: | ---: | ---: | --- |
| 1 | 15 | 1 | 11 |
| 2 | 45 | 3 | 9, 10 or 11 |
| 3 | 91 | 6 | 8, 9 or 10 |
| 4 | 121 | 5 | 8 or 9 |

An ordinary completion needs four births from the start. An extra use away from Q adds one. An early second double gives the source after just three births, including the intervening one. Two complete groups of four additional births give both reports. The rule identifies an intact source at or after the actual interruption. The source may be older. For example, if a second double intervenes before choice two and the cross uses its product, the untouched first double was born before the interruption. All eight subsequent births are new. In particular, if the last ordinary choice was itself the intervention, its child cannot count as strictly later. With no interruption the reports occur at births eight and twelve. These are achieved bounds. No claim of minimal time is made. [Input classes](../census/check.md) · [Full replay](../replay/check.md)

## Controls

The separate `control` preference uses the final Q pair for a third double if there are already two doubles with no cross. It then crosses any two of the three interchangeable children. Only those two have a cross child in common with each other. The untouched one is S and remains identifiable as its descendants grow. This alternate preparation takes four births instead of three in that case. The legal and parity checks for this option are in the [early double calculation](../transmission/proof.md#source-from-an-early-second-double).

For the extra check the stopping comparison is moved one repetition later. At each report inspect whether P was the first source or its immediate successor. This extends the same choices without using a time supplied from outside. The third comparison is a stress test only and does not enter the fifteen-birth bound. The [outside-setting controls](../controls/check.md) also change the continued group from V to W at the first report. That choice gives legal births but loses the next contrast.
