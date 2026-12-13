# Many separate consequences can each continue for a growing number of steps

Use the [prepared history and its notation](../challenge/proof.md). The result here concerns a **sequence of different finite preparations**. As the number $m=2^h$ of prepared terminal groups increases, conditional on the history through its specified loss $e$, the following event has probability tending to one under **either** unrestricted drawing. Use natural logarithms and take $m$ sufficiently large.

* One further loss $f$ on the followed part needs $e$.
* At least $\lfloor\sqrt m\rfloor$ different parts put aside at that $f$ each contain a loss $g$ needing $f$. Withholding $e$ alone leaves those same meetings refused.
* In **each** of these parts the loss $g$ is followed by
  $t=\lfloor\log m/(30\log\log m)\rfloor$ further losses $h_1,\ldots,h_t$ in its descendants. Each uses the effect of the preceding loss. For each specified watched meeting at the $h_i$, the immediately preceding loss is in fact the **only** earlier individual payment whose literal omission restores the meeting. All comparisons omitting earlier losses of these lines are defined. No exclusivity over payments in the preparation is claimed for the earlier tests at $f$ or $g$.

All witnessing payments are actual draws. The recipe below describes events to count. No draw is retried, no target is given preference and the uniform drawings do not consult the recipe. In particular there is no lower bound here on how often growth prepares the initial history.

## The common continuation at one target

After its $g$, a regular target has an opposite pair and a part with two mixed fives $A,B$ and the untouched fresh six of $g$, at one total. Issue new sixes $X,Y,Z$ successively by crossing

1. one of $A$ with one of $B$,
2. another of $A$ with one of $X$,
3. another of $A$ with one of $Y$.

Choose slots in fixed order within these roles. The third payment is $h_1$. The surviving pair of $A$ is now opposite. Watch either member against any of the four survivors of $B$. All eight meetings were possible immediately before and are now lost. Leave $Z$ untouched. For the next round take the five survivors of $Y$ as the new $A$ and the five survivors of $X$ as the new $B$. All other surviving mixed groups still supply spare letters for the total. The same three payments and tests can repeat. The first two are preparations which lose no old meeting.

Withhold $g$ through the first round. Its first payment then crosses the two original sixes instead of two fives, carrying out the separation of the old opposite pair at different slots. Each of the two tails is mixed with one extra letter. After three payments the watched $A$ residue has **three** names rather than two. At a later round, withholding the preceding $h$ leaves its $Y$ whole and the previous round's reduced $A$ still a mixed triple. Its $X$ still has five names. Again the watched $A$ residue after this round has three. The mixed groups with their common total allow the watched two-letter flip, both just before and just after this round's third payment. The tested payments do not use an omitted receipt. Other families in the same actual history are independent when this preceding loss is omitted.

For necessity, the six supplying each round's $A$ is required mixed at issue. A retained use taking a single name from it forces the survivors mixed: both old values must work, even if other predicates changed under an earlier omission. Four such uses leave an opposite pair. They are the immediately preceding loss and the present three payments. Omitting the issuer or either of the first two preparations would remove a later input. The last payment is the loss under test. Thus every other defined earlier omission still leaves the two survivors opposite. The monitored pair across to $B$ is then impossible. Its positive precondition follows by [commuting a retained proposed payment past an unused omission](../../FREE-CAUSE-20261212-001/turnover/proof.md). This also explains why merely relaying a common old difference cannot explain these tests.

## How many of these events can occur at once?

