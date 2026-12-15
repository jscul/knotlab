# A cumulative charge for every competing explanation

Start at any fixed reached loss \(h\) in an \(s\)-name part in a finite history. Use the [specified drawing and comparisons](../plan/main.md). Count each actual later loss at most once even if several earlier changes could save it. Arbitrarily many links can be under test at the same time. We give an accounting that forgets no real service.

## What is kept

Call a payment *retained* for the count if it is in a part the exploration still follows. Retain \(h\). Thereafter at each draw decide which whole parts are still being followed before choosing the pair. Once a part is dropped, no later work in it or its descendants is retained. Initially drop everything separate from \(h\). We may also leave the dropped histories physically present and decide comparisons from all their actual payments. Independence and permanent separation of actual parts mean that the tape consisting only of retained payments is legal in the starting world, with every retained prepayment part and all its output parts unchanged. This assertion concerns the actual tape. Never shorten a clock or check a rival by deleting intervening draws.

For a six **issued on this tape**, call its fourth use clean if the first four uses each took one member of that six and one other name. A double here means a payment of two members of the same issue. A fourth such single puts the remaining two names apart as an independent opposite pair. No fifth single is possible. This also holds when a payment completes two fourths at once. [Four singles and their only possible earlier causes](../../AFTER-RESET-20261214-001/fourth/proof.md)

Skipping outside work cannot create a false first four singles in a retained six. Until its first double or fourth single its remaining three or more names must mix and enter the other tests only through their sum. They are together, by flipping two opposite entries at an admitted mixed word and using interchangeability. A dropped part taking any of them therefore takes them all and no retained use can follow. Once the first double or fourth single occurs, subsequent work cannot change which came first.

Classify the reached losses after \(h\) on this tape at the moment they occur.

* Count a loss in \(A\) if **some** eligible valid incoming comparison restores a watch using an endpoint of a clean pair just released. The responsible earlier source had to pay an earlier single of this very issue. One earlier payment can therefore have at most two candidate sixes to hit in the future. A payment counted in \(A\) has at most one, since at least one payer has just completed its fourth.
* Count every other reached loss in \(B\). A new clean pair at this payment cannot contain either endpoint of its rescued meeting. The two surviving endpoints must be in different parts besides all the clean pairs.

We can also classify by the release of an older clean pair if the four-single theorem applies to the original history, but the count does not require it. Count as \(D\) the number of retained first doubles on issues born from \(h\) onward, stopping consideration of that issue after its fourth single. Including every double of such issues instead gives a weaker upper bound. At **every** cut,
\[
                       B\ \le\ s/2-1+D.                        \tag{1}
\]

## Proof using only the size on entry

Write \(C\) for the count of present parts on the retained family, including all children put aside (unserved on this reduced tape). Let \(P\) count all clean pairs released since \(h\), including ones now redeemed. Each release creates one additional part even if there is no marked link. On a payment releasing \(p\) such pairs the fresh issue belongs to another part. A payment counted in \(B\) needs at least two remaining parts. Other payments do not decrease the part count. Thus
\[
                         C\ \ge\ 1+P+B.
\]

For an upper bound freeze the actual retained tape at this cut. In the [physical parity description](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus), mark as new exactly the suppliers issued from \(h\) on. Let \(a\le s\) count opening names spent since and including \(h\). Delete the old suppliers after fixing all their loose letters and all their incidences to one viable missing assignment. This fixes constants in the adjacent block equations. Keep the blocks touching at least one new supplier and all the new supplier tables. The resulting forest has at most \(a/2\) components: each earliest new supplier in any connected component of the graph on new suppliers joined through paid names took two opening names. Each such graph component remains connected through its block nodes, and a block touching more than one can only reduce the count. No original history size enters this estimate.

Ignoring row exclusions, the affine equations on this forest give at most one independent parity on the new loose exterior letters per component. Indeed internal incidence variables can be solved by adding the equations from the ends inward. A component with no exterior has a consistent constant since the witnessed assignment remains. Restore the pins needed in the **original full propagation**, in their original order. All pins imposed by old suppliers are already fixed. Any affine consequence of earlier pins remains a consequence after fixing the old data. A block equation alone cannot impose a new independent pin. A new supplier can charge at most one and only if it has at most two loose original slots left at this cut: the two excluded rows could fix a variable in an affine parity table only in dimension at most two, after which that table is already affine. [Detailed rank argument](../../FIRST-DEPARTURE-20261213-001/restart/proof.md#one-additional-equation-per-supplier)

Each new supplier down to at most two loose names has either paid four clean singles or paid a double before that point. At most \(P+D\) independent extra pins are needed. We only need an upper estimate on the rank of the **part parity equations**. Those follow by summing the original equations with the pins, even on this more restricted affine system. Every actual part containing new letters gives one such equation on a nonempty disjoint set of new exterior letters once the old data are fixed. These equations are independent. All other parts in this family each use at least two of the \(s-a\) surviving opening names. Consequently
\[
                C\le (s-a)/2+a/2+P+D .
\]
This proves (1). The word assignment is used only for the rank comparison at the final cut. It supplies no input to the law.
