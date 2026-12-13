# Calibrating one outgoing branch at a changing restriction

**Standard statement.** Suppose the outward parts in the [changing-site comparison](../changing/proof.md) are actual branches in each physical tree under comparison. All but one have already been calibrated; the remaining direction is toward the parent. The measured comparison and those free counts determine the site's outgoing free odds, a retained probe's conditional flip share, and the full posterior marginal of the outgoing mode. This also holds at the genuine tie with an adjacent parity site, including when the unknown direction is one of that parity site's other branches.

**Nearest known result.** The [local changing-site formulas](../changing/proof.md#the-direct-names-and-the-first-comparison) recover $H$ and $D$, and the [tie comparison](../changing/proof.md#recovering-the-two-arms-including-the-exact-tie) gives every branch of the contracted pair. We use the [parity bias calculation](../alternating/proof.md#the-tree-measured-by-simultaneous-flips) to transport the calibration across the tied site. The following probabilities refer to the complete finite history with uniform weight on missing words. Free counts of a branch, in contrast, take its entrance unrestricted.

## One changing site

In the site's own incidence coordinates, write $z_s$ for the probability of zero arriving freely at place $s$. A changing place is fair. At any viable invariant place $1/2\le z_s<1$, so its unsigned free odds determine $z_s$ by putting the larger count at zero. A direct connection of restrictive sites reverses their bits. Let $e$ be the remaining parent direction. From two direct names,

$$H=h_{xy},\qquad D=\frac{1-H}{2-H}=4\prod_s z_s.$$

Thus all other $z_s$ determine $z_e$ even before the unknown branch has been reconstructed. Retain any direct name $x$ distinct from the output. When writing $\lambda$ we condition on the smaller free mode of the branch *sent* to the parent. Its two free counts scale together; their ratio and the indicated flip fraction do not depend on that scale.

* **Invariant $e$.** Write $z=z_e$. For the branch sent from $C$, original one is the larger mode, with free odds $A=(1-D/z)^{-1}$. Indeed the other branches have balanced parity, and the two excluded rows both have $e=0$. Any accepted filling at $e=0$ stays accepted when $e$ and $x$ are flipped together: parity holds, and both exclusions require $e=0$. Thus $\lambda=1$. Gluing back the unknown branch gives the posterior probability of the larger mode
  $$\pi=\frac{(1-z)A}{z+(1-z)A}=\frac{1-z}{1-D}.$$
  This is a posterior; it can be below one half even though $A>1$.
* **Changing $e$.** The sent branch is fair by complementing every child branch and the direct names. The opposite branch is fair as well, so $\pi=1/2$ in either orientation. When $x$ and $e$ are flipped the two marked places are changing, exactly as for two direct names in the comparison defining $H$. Equivalently, under independent fair $e$ the mass allowing both rows is $(1-2D)/2$ and the accepted mass is $(1-D)/2$. The successful flip pairs the two equally large mode classes, giving $\lambda=H$ in each. Any fixed reversal of the fair outgoing mode leaves these numerical statements unchanged.

When the calibrated children are available as actual two-mode lists, the two free output lists are also obtained by imposing the site's equation and exclusions on them in their incidence coordinates. The numerical calibration alone does not label a hidden fair branch's two word lists.

## One unknown direction at a tied pair

Let $w<z$ be the zero probabilities of the two invariant branches at the four-direct-name $C$, both known from $D$ and the measured cross ratio. Define

$$a=\frac w{1-w},\qquad c=\frac z{1-z}=1+\frac{7a}{4},\qquad S=(1-D/z)^{-1}=\frac4{4-w}.$$

The arm of odds $a$ attaches to $C$. The arm of odds $c$ begins at the tied $P$, and each of that $P$'s other incoming arms has odds $b_j>c>a$. Consequently if a calibrated direction has odds $a$, it is the unique small arm. Otherwise the unknown direction is the small arm. Equal $b_j$ cause no ambiguity. This uses only their magnitudes, even if the subtree supplying a known $b_j$ has its own exact tie. If the small arm is unknown, combine the known $P$ arms to form the large arm and apply the invariant-output case just proved with $z_e=w$.

Suppose instead the unknown direction is one of the $P$ arms, denoted $*$. At $P$ the bit received from $C$ favors one with odds $S$. Each remaining $P$ arm also favors one at its input. There are no fair inputs: the message from all these other arms toward $C$ has strict odds $c$. In these coordinates $P$ requires an odd number of zeros, so its output zero corresponds to an even number of input zeros. Write $s(b)=(b-1)/(b+1)$. Parity under independent incoming fills gives

$$ s(c)=\prod_j s(b_j),\qquad
 s(b_*)=\frac{s(c)}{\prod_{j\ne *}s(b_j)}. $$

The denominator is positive. At least two $P$ arms contribute to the first product, and every $s(b_j)$ lies strictly between zero and one. Hence $s(c)<s(b_*)<1$, which uniquely determines the free odds of the incoming unknown arm. For the outgoing branch formed using $C$ and all $P$ arms except $*$ put

$$ B=s(S)\prod_{j\ne *}s(b_j),\qquad A=(1+B)/(1-B). $$

It sends zero as its larger mode with odds $A$; an input from the unknown side favors **one** with odds $b_*$. Therefore its full posterior larger-mode marginal is $\pi=A/(A+b_*)$.

Retain $x$ at the original $C$. It flips together with the $C$–$P$ attachment on free fraction $2/(1+S)$, with a balanced attachment conditional on success. The other $P$ inputs are free and independent, and the output determined by parity is therefore balanced on this success. Before conditioning on success its smaller mode, one, has probability $(1-B)/2$. Its conditional flip share from that mode is

$$ \lambda=\frac{2}{(1+S)(1-B)}=\frac{1+A}{1+S}. $$

Here $A<S$, since at least one other known $P$ arm multiplies $s(S)$ by a factor strictly below one. This checks in particular that the displayed share is a valid conditional probability.

For the [physical tie with incoming odds $4,15,17$](../changing/proof.md#a-physical-tie-at-a-changing-site), $c=8$, $S=5/4$. Leaving the odds-$17$ direction unknown, $s(c)/s(15)=8/9$ recovers $17$. The outgoing odds, conditional share and marginal are $79/65$, $64/65$ and $79/1184$. Leaving the small odds-$4$ direction unknown instead gives $9/7$, $1$ and $9/37$. These alternatives illustrate why the bias and the marginal must be sent in the coordinate of the specified outgoing direction.

The argument supplies an induction step once the stated branches in each candidate are actual and all but the parent direction have been calibrated. It does not by itself show that every proposed earlier semantic contraction leaves an actual site tree on the remaining modes.
