# A paid collective choice can make the next one restrictive again

Start with a separately released mixed even six. Grow two private contributions inside a newly issued six. Either may take the alternative B. A later payment \(H\) is possible after either single change from AA and is refused after changing both. On a successful setting, pay \(H\). It separates a surviving pair of names from a name on the private side. Pay the separated pair itself to issue a new six \(D\). Inside this fresh six the whole procedure works again with two **new** private contributions. In an all-AA continuation the same later payments cause new named losses. Substituting an earlier payment in the same part, with the same second payer and an older first payer, preserves each subsequent watched meeting. Each \(H\)'s own six outputs may all be spent before issuing \(D\). This holds for any finite number of consecutive returns, and the prescribed choices define one infinite legal history.

The other reachable beginning, where the source supports both parities, separates a new collective use from persistence. All four private settings there permit the first \(H\). After it has actually been paid, a second BB permits its own \(H\) precisely if the first setting contained an A. Replacing the first \(H\) with its rival makes the second BB possible even after a first BB. A different test, giving the second set of contributions AA, pays the same second \(H\) in **all** comparisons and watches whether a meeting survives it. The incoming six's one parity bit suffices for this experiment at arbitrarily large depth. The order can be prescribed. Any fixed finite prefix has positive probability, while indefinite repetition of this particular opening has probability zero under the stated drawing.

[Frozen test](../plan/third.md) · [Physical replay](replay.py) · [Exact prices, named payments and controls](results.json)

## What the incoming six supplies

For a word on a group \(K\), let \(p(K)\) be its parity and \(M(K)\) mean it contains both letters. All parity sums are modulo two. The incoming missing relation is \(M(Q)F(p(Q),e)\) for an intact six \(Q\) and its whole exterior \(e\). At each supported fixed \(e\) there is exactly one \(q=p(Q)\). Some exteriors may admit odd and others even. The starts below all admit even. Write \(o=1\) if some exterior also admits odd. Keep the *same* exterior in a two-word witness.

A new mixed six allows exactly the two old payer assignments of parity one plus its own parity. A constant new six admits old assignments of both parities, which cannot all be missing at the fixed exterior of an old relation of fixed total parity. A word after payment is therefore missing just when its new six is mixed and both these old completions are missing. The total missing parity switches at each payment. This proves both the local update and the criterion for legality used below. A missing terminal word certifies every preceding payment by lifting the two completions.

Pay \(Q_1,Q_2\) for \(B\) and \(Q_3,Q_4\) for \(C\). Leave \(T=(Q_5,Q_6)\), with \(t=p(T)\). Apart from mixing in both sixes and \(F(q,e)\), the new predicate is

\[
 q=b+c+t,\qquad t=1\ \text{or}\ b=0\ \text{or}\ c=0. \tag{1}
\]

The two old paid pairs can independently be oriented. A constant older six is one of the required completions precisely when \(T\) is constant and neither of the two paid pairs is forced opposite. This proves (1) in both directions. In subsequent operations confined to \(B\) or to \(C\), the parity referred to at its entrance is recovered by adding, modulo two, the number of payments wholly inside it to the parity of all its current names. Its value is fixed over the backwards orientations of those payments. Thus separate local predicates below may be combined at fixed \(b,c,t,q,e\).

## Growing the two private contributions now

Do the following 16 payments inside \(C\). They use no old exterior name or outside supply.

