# A return can use names issued after the private separation

At the private separation of each wholly inside daughter of size \(k\), mark its \(k\) then available names. Count **every** later payment in this daughter's family with the full fourteen-name prepayment relation and paid pair of 35, requiring only that at least \(g\) of the fourteen inputs still have that mark. The six issued by any payment bears none of these marks. Count separate daughters at their own separations. Marks describe an observation; the draw always runs on its actual whole state.

For \(g=2\), any twelve of the names can thus have been supplied after separation. With the [recursive funding](suppliers.md#returning-to-the-complete-type-at-birth-35) at sizes at least 42, the mean number of these 35 returns is below \(49/50\) from one 35, even allowing initial payers from **any two** of the sixteen. For \(g=1\), allowing thirteen later names and both initial payers from the same original group gives a bound below \(97/100\). These statements count every competing return, including payments after lengthy replacements for which a literal causal comparison might fail. One can enforce the causal criterion after this upper count. None of these figures bounds the number of all causal losses of different types.

## The next compulsory service has a known price

At a prospective whole fourteen of the specified type, write \(T,A,B\) for the distinguished two and the two sixes. Given its service, the pair is uniform among 91 choices. The exact menu after each choice is known from the [entrance calculation](../../FIRST-DEPARTURE-20261213-001/restart/earliest.md#the-first-three-local-draws). Write \(n=t+a+b\) for the total marked in the three groups. If the two payers have mark indicators \(x,y\), the possibilities are as follows.

| Paid slots | Count | Where the marks can still occur in a qualifying fourteen |
|---|---:|---|
| One from each of \(A,B\) | 36 | One success now. The remaining sixteen holds \(n-t-x-y\) marks. Any in the opposed pair \(T\) disappear at its next service before another fourteen is possible. |
| One from \(T\) and one from either six | 24 | The untouched six separates as a whole mixed even six with \(u\) marks. The other twelve holds \(n-u-x-y\). |
| Two in the same group | 31 | The whole eighteen holds \(n-x-y\). |

There is no fourteen yet in any of these daughters. Charge the **first local service** of each nontrivial daughter before allowing a new prospect there. In the six, twelve and sixteen charge the second service too. An independent even six first leaves one whole ten. The twelve consists of a free singleton and mixed groups of five and six at a single total. Indeed in the old \(T,A,B\) table, paying one from \(T\) and one from \(A\) toggles the old \(A\) parity through both reverse fillings, forcing \(B\) even. Both values of the \(A\) payer work exactly when the unspent five mix. The remaining \(T\) singleton is unrestricted except for the total. Similarly the sixteen consists of mixed groups of five, five and six at one total. At either size, the first service always leaves one entire part of size four larger. For a cross between different mixed groups, mixing on both remainders and the issue suffices at the new total; for a cross with the singleton use the same test on the one remainder. For a double inside a group, keep its remainder mixed, which suffices for both old completions. Every group remainder in any of these tests has size at least three. Any chosen pair can flip together at the total in this all-mixed subtable. Within a group swap opposite letters and fit the total elsewhere. Between groups keep the other letters in each participating group mixed, fit their two paying letters to the required total and flip both. A surviving singleton may be either letter at the total. These witnesses give the whole menu after this service, regardless of its pair. For an incoming part of size \(c\) with \(m\) marks the chance to spend exactly \(i\) marks at its first service is

\[
 H(c,m,i)=\frac{\binom mi\binom{c-m}{2-i}}{\binom c2}.
\]

For \(c=6,12,16\) apply \(H(c,m,i)\) then \(H(c+4,m-i,j)\). Other family work is free to proceed during these waits. The first service occurs almost surely by the first-name draw, and each choice inside a part at service is exactly uniform. After these compulsory services grant any division and timing of new prospects compatible with the *remaining count* in that daughter. This concession may overestimate the return.

## A finite rational upper certificate

For \(n\le14\), seek \(K_n\) bounding all prospective visits descended from any allocation of \(n\) marks, as long as each new service counted has the exact prepayment table above and its pair is one of the 36 marked choices. An arbitrary service before those prospects can destroy marks or divide them between independent daughters. Set \(K_n=0\) for \(n<g\). For a fixed \(t,a,b\) with sum \(n\), let \(w_m(t,a,b)\) be the expected number of residual sets of \(m\) marks after the compulsory services, summed over the 91 present choices. The table and \(H\) above specify this by finite sums. Include even residual sets with zero marks, whose charge is zero. For every \(n\ge g\), set \(K_n\) to the largest of

\[
 K_{n-1},\quad
 \max_{1\le j<n}(K_j+K_{n-j}),\quad
 \max_{t+a+b=n}
 \frac{36+\sum_{m<n}w_m(t,a,b)K_m}{91-w_n(t,a,b)} .
\]

Omit an empty maximum. In the last maximum \(0\le t\le2,\ 0\le a,b\le6\). All denominators are positive. For example, for any nonempty marked set at this fourteen at least one present draw consumes a marked name; no outcome creates two nonempty sets of size \(n\). Each summand in the numerator is priced at a smaller count, including when the same present service produced two charged daughters. The first two entries make \(K_n\) increasing and superadditive over its domain. At a candidate the resulting inequality is \(91K_n\ge36+\sum w_mK_m\). It holds for every placement.

To verify that this prices the whole future, first bound the depth of successive prospective whole-fourteen services along each descent. Before the first such services the disjoint prospective parts use disjoint sets of marks. They can be discovered as they occur, stopping that descent at its first qualifying table's service and leaving siblings free. Monotonicity and superadditivity bound their aggregate potential on every prefix; at each registered service apply the displayed inequality and the compulsory services in its daughters. Induction over the prospect depth, then increasing that depth, prices all visits. Equivalently this is the expected accumulated unit rewards from the 36 marked outcomes plus the \(K\)'s on the remaining sets. Restricting to genuinely reached or fresh payments only reduces their number.

For an actual prospect with \(n\) marks we know the fourteen is serviced before there is any division. Its sharper price is \(Q_n=\max_{t+a+b=n}(36+\sum_m w_mK_m)/91\). For one initial released part of size \(k\), all its names are marked. If \(k=14\) and it already has the required table, give that first prospect \(Q_{14}\). In every other case before any prospect two initial marks have to pay together at the first service. The disjoint *first* prospects therefore contain in total at most \(k-2\) initial marks. A first prospect with \(n\) marks costs at most \(Q_n\). This gives a uniform price \(b_g(k-1)\), where

\[
 b_g=\max\left\{Q_{14}/13,\ \max_{g\le n\le14} Q_n/n\right\}.
\]

The [private accounting](../../NEXT-THREE-20261215-001/costs/private.md#account-for-every-separation) grants at most five in expected total \(k-1\) from any one new issue, even for mixed work releasing several daughters. The resulting price per funded issue is \(5b_g\). The [finite calculation](roster.py) evaluates the certificate with rational arithmetic. Run that file with Python 3 from any working directory.

| Required separation names \(g\) | Upper price per issue \(5b_g\), rounded up | All initial pairs and recursive funding at 42 | Initial pairs within groups and recursive funding at 42 |
|---:|---:|---:|---:|
| 1 | 5.888 | 3.312 | 0.966 |
| 2 | 1.732 | 0.974 | 0.285 |
| 3 | 0.942 | 0.530 | 0.155 |
| 4 | 0.641 | 0.361 | 0.106 |
| 5 | 0.460 | 0.259 | 0.076 |
| 7 | 0.317 | 0.178 | 0.052 |
| 13 or 14 | \(180/1183\) | 0.086 | 0.025 |

For general \(M\ge10\), multiply \(5b_g\) by \(120d_M/(2M-18)\) or \(35d_M/(2M-18)\), respectively, with the entry price in the [funding proof](suppliers.md#returning-to-the-complete-type-at-birth-35). In particular \(5b_1=32400/5503\) and \(5b_2=11991375/6923857\). Even allowing one replacement at the terminal fourteen costs exactly the same *upper price* as requiring all fourteen separation names. Thus the previous all-size, original-groups-only price \(12780/13013\) applies for \(g=13\) as well, without recursive funding in that all-size statement. At \(g=1\) the all-initial-pair price at 42 still exceeds one. It grants arbitrary later reassembly inside a daughter after the compulsory services; an actual history still has to form the specified fourteen. At zero retained names the unfiltered physical count can actually [be infinite](no_roster.md).

The smallest even funding cutoffs at which this particular certificate is below one are 74 and 42 for \(g=1\) (all initial pairs and same-group initial pairs respectively), 42 and 26 for \(g=2\), and 18 and 12 for \(g=13\) or 14. These cutoffs belong to the bound. For example, the \(g=1\) allowance at funding size 74 is \(<0.940\) even for all initial pairs. Its lower counterpart at zero separation names can be reached at any larger finite funding cutoff as well. Keep the original three reserved and extend the [preparation at 44](no_roster.md#the-same-obstruction-with-the-funding-price-paid-at-size-44) by crossing two ordinary sixes. Use one of the resulting fives against the newest six. At each repetition that six leaves a new five and the payment issues another six, so the same two roles are available.

There is a short arithmetic check on \(g=1\). Follow one specified marked slot through each qualifying prepayment table. For a name in a six, the total weight of such a name surviving the compulsory services is at most
\[
 26(8/9)+30(63/80)+10(35/48)+12(8/15)=10877/180
\]
in units of the 91 draws. The terms are respectively a same-group double, a cross of the two sixes, a cross of the pair with this six and a cross of the pair with the opposite six. For a name in \(T\) this weight is \(30(8/9)+12(35/48)=425/12\). Thus \(6480/5503=36/(91-10877/180)\) buys all qualifying marked-type returns still containing any **one specified** name. Add baselines for distinct names to upper bound their union. If a whole marked fourteen is already the first prospect, apply its compulsory first service before summing the remaining charges. Relative to \(6480/5503\) its price is at most \(148777/16380<13\). This recovers the stated \(5b_1\) without enumeration.
