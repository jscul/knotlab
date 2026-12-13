# Finding the knots with four or more changing places

*Earlier step.* The [general reconstruction](../general/proof.md) uses these intermediate calculations and addresses the remaining physical cases. Limits below refer to this step alone.

**Standard statement.** In every finite legal history of the eight-place rule, the two named measurements identify every surviving restrictive knot with at least four changing places in the normalized description. They give all its individual directly available places, all its odd branches and the number of its invariant branches. They also give the individual invariant branches except for the following precisely located ambiguity of this procedure. A knot with four directly available names and two invariant branches can tie with the ordinary parity equation at the start of its larger-odds branch. In that case the procedure gives the individual outward branches of the two sites taken together. Their free odds, if independently recovered, determine the division. A physical construction attains the tie.

**Nearest known result.** The [two-flip calculation](../../TWO-COUNTS-20261212-001/transfer/proof.md) recovers the simultaneous-flip probabilities $h_{ij}$ from $d,u$ and locates pairs representing restrictive knots. The [four-changing-place calculation](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#finding-all-four-weight-two-branches) gives all four branches when there are exactly four places in total. We use the same [normalized equations](../../TWO-COUNTS-20261212-001/reduced/normal.md), including the replacement at two changing places. No part, physical name grouping or exterior setting is supplied.

## The direct names and the first comparison

Work in one component, read by $d<1/2$, with uniform weight on its missing words. In its description a restrictive site $C$ has even parity and excludes zero and the row with ones at all changing places. These rows coincide at an all-invariant site. The other sites are ordinary parity equations $P$ and tables $Q$ requiring exactly one zero. Along a direct connection of restrictive sites use opposite attachment bits. The free filling of a branch is counted with its attachment unspecified. Each assignment of available names determines that attachment uniquely.

Call a $C$ with $c\ge4$ changing places counted. Its direct names form one class of interchangeable single names. Their pairs are exactly the pairs with $d_{xy}=0$, $r_{xy}=1-2u_{xy}<0$ and $h_{xy}<1$. Indeed the [representative calculation](../../TWO-COUNTS-20261212-001/transfer/proof.md#recognizing-the-counted-knots) proves that such a path has one counted knot, with every intervening transmission deterministic. After normalization those transmissions have no side branches. A plain equation with viable side places permits both parities there. A surviving restrictive site either carries invariant bits only or has strictly imperfect transmission on any two changing places. A binary relay transmits an opposite at each of the physical equation and knot relays, which occur in pairs between a counted knot and a single name. Thus the representatives have the same orientation as direct letters. The converse follows from the displayed probabilities below, also for a counted knot having only two directly available letters. Uniformly flipping the two letters has $h=1$ on a path with no counted knot. The prior calculation of $h$ includes the isolated-pair case.

An odd internal incidence uses at least three original places and an even one uses at least two. Every counted knot therefore has at least two directly available letters. In what follows “direct” includes a single letter reached only by the suppressed relays. If there are $r$ such letters, $j$ other changing incidences and $l$ invariant ones, then $r+3j+2l\le8$ and $c=r+j$ is even. A replaced direct incidence costs at least as much as the single letter counted here. Hence $r=2$ gives $(j,l)=(2,0)$, $r=3$ gives $(1,0)$ or $(1,1)$, $r=4$ gives $(0,l)$ with $l\le2$, $r=5$ gives $(1,0)$, $r=6$ gives $(0,l)$ with $l\le1$, and $r=8$ gives $(0,0)$. A case with no outside letter is immediate.

Choose $x,y$ from the direct class. In the free branches let $z_s$ be the probability of zero on incidence $s$ at $C$. It is $1/2$ on a changing incidence and belongs to $[1/2,1)$ on a viable invariant one by the [directional count](../../TWO-COUNTS-20261212-001/transfer/proof.md#the-isolated-pair-at-r-13). Put

$$ D=4\prod_s z_s=2^{2-c}\prod_{s\ {\rm invariant}}z_s,\qquad
H=h_{xy}=\frac{1-2D}{1-D},\qquad D=\frac{1-H}{2-H}. $$

The mass of the allowed local table under free branch sampling is $(1-D)/2$: parity accepts half and each excluded row has mass $\prod_s z_s$. For a name $k$ in branch $a$ let $w_k$ be its free probability of flipping together with its attachment. Such a flip balances its attachment on its success event. For names in different branches $a,b$, write $A=1/(2z_a),B=1/(2z_b)$. Successful flips must keep parity and avoid both restrictions on the other places. Those restrictions are distinct because at least two changing places remain there. This gives

$$h_{xk}=w_k\frac{1-2DA}{1-D},\qquad
h_{kl}=w_kw_l\frac{1-2DAB}{1-D}.$$

On the outside names form the measured numbers

$$ R_{kl}=\frac{Hh_{kl}}{h_{xk}h_{xl}}. $$

Between actual different branches,

$$ R_{kl}=\frac{(1-2D)(1-2DAB)}{(1-2DA)(1-2DB)}\le1. \tag{1} $$

The numerator minus denominator is $-2D(1-A)(1-B)$. All denominators in this proof are positive.

## Recovering each changing branch

Join two outside names if $R_{kl}>1$. Its odd-sized connected parts are precisely the changing branches. The parity of the number of available names in a branch is its attachment's change under complementation, since this bit is their parity up to a constant.

First consider a changing branch. It has the free law even after the exterior is attached, because that exterior also has balanced counts at the changing bit. Its first branching site is a plain equation or another counted knot. For probe names in different children, $h_{kl}/(w_kw_l)=1$ at the plain equation and $\ge1$ at the counted knot by [the free changing-entrance formula (2)](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#finding-all-four-weight-two-branches). Since $h_{xk}=Hw_k$, every two different children join across all their names. Together with (1) this proves that this whole branch is one connected part.

It remains to exclude odd-sized parts inside an invariant branch. Walk away from its entrance along invariant incidences. At each visited site the number of its changing children is even. We show that, whenever present, their union is connected. This gives a partition into connected sets of even size by continuing separately into every invariant child.

Replace two different changing children temporarily by fair bits $s,t$. Denote their within-site flip share by $H'$, and by $g$ the joint flip share of $x$ and $s$. The share for $x,t$ is also $g$ by interchangeability of the fair places. For actual leaves $k,l$ in these children let $\omega_k,\omega_l$ be their free leaf-and-attachment flip shares. Independent fills and balancing on success give $h_{xk}=g\omega_k$, $h_{xl}=g\omega_l$, $h_{kl}=H'\omega_k\omega_l$. Flipping $x$ changes whether $x=y$, interchanging two sets of which the smaller has probability $H/2$. Thus $g\le H$. At a plain site $H'=1$, giving $HH'/g^2>1$. At a counted site the same minority argument at $s,t$ gives $g\le H'$, since their correlation is $-(1-H')$. Here also $g<H$. To see strictness put ones precisely at $s$ and the incidence toward $x$ at this counted site. That row is allowed, and flipping the two places gives excluded zero. Carry its supported incoming value toward the original $C$. At $C$ either entering value is compatible with $x=y$: for entrance zero use ones just at $x,y$, and for entrance one put a one at one further place and zeros at $x,y$. All other branches fill independently. This supplies positive mass in the smaller class $x=y$ where the flip fails. Again $HH'/g^2>1$. The remaining site types have no changing children. This proves the assertion and already recovers every individual branch except possibly the two invariant ones at a four-direct-name knot.

## Four direct names with outside names

Here $p=4D$ is the product of the free zero probabilities of the invariant branches. We first prove a measurable distinction between **one** and **two** such branches.

Fix one actual branch of zero probability $z$. With the bit $e$ read at $C$, the counts from $C$ and the other branches at $e=1$ and $e=0$ have ratio

$$ S=(1-D/z)^{-1},\qquad 1<S\le4/3,\qquad M=z+(1-z)S=S(1-D). $$

Indeed parity has balanced completions on the four direct names, and only $e=0$ loses the two excluded rows. For a probe $k$ in this branch, $h_{xk}=w_k/M$ by the earlier calculation. Let $N$ be the first branching site of this branch. For probes in two different outward directions of $N$ we claim

$$R_{kl}\ge B_e=\frac{H}{2}(1+S)M=\frac{1-2D}{2}S(1+S). \tag{2}$$

Equality holds at a plain equation: free fills determine $e$ by parity. When the two child flips succeed, $e$ stays unchanged and is balanced, giving $h_{kl}/(w_kw_l)=(1+S)/(2M)$.

Here are the computations at every other possible $N$. At these restrictive neighbors the incoming bit $b=1-e$ has zero probability $\xi=S/(1+S)\le4/7$ from the $C$ side. Normalize the outgoing branch counts independently. Let $F$ be the probability that their row has a completion at $N$ when $b$ is free. Let $\psi(b,u)$ be the probability that the remaining places avoid the excluded restrictions when flipping $b$ and outgoing port $u$. Define $\psi^\xi(u,v)$ in the same way for two outgoing ports, now with $b$ drawn with zero probability $\xi$. At $Q$ the corresponding condition is that all other places be one. Conditional on two separate branch successes, their port bits are fair and half the settings fit parity. When $b$ is free it is instead determined by parity. Dividing the resulting two-flip count by the two free probe flip counts gives

$$ R_{kl}/B_e= F\psi^\xi(u,v)/[\psi(b,u)\psi(b,v)]. \tag{3} $$

In detail, if $\omega_k$ is the probe's flip share on the child at $u$, then $w_k=\omega_k\psi(b,u)/F$. Also $h_{kl}=\omega_k\omega_l\psi^\xi(u,v)(1+S)/(2FM)$.

* At $Q$, let $a$ be the sum of the outward zero-to-one odds. The single zero can sit at the entrance or in one of those arms. Thus $a=z/(1-z)\ge2$. Formula (3) gives $(1+a)/(1+S)>1$ by canceling the outward one probabilities.
* At a counted $C'$, put $d_0=4\prod_{\rm outward}z_j\le1/4$, $U=1/(2z_u)$ and $V=1/(2z_v)$. The $C'$-side one-to-zero odds at $b$ are $a=1/(1-d_0)$, so $z\le4/7$. The two restrictions are distinct on the unmarked places. Formula (3) gives
  $$\frac{(1-d_0/2)(1-2\xi d_0UV)}{(1-d_0U)(1-d_0V)}>1.$$
  Subtract the denominator and divide by $d_0$. The result is $U+V-1/2-[2\xi+(1-\xi)d_0]UV$. The bracket is at most $5/4$, and the resulting lower bound is positive at all four corners of $[1/2,1]^2$, hence everywhere there.
* At a four-place all-invariant $C'$, write $U,V,W$ for the zero probabilities on its outward places, the first two marked. The only exclusion is zero. Formula (3) gives
  $$\frac{(1-UVW)(1-\xi W)}{(1-UW)(1-VW)}\ge10/9.$$
  This increases with $U,V$. Set them to $1/2$ and $\xi$ to $4/7$. After clearing denominators the claim is $-1+73W/28-17W^2/14\ge0$, which follows by concavity and the endpoint values on $[1/2,1]$.

These cases exhaust first sites of invariant nonsingleton branches. For one actual arm $z=p$, $S=4/3$ and $B_e=L=7(2-p)/9$. Therefore joining all outside pairs with $R_{kl}\ge L$ connects all names through the different children of $N$. For two actual arms let their zero probabilities be $z,w$, $zw=p$. Every pair across them has, by (1), the same value

$$ K=\frac{7(2-p)}{16-4(z+w)+p}<L. \tag{4} $$

Indeed the denominator is $(4-z)(4-w)>9$. Such a pair never joins. **Connectivity at $L$ distinguishes the two cases in both directions**, including a balanced branch with zero probability $1/2$.

## Recovering the two arms, including the exact tie

In the two-arm case enumerate the nontrivial bipartitions of outside names having a single constant $R$ across them. One exists and its constant must be $K$: any two nontrivial bipartitions have a pair separated in both. Thus (4) recovers $z+w$, and $p$ already gives $zw$. Both probabilities are known as an unordered pair.

Now join outside names whenever $R_{kl}\ne K$. The two actual arms never join across. For the arm of probability $z$, $S=4/(4-w)$ and

$$ \frac{B_e}{K}=\frac{(8-w)(4-z)}{7(4-w)}. \tag{5} $$

At a plain $N$ there is equality with $K$ exactly at $z=(4+3w)/(8-w)>w$. At a $Q$ the true ratio $R/K=(4-z)/(7(1-z))>1$ since $z\ge2/3$. At a counted $N$, $z\le4/7$ whereas $(4+3w)/(8-w)\ge11/15$, so $R>K$. At a four-invariant $N$, (5) is at least $45/49$ on $1/2\le z,w<1$ and (3) contributes at least $10/9$, so $R/K\ge50/49$. Thus apart from the specified tie at a plain site, all names of each actual arm connect through its different child branches. If the probabilities coincide both arms are recovered.

Suppose that the tie occurs. Put $a=w/(1-w)$ and $c=z/(1-z)=1+7a/4$, with $z$ the larger. At the tied $P$ the message it sends has odds $c\ge11/4$. Each of its other incoming odds $b_j$ is strictly larger than $c$, and the odds sent back towards each such arm are strictly smaller than $S\le4/3$. Indeed the magnitude of the parity bias is the product of the other bias magnitudes $(b-1)/(b+1)$. All other arms have positive bias, so these arms are invariant. Their first sites must be $Q$ or four-invariant $C'$: a counted site on this side would send odds at most $4/3$, and adjacent plain equations have been merged.

Each individual branch $j$ at $P$ is connected in $R\ne K$. Take probes $k,l$ diverging at its first site and $i$ in any other outward arm of $P$. Since $R_{ik}=R_{il}=K$, we can read

$$ R_{kl}/K=\frac{h_{xi}h_{kl}}{h_{xk}h_{il}}. $$

At $Q$ this is $(1+b_j)/(1+a_j)>1$, where $a_j<S$ is the reverse odds, by the [four-probe identity](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#a-quartet-tie-on-an-actual-one-zero-table). At a four-invariant neighbor it is the right side of (3) with $\xi=a_j/(1+a_j)\le4/7$, hence $\ge10/9$. For this last application, at the intervening $P$ either marked outward probe flips the attachment to $C'$ and balances it on success. Flipping both leaves it fixed and balanced. The local four-probe quotient consequently cancels their free flip probabilities, just as in (3). The connected parts are therefore exactly the smaller arm of $C$ and the individual outward arms of this $P$.

This is an intrinsic contraction test. Two connected parts give both true arms. Three or more give the outward branches of exactly this tied pair of sites. The smaller arm exposes free odds $a$, while each arm on the $P$ side exposes odds $b_j>c>a$. Thus calibrating the magnitudes for all but at most one of these branches suffices to orient the division. Without that additional step this result does not designate the smaller branch among those parts. All comparisons and partitions made before calibration use only the two given named matrices.

## A physical tie at a changing site

Start at seed $Z$, make $U=(Z,Z)$, $W=(Z,U)$, $v=(Z,U)$, spending distinct available names each time. Apply the [five-birth odd filter](../../FIXED-PARENTS-20261212-001/criterion/proof.md#how-outside-writes-can-erase-the-difference) on $W$. This fixes its incidence to one and leaves the common block on $Z,U,v$ with even parity. Each of $Z,U$ has four loose names. Make a child on each of two disjoint doubles at $Z$, then at $U$. On the two children of $Z$ apply respectively $G_7,G_8$, and on those of $U$ apply $G_8,G_9$, using the [physical construction $G_m$](../../TWO-COUNTS-20261212-001/transfer/vanishing.md#a-quartet-tie-on-an-actual-one-zero-table) which sends knot-side odds $m$. The three invariant places at each of $Z,U$ require precisely one zero. Their messages to the common block have one-to-zero odds $15,17$. It sends zero odds $(1+15\cdot17)/(15+17)=8$ to $v$. At $v$ double two names, apply $G_4$ on that child, and leave the other four names of $v$ available. This last branch sends zero odds $4$ to $v$ after incidence reversal. All indicated messages are positive and the resulting table has a filling, certifying each preceding physical birth by pulling the filling back.

At $v$ the two probabilities are $8/9,4/5$; $H=29/37$, $L=406/405$, $K=29/32$. The three outward pieces are the odds-$4$ branch and those supplying $15,17$. Every comparison between different pieces gives $R=29/32$. In the actual description just the odds-$4$ branch attaches directly to $v$ among these three. This realizes the obstruction to the strict branch comparison. It leaves open whether the full named measurements always calibrate the remaining branch at such a tie, or whether two physical histories can agree on those measurements and differ in a requested permission.