1. Double \(C_1,C_2\) to issue \(L\), and \(C_3,C_4\) to issue \(K\). The pair \(Z=(C_5,C_6)\) survives.
2. In each of \(L,K\) pay its first two names for a private six \(P\). For choice A pay its third and fourth names for a second six \(V\). For B pay its third name and \(P_1\) for \(V\). The two choices use separate sixes and their own fresh names. Under a switch interchange the fourth original name and the first private name for matching unspent private slots. All later common payers keep their physical names.
3. Pay \(L_5,K_5\) for one join and \(L_6,K_6\) for the other. Inside **each** join \(J\), pay \(J_1,J_2\) for \(U\), \(J_3,J_4\) for \(V'\), \(J_5,U_1\) for \(Y\), and \(J_6,V'_1\) for \(D'\).

Here is a derivation at any supported exterior of \(C\). A fresh group retains the mixing condition of all its unspent names when one of its names is required at both orientations. This applies to the fives below. On each private side and each finished join the complete interior conditions, in addition to mixing of each remaining five or six, are as follows.

| Grown group | Condition | Parity on its unspent private or join names |
|---|---|---|
| A side | The two private sixes are not both odd | \(h_i=0\) or \(1\) |
| B side | The surviving fourth original name differs from the combined parity of its private five and six | \(h_i=1\) |
| Finished join | The total on its two fives and two sixes is odd | \(1\) |

For A, the fifth and sixth outward names have independent orientations through the two distinct joins. If both private sixes are odd, the first two discarded pairs can also be constant. One choice of all these orientations makes the entire older six constant. An even private six prevents this. For B, call the fourth surviving letter \(v\). If both outward names are set to \(v\), the older six can be constant exactly when its third letter can equal \(v\) and the first discarded pair can be constant. The former fixes \(P_1=1+p(V)+v\), and the latter then requires \(p(P_{2:6})+p(V)+v=0\). The complement of this condition gives the B row. These orientation arguments test each requirement on *every* old completion. Correlations between the two ends of an outward pair do not prevent either local test, since its opposite end is unrestricted in checking that necessary requirement. Once the local requirements all hold, every backwards orientation satisfies all of them together.

For a join, temporarily withhold the last internal payment. Put \(v=J_6\), \(x=p(U_{2:6})+p(Y)\), and \(y=p(V')\). An all-equal older \(J\) is possible exactly when \(v=x\) and \(y=1\). Indeed at \(J_5=v\) the old value of \(U_1\) is \(1+p(Y)+v\). Both original discarded pairs can be constant precisely when \(v=x\) and \(V'\) is odd. Paying \(v,V'_1\) now requires both orientations with \(v+V'_1=1+p(D')\). At \(v=x\) one must have \(y=0\), exactly \(x+p(V'_{2:6})+p(D')=1\). The mixing and displayed total are also sufficient. Mixed tails of size five or six attain either parity. All allowed totals in the table are attained.

Write \(z=p(Z)\), \(h=h_L+h_K\). Each finished join's old parity equals its current odd total, since it received four internal payments. In reconstructing \(L,K\), the two outward pair sums are consequently both zero. The sum of the incoming parities of \(L,K\) is \(h\), and one outward orientation toggles the two individual parities simultaneously. Applying (1) within \(C\) therefore requires \(z=1\) or \(h=1\). Conversely that condition guarantees the older mixing for both orientations. The complete restrictions on the outer \(c\) are

\[
                 c=z+h,\qquad z=1\ \text{or}\ h=1.                 \tag{2}
\]

Let \(a=1\) if at least one private setting is A. \(h=0\) is always possible and \(h=1\) is possible exactly at \(a=1\). In particular \(c=1\) is always possible. \(c=0\) is possible precisely at \(a=1\), using \(h=z=1\). At \(a=1\) one can hold the **same** private words with \(h=1\) and flip \(C_5\) alone, taking \(z\) and \(c=1+z\) to the opposite values. This last feature supplies a named surviving watch.

The 16-payments calculation agrees with the earlier [physical parity proof for two private choices](../../THREE-INPUTS-20261214-001/referee-R2/parity.md). Applying it here with the effective \(c\) in (1) lets the earlier collective use change what the newly grown contributions can do.

## Which payment the other group can make

Inside \(B\) pay \(B_1,B_2\) for \(P\), \(B_3,B_4\) for \(S\), \(P_1,P_2\) for \(V\), and \(B_5,P_3\) for \(W\). Let \(u=B_6\), \(G=(P_4,P_5,P_6)\). At this cut \(S,V,W\) are mixed. In addition one needs

\[
 [M(G)\ \text{or}\ p(V)=0]\,[b=1\ \text{or}\ p(S)=0],\quad
 b=u+p(G)+p(S)+p(V)+p(W).
\]

In undoing the last cross, both old \(P_3\) values are tested. Thus mixing of old \(P\) requires \(G\) mixed unless \(V\) even already forces an opposite pair. Exactly one backwards orientation sets \(B_5=u\). The old \(B\) mixing then requires original \(P\) or \(S\) even. Their parities sum to \(b\) at that orientation, yielding the second condition. The other orientation of \(B_5\) already makes \(B\) mixed. This proves necessity and sufficiency.

Next pay \(V_1,W_1\) for \(J\). The old \(V\) parity takes both values, so \(G\) must now be mixed. In addition to \(M(G),M(S),M(V_{2:6}),M(W_{2:6}),M(J)\), the exact conditions are

\[
 b=1\ \text{or}\ p(S)=0,\qquad
 b+1=u+p(G)+p(S)+p(V_{2:6})+p(W_{2:6})+p(J). \tag{3}
\]

**High** \(H=(S_1,P_4)\) flips \(p(S)\), so it is possible exactly at \(b=1\). The **disjoint rival** \(L=(J_1,P_5)\) admits either \(b\). The **same-payer older rival** \(O=(B_6,P_4)\) also admits either \(b\). To see sufficiency for \(H,L\), leave the shortened groups mixed, including the other two members of \(G\) opposite, with \(S\) even when necessary, and adjust \(u\) to fit (3). For \(O\) the joint flip of \(u,P_4\) preserves the total at fixed other names, and its initial orientation can fit that total. After each successful payment the corresponding fixed \(b\)'s remain exactly those just listed. An omitted \(H\) leaves both possibilities. These claims hold at each supported fixed exterior of \(B\).

Whenever \(H\) is legal, the payers of \(H,L,O\) are in one part already. In (3) on a \(b=1\) slice any two of \(u,S_1,J_1,P_4,P_5\) can flip together. For a flip of the two \(G\) members set them opposite. For just one \(G\) flip keep its other two members opposite. Leave the other letters of \(J,S\) mixed and fit the starting total on a mixed unqueried group. The disjoint offers \(H,L\) cannot both be paid because their two independent backwards orientations would include one making \(P_4,P_5,P_6\) constant. Thus they genuinely compete. The same-payer rival makes a separate comparison and uses an older name from the same part. [Earlier calculation for this B preparation](../../FREE-CAUSE-20261212-001/cost/proof.md)

## A fresh return and its watch

The surviving watch throughout this cell is \(Q_5,C_5\). When \(a=1\), fix the same \(C\)-side private words at \(h=1\) in (2). Flip \(Q_5,C_5\), changing \(t,c\) simultaneously. Before \(H\), after \(L\), after \(O\), or after omission, fix \(b=0\), and choose \(t=q+c\). Both orientations satisfy (1). After \(H\), fix \(b=1\). At \(q=1\), take \(t=c\). Both orientations again satisfy (1). At \(q=0\) the only possibility is \(t=1,c=0\). The two members of \(T\) have to be opposite, independently of everything else. They no longer meet any name outside \(T\). This is a newly lost meeting. At \(a=0\), \(h=0,z=1,c=1\) already, so the particular watch was absent before the payment. A refused \(H\) and an absent pre-payment watch are separately recorded.

Now pay \(T\) on either actual route, issuing \(D\) **after** the paid use. The global predicate sees its letters only through \(M(D)\) and \(t=1+p(D)\). At fixed \(q\) the two exact possibilities are summarized below. A dash means \(H\) itself was refused. All unmarked entries include even \(D\).

| Incoming \(q\) | \(a\) | \(H\) then pay \(T\) | \(L,O\) or omit \(H\), then pay \(T\) |
|---:|---:|---|---|
| 0 | 0 | — | Even |
| 0 | 1 | Even | Even and odd |
| 1 | 0 | Even | Even and odd |
| 1 | 1 | Even and odd | Even and odd |

For example at even \(q\), \(H\) requires \(b=1\), then (1) forces \(c=0,t=1\). At odd \(q\) and high, \(t=c\), so odd \(D\) needs \(c=0\). For either rival \(b=0\) is available, with \(t=q+c\). At \(q=1,c=1\) this gives odd \(D\), and at \(q=0\) odd \(D\) needs \(c=0\). Even \(D\) comes from \(t=1\). At \(q=1,a=0\) use \(b=c=1\). Thus taking the union of supported exteriors gives the closed update below.

| Action on \(B\) | Admissible | Odd possible on the newly issued \(D\) |
|---|---|---|
| Pay \(H\) | \(o\lor a\) | \(o\land a\) when paid |
| Pay \(L\), pay \(O\), or omit \(H\) | Always | \(o\lor a\) |

Every listed \(D\) parity is filled by all mixed six-words of that parity at an appropriate later exterior. At each fixed viable later exterior only one parity is possible. Every row has a nonempty missing word, so every preceding common preparation is legal. The chosen \(H\) cannot be replayed when it is refused. The update is about possibility, and does not equate the numbers of supplying exteriors on two different histories.

All six names of the incoming \(Q\) are now spent. On a successful high at even-only entry, \(D\) is an independent mixed even six. Earlier private carriers, and the names issued by \(H\) itself, cannot meet a descendant growing wholly inside this separated six. Restoring the older same-payer rival, with every other paid pair fixed, admits odd \(D\). The same six *names* can have different future permissions. The physical antecedents of \(D\) are \(T\), which the actual high separated. No input of \(H\)'s receipt is spent in issuing \(D\).

As a further control, after \(H\), or after either rival, pay three disjoint doubles spending all six outputs of that payment, then redeem \(T\). This leaves every claimed future watch or source-parity possibility unchanged. For the old receipt \(I\) the three resulting mixed sixes have parities \(x,y,z\), with \(p(I)=1+x+y+z\), and they cannot all be odd. A constant old six is possible exactly when all its discarded pairs may be equal. Both old parities can be represented, for example by \(000,100\) for old odd and even respectively. The same replacement words can be used at both orientations of any watched flip avoiding \(I\), because its old parity stays fixed in that flip. Conversely choosing an old filling reconstructs the old watch. No subsequent input in the construction uses \(I\). The spending control therefore also covers all later reported comparisons with the same three retirement pairs. A literal omission is tested on the unretired tape because that intervention issues no six for the retirement.

## Repetition and the effect of both new private choices

Give the next \(D\) the role of \(Q\), and make both of its private choices afresh. This spends four of its six names in the very first two payments, tests a surviving fifth in the new watch, and spends the last two to issue a further \(D\). There is no pre-grown second preparation to inherit. The next evidence follows by induction from the intact-slice condition and the closed update.

* From any even-only beginning with \(a_i=1,H_i\) each time, each \(H_i\) removes its own then-offered fresh watch. Every \(T_i\) is a separate opposite pair. Changing just \(H_i\) to \(L_i\) or \(O_i\), or omitting it on the unretired tape, makes \(D_i\) support odd. Each subsequent actual \(H_j\) remains legal at the same inputs and preserves its watch instead. Each later watch was offered on both histories immediately before \(H_j\). Replacing the earlier \(H_i\) by \(O_i\) also works when every paid output from every \(H,L,O\) is fully retired. Switching both private settings to BB at an even entrance refuses \(H\) there. That separate comparison cannot pay this refused action.
* From a both-parities beginning the first \(H\) may be paid in all four settings. It leaves odd possible if and only if that stage included an A. A **new** BB therefore has its own high permitted after first AA, AB or BA, and refused after first BB. In the latter history changing just the *paid* first high to either rival or holding it out restores that later BB offer. Changing the **new** BB to AB or BA instead makes the second high legal at both entrances. With a common new AA, its high is paid everywhere and the watch survives exactly when one first private setting was A. The interaction uses the earlier paid choice, and later choices can change its consequences.
* More generally, along any legally paid sequence of highs, the odd bit after \(m\) such cells is \(o_0\land a_1\land\cdots\land a_m\). From \(o_0=1\), only the first BB can be paid. All paths changing **one** earlier AA, AB or BA to BB and keeping every other cell successful can be matched through a common further AA high. If the reference setting is AB in each of \(m\) cells, changing its single A to B in **any one** cell changes the survival of that later watch. This is an unbounded number of essential earlier private choices on one reference sequence, with only one bit passed between cells. It is a conditional truth table on legal histories. Claiming a common paid continuation after *two* BB settings would give a false full-cube result.

Even-only vs both at input is a restriction of the internal histories available from both. Consequently this use of \(H\), compared with a rival, can be essential to the **next loss**, or can prohibit a later proposed \(H\). Every positive internal payment on this even-only route is also available from the parity-richer rival. Formula (1)–(3) and the actual loss/rescue comparisons specify this direction of influence.

## Physical starts, sizes and prices

An independent even six is actually reachable from the seed at the six named payments \((1,2),(3,9),(4,10),(5,11),(6,12),(7,8)\). An intact both-parities six occurs after \((1,2)\). At the long entry, independently replay the 76-name prelude through the whole replacement, then \((333,315),(339,321)\) and the matched substitution \((333,334),(339,321)\). In each of AA, AB, BA the six 327–332 is even only on the first route and admits both on the second. To spend all six of those names as well, perform two disjoint doubles on its first four, cross one name of the two issued sixes and then pay the last two old names. This [four-payment return](../../PASS-THE-ODDS-20261214-001/switch/proof.md) preserves the odd bit on the last receipt, which begins at 369. All six long routes were replayed through every new private setting. The earlier BB has **two different first refusals**, at 56 on \((333,315)\) and at 57 on \((339,321)\) after the paid rival. [Prior long replay](../../PASS-THE-ODDS-20261214-001/collective/next.json)

There are 23 common preparatory payments including the two private choices in each cell, \(H\) or its rival at payment 24, and redemption at payment 25. Retiring all six high or rival outputs between the use and redemption costs three more payments, for **28**. On an independent even source taking AA and \(H\), the exact sizes of the part paying each of the 28 rows are

\[
 6,10,14,18,22,26,30,34,38,42,46,50,54,58,40,44,48,52,34,38,42,46,50,54,28,32,36,2.
\]

The maximum is 58 at this setting. This is an exact finite calculation on an independent six and hence repeats after every favorable restart for any earlier exterior. The corresponding high-paying size is 54 for AA and 42 for AB or BA. Sizes on a rival continuation can be larger. For example, after a single older substitution the next three all-AA high-paying sizes were 120, 146 and 172 on the four-cell test.

At global count \(N\), a specified pair in a part of size \(s\) has probability \(2/[N(s-1)]\), obtained by adding its two orientations under uniform eligible name followed by uniform legal partner. The sizes above, with \(N=N_0+4j\) for \(j\) previously paid rows, price every specified actual draw. Each omission uses its own earlier global count and retains the later output slots in the naming. All 18 pairs from \(S\)'s six to \(G\)'s three have the same outcome on the fixed watch under within-issue renaming. On AA at the small even beginning they remove the watch on the next unrestricted draw with probability \(9/1643\) after the 23 actual preparations. In AB or BA this probability is \(9/1271\). At BB it is zero.

For two all-AA cells on the small even entry, the first high \((159,156)\) removes \((43,55)\). In the next cell \((309,306)\) removes \((193,205)\). The 18 possible highs at that second cut have combined probability \(9/2968\) and all remove this watch. If the first high alone is changed to the same-payer older \((50,156)\), the 18 highs have probability \(9/5992\) and all **preserve** it. The disjoint rival \((177,157)\) gives the same figures. Literal omission gives \(3/1925\) and all preserve it. After completely spending each high receipt, the next watch is \((211,223)\). The actual high class has probability \(9/3127\) and still removes it. In all cases the named preparations have their own path probabilities from the seed. [Each paid row and full draw price](results.json)

For any fixed number \(m\) of traversals there is a positive-priced finite physical tape. For an indefinitely continued line following this **particular** opening, allow any work in separated parts, let the first payment on a source \(Q\) be any double within it, and accept any subsequent private settings and payers that qualify. After that first double the remaining four old and six new names belong to one part. At fixed \(q\) one can leave the old remainder and new group mixed while flipping an old and new letter together. Each set also permits its internal pairs. At least ten names therefore compete at the next service of this part. Only six of its at least 45 unordered pairs spend two of the four original names. The conditional probability is at most \(2/15\) at each fresh start. Under eligible-first, conditional on servicing a particular complete part all its pairs have equal probability. The first two service payments determine \(T\) uniquely, and its actual payment determines the next source, whatever later labels were used for the private choices. Iterating the conditional bound yields at most \((2/15)^m\). This argument applies also to the both-parities restarts for this opening. It does not include extra work within the same part before the second double, nor alternative ways to pass a restriction onward.

The checker independently rebuilds the complete menu at every prefix from the original eight-name knots, cross-checks a second physical menu reduction, and computes parity feasibility on each intact source by eliminating the physical holder and block tables. It checks 32 distinct single-cell preparations across eight actual entries, 92 second-high proposals from the two small starts, 30 extra two-cell comparisons retiring the first high or rival's whole receipt, and 16 using the same-payer older alternative. On all four even entries it also checks four consecutive retired all-AA cells, replacing just one high in positions one, two or three or leaving all four actual. Every one of the four reference watches is lost. Every watch at and after the single substitution survives. The procedure retains every input and output identity of all unaffected rows. A bounded-word block engine reached its 22-variable limit in the first pilot and supplied no numerical conclusion. The replacement full-incidence pilot took 0.32 s and 30,860 KiB. The final replay with formatted output took 5.09 s and 70,588 KiB with a two-GiB address-space and 120 s time cap. Reproduce from the repository root with `python3 -B research/AFTER-USE-20261214-001/collective/replay.py --physical`. [Source and independent checks](replay.py)