Use the conditional experiment at $e$ from the [probability proof](../challenge/proof.md#pricing-the-unchosen-suffix-from-e). With uniformly chosen first names, allow up to $\lceil\sqrt{\log m}\rceil$ draws for the first principal payment. Its menu stays of order $m$ until it acts. It acts with probability bounded below each draw, and the chance of a hit to the bounded protected exterior during this wait tends to zero. With uniform legal pairs the very next global draw is principal with probability tending to one, since all other families together offer only $O(m)$ pairs against order $m^2$. In either case a cross between different regular targets has conditional probability tending to one. Apply the two cases of the $e$-only test and retain the at least $m/2-3$ eligible untouched targets.

After $f$ use independent clocks for separate actual families, aggregating all descendants of each. Their rates are their name counts or legal-pair counts, respectively. The earliest ring chooses a family with probability proportional to its rate and its own draw is the conditional local draw. This gives the actual law, also when the auxiliary clock times are omitted. We use the clocks for a finite prefix only.

Let $\ell=\lceil\log m\rceil$, $L=2+3t$ and $\tau=c/\log m$ for a sufficiently small fixed $c>0$. Cap each family at its $\ell$th ring. All $O(m)$ families start with size $O(1+\sqrt{\log m})$. A family adds four names per birth, so up through the cap its rate is at most $C\log^2m$ for a constant independent of $m$. Integrating over the ordered ring times, the chance that any reaches the cap by $\tau$ is at most

$$ O(m)\frac{(C\log^2m\,\tau)^\ell}{\ell!}
     \ \le\ O(m)(\mathrm e Cc)^\ell=o(1) $$

by taking $\mathrm e Cc<\exp(-2)$. This justifies reading the independent clocks through this interval even for uniform pairs. A ring in the bounded protected families of $e$, the touched 24 or the reserved fourteen has probability $O(\tau)$ in total. On the complementary event all the earlier tests at $f,g$ remain as in the proof. Work in other targets is allowed. For a given omitted $f$, the odd witness is placed at its own target and all other targets keep their actual even histories. Different tests may use different witnesses.

In each eligible ten require first its two indicated payments ending in $g$, then the $3t$ above. At each of those $L$ local steps the rate is at least one, the family size is $O(L)$ and a specified legal pair has conditional probability at least a constant times $L^{-2}$ under either draw. Request each wait at most $\tau/L$, then no further ring in that family until $\tau$. This last condition keeps the compared receipts of **all** successful targets untouched through the last test. The chance per target is bounded below by

$$ (\text{const}\cdot\tau/L^3)^L\exp(-C' L^2\tau)
          =m^{-2/5-o(1)}. $$

Indeed $L=(1/10+o(1))\log m/\log\log m$. Conditional on the post-$f$ state the target events in the capped clocks are independent. Their expected count is at least $m^{3/5-o(1)}$ and the variance is at most the mean. Thus the chance of fewer than $\lfloor\sqrt m\rfloor$ successes tends to zero. Remove the vanishing chances of a cap or a protected hit by addition of probabilities. These finite-prefix events therefore occur with the asserted conditional probability in the unrestricted drawing. The clock, the interval and the targets measure the history. They do not participate in selecting a physical payment.

The [named checks](../fan_check/check.md) test finite instances. The number of initially prepared physical names is proportional to $m$. The proof moves the starting cut with $m$. It neither keeps following the descendants of a single fixed loss across that limit nor proves that the store of earlier preparations is rebuilt. In the ordinary continuation each new $h$ needs **one** preceding payment under the single-omission test. Having many such lines is also different from combining their decisions in a single later meeting.

## Inside one history from the seed

With uniform first names there is also an **unconditional finite** consequence. Almost surely, for every finite $k,j$ there are infinitely many different starting losses whose effects pass through one common middle payment into at least $k$ separate parts, each followed by at least $j$ of the uniquely dependent losses above. For each $k,j$ choose a sufficiently large but finite preparation, one specified cross between halves and one specified continuation within each of $k$ targets. Those finite actions have positive probability. Start at the independent even six used to prepare the outside cell. The [sibling-family argument](../../FREE-CAUSE-20261212-001/turnover/frontier.md#why-positive-probability-would-suffice) supplies infinitely many independent local sequences from such sixes in the one history, each served through every finite prefix almost surely. Interleaving outside service does not change the tests inside a product factor, since all tested omissions occur after it separated. Each finite prescription thus occurs infinitely often almost surely. Intersect over integers $k,j$. No one of these starting losses is held fixed as $k,j$ increase. Uniform pairs lack this premise. For that weighting the [previous exclusion of an endless line](../../FREE-CAUSE-20261212-001/turnover/pairs.md) still holds.
