# The cost of moving a pending answer

At the return of public answer \(j\), one complete turnover of its two sending families costs exactly \(8j+15\) births. This is the minimum that can spend all their present names. Giving the sender \(h\) complete turns increases that cost to \((16j+30)(3^h-1)/4\). At a fixed completed raw-input count the number of behavioral bits needed to predict all future reports stays exactly the same. A reader of an individual measured offer faces a different cost. The margin and an ambiguity of the whole rounded input are proved in the [precision calculation](precision.md).

## Counting the actual births and names

Use the [matched delayed comparison](../../COMBINE-CHOICES-20261212-001/direct/delivery.md) with \(d_{j,v}=2j+2+v\). Let \(a=r_j\) be the paid answer. After the two immediate sends the flexible side has \(4+4d_{j,a}\) names. Its first remainder has size two, its intermediate remainders have size four, and its terminal group has six. The separate side has \(6+4d_{j,1-a}\) names. Its corresponding first remainder has size four. In particular its two original, unused sending slots are still present. These sizes add to
\[
                         S_j=16j+30
\]
for both choices of \(a\). A first complete turn spends two old names per birth and introduces six fresh ones. There are \((S_j-2)/2=8j+14\) births on the common pairs and one on the surviving private pair. Both terminal groups are included. The last pair is specified by the surviving role across the two histories. Calling its two input names identical across those histories would give an impossible payment on an already spent pair. [Registered matching](../instrument.md)

After \(h\) complete turns exactly \(S_j3^h\) names in the two sender families are current, and the added number of births is \(S_j(3^h-1)/4\). For \(j=1\), the first turn spends 46 old names in 23 births and leaves 138 current names in those families. The second spends those 138 in 69 more births and leaves 414. The receiver groups and other names do not enter these counts.

For the lower bound, a birth can spend at most two currently required old names. Spending every one of \(S\) names requires at least \(S/2\) births when \(S\) is even. In an internally acting family retaining all six outputs of each such birth, its new size is \(S+4B\ge3S\) after \(B\) births. The specified pairings attain equality at every completed turn. This prices complete replacement under the stated retention requirement. The task of predicting one binary answer need not perform those births.

**A coarser observation can be more stable.** If the reader is given the identity of the *separate* sending part, its width after \(h\) turns is \(3^h(8j+18-4a)\). That part remains one complete permission part. At the first turn, group its output sixes according to their old residual four or terminal six. Keep at least one child even in each group. For marks in distinct groups an unmarked even sibling in each suffices for both flips. For marks in the same two-child group choose opposite child parities, and in a three-child group one can keep the third even. A different group with both children unmarked can fit the fixed total. Within one fresh six an opposite pair can flip at its assigned parity. At later turns lift a one-child flip by keeping its two unused siblings even. For two marks below the same first child keep their common ancestor parity fixed, using an even unused sibling where their paths separate. These fillings preserve every old mixing guard. A single flip out of the part still violates its fixed parity. [Full replacement predicate](../replacement/proof.md)

At known \(j,h\), an error of less than \(2\cdot3^h\) names in this *supplied part's size* therefore still gives the correct bit by nearest width. This does not solve identification of that part from the entire roster. For example a once-turned separate part from \(r_1=0\) and a still unturned separate part from \(r_8=1\) both have width 78. Both can coexist after the eighth report has made its immediate sends, since the first delayed payment left its separate part untouched. The two kinds of predicate differ. The equality concerns just their sizes. It contrasts with the shrinking margin at the specified exchange measurement.

## Matching the number of completed inputs or the name budget

