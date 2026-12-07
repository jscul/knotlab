# What the directed costs and closing weights can establish

## Combining two readings at one shared distinction

Let two sets of measured names, \(A,B\), intersect in exactly one name \(x\). Use distances from the whole original rough lower. Each directed traversal of a held pair costs 1 if it advances one reader class modulo 3 and 2 if it reverses that orientation. Suppose that for every \(u\in A\setminus\{x\}\), \(v\in B\setminus\{x\}\),

\[
D(u,v)=D(u,x)+D(x,v),\qquad D(v,u)=D(v,x)+D(x,u).
\]

Then **any two separately realizable words agreeing at \(x\) extend jointly on that same lower**. This also applies when a parent reading is only partially free. In particular if both are individually free, the entire union is free. This conclusion is an original-word test. Paid parents, a legal higher closing and its sixteen separate signed returns are further requirements.

The rough prefix is connected and simply connected, and its written triples have three consistently ordered reader classes. Consequently each full allowed binary state lifts to an integer height with its given parity and reader class modulo 3. Take one lift for a full extension of each parent word. Agreement at \(x\) makes the two heights there equal modulo 6. Shift the second lift by this multiple of six so they agree exactly at \(x\). Their joined heights \(g\) already obey every same-parent bound. Across parents,

\[
g(v)-g(u)=[g(v)-g(x)]+[g(x)-g(u)]\le D(x,v)+D(u,x)=D(u,v).
\]

The other direction gives the other bound. The formula \(h(z)=\min_{s\in A\cup B}(g(s)+D(s,z))\) therefore realizes the merged heights on the whole lower. Its parity is the promised assignment. The underlying equivalence says a measured set is constrained exactly when some cyclic list of \(m\ge3\) different measured names has total directed cost at most \(3(m-2)\). Both arguments use the topology of the witnessed rough lower and the written knots. A distance rule imposed on an arbitrary binary relation would lack these hypotheses. [Height lemmas 1–2 and proposition 3](../../../proofs/WEAVE-HEIGHTS-20261118-001A/WEAVE-HEIGHTS-20261118-001A-P001_heights/proof.md) · [Verification of the rough-prefix hypotheses](../../ROUGH-WEAVE-20261206-001M/bond_certificate.md)

Distance equality says **some** cheapest route goes through \(x\). To require every cheapest route to visit \(x\), forbid visiting it while preserving all costs on surviving directed pairs, including a cost-two arc whose two cost-one steps used to pass through \(x\). The cheapest avoiding cost must then be larger. In an intact lower those two forward steps can simulate the cost-two arc using the third name of a holding knot. That simulation can disappear after forbidding a visit to the third name.

| Reachable control | Weak equality in both directions | Every cheapest route through the shared name | Joint allowed words |
|---|---|---|---:|
| Ten-knot fresh fan, left `(0,1,4)` and right `(0,8,11)` | Yes | Yes | 32/32 |
| Same lower and left, right `(0,7,10)` | Yes | No | 32/32 |
| Same lower, shared 1, private 0 and 3 | No | No | 8/8 |
| Seed only, shared 0, private 2 and 1 | Only 2 to 1 | No | 6/8 |
| Four-knot rough lower, an opposite demand on an unmeasured name | No | No | 12/16 |

Each side of each example is individually free. The fan contains the knots \((0,i,i+1)\) for \(i=1,\ldots,10\), grown by ten knots including the seed. In the second row, name 7 to 4 can use a cheapest route both through and around name 0. Complete binary enumeration, a separate SAT solver and the signed cyclic criterion agree on all five joint projections. The receipt gives a whole-state witness for every present word. [Controls and full assignments](small_controls.json) · [Independent fixture reader](small_controls.py)

## A path bound and a probability bound give different answers

Let \(L\) be the number of singly held pairs and \(C\le L\) the number of distinct eligible old closing knots. A positive finite \(\lambda\) gives each fresh knot weight 1 and each old knot total weight \(\lambda\). As the latter has two possible payers, sampling \(\lambda\) copies per payer would change the law. The conditional expected change is \((L-\lambda C)/(L+\lambda C)\). It depends on the current number of actual closes. [Birth invariant and two available sides](../../ROUGH-WEAVE-20261206-001/referee/retirement.md) · [Exact doubled law](../../ROUGH-JOINS-AND-CLOSINGS-20261206-001/referee/doubled_proof.md)

At each step the conditional fresh probability is at least \(p=1/(1+\lambda)\). Any block of \(k\) births has conditional probability at least \(p^k\) of being entirely fresh. The conditional probability that none of \(j\) successive disjoint blocks is entirely fresh is at most \((1-p^k)^j\). This remains true after any finite past. Thus for each \(k\) almost surely infinitely many all-fresh blocks of length \(k\) occur. Intersecting over the positive integers gives \(\limsup_n L_n=\infty\) almost surely at every fixed finite weight, both by birth and at first attainment of successive name counts. The argument permits tight marginal distributions, bounded sample medians and repeated returns to small values.

There **is** a legal infinite schedule with bounded \(L\). Grow `012,013,124,025`. The six singly held names in order are `0,3,1,4,2,5`. Their incidence counts alternate between three and one. Attach one fresh name to each of the six successive pairs, then close each of the six old names on its two new neighbours. Each old name gained two incident knots and has the required odd count. Before its closing the two new neighbours have precisely that common neighbour. They each meet only their original endpoints and their immediate new neighbours, and two adjacent names in a six-cycle have no common third new neighbour. At the end all six new singly held names have count three, and the construction repeats. Throughout all rounds \(6\le L\le12\). Every prescribed finite prefix has positive probability at every fixed \(0<\lambda<\infty\). The probability of the set of *all* eventually bounded schedules is zero by the block bound. The independent reader checks all permissions and incidences through four complete rounds. [Four physical repeats](small_controls.json)

## Interpreting the finite sweep

One tape gives one independent-stream observation per weight if sampling across seeds is the inferential population. The weights on a tape and all repeated ages, roots and radii belong to that tape. With sixteen independent streams, the fourth to thirteenth ordered slopes cover a population median pointwise with probability at least \(1-2(1+16+120+560)/2^{16}=0.978729\ldots\). For the 32 prespecified fine-grid median slopes the second to fifteenth order statistics give simultaneous coverage of at least \(1-32\cdot2(1+16)/2^{16}=0.983398\ldots\). This simultaneous statement applies to those 32 medians. A pointwise interval on a paired contrast selected for being the largest jump does not inherit this coverage. Coverage for a root stratum with eligible tapes concerns that eligibility-conditioned population. A separate maximally deep root is an explicitly favorable control. [Finite comparison design](../../ROUGH-CLOSING-WEIGHTS-20261206-001A/design.md)

The size-to-height slope measures maximum minimum-to-seed step distance in a finite roster. A dimension claim would additionally require interior rooted ball growth and control of increasing scales. A ball of radius strictly less than its root's distance to the current singly held cycle is actually unchanged by every later write. A future shortcut or a visit to any later-born name must first reach that cycle using the old graph. This fact makes each such ball an exact finite observable, including in the ultimate union. It does not extrapolate a slope between the tested radii. The finite grid can locate or dislodge a finite crossover bracket. Its tolerance bands and registered selection rule cannot alone prove a critical weight, a discontinuity, quadratic growth or fourth-power growth.
