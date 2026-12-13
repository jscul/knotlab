# Paying one offer reverses the next pair of permissions

**Standard statement.** Starting from the eight-name seed, two disjoint proposals can each be paid, and paying either prevents payment of the other. Four common births then give two new proposals on fresh names. Exactly one is permitted, and paying it reverses which proposal is permitted after the next four common births. This continues indefinitely on either initial history. Withhold the latest payment and make exactly the same four births. The next two proposals can now **both** be paid, in either order. The criterion below gives all jointly payable sets of requests through any finite round.

**Nearest known result.** The [earlier comparison](../carry/proof.md) relays which initial decision occurred to the joint permission of two later proposals that are each singly available. Here their individual permissions are opposite. Every later comparison uses four of that round's new groups, and the effect of the last actual payment can be removed while keeping those four births fixed. The [question](question.md) supplies the proposals and fixes their correspondence across histories.

## The common births and the requests

Write $p(A)$ for the sum modulo two of the bits on a list $A$. A mixed list contains both bits. A *missing* word is an assignment to the available names with no physical completion. On a legal list the missing words have one total parity. At a birth on two old names the new word is missing exactly when the fresh six are mixed and **both** orientations of the old pair with sum $1+p(\text{fresh six})$ were missing at the specified remainder. Total missing parity changes by one. A nonempty new missing set certifies legality. Consequently disjoint requests can all be paid exactly when there is one missing word that stays missing under every subset of their pair flips. Their payments can then take place in any order. These facts follow by eliminating the two inputs of an odd-or-constant knot. [One-birth identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) · [Joint permission](../../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md#predicting-joint-permission-before-any-birth)

Spend a pair of the original eight. The two resulting mixed sixes have odd total. Cross the two groups three times, spending distinct names on each occasion. At each cross the two survivors must be mixed, since both values of each spent name are required, and mixing the survivors suffices. The full missing set now consists of the words on two mixed triples $G,Z$ and three mixed fresh sixes $H_0,J_0,L$ with even total. The first pair of proposals is

$$
X_0=(g_1,H_{0,1}),\qquad Y_0=(g_2,J_{0,1}).
$$

Here $g_1,g_2,g_3$ are the names of $G$. For every $i\geq1$ make four common births in the following order. Each capital on the left denotes the new six, whose slots are fixed once for both histories.

$$
\begin{aligned}
 F_i&=(H_{i-1,2},J_{i-1,2}),&
 T_i&=(H_{i-1,3},J_{i-1,3}),\\
 W_i&=(H_{i-1,5},H_{i-1,6}),&
 V_i&=(J_{i-1,5},J_{i-1,6}).
\end{aligned}
$$

Set $H_i=F_i,\ J_i=T_i$ on every history. The two new proposals are

$$
X_i=(W_{i,1},H_{i,1}),\qquad Y_i=(V_{i,1},J_{i,1}).
$$

All request pairs at all rounds are disjoint. A request uses slot 1 of its relevant sixes. All later common births use slots 2, 3, 5 or 6 and never consume an output of a request. Thus any requests can be deferred until the four common births at every desired round have been made. Once their inputs exist, the constraints on the disjoint pairs can be added and their private inputs forgotten in either order. A joint witness at the final list certifies every prefix of any such ordering by the same two-orientation test.

## The full table before the requests

Fix $n\geq0$. Make all four common births through round $n$, deferring all requests. A word on the available names is missing exactly when all the following hold.

- $G,Z,L,H_n,J_n$ and every $W_i,V_i$ are mixed.
- The total on all available names is even.
- For $1\leq i\leq n$ the two conditions are

$$
\begin{aligned}
 H_{i-1,1}\ne H_{i-1,4}\quad &\text{or}\quad p(W_i)=0,\\
 J_{i-1,1}\ne J_{i-1,4}\quad &\text{or}\quad p(V_i)=0.
\end{aligned} \tag{1}
$$

The initial three crosses gave the $n=0$ table. For the induction, the two current sixes enter the old conditions only through mixing and total parity. Crossing their second and third slots leaves slots $1,4,5,6$ on each side. Both four-name remainders must be mixed, and that suffices. Indeed, as either cross is reversed, either bit can occur in each shortened group. A constant remainder would fail on one orientation. The new sixes $F_i,T_i$ must be mixed. Doubling slots 5 and 6 now leaves slots 1 and 4. Opposite values there always keep the four mixed. If the two are equal, both old orientations keep the four mixed exactly when slots 5 and 6 were opposite, which requires even output parity. This gives (1) independently on both sides. Four births restore even total parity, and every old condition on retired names is preserved. The following explicit words also certify nonemptiness at every round.

## An exact criterion for every finite set of requests

Let $x_i,y_i$ indicate which requests are to be paid. Exactly the following conditions are necessary and sufficient.

$$
x_0y_0=0,\qquad x_{i-1}x_i=0,\qquad y_{i-1}y_i=0
\quad(1\leq i\leq n). \tag{2}
$$

For necessity, if both initial requests could act, independent flips would permit setting $g_1=g_2=g_3$ in a missing word. If both $X_{i-1}$ and $X_i$ could act, one flip controls $H_{i-1,1}$ while the other controls $p(W_i)$. Their four orientations include $H_{i-1,1}=H_{i-1,4}$ and $p(W_i)=1$, violating (1). The identical argument with $J,V$ excludes consecutive $Y$'s. These obstacles hold at **every** exterior setting.

For sufficiency use one fixed setting at this finite cut. Pin $g_3=0$ and pin every retired fourth letter $H_{i-1,4}=J_{i-1,4}=0$. Give $Z,L$ fixed mixed even words. Give slots 2 through 6 of each $W_i,V_i$ and of the final $H_n,J_n$ fixed mixed even words, for example two ones and three zeros. Write $s_i=H_{i,1}$, $t_i=J_{i,1}$ and, for $i\geq1$, $u_i=W_{i,1}$, $v_i=V_{i,1}$. Every unpinned name belongs to one of the requests. The full missing set at these pins is given by

$$
\begin{gathered}
g_1\lor g_2=1,\qquad u_i\leq s_{i-1},\qquad v_i\leq t_{i-1}\quad(1\leq i\leq n),\\
g_1+g_2+\sum_{i=0}^n(s_i+t_i)+\sum_{i=1}^n(u_i+v_i)=0\pmod2.
\end{gathered} \tag{3}
$$

The first line has $2n+1$ conditions on disjoint pairs of bits, each admitting three settings. The terminal bits $s_n,t_n$ give exactly two choices with the required parity. The complete fiber therefore has **$2\cdot3^{2n+1}$ missing words**, including six at $n=0$.

Within this same fiber choose a single word by setting $g_1=g_2=1$, all $u_i=v_i=0$, all $s_i=t_i=1$ for $i<n$, and $s_n=t_n=0$. Its parity is even. Flipping both names of a request preserves total parity. The initial disjunction fails exactly when both $X_0,Y_0$ are flipped. Each inequality starts with its sides $0,1$ and fails exactly when the pair of consecutive same-side requests controlling its two sides are both flipped. For any set satisfying (2), every subset also satisfies (2), so the whole family of flips stays missing **from this one word**. The joint-permission test proves sufficiency, with the same pins for every permissible set of requests at the given cut. The pins supply witnesses and play no part in selecting a birth.

## Paying, withholding, and repeating

At round zero each proposal is legal by itself. After exactly one payment at any round, (2) allows just the opposite proposal at the next round. Pay that sole offer from the supplied pair and the roles exchange again. Thus starting with $X_0$ gives $Y_1,X_2,Y_3,\ldots$ and starting with $Y_0$ gives $X_1,Y_2,X_3,\ldots$. Both histories use exactly the same named common inputs and the same matched fresh outputs throughout. Every finite prefix is legal, which supplies both infinite legal orders.

At any round on either history, withhold the payment while retaining all earlier payments. Make the same four next births. There is now no request at the preceding round, so (2) permits **both** of the next proposals together, in either order. Taking the successor of the same type as the withheld request also prevents paying the withheld one later, while leaving its two inputs untouched. This tests the use of each intervening payment with both later proposals held fixed.

More generally, (2) lists all inclusion-minimal forbidden sets at every horizon. Each has two members. If a skipped round permits both proposals at the next round and both are paid, neither is permitted one round later. The common births can still proceed, and leaving that round empty permits both at the following one. Alternation for arbitrarily long consecutive paid runs thus coexists with a two-request obstruction for each refusal. At fixed intervening payments, removing a remote request alone cannot change a given later permission.

The two initial sides admit an exchange of names which also exchanges the tests. The construction fixes their correspondence before the decision. Its claim concerns the two supplied proposals and the prescribed common births, with other physical births still available. Slots 4 may stay unused indefinitely. The [separate asymmetric construction](asymmetric.md) addresses historical identification under unrestricted renaming.
