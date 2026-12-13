# Every component covered by mixed sixes, at any depth

*Earlier step.* The [general reconstruction](../general/proof.md) uses these intermediate calculations and addresses the remaining physical cases. Limits below refer to this step alone.

**Standard statement.** In one component, suppose the zero-exchange classes are all sixes, each with disagreement greater than half. This is a condition on the two measured tables alone. Then the two tables determine the **entire named missing list**, even against arbitrary physical competitors. This result allows unrestricted branching and any number of internal four-place restrictions with invariant places. It does not require measuring settings on three or more names.

**Nearest known result.** The [single odd group theorem](../../TWO-COUNTS-20261212-001/hidden/divisions.md#exactly-one-of-any-number-of-mixed-sixes-is-odd) identified one special distribution on sixes. The [graph calculation](graphs.md) goes further for zero or two odd groups. Here there is no such restriction on the distribution. We use the quantitative tests on [four invariant places](four.md) together with two simpler identities, and prove why the tests can be iterated.

## Starting the reconstruction

A component consisting just of one such class is already covered by the [permutation result](../../TWO-COUNTS-20261212-001/hidden/proof.md#every-component-with-one-transposition-class). Otherwise every class is a genuine mixed six with one even attachment. Indeed its internal $d=0$ and nonzero correlation have a third correlate. The [representative argument](../../TWO-COUNTS-20261212-001/transfer/proof.md#recognizing-the-counted-knots) puts all six on deterministic routes to the same counted knot. Such routes are single names after reduction. The six slots and one further incidence exhaust the eight places, so the incidence has multiplicity two. Its value is the parity of the mixed six. Every such terminal permits all mixed words of either admitted parity. This applies in every competing history with those measurements.

There are no other remaining knots with changing places in the [normal form](../../TWO-COUNTS-20261212-001/reduced/normal.md). Any one would need at least two directly available letters, and all the names are accounted for. Thus the remaining interior sites are parity equations $P$, sites $Q$ with exactly one zero, and invariant four-place sites $T$ allowing even words except 0000. Regard a $T$ in terms of its zero indicators: either none or exactly two are one. We need not know which tree of these sites was used. We prove that any one physical description can be read back by measurements, in the sense that its full named relation is forced even if a different description competes with it.

## Counts on an already identified part

For each part retain the interpretation of its two boundary modes 0 and 1. Every assignment has at most one mode and the two modes have opposite total parities. Conditional on a permitted mode, its list is independent of the rest. Write $m_0,m_1$ for its positive free counts. Use the mode with the larger count as 1, and put $a=m_1/m_0>1$. The probability of mode 1 in the entire uniform missing list is $\pi$. Pick any name in the part for which the number of mode-zero fillings permitting a flip to mode one is positive. Divide this number by $m_0$ and call the ratio $\lambda$. The reverse flip has the same unnormalized count.

For an initial mixed six these data are $a=16/15,\lambda=1$ and $u=(1-\pi)8/15+\pi/2$ inside the group. Thus all three numbers can be read or initialized. For two disjoint parts $i,j$ let
$$K_{ij}=h_{ij}/(2\lambda_i\lambda_j),$$
using their probe names and the [measured flip probabilities](../../TWO-COUNTS-20261212-001/transfer/proof.md). Freeze any exterior for purposes of proof. On the two modes only one parity can occur. Give the four rows $00,10,01,11$ weights $1,a,b,ab$ with $a=a_i,b=a_j$. Each pair of rows differing in both modes contributes **one** to the numerator of $K_{ij}$ at this scale. Single rows contribute nothing. All counts are summed with the same exterior weights before normalizing. No exterior is selected by the reader.

## Two identities with exact equality tests

For an ordinary parity equation, test
$$K_{ij}\le\frac{(1-\pi_i)+\pi_i/a}{1+b}.$$
At a fixed exterior the two rows of **either** parity together contribute precisely one to the right numerator, and each row has strictly positive cost. Equality is equivalent to every nonempty exterior admitting a complete parity class. It permits replacing the two modes by $z=1$ for equal letters and $z=0$ for opposite letters. The ratio and retained probe at $i$ become
$$a'=\frac{1+ab}{a+b}>1,\qquad \lambda'=\lambda_i\frac{1+b}{a+b}.$$
The probability of mode 1 at $i$ is $ab/(1+ab)$ in the equal class and $a/(a+b)$ in the opposite class. These differ since $b>1$, so $\pi_i$ determines the new marginal.

For a one-zero site test
$$2K_{ij}\le \pi_i/a+\pi_j/b.$$
At a given exterior the opposite pair contributes two on each side. The equal pair contributes two on the left and $a+b>2$ on the right. The only singleton of zero cost is $00$. Thus equality holds exactly when every supported exterior gives the opposite pair or the singleton $00$. The two modes use the zero indicators at $Q$ in this formula. Replace them by $z=1$ for one zero among these two branches, $z=0$ for neither. Now
$$a'=a+b,\qquad\lambda'=\lambda_i,\qquad\pi'=\pi_i+\pi_j.$$
All formulas follow by counting the free fillings and flips of the two new modes. This test detects the relation even when a chosen parity string on the rest is extremely unevenly weighted, since a strictly positive contribution cannot cancel.

For a four-place invariant site use [the equality test with three measured marginals](four.md#three-observable-marginals). It recognizes a complete even quartet or the three odd singletons at every supported exterior. The higher mode is the quartet. The ratio for incoming odds $a,b,c>1$ is
$$(1+ab+ac+bc)/(a+b+c)>1,$$
and the same calculation gives a positive new probe and the new marginal. All three tests certify the exact conditional lists, including the modes' parity, independent of how an outside history was written.

## Why repeated tests suffice

Root one possible physical description at a terminal. Seen at a $P$, heavy incoming modes are ones. Seen at a $Q$ or $T$, they are the indicators of zero. This is true for a six, using an opposite bit across two restrictive sites. It persists at later contractions:

* At $P$ the total number of zero entries is odd. Replacing any two entries by the equality bit preserves this condition. With the final two children combined, the bit delivered at the parent link in the old site's coordinates is the reverse of the equality bit. Thus it favors zero toward a restrictive neighbor.
* At $Q$ the zero indicators add to one. Combine any two children by their sum. The bit delivered by the site to its parent is one when one of its descendants provides the zero. It therefore favors one, reversed on a direct link to another restrictive site.
* At $T$ the bit on the parent link in the site's coordinates is one exactly for the even quartet of child indicators. It too favors one.

An ordinary binary link between two restrictive sites transmits opposites, including if there are just two terminal groups. Thus we can combine all but the root terminal recursively. Every contraction along this description is certified by one of the three equalities. Viable cuts mean both modes occur. For partial groupings of children at $P$ or $Q$, one may take the remaining parent port and the other children free to see both cases. The final two modes have only one total parity and each takes both values. The equal pair has sum of marginals $2ab/(1+ab)>1$. The opposite pair has sum one. This decides the final row set and therefore the whole original relation by reversing the contractions.

The reader can enumerate possible sequences of contractions and test the stated equalities, requiring positive interior marginals and both final modes. Every successful step is forced on *any* competing history with the same data. To see this, the initial branch descriptions are shared. If the current ones are shared, identical measurements and the already computed free and marginal counts give equality in both histories. The row arguments then force the same two new mode lists, and they come with identical computed data. This induction does not assume that a contraction represents a site of the competitor's tree. At least one sequence succeeds, by rooting a physical description. This proves uniqueness under the requested fixed correspondence. There is no need to choose a canonical order among successful sequences. For permission apply the three-name test to the recovered relation, or use the earlier local criterion on an enumerated compatible description.

## Actual depth is unbounded

Spend the four disjoint pairs of the seed. Its four new groups are mixed sixes with none or two of them odd. This is a single $T$ in zero indicators. At any terminal six spend its three disjoint pairs to replace it by three more. If the three new parities are $a,b,c$, the old parity is $1+a+b+c$ modulo two and $111$ is excluded. For an old odd group the children run through the even quartet, for an old even group through the three singletons. This is exactly another $T$ with the transmitted bit reversed. Both old parities still extend, and every child's parity can vary. Each resulting missing list is nonempty, hence each prefix is legal by the [two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything). A terminal group can instead be split by the [one-zero construction](graphs.md), leaving separate spectator names. Any finite depth of this hierarchy is possible by prescribed births. No measurement of its frequency or selection of any one of these histories is implicit.

The proof depends on the **strict** bias of the current modes, and on knowing a marginal at the first step. An arbitrary balanced attachment can hide its marginal from all internal pair counts. Then the last inequality for two equal-mode rows need not be strict, and recovering the new marginal can fail. The [alternating proof](../alternating/proof.md) handles many such cases by using the whole arrangement.
