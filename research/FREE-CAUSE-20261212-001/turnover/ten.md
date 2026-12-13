# Starting the next six before the loss

**Theorem.** Moving one birth earlier gives a continuing prescribed line on ten names at a time. Each loss is necessary for the next on their actual surviving names. Under uniform first names followed by uniform legal partners, almost surely **no** infinite line of individual causal losses eventually uses only the following parts to reach the next loss, in any order.

* A separate pair.
* A six still whole from its birth.
* A part made of the four remaining names of such a six $W$ after one internal double, together with all six names $U$ of that double.

Use the **immediate** permission part after the loss which contains the inputs or ancestors of the next loss. Allow that next loss anywhere among its descendants. There is no requirement on which operation separates the part, which transfers are tried or how many unrelated births intervene. A part with ten names of a different origin is outside this claim. The estimate for all these types combined is $257/260$ in expected weight per unit of starting weight. It is an upper bound for the proof, not a measured chance of continuation.

## Twenty-four plus thirty-six lost meetings

In the [four-birth comparison](../line/proof.md#which-actual-birth-matters) make $A,B,C$. **Before** the separating payment $e$, double two names of $B$ into $U$, the first payment of the next round. Write $R$ for the other four. This substitutes for the mixed $B$ of parity $b$ the table
$$
 M(U),\quad p(R)+p(U)=1+b,\quad M(R)\text{ or }p(U)=0 .
$$
The two old orientations are opposite for even $U$ and both equal orientations are required for odd $U$. All the other conditions still see only $b$. The advance commutes with $e$. When the entrance is even, $e$ forces $b=0$, leaving exactly $M(R)M(U)$ of joint odd parity. This is one separate ten, with $6\cdot32+8\cdot30=432$ missing words. All its internal pairs can flip. No single letter can flip out of it.

Watch all ten against $C$. Before $e$ use the opposite last two original letters of the source and mixed other tails in (1) of that calculation. Changing $b$ and the parity of $C$ together works. For a test on $R$ or $U$ keep two other letters there opposite and fit the parities. With an odd entrance that simultaneous change still works after $e$ by (2). With the even entrance the 24 and 36 watched pairs are all lost. Withhold just $e$ and one can choose an exterior permitting odd $b$. Continue in the actual ten with the next $A$ already made, do its remaining two preparations, the next advance and its separating cross. The same argument restores every watched pair in that next loss under the single omission. No name of the withheld payment was needed. This repeats by induction, including when the surviving four names of the preceding $B$ supply the new second double and cross. [Three physical controls](../ten_check/check.md)

A legal prescription for every length follows, and under first names the [separate restarts](frontier.md#why-positive-probability-would-suffice) supply every fixed finite length infinitely often. At each immediate release, even entering this ten before touching the preceding six has probability at most $10/(10+6)$. That observation alone would not price many possible later losses from the ten.

## What to count

Follow one of the parts above with the preceding receipt $D$ untouched. As in the [switching proof](../line/switch.md), a part already separate before the payment cannot carry its omission. No subsequent physical row can use $D$ through the next test. A ten first made by the separating payment itself cannot offer an exception. The first internal double on an intact $W$ cannot remove any meeting on its surviving old names. The pretable has form $M(W)B(p(W),z)$. In both witnesses of any such meeting choose the spent pair opposite, adjusting the same unmarked loose letter of the four as needed in both witnesses to preserve their parities. Both old orientations now work, with the fresh six mixed even. No old loss occurred. Thus we need count only parts all of whose names existed before separation.

Give a pair weight $1/4$, an intact six weight one and the ten weight two. Count every newly separated such part until $D$ is touched, even without an actual causal test. One issued $W$ can be credited only once as a whole six or as the older supplier of a ten. If it separates as a six, an internal double could only leave the entire resulting ten already separate or split. No later operation can newly separate those same ten without using any of them. A six that was separate at issue cannot qualify as a later release on those terms either. We still allow its other contributions as a supplier.

## Two estimates for a prospective six

Start with $W$ whole and $z$ other names in its menu. Its expected eventual credit before the deadline is at most
$$
 T(z)=\frac{z(z-1)}{(z+5)(z+12)}
       \left(1+\frac{60}{(z+9)(z+16)}\right)\le1 .
$$
At the first operation in its menu, price disjoint operations at one each. A cross using $W$ spoils both types. Any of the 15 internal doubles could earn weight two only after a further disjoint operation in the resulting ten's menu. The chance of that before any use of the ten or $D$ is at most $z(z-1)/[(z+9)(z+16)]$, since the ten has at most $z$ other partners. If the ten splits at issue it cannot qualify. Use the first-choice hazard $6/N$ for $D$ in both races, yielding the stated expression. The credit of one on a disjoint operation follows by induction on a finite remaining horizon. At that operation there is either immediate credit one for a released six or a continuing whole six, whose future expected credit is at most one. Then let the horizon increase. The bound increases with $z\ge2$ and tends to one. Indeed the logarithmic derivative of $(z-1)/(z+12)$ is $13/[(z-1)(z+12)]$, greater than $120/(z+9)^3$, which bounds the magnitude of the negative logarithmic derivative of the last bracket. $T(0)=T(1)=0$. At issuance in an input menu of size $c$ use $T(c-2)$.

For a second bound let $r$ names of one input maker $H$ of $W$ remain. At $r\ge3$ they share the menu with $W$ by the [two-incidence argument](../line/switch.md#a-six-stays-connected-to-either-maker-with-three-unspent-names), even after a first double on $W$ leaving four. In that case the new $U$ is connected too. For a prepared ten let $q'_r$ bound the chance that $H$ gets down to two survivors in time, preserving the ten. For a whole six let $q_r$ bound its expected credit including the option to become a ten. Set both bounds to one for $r\le2$, using the preceding estimate in the second case. For $r=3,4,5$ use
$$
 q'_r=\max\left\{
  \frac{\binom r2 q'_{r-2}}{\binom{r+10}2+3(r+9)},
  \frac{r q'_{r-1}}{r+13}
  \right\},\qquad
 q_r=\max\left\{
  \frac{\binom r2 q_{r-2}+30q'_r}{\binom{r+6}2+3(r+5)},
  \frac{r q_{r-1}}{r+9}
  \right\}.
$$
These compare the first touches of maker, candidate or deadline. With $z$ further names the numerator and denominator are affine in $z$, so the two endpoint bounds suffice. The bonus $30q'_r$ is for 15 possible first doubles on $W$ and weight two. Intervening activity cannot hurt an upper bound valid at every waiting cut. The values are $q'=(3/16,3/65,1/78)$ and $q=(1/4,4/39,10/273)$ on those three indices.

## A strict decrease even allowing changes of type

Charge each $W$ to the two maker slots issuing it, half to each. Use [inequality (2)](../line/switch.md#charge-the-two-slots-which-issued-each-six) with these $q$ and with $T(c-2)$ in place of $t_c$. The respective bounds on all future charges through a maker's $r=0,\ldots,6$ remaining slots are
$$
        V=(0,1/8,1/4,3/8,7/24,1/4,41/208).
$$
For a reproducible exact verification, [charges.py](charges.py) tests all even $c<80$ with $1\le r\le\min(c,6)$. For larger $c$ replace $T$ by one. The slack in each row is affine with nonnegative value at 80 and nonnegative slope from 80 to 82. This verifies all menu sizes. The charging proof does not assume independence between a maker and its offspring.

From $m$ names there are at most $m/2$ expected further births in their whole family before the deadline, by the [local waiting calculation](../line/proof.md#counting-later-losses-before-a-necessary-surviving-name-is-used). Each such birth registers one further six-name maker. The earlier pair bound charges at most one newly separate pair to each maker, requiring that maker to have at most two surviving names. Its chance is at most $1/5$ starting with six names and $2/5$ starting with four by the [turnover inequality](proof.md#uniform-first-name).

* From a six count its maker and at most three further makers in expectation. The expected outgoing weight is at most $4(V_6+1/20)=257/260$.
* From a pair the first expenditure beats the receipt with probability at most $1/4$ and leaves a six. This gives at most $(257/260)/4$.
* From a ten start with four older names, six younger names, and at most five further makers in expectation. The younger six $U$ was **already issued** before this count started. It could qualify on its own or with its first double. Charge $q_4$ for that preexisting possibility using the four older names. The total is bounded by
$$
 V_4+6V_6+q_4+\tfrac14(2/5+6/5)=257/130 .
$$

Thus every starting type has conditional expected outgoing weight at most $257/260$ of its own weight. As in the switching proof, sum over the observed registrations recursively, counting all potential continuations with repetitions of common descendants if necessary. Even the lightest terminal part has weight $1/4$. The probability of any chain with $h$ further changes from a specified starting type is at most eight times $(257/260)^h$. Take the countable union over all finite starts. The conclusion applies to retrospective choice of the entire line. It includes no bound on a line repeatedly passing through other parts, including a larger one that stays together with the issuing receipt. [Independent check](../review/ten.md)
