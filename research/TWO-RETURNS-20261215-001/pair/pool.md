# How long can a change still affect the pair after all six have paid?

For one candidate spare \(x\), let \(D_t\) require all of the following in the actual sixteen family at time \(t\) since the fourteen-name loss \(J\).

* All of \(C\), the issued six, have paid.
* The extra name \(x\) spent on the replacement tape has not paid on the actual one.
* The work done in the sixteen still admits the odd alternative on redeeming the released pair. Include the work done **after** redemption in this test.

Then for each \(t\ge0\),
\[
 \Pr(D_t)\ \le\ 0.0781894318\,e^{-10t/3}.
\]
We can sum this over ten candidates when an upper price is enough. This is a bound at a **given time**, with unrestricted work on the sixteen. It does not bound the probability of ever arriving in such a condition by that same constant.

[Independent proof of the expiration rate](../checks/clock.md) · [Calculation](pool.py) · [Second calculation](../finite/pool.py)

## One fixed rival

Use the [full equations](../../RESTARTING-SIXES-20261214-001/pair/proof.md#the-return-from-the-opposite-pair). The two fives are \(A',B'\). Replace \(A_1,B_1\) by \(A_1,x\) with \(x\in A'\). If two other names of \(A\) pay instead, exchange one with the restored \(A_1\). This fixes all subsequent common inputs since both of the changed names must remain unused in the actual continuation. The resulting extra candidate suffices for our upper count. Exchange \(A,B\) for the other five. A change using either old member of the pair misses redemption. Another cross merely exchanges unused and restored positions within the two original sixes.

For the odd redemption, before reversing its history write \(L=B'\) and \(H=(A'\setminus\{x\})\cup C\). The effective old \(L\) parity must equal the restored \(B_1\), and \(H\) must be odd. Thus a payment using one descendant of each ends the comparison. It would require opposite values of the same old \(L\) sum at fixed \(B_1\). Similarly the spare cannot have paid. Both conditions remain necessary after redemption, since at the scored joint test the whole physical sequence must admit all reverse orientations with a **single** exterior. The families are physically separate on the actual tape. In particular viability tested against the sixteen alone is a necessary condition there.

Throughout viability there is a part containing \(x\), with \(b\ge1\) other names from \(L\) and \(h\ge2\) from \(H\). This uses the [mixed subtable and parity argument](../checks/clock.md), including the proof that the requisite sums have flippable representatives. The exclusion rate in this part alone is at least
\[
                   2+2hb/(h+b)\ge r=10/3 .
\]
It remains so after the third private payment on \(L\), when just one flexible \(L\) name is possible. The first three private menus have respectively \(b=5,9,13\). All the \(L\) names are then in the part, which has even size, so \(h\) is even.

## Removing a constant rate

At rank \(j\) of this sixteen family the whole family rate is \(N=16+4j\), independent of the payments. Retain each viable transition at its old rate, send the remaining rate to failure, but take away \(r\) units of failure. This gives a process of total rate \(N-r\) until failure. A path still viable to time \(t\) has its original density multiplied by \(e^{rt}\), including the last wait. One may continue the rank clock harmlessly after failure. Conditional on the rank, the new choices use the original rates divided by \(N-r\). The clocks are independent of these choices. They have no finite accumulation, by the linear total rate. Consequently a uniform bound in this calculation over all fixed ranks suffices. For ranks at least 64 one may grant success on reaching rank 64 alive even before all \(C\) have paid.

## The finite upper calculation

Stop earlier with credit one on the third \(L\) payment. Until then track the following in the stronger raw \(H\) predicate, with the two old groups of four and six required to mix and before imposing a total.

* Retain the issued group \(C\) while its remainder is a separate mixed group of at least three, and at most two other separate mixed groups. Start the latter list with the four. A double inside a group drops it from tracking. A single shortens it, dropping at two, and a cross with a different group or any other \(H\) name supplies one new independent mixed six. The reason is that the reverse orientations must permit both values of each old payer in its own predicate. The two predicates are separate. Any required fresh parity is then possible. If the strong test fails, the odd section has already failed. Retain the two largest other known groups, ignoring the rest.
* All retained slots can flip in the stronger raw table. They meet \(x\) in the actual one, so they are inside the \(h\) counted above. Once the \(C\) group drops, count its remaining original names until spent, even if detached. No new group can contain one of these remaining names under this accounting.
* In the program \(c>0\) gives the residual tracked \(C\) size. For \(c\le0\), \(m=-c\) is the number of remaining untracked \(C\) names. At each step allow every \(u\) of these in the part containing \(x\), writing \(d=m-u\) outside. If \(a\) is the total tracked size including tracked \(C\), let \(h\) range over the even interval from \(\max(2,a+u)\) to \(N-b-1-d\), rounding inward.

Compute the future upper credit one payment backwards. Each pair in the common part has rate \(2/(b+h)\). Eliminate \(x\) uses and \(L,H\) crosses. Count all \(L\) pairs. For each retained group count its doubles, crosses with every other retained group, and crosses with untracked members, including the \(u\) named above. Two untracked \(H\) payers may also use one or two of those \(u\). Remaining harmless work keeps the same summary. If actual work erases the odd section that can only reduce credit. The \(d\) detached names pay at rate two each. Allow both a two-name service rate zero and the largest possible upper allowance \(d\) (zero when \(d<2\)), with the remaining single-use rate twice the difference. These endpoints maximize an affine expression, even when different detached parts share no meetings.

With the unchanged-summary value as default, all contributions multiplied by \(b+h\) are affine in \(h\) for fixed \(u\). The rate of payments between two entirely untracked, unmarked members is already included in the default. Thus testing the two endpoints of the interval for \(h\) suffices. The reduced denominator is \(N-r\). Round upwards to units of \(10^{-10}\) at every step, capping at one as every genuine continuation has at most unit credit. Unattainable endpoint summaries in the relaxation do not restrict any actual transition. Backwards induction bounds every actual state represented by the summary, even if a different worst continuation is used at every step.

The largest credit at a rank below 64 was \(0.0723448793\), at rank 63. The surviving credit at 64 regardless of remaining \(C\) was \(0.0781894318\). A twelve-rank pilot took 0.06 seconds. The full [integer check](pool.py) took 2.55 seconds, 13,156 KiB peak resident under 512 MiB and 30 seconds. The [second count](../finite/pool.py) totals physical pair categories separately. Neither calculation uses a sampled horizon as a stopping assumption on the growth.
