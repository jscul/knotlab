# A repeatable second payment inside a joint group

There is a useful exception to the stopping convention in the [renewal estimate](proof.md). Permit a payment using one $S$ and one $U$ inside the **same** $H_2$. Require the remaining **outside** after removing the whole $H_2$ to have at least two lists and an ordinary six or another $H$. If it does not, end the local estimate before that draw. The other stops remain. This test reads the current description and the drawn pair. No draw is prevented. The bounds $552/721$ on direct successor births in the description and $26135/34944$ on [distinct first departing families](first.md) still hold. This move can repeat in separate parts on a single legal history.

## What separates

Name the spent letters $x,y$, the surviving $S$ letter $s$, the five $U$ survivors $T$, and the new six $W$. Before payment we have $M(y,T)[M(x,s)\text{ or }y+p(T)=0]$. Require both $x+y=1+p(W)$ orientations. Both $y$ values must give mixing, so $M(T)$ is necessary. At $x=s$ the second condition imposes $s+p(T)+p(W)=1$. At $x\ne s$ it is automatic. The exact new independent part thus has

$$ M(T)M(W),\qquad s+p(T)+p(W)=1 . $$

The outside retains its own predicates with the old total. The part just separated has twelve names, including the **new receipt**. Both children satisfy the continuing description. Prior to the payment a survivor of the twelve could meet an outside survivor, so this is a loss. Without the outside condition additional splits can occur. For example a sole remaining $H_2$ at odd total must have $S$ opposite and $U$ even. This case is excluded from these prices.

If this is the new loss $e$, the only ordinary mixing condition which need not hold on omission is $M(T)$. The outside guards remain necessary. A change of the outside total alone cannot restore a loss in the stated description. Thus in the direct-successor argument charge $A_5$ in the new twelve with the same receipt. For first departure allow the twelve any subsequent service, but it must act at least once before $W$ is touched. At most $\binom62/\binom{12}2=15/66$ of the first local pairs avoid $W$. There are no internal successors in the continuing outside for this omission. The tracking convention for the first-departure argument follows ordinary groups outside this $H_2$.

## What an earlier omission can change

When the payment is **retained**, an unmarked $H_2$ still forces this whole twelve, including its total, so cannot carry an earlier difference into its interior. A marked $B_2$ retains $M(U)$ and consequently $M(T)$ and $M(W)$, but could lose the parity restriction. Charge one possible successor at the division. Within the covered description there is no further mark in the twelve, since all local conditions are necessary. For the first-departure argument with unrestricted later service, charge one extra entry for this twelve regardless of its actual success. All other marks stay with the continuing part or in still-separate families.

In the local pair units of the price proof, $z$ outsiders available for ordinary crosses exclude the old receipt. There are twelve new internal pairs to count. In addition to the deadline weight proportional to $z$ already charged, there are $6\cdot8+\binom62=63$ unused deadline units if the old receipt is present in the part and at least $3(8-1)=21$ if it is absent from that part. A still-untouched old receipt in the part is an ordinary six outside the marked group. The new constant-end ratios are therefore $12/75$ and $12/33$ for direct successor charges, and $24/75$ for unrestricted entry with a common receipt. They are smaller than the corresponding $B_2$ prices. The large-$z$ ratios are unchanged. This proves the extension. [Independent review](../exception/renewal_review.md)

## A further use

Pay $s$ with one of $T$ to issue $V$, double two of the four remaining names of $T$, then pay between its residual pair and the six of that double. The outside now contains $W,V$. The next twelve again has one single letter, a mixed five and a mixed six with total one. The [physical omission proof](../challenge/twelve.md) tests that it is the last actual loss that matters each time. This route **can** repeat on a chosen history, but the decreasing path count applies to it under the unrestricted first-name draw. An infinite choice sequence and positive probability for each finite prefix do not imply positive probability of this whole sequence.

## Counting every direct successor inside that twelve

There is an unrestricted bound **inside** this destination, even allowing subsequent payments excluded by the simple description. Follow the entire separate twelve and all its descendants. Inside it the [two first-draw checks](../challenge/twelve.md#cost-under-uniform-eligible-first-name) show that its first two draws avoiding the receipt lose no old meetings and keep a single complete menu. The chance of a third draw before using the six receipt names is at most

$$p_{12}=(15/66)(45/120)(91/190)=273/6688.$$

After the third draw there are 18 nonreceipt names in the family. More generally with $b$ such names, a draw entirely within the family avoiding the receipt has probability at most $b/N$, and one touching the receipt has probability at least $6/N$. These bounds persist under arbitrary outside work. Each successful local draw increases $b$ by four. The conditional expected remaining number is at most $b/2$: over a finite horizon this follows by induction since ${b\over b+6}\,(1+(b+4)/2)=b/2$, and then by a limit. This does not require the receipt to remain in a large part. Counting the third draw too, the expected number of possible direct successor losses **anywhere in this family** is at most $10p_{12}=1365/3344$. Every one may be considered, including ones separated by later draws.

At any successor that issues another such twelve with its own receipt, begin the count again. The next destination is unique because it contains that receipt. Thus the expected number of paths of $j$ links which all use such destinations from a specified loss is at most $(1365/3344)^j$. Countable union excludes an endless line of that form almost surely. There is no condition on intervening service in those destinations. A different relation of size twelve, or following another child instead of the twelve, needs its own price.
