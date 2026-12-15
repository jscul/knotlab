# When the same 25 alternative payments must all work

Fix the [common loss J](consecutive.md). Among the 90 different payments at that point, the [two-double continuation](../../RESTARTING-SIXES-20261214-001/replay/check.md#the-first-return-from-the-separated-pair) has 25 strong alternatives. Each preserves both the watch at J and the next one. They are all doubles in the second six and all doubles in the first avoiding its watched survivor. This is a specific additional requirement. It is far stronger than asking for one successful legal replacement.

**Bound.** Even allowing the roles of the present J to be decided afterwards, and both parts, any preparations, delays and competing work, the mean number of following occurrences of the full J type reached by any such joint test is at most \(88/91\). Iterating only these links from any fixed J gives extinction almost surely.

The alternatives together spend nine of the ten surviving A and B names in the sense that each of the nine would be absent in some comparison. So at most **one** of the ten may be used through a successful test. Count all complete J payments before the second distinct name is spent, even including the service causing expiry. Do not ask whether the controls in fact succeed. This overcounts even if the choice of watch is retrospective.

## Paying for the waiting time

Use auxiliary time within the family. With Z names total the family pays at rate Z, including every part. If q out of s names in a part are still protected, the rate of touching at least one is
\[
        q+\frac{q(s-q)}{s-1}.
\]
For odd q the excess over q is at least one since s is even. Therefore the total rate \(\lambda\) of touching the remaining original names is at least ten both with ten and with nine left. A single payment may consume two of them.

Kill \(Z-4\) at the next touch, assigning zero thereafter. Its mean rate of change while live is
\[
                 4(Z-\lambda)-(Z-4)\lambda=(4-\lambda)Z\le-6Z .
\]
In family order its conditional decrease per service is at least six. Stopping at a finite limit and increasing it bounds the expected number of services through that touch by \((Z_0-4)/6\). The mean of the un-killed \(Z-4\) at the first touch is therefore at most \((Z_0-4)(1+4/6)\). If two touches are allowed, the total expected number is at most \((Z_0-4)(1+10/6)/6\).

Initially Z is 18. At the first service the chances of spending zero, one or two of the ten names are \(4/18,8/18,6/18\). At the second service on surviving cases the touch probability is at least \(10/22\). After two services the probability none have paid is at most a, and the probability fewer than two have paid is at most \(a+b\), where
\[
 a=\frac4{18}\frac{12}{22},\qquad b=\frac8{18}\frac{12}{22}+\frac4{18}\frac{10}{22}.
\]
This does not assert b bounds the probability of exactly one spent. Neither service qualifies. The initial parts are 2 and 16. With fewer than two originals touched after the first service, either the pair has redeemed or the sixteen remains together at 20. A W cross leaves all groups at least four and mixed. A double of W leaves a four which can be kept mixed regardless of the issued parity. The other groups can fit the total and support a joint flip on any two names.

## Counting the next loss just once

Under a renaming of the full J relation there are still only 36 candidate payments among the 91 pairs. The three groups of interchangeable names have sizes 2,6,6. Within each group arbitrary swaps preserve the table. To distinguish a member of a six from an outsider, give it the unique one in that six, make the other six mixed even, and make T opposite, with the outsider zero. A swap violates mixing. The two sixes may exchange roles but their cross pairs are the same. Thus at each subsequent family service the conditional probability of any J is at most \(36/91\), including when other parts compete.

With \(Z=26\) after the first two services the resulting upper bound is
\[
        \frac{36}{91}\,\frac{22}{6}
              \left(a+b+\frac{10a}{6}\right)=\frac{88}{91}.
\]
Apply the conditional pair bound **before** each service still to be counted, allowing the stopping service itself. For each payment counted, restart at that actual history. All previous tests through that payment are determined by then. Iterated conditional means bound the expected number of paths of d links by \((88/91)^d\), including overlapping futures. The probability of any infinite path in this class is zero.

For fixed earlier roles the nine protected names are known. Their first touch has rate at least ten, giving the simpler bound \((36/91)(14/6)=12/13\) without the two opening services. The bound above also allows retrospective choices of those roles. Neither argument applies when only one successful rival is required, or when intervening causes of other types are admitted as links.
