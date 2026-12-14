# Counting whole loss payments in the separated sixteen and six

**Standard statement.** After a first cross between the intact $U,V$ in the advanced 24, the sixteen on the two surviving fives and the cross receipt can contain arbitrarily many losses requiring the earlier $h$ on a prescribed history. Under uniform first name then uniform legal partner, the expected number of **all** such later payments in this sixteen and its descendants is less than **0.062907**. The payment creating the sixteen is separate. A bound of **0.106369** only needs an exterior effective deadline of rate eight and the fact that any local restoration has to come from switching the total. From a fresh, separate mixed-even six with the same exterior rate eight, even the expected number of **all physical loss payments** is less than **0.277312**. Each payment has price one, including a loss that puts aside only a pair. All counts allow arbitrary outside activity.

**Nearest known result.** The [paid three-family example](../structure/three.md#two-sixteens-at-the-first-crosses) proves that effects inside this sixteen can occur. The [mixed collection rule](../../FREE-CAUSE-20261212-001/turnover/names.md#how-to-follow-one-part) explains why a supply of ordinary mixed groups can persist. Here it supplies a necessary stopping event for the sixteen's first restored loss, with its random size charged at that same event. A [separate calculation for the twelve](../structure/last.py) uses the corresponding rule with a free singleton.

## A necessary event inside the sixteen

Let $W$ denote the protected receipt of $h$, in the *other* part of size twelve. The actual sixteen has mandatory mixing on three lists of sizes $5,5,6$ at total zero. At a fixed exterior the omission section on the sixteen can offer only this table or the same table at total one. Indeed if $t$ is the sixteen's total, the omitted guard is $t=0$ or $\beta\ne s$ for the fixed restored input $\beta$ and the outside singleton $s$. The rest of the external omission may restrict support further. After any retained payment in this family the effective entrance total is the current total plus the number of such payments modulo two. Its two required backward orientations agree on that bit. Thus both local comparisons consist of the same evolved predicate at opposite totals. The actual-total section can never restore a local two-name loss. These tests concern the same surviving physical names before and after the losing payment. [Two omitted sections and the first cross](../structure/proof.md)

In this common predicate retain a collection of separate ordinary mixing tests, with the other names in an arbitrary disjoint predicate. Initially take all three mixed groups. If any such group of size at least three remains, every pair offered at one total is offered at the other. In two witnessing words, preserve the names outside this group. With neither watched name inside, a mixed word of either parity fits. With one inside, set two untested letters opposite and choose the watched letter to fit the new starting parity. With both inside, make the watched letters opposite and use a third letter to fit the parity. This proves the assertion even when the original two words differed outside the group. In particular any surviving groups lie in one actual complete menu: two letters in the same group can exchange opposite values, and a single change in each of two groups can preserve mixing and their combined parity.

On a cross involving a tracked group, shorten each tracked input group by one and add the new six as a separate mixing test. Drop any remainder of size two, leaving it in the other predicate. On a double inside a tracked group, drop that group, with its new receipt and remainder now in the other predicate. On a payment avoiding the collection change nothing. These identities follow from taking both old orientations; a cross on disjoint predicates requires both values of the spent name in each predicate and leaves an independent mixing requirement on the receipt. We may discard additional tracked groups, keeping only the five largest. This weakens the necessary condition. For equal sizes use any choice fixed at the draw.

Let $\tau$ be the first empty collection. No direct local loss requiring $h$ can precede it. The last service itself must double in the final tracked group. It cannot lose an old watch at one total and restore it at the other. The new six can be even, which permits arbitrary values on the remaining old slots of that group, at least one of which survives. A survivor watch cannot use a name of the new six. Fit the total with a remaining slot, choosing the starting orientation of a watched slot there if needed. All common constraints outside the group are unchanged. The numerical bound below would also cover the extinction service.

## What a family of size $m$ costs at extinction

Use independent rate-one clocks on eligible first names. Start with an independent exponential deadline of rate $b=8$ or $12$. At any cut after $j$ services the family has $m=16+4j$ names, across all of its actual parts. There are $j+3$ suppliers when the initial mixed lists are represented separately at their one total. The sum of their deficits from six original names is $2j+2$. The cumulative number of physical loss payments is at most the increase in the number of parts, itself at most the count of suppliers ending with at most two original names. This is the [common-cut supplier rank](../../REBUILD-SPLITS-20261213-001/mix/proof.md#which-tables-admit-that-calculation).

At rate $b$, a supplier currently having $r$ loose names has final expected rank charge at most $v_r$, with $v_0=v_1=v_2=1$ and
$$
 v_r=\max_{d=0,\,2\lfloor r/2\rfloor}
  \frac{(2r-2d)v_{r-1}+d v_{r-2}}{2r+b-d}\qquad(r\ge3).
$$
The single and double rates are $2r-2d,d$ and the two endpoints bound all legal menus. The family issues $m/(b-4)$ further suppliers in expectation before the independent stop. Each has conditional final allowance $v_6$ at its issue. [One-deadline recurrence](../accounting/twelve.md#one-computation-for-both-stopping-rates)

Write $a=\max_{r<6}(v_r-v_6)/(6-r)$. At extinction bound the entire final division count using
$$
 (j+3)v_6+(2j+2)a+\frac m{b-4}v_6
    =D_b m-E_b,\qquad
 D_b=\frac{v_6+2a}{4}+\frac{v_6}{b-4},\quad E_b=v_6+6a .
$$
This includes earlier physical divisions and all later receipts. Information about which divisions were actually restored is unnecessary. At rates $8,12$, respectively, $(v_6,a,D_b)$ is $(1/7,3/14,5/28)$ and $(1/12,11/48,7/48)$. Applying a fixed-start bound after conditioning on a large final family would miss the factor $m$.

## The finite calculation

The state $S$ is the multiset of tracked sizes in $\{3,4,5,6\}$ with at most five entries. There are 126 states including the empty one. Set $g=\sum S$. All these names share one actual complete menu of even size $c=g+z$, with $z$ untracked names. The two endpoints of the following rates suffice. Within the tracked names, give a double in group $i$ numerator $r_i(r_i-1)$ and a cross between $i,j$ numerator $2r_i r_j$. Divide by $c-1$. One tracked name in group $i$ meeting an untracked name has rate $2r_i z/(c-1)$. Each move updates the multiset as above. Write $Q_cF(S)$ for the sum of each such rate times $F(S')-F(S)$. Other family services preserve the multiset, though they grow the family. All rates and conditional inequalities concern actual groups at the current cut.

For a fixed minimum mass $m_*$ use a bounded nonnegative function $F$ with $F(\varnothing)=1$ and
$$
 Q_c F(S)\le \delta_S F(S),\qquad
 \delta_S=(b-4)\,\frac{\max(m_*,g)}{\max(m_*,g)+4}.
$$
This holds for all possible $c$ if checked at the least even $c\ge g$ and at infinity, by affinity in $1/(c-1)$. The generator applied to $mF(S)$ and discounted at rate $b$ gives
$$
 -(b-4)mF(S)+(m+4)Q_cF(S)\le0
$$
for every actual $m\ge m_*$. Stop this nonnegative process at extinction, truncating first at a finite time and population. The family birth rates $16+4j$ give no explosion in finite clock time. Increasing the truncations bounds $\mathbb E[e^{-b\tau}m_\tau\mathbf 1_{\tau<\infty}]$ by $mF(S)$. Together with the preceding rank estimate, $D_bmF(S)$ prices the future target count.

The [arithmetic certificate](sixteen.py) starts $F$ at one, repeatedly replacing each nonempty value by the maximum of $\sum\lambda F(S')/(\delta_S+\sum\lambda)$ at the two endpoint menus. It uses 64 iterations, rounding each value upwards in units of $10^{-12}$. The rounded operator is monotone, preserves the upper bound one and therefore produces a decreasing sequence. Each iterate is already a supersolution of the exact inequality, irrespective of convergence speed.

The final row below averages eight more initial services. Set $m=16+4j$, with $j$ increasing from 0 to 8. At the last cut use $D_bmF(S)$ with $m_*=48$, retaining $D_bm-E_b$ if the collection is empty. Average backwards. With independent rate $b$, a service of the family has chance $m/(m+b)$. Given service, use the three rates above divided by $m$, with the remaining probability assigned to the unchanged multiset. The expression after multiplying by $c-1$ is affine in $z$, so the smallest allowed $z$ and $m-g$ suffice. At $j=0,1$ the entire family is a single menu: through one payment all initial charged suppliers retain at least three names and the rank permits no split. Hence use only $z=m-g$ at those two cuts. At a prior empty collection use $D_bm-E_b$ immediately.

| Tracked groups and early services | Rate 8 | Rate 12 | Physical sister twelve |
|---|---:|---:|---:|
| Four and zero | 0.213814 | 0.065013 | 0.132650 |
| Five and zero | 0.192127 | 0.057812 | 0.118864 |
| Five and eight | **0.106369** | **0.026688** | **0.062907** |

For the last column the actual sister twelve consists of $s,B_5,W_6$ at one total. The switched sixteen requires $\beta\ne s$ at every retained exterior completion. Spending $s$ would require both of its values at fixed $\beta$. Thus either such a draw or first use of $W$ ends this additional section forever. The first service has rate twelve and avoids $s,W$ only on ten of 66 pairs. Subsequently $s$ and $W$ stay together while untouched, since $s$ is free apart from the total and $W$ realizes either parity. In their even menu $c\ge8$ the seven protected names have touch rate $14-42/(c-1)\ge8$. Consequently survival in this external family is bounded by
$$
e^{-12t}+12(10/66)\int_0^t e^{-12s}e^{-8(t-s)}\,ds
 = (5/11)e^{-8t}+(6/11)e^{-12t}.
$$
The actual sixteen evolves independently of these exterior services. Count its own local, monotone upper observable, all physical losses after the tracked collection has emptied. It covers any restorations still supported by the full omission. This justifies mixing the two bounds even though the actual omission must retain every outside birth.

## Separate fresh-six control

At a fresh mixed-even six, the unit rank charge is at most $v_6=1/7$ for that supplier and for each later one at issue. A disjoint rate-eight deadline gives at most $6/(8-4)$ later issues in expectation. Thus $5/14$ prices every physical loss birth there. It also covers a nomination at a stopping time where the established exterior effective deadline has rate at least eight independently of this family's actual local evolution.

An exact early average improves this. From the six the first two local draws preserve a single complete menu by the [three-draw classification](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws). After this, as long as every supplier retains at least three names, rank still gives one part. At a cut known to be complete, survive the outside race with probability $m/(m+8)$ and draw its pair uniformly. Decrement both input counts and add a six. At the first potential division from local draw three onward, or after the chosen depth, use $\sum_i v_{r_i}+(m/4)v_6$. It includes all prior divisions. Depth three gives $330653/1135134<0.291290$. Depth six gives **$3184058743/11481880410<0.277312$**. Unlike the sixteen estimate, this control does not need a necessary switched-total test.

The full certificate, including the fresh-six control, took 0.07 seconds and under 12 MiB with a 256 MiB cap. These prices enter the [count of all direct loss payments from the advanced loss](../accounting/raw.md). No sampled occurrence or chosen future successor enters these bounds.
