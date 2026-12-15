# Keeping the size contributed by a large ordinary part

[Comparison](../plan/size.md). All draws select a uniformly eligible name then a uniform legal partner. Each available name is eligible, and its possible partners are all the other names in its part. No choice favors the part being read.

We use two proved estimates on this **same** drawing. Here is how their errors can be combined. For \(N_j=N_0+4j\) put
\[
   P_z(j)=\prod_{i<j}(1+z/N_i),\qquad P=P_\lambda,\quad Q=P_{2\lambda}.
\]
Here \(3<\lambda<4\) solves \(\lambda^4+30\lambda^3+272\lambda^2+288\lambda-5760=0\), \(\alpha=\lambda/4\), \(a_2=0,\ (\lambda+2s)a_s=s(1+2a_{s-1})\) for sizes three to six. Then \(a_6=1\). Uniformly in \(N_0\ge 8\), \(P_z(j)\) for either exponent is comparable with \((N_j/N_0)^{z/4}\) by summing logarithms. In particular \(Q\le P^2\), \(\sum 1/Q(j+1)=O(N_0)\), and \(\sum1/[N_jP(j+1)]=1/\lambda\) by telescoping.

* As in [the whole-system bound](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together), assign \(V=\sum a_s X_s+m/4\) in each current part. Use all fresh issues through singles until size two, with \(X_s\) such groups of size \(s\) and \(m\) other names. Remove remainders after a double from this tracking, and include both members of a separate two as other names. This is an estimate using the history. It need not be recovered by the reader. For a part of size \(c\), \(c/10\le V\le c/4\). On service in this part, the expected change of its contribution to the sum of squared weights is at most \(2\lambda V^2/c+C\) for an absolute constant \(C\). New separate pairs are included. The same calculation works for any valid initialization by the [simultaneous group rule](../../RANDOM-WIDTH-20261211-001/tracking/proof.md). For example the starting roster of a new family may all be assigned to the other names.
* In an initially ordinary collection keep the narrower tracking of [a surviving ordinary supply](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#drift-at-a-surviving-launch). Its groups share only mixing and a single total with an exterior predicate. Use every new receipt after a cross involving a tracked group, remove a group after its internal double, and follow the one part containing the ordinary collection. Its weight \(A\) uses just these tracked groups. Until its specified exit, \(\mathbb E_j\Delta A\ge(\lambda A-C')/N_j\) including every outside drawing. These tracked groups are also in the wider tracking, so \(A\le V\) in that one part. This inclusion continues at the step of stopping. The [ordinary size limit](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#numbers-of-physical-groups-of-each-size) gives \(c/A\to d>0\) almost surely on no exit. Indeed \(d=\sum s v_s\) with the positive limiting proportions normalized by \(\sum a_s v_s=1\). It is the same for every such launch.

## The centered bound

Take several initially ordinary parts with initial weights \(H_i\). Their later tracked parts are distinct, since separated parts never rejoin. For the moment take \(F=\sum V^2\) over the system. We can also include certain parts at a fixed provisional value until their first service as specified below, provided that service does not increase their provisional sum. Write
\[
      D_j=F_j/Q(j)-2\sum_i H_i A_{i,j}/P(j)+\sum_i H_i^2 .
\]
As \(Q\le P^2\), \(D_j\) is nonnegative and dominates the sum of squared errors \((A_{i,j}/P(j)-H_i)^2\) **plus** the sum of \((V/P(j))^2\) on all other ordinary or actually tracked parts. Stop at the first exit of any selected ordinary collection from the regime of its drift bound, retaining the state at exit. Each selected part receives probability \(c/N_j\) of acting. The two inequalities give
\[
        \mathbb E_j D_{j+1}\le D_j+C/Q(j+1)
                  +2C'\sum H_i/[N_j P(j+1)]
\]
up to that stop. Inactive provisional values have zero or negative expected change in the unnormalized sum and obey the same upper bound.

Add the remaining deterministic error sums at index \(j\), then stop the resulting nonnegative supermartingale. By stopping also at the first crossing above \(x^2\) up to a finite horizon, then taking increasing horizons,
\[
  \Pr\!\left(\sup_{j\ \text{through exit}}D_j\ge x^2\right)
        \ \le\ (D_0+C''(N_0+\textstyle\sum H_i))/x^2 .
\]
When \(H_i-x\) is large, the good event excludes every exit. Indeed \(A_i\ge P(H_i-x)\), whereas at exit the ordinary stock \(\sum(s-2)X_s\) has fallen below 32 and \(A_i\) is at most that stock. No independence between different observations at fixed global ranks has been assumed.

## When a new family is small

For later use take a whole family of \(v\) names at global rank \(n\) and let \(N_n=8+4n\), now counting from the seed. Its later fraction of all names is a martingale because its conditional chance of receiving the increment of four equals that fraction. For the squared sum in this family alone, at each global step the additive \(C\) in the drift of \(F\) is multiplied by its current fraction. Starting at \(n\), initialize with \(F\le v^2/16\). Stop the normalized sum on the first crossing of a threshold. The accumulated expected additive cost through this stop is no more than \(C(v/N_n)\sum_{j\ge0}1/Q(j+1)=O(v)\), using products restarted at \(N_n\). This follows also without optional stopping by multiplying each drift by the indicator of no prior crossing and bounding the positive error by its unrestricted conditional mean.

Consequently conditionally at the cut, for \(x>0\),
\[
 \Pr\left(\exists r\ge n,\ \exists\text{ descendant part at }r
       \text{ of size }>x(r+2)^\alpha\mid\mathcal F_n\right)
      \le C_0(v^2+v)/(x^2(n+2)^{2\alpha}).
\]
Indeed the size divided by ten bounds its weight from below, and \(Q(r-n)\) is at most a constant times \(((r+2)/(n+2))^{2\alpha}\). This estimate is simultaneous over all later services, including all later splits of this family. The argument pays for work in unrelated parts through their share of the global drawing.
