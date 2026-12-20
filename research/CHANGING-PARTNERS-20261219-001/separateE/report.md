# Two separate permissions in the four continuing histories

**Verdict.** The proposed per-name weight works under the common-first comparison. Once the four required stocks for the two separate readings have reached a sufficiently large fixed size, they can persist together with high conditional probability. On survival the four settings have four distinct rows of permitted meetings at every later cut, including after complete turnover. This statement concerns two current permissions. The positive drift here alone gives no infinite count of these two types of actual readings. [Registration](../answers.md)

## What is kept

Fix one of the two choices. Its two enabling histories are the actual history and the one changing only the other choice. In each follow an ordinary-group phase, with all retained names in one continuing part on that history. The two disabling histories have the founding six $X$ in a separate factor. Descendants of that factor and descendants of its complement cannot pay together.

In one stock retain names in ordinary groups on both enabling histories and in the $X$ family on both disabling histories. Use a second stock with the same enabling parts and complement ancestry on both disabling histories. Start from the stipulated stocks at the target size. At every draw discard every held name that occurs as the common first payer or any of the four partners, counting overlaps only once. A name that survives this removal keeps its own birth slot on every history under the registered displacement rule. Accept the six new slots from a held first payer when the draw is a cross on both enabling histories. Its partner can be untracked there. The fresh six is ordinary and remains in the corresponding continuing part. In each disabling history both payers must come from the first payer's family, so the six has the required ancestry there. A double in an enabling ordinary group discards all held names of that group, including those other than its two payers. A shortening to two releases the group and ends its contribution in that arm. [Ordinary groups](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Common-first correspondence](../../../proofs/CHANGING-PARTNERS-20261219-001D/CHANGING-PARTNERS-20261219-001D-P001_parts/proof.md)

## Simultaneous changes of group sizes

Let $s,t$ be the two physical group sizes of a held name. For $s\ge2$, put $P_s(x)=\Pr(\operatorname{Binom}(s-1,x)\ge2)$, so $P_2=0$. The registered weights have the integral representation

$$
w_{st}=\int_0^\infty 5 e^{-5u}P_s(e^{-2u})P_t(e^{-2u})\,du.
$$

For this calculation only, give each of the $s-1$ and $t-1$ other slots an independent exponential lifetime of rate two and test their two surviving counts at an independent time of rate five. At least two other slots in each group must remain at that test. Conditioning on the first event gives precisely

$$
5w_{st}+2(s-1)(w_{st}-w_{s-1,t})+2(t-1)(w_{st}-w_{s,t-1})=5.
$$

These auxiliary variables only evaluate a finite table. No independent losses in the physical histories are assumed. The weights increase in each index. Their mixed backward difference is nonnegative, since its integrand is the product of two nonnegative differences of $P$. In particular the loss when both sizes decrease by one is at most the sum of their two single losses at the old sizes. This includes either index falling to two. Exact recurrence arithmetic gives

$$
w_{33}=5/13,\qquad w_{66}=1221071/1448655,\qquad
6w_{66}-5=27717/482885>0 .
$$

Let $g$ count held names, $V=\sum w_{st}$, $N$ count all names, and $c_*$ be the smaller of the two designated continuing part sizes. Each of the five payer roles has marginal probability $1/N$ per name. For a second payer this follows by summing over its possible first payers in the same complete part. For an old held name the expected direct-removal loss is at most $5w_{st}/N$. In each enabling arm, a hit on another member of its group costs at most its single-size loss before doubles are charged. The two payer marginals give upper bounds $2(s-1)/N$ and $2(t-1)/N$ for these sibling hits. Simultaneous hits on both sides satisfy the mixed-difference inequality. Siblings removed from the *stock* merely by a different arm's displacement do not shorten this arm's physical group. Including direct loss as well can only overcharge an overlap. The displayed equation bounds the combined charge by $5/N$ per name.

