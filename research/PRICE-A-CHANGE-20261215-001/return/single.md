# Spending all six before a fourth single

[Question](../plan/main.md) · [Earlier bound](../../SPEND-AND-RENEW-20261215-001/throughput/mixed.md#price-all-fourths-including-shared-ones) · [Fraction calculation](single.py) · [Different enumeration](../switch/price.py)

A nominated ordinary group has \(r\) surviving names after a loss. Its next uses must be singles until it has paid down to two. Initially it shares its part with the whole new six, and the two groups are required to mix separately and enter the other conditions only by their combined sum. We price the chance that all \(k=6\) new names have paid **strictly before** the last such single. Each of the two original fives after the crossing in the fourteen starts with \(r=5\). This test prices a necessary opportunity before asking what the new loss itself can do.

Count the physical rates at an arbitrary prior history. Until its next double or reduction to two, a group required to mix remains mixed after paying singly, and enters the rest only through the combined sum. Indeed the old paying name takes both values on reversing the payment, so the rest must mix. Each of two such groups with at least three names allows a flip at either initial parity, and the joint flip preserves their total. This keeps the groups together until one leaves this description. The remaining nominated names are always together up to the first double there, which fails the test.

Write \(u\) for the number of outstanding issue names in the nominated part, \(z=1/(s-1)\) for part size \(s\). The rates for two nominated, two issue, or one of each are
\[
             d=r(r-1)z,\qquad e=u(u-1)z+e',\qquad b=2ruz.
\]
Here \(0\le e'\le k-u\), zero if fewer than two issue names are outside, because those \(k-u\) names each pay at rate two. Before a double on the issue or its reduction to two require \(u=k\). After that allow every \(u\). For fixed \(u\) the quotient below is fractional linear separately in \(e'\) and \(z\). Allow both endpoints, with \(z\) from zero to the reciprocal of one less than the smallest even size at least \(r+u\).

The upper value is zero at \(r=2\), one at \(k=0,r\ge3\). Otherwise maximize
\[
 \frac{(2r-2d-b)V(k,r-1)+(2k-2e-b)V(k-1,r)+bV(k-1,r-1)+eV(k-2,r)}
 {2(r+k)-d-e-b}.
\]
Carry the common-part condition until a double on the issue or its reduction to two. An actual touch decreases \(r+k\) or fails. Costs for a simultaneous last issue use and last single therefore go to zero. The bound is valid after any unrelated payments before this touch, by applying the inequality service by service and assigning zero to histories never earning it. The rates here are the full rate-one first-name clocks, so no order or choice of an outside partner is imposed.

The exact maxima for \(k=6\), \(r=3,4,5\) are \(41/630,8/63,40/231\). Thus both fourth singles together cost at most \(80/231\), even if they have the same physical payment. This is an upper allowance. [Exact check](single.py) with Python fractions took 0.01 s and 11092 KiB under a five-second and 256 MiB cap. Only sizes through six enter.
