# Can a single change keep producing direct effects?

[Previous bound](../ONE-HIDDEN-SUM-20261214-001/general/clearance.md) · [Tests](instrument.md) · [Result](decision.md)

Begin with one knot on eight names. Its missing words are all the words of even sum that use both letters. Pay two names that can meet, and issue six. The new missing words require this issue to mix. At the other names both old pair fillings of sum one plus the issue sum must have been missing. All sums are modulo two. Two names can meet when two missing words differ at exactly those names. Current names form [independent complete meeting parts](../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus). They can divide and never meet again across a division. A loss makes a meeting impossible between two names that survive the payment.

Choose an eligible first name uniformly, then a uniform legal partner. All current names are eligible. In a part of s among N names a specified pair has probability \(2/[N(s-1)]\). For the proof give each name a clock of rate one for proposing itself. Each name is spent at rate two. Times are auxiliary, independent of the ranked choices. They neither schedule a useful payment nor enter the physical state.

An earlier loss e has a direct effect on a later loss f when changing just e to a different legal payment in its part preserves some meeting f destroys. Test the same old pair before and after f in each history. Both actual and changed replays must be legal with all later physical payers, output slots and order fixed. Distinguish saving some meeting at e too, which can only reduce the count. A missing input fails. Literal omission is a different test that supplies no outputs. No limit on the number of intervening payments is imposed.

## The three allowances

Use a common finite horizon of at most m further payments in the family being studied. All stops may also occur sooner. For the initial proof allow an independent expiration at rate two. In the last step use the actual original name spent by a rival instead.

* **T, 200.** Start on a complete mixed even six and compare with the full mixed odd six. Count payments that lose at least one meeting of old survivors saved in this comparison. Follow all parts formed, with all preparatory work included.
* **G, 120 per starting name.** Start from any cut with v local names, including a subset of a larger actual part. Stop on a payment crossing the boundary of the local set and its descendants. Count each local payment with an actual old loss and a local joint witness on the changed entrance. For an upper count it suffices to demand that the joint witness is still possible if the old entrance restrictions are removed, retaining every intervening issue and order. Exterior payments continue.
* **U, 300.** Start with an actual family whose missing words are a product \(M(H)B\) subject to one total on all the letters. Here H is any freely mixed six and B is the remaining predicate, invariant under simultaneous complementation. Compare with the opposite total, and use all descendants. Already separate fixed factors can be set aside. The whole actual family must have a physical realization, established when this test is invoked. A price can be spent before the successful opportunity is recognized.

These are allowances for an upper estimate. To count from one actual loss with a specified earlier change, the price will be linear in the starting size, with **no** additional assumption of a separate physical expiration.

## Simultaneous induction

With zero payments there are no effects. Given all three estimates through horizon \(m-1\), establish the following in order.

1. [G at m](price/general.md). New two-input and larger even-input pieces arise only after at least one payment. From their creation charge the standalone section where the original sum equals one, regardless of when that sum becomes forced. Prospective payments in this section are bounded by the T or U estimate at strictly shorter horizon. The per-name charge is at most \(807/7<120\).
2. [T at m](price/root.md). Two-input charges invoke another T after creation. For four inputs use U or [the stronger estimate on extra groups](price/exposure.md). Both use estimates strictly after the original six has paid. Preparatory work can be paid for from a prospective opening only when its earlier prefix has the right distribution or an upper price on each word. Reconstructing the horizon from the earlier prospective cut includes those preparatory services. The price is at most \(6623719/33592<200\).
3. [U at m](factors/proof.md). The competition of two factors costs at most one payment at fixation, the T price when the older factor fixes first and at most \(3G/4\) when the new factor fixes first. Each crossing starts a new phase with its own free six, keeping the same deadline. The proof sums competing rates or inducts on a finite number of such phases. Even if the older factor already had a fixed total at entry, T at this horizon is available. The price is at most 291.

The time representation prices all interleavings and the possibility of expiration before a service. A shorter horizon always reduces the actual nonnegative count. Where a new local process is compared with a standalone one, bound its same named prefixes up to their local ranks. Any intervening exterior services consume additional horizon and cannot raise the upper price. This covers shared branches without requiring independence of their successes.

[Arithmetic](price/bill.py) · [Independent checks](checks/general.md). The estimates are uniform in m. Taking increasing ranks proves the finite-mean bound over the unlimited future. This step has no finite size cutoff.

## Back to a legal alternative on the original history

Let v count the names immediately after the source in its whole paying family. Each distinct rival in the original paying part spends an extra actual old name x. At its first actual use the comparison fails, including any simultaneous use with a prospective target. Count through the prefix strictly before this service. Each other original name has probability at most one half of being spent strictly before x, since their two exclusive hazards are equal while both are present. At every original-pair issue, expiration at rate two before or jointly with its first touch has chance at least \(1/7\), including every waiting history. This keeps the [forest estimate](price/general.md#counting-nested-mergers).

Every new even-input piece entering the standalone comparison excludes x from its inputs. While eligible, in any actual host of s names its u members are a union of whole standalone parts, so u and \(s-u\) are even. The rate of touching any of the a local names or using x is
\[
 a+2+\sum_{\text{hosts}}\frac{u((s-u)-2\mathbf1_{\{x\text{ present in host}\}})}{s-1}
 \ \ge a+2 .
\]
Indeed if x shares the host there are at least two other-than-local names there. The desired pair rates have not increased. Thus the same word-by-word domination holds even for shared hosts. All physical deadlines are included. For the full [earlier calculation](../ONE-HIDDEN-SUM-20261214-001/checks/epoch.md#a-deadline-in-the-same-family-is-also-manageable), only the exclusive hazards and this last inequality are needed.

**Conclusion.** The expected total number of distinct later losses directly attributable to this particular replacement is at most \(120v\). For a source on s names before its own payment, \(v=s+4\). In fact the same estimate covers **all** legal alternatives that spend the same extra x. Removing the old entrance restrictions already admits their union in G. Grouping the alternatives by choosing one such x per alternative, there are at most \(s-2\) groups. The expected number of distinct direct successors over all of them, counting each actual payment once, is at most
\[
                         120(s+4)(s-2).
\]
This is a loose upper bound. Witnesses in different groups may overlap. [Independent proof](checks/general.md). Requiring all six issued names spent, forbidding shortcuts, or requiring the original watch saved as well can only lower it. The origin is any one fixed loss. Later causally reached losses can change which comparisons are used. The proof does not bound their expected number below one.

## The information comparison

Separately, [study the past hidden in a free history](free/proof.md). Keep the ordinary named state at n and actual subsequent work through twice n. Price all possible earlier changes separately to read which particular earlier payments can save each later loss. This observation includes comparison answers unavailable in the actual relation. It has no effect on how any payment is chosen.