Gross birth credit on a held first is $6w_{66}/N$ per name. Charge back the entire credit if either enabling arm doubles that first's group. Besides this, charge up to $w_{st}$ if *any* internal pair doubles either group of an old mark, whether either payer was held or the two groups correspond name for name. Each such group's double has ordered probability at most $30/[N(c_*-1)]$. The credit failure conditional on a specified first has probability at most $10/(c_*-1)$. Thus

$$
\mathbb E(\Delta V\mid\text{past})\ \ge\
\left(6w_{66}-5-O(1/c_*)\right)g/N .
$$

This charges every possible interaction in either enabling group without multiplying cross-history probabilities. The jump is bounded: two endpoints in each enabling arm can affect at most four groups of size at most six, there are only five directly removed positions, and at most six newly credited names. A nonzero jump requires hitting some held name or an enabling group containing one. Summing the marginal bounds gives conditional second moment $O(g/N)$. Also $c_*\ge g$, and $w_{33}g\le V\le w_{66}g$.

Apply the stopped drift argument from the one-change proof. Above a fixed large threshold $H$ the exponential of $-\theta V$ is a supermartingale for sufficiently small fixed $\theta>0$. Starting at $v>H$, the probability of a drop below $H$ is at most $\exp[-\theta(v-H)]$. A stock above this threshold sustains both tracking phases: an ordinary group has at most six of the retained names and supplies at least one unit of tracking weight. For growth the drift is at least $(r-O(1/c_*))V/N$ with $r=(6w_{66}-5)/w_{66}$. The stopped reciprocal estimate gives finite sum of $1/(NV)$ on no exit; the logarithmic errors and conditional variances are summable. Thus $g$ eventually exceeds a positive random multiple of $n^{r/4}$, with $r/4=83151/4884284$. This is a lower bound. Summing the finitely many failure bounds works for the two targets, their two reserves and any other previously certified stocks required on the same event. Initialization at one founding six is a separate question. [Stopped estimates](../../../proofs/CHANGING-PARTNERS-20261219-001D/CHANGING-PARTNERS-20261219-001D-P001_parts/proof.md#what-positive-drift-guarantees)

## What a current draw can distinguish

For each choice select one of its held target names and one of its held reserve names. The pair is in the same complete part on both enabling histories. On either disabling history it straddles two distinct ancestral factors. Its positive permission therefore equals that one choice on all four settings, regardless of which way the other choice went. The two pairs together distinguish every setting. The pairs can be selected at the observed cut before the next draw. Their identification uses the four histories, the registered birth-slot correspondence and the stock readout. The growth law is given none of those readings.

At any current cut with $a$ target and $b$ disjoint reserve names for one choice, its actual next-draw probability of any such reading is $2ab/[N(c_A-1)]$, where $c_A$ is the actual part size. A specific unordered pair has price $2/[N(c_A-1)]$. Under the common uniform partner ranking, that same pair is chosen on **both** enabling arms with probability $2/[N(|C_A\cup C_E|-1)]$, identifying the two parts on the registered common roster. For either choice of first endpoint the other must be ranked first in the union of its two legal partner sets. On the disabling arms other legal partners are drawn. Arbitrary correct-marginal common-first couplings need not give this joint price. These are pre-draw prices at a reached cut, without conditioning its next draw on future stock survival.

Every name in any finite roster of the four histories is eventually paid almost surely, by its divergent first-name probabilities while present. This holds successively at every finite turnover time. On simultaneous stock survival, the two readings continue to exist after every turnover and immediately after any actual combined use, since the rivals made successful draws there too. An infinite count of actual combined uses calls for its own estimate on the same survival event. This separate-weight lower bound by itself is too small to force infinitely many actual individual readings by summing the prices above. None of these counters establishes that the actual second payer transmitted both ancestries, that only one pair could make a further birth, or that an increasing number of old choices is individually recoverable on one such four-history comparison.