Consider the scheme that gives sender \(j\) exactly \(h_j\) turns immediately before its one delayed payment, leaving its exterior fixed through those turns. The values \(h_j\ge0\) are supplied and independent of the raw input values. At the completion of public report \(n\ge1\) put
\[
  m=\max(0,\lfloor(n-2)/2\rfloor),\qquad f(n)=n+m.
\]
There have been \(m\) delayed payments. Relative to the [unturned count](../../COMBINE-CHOICES-20261212-001/direct/proof.md#a-test-of-one-present-pattern), the exact physical totals, counting births after the seed, are
\[
\begin{aligned}
 B(n)&=10+33f(n)+2n^2+7n+\tfrac14\sum_{j=1}^{m}(16j+30)(3^{h_j}-1),\\
 N(n)&=8+4B(n).
\end{aligned}
\]
This extra sum does not charge unperformed replacements on other pending reports. For a uniform dose \(h\) its contribution to the number of available names is \((8m^2+38m)(3^h-1)\).

At fixed \(h\), \(N(n)=(6+2\cdot3^h)n^2+O_h(n)\). Thus with a budget of at most \(N\) available names, the largest number of completed inputs on this prescription is \(\sqrt{N/(6+2\cdot3^h)}+O_h(1)\). For one turn at each due use this is asymptotically \(\sqrt{2/3}\) times the unturned count at the same budget. The translation is between completed reports. A more frequent schedule that turns all pending groups or turns their exteriors has a different physical price.

Give a predictor the current logical cut \(n\), the timing rule and future raw inputs. Ask it to retain enough information about the past to give **all subsequent public reports**. On the matched continuation that preserves the delayed delivery the exact worst-case fixed-length summary has \(p=n-m\) bits. The pending reports \(r_{m+1},\ldots,r_n\) suffice. All \(2^p\) lists occur, since each raw input can be chosen to produce its prescribed next report. With later raw inputs set to zero, the two reports immediately surrounding the extra use at \(2j+2\) recover \(r_j\) by adding them modulo two. The later reports at \(2n+1,2n+2\) recover \(r_n\) too, including when it was needed just before the first later extra use. Hence different lists have different future responses. The [physical replacement](../replacement/proof.md) preserves the tested contribution at its delayed use. The number of intervening turnover births appears nowhere in this inverse. Given a queue at a matched cut, taking or appending one bit and performing the prescribed additions costs a constant number of queue operations per raw input. [Exact behavioral inverse](../../COMBINE-CHOICES-20261212-001/delay/memory.md)

At the above fixed-dose name budget this means \(\tfrac12\sqrt{N/(6+2\cdot3^h)}+O_h(1)\) bits for the resulting completed-cut prediction task. At fixed \(n\), arbitrarily many extra generations on one due sender increase \(N\) without changing that task's \(2^p\) possible responses. Neither estimate says that an arbitrary incoming relation supplies the named pending reports or that an unlabelled observer can index them at no cost.

## What is supplied to a current reader

| Data supplied | Task and cost |
| --- | --- |
| The two named alternatives, the promise that exactly one works, and an oracle for an exact current pair measurement | One query of the exchange loss \(d\) determines the answer by \(d<1/2\). The fixed-roster relabelling in the precision proof gives both outcomes on the same named query when the producer assignments are withheld, so zero queries cannot suffice in that access model. [Permission threshold](../../READ-THE-NEXT-SIX-20261212-001/exchange/threshold.md) |
| Only an approximation to that named value | For the actual moving terminal descendant and the unchanged receiver the margin is explicitly given in the [precision proof](precision.md). At a fixed old report, positive fractional precision eventually grows linearly in its number of turns. |
| A named reduced tree, with its local tables, and requests for simultaneous payments | The existing test for any list of \(l\) disjoint proposed pairs takes \(O((N+l)\log N)\) word operations. From the named legal history a direct construction of this representation takes \(O(N^2)\) preprocessing. [Algorithm and access model](../../COMBINE-CHOICES-20261212-001/cost/algorithm.md) |
| Both complete named tables of exact pair measurements | They determine the whole missing relation. The known enumeration bound for inversion is \(2^{O(N\log N)}\) time and polynomial space. One need not perform that inversion to test a specified single offer. [Recovery and its computational limit](../../COMBINE-CHOICES-20261212-001/cost/algorithm.md#when-only-the-measured-tables-are-supplied) |

An exact named menu for every current pair is a different output from the \(p\)-bit behavioral state. Over unrestricted reachable histories, arbitrary labels give the former a sharp worst-case cost of \(\Theta(N\log N)\) summary bits. That lower bound uses many independently permutable groups. No corresponding lower bound on this fixed sender family follows from it. [Named representation and query bounds](../../COMBINE-CHOICES-20261212-001/cost/representation.md)
