# Uniform legal pairs give quadratically many offers

Start with the prescribed eight-name knot. After $n$ further writes let $M_n$ be the number of legal unordered pairs, and let $\mathcal F_n$ record the first $n$ choices. At the next write every one of the $M_n$ pairs has probability $1/M_n$. Then
$$
\Pr\left(\liminf_{n\to\infty}\frac{M_n}{n^2}>0\right)=1,
\qquad M_n\le\binom{8+4n}{2}.
$$
The eventual lower constant furnished by the proof can depend on the realized order. In particular for each requested confidence below one there is a deterministic positive lower constant valid at all sufficiently large stages with at least that confidence. This uniform-pair theorem makes no inference about a first-name weighting.

## The estimates used from the logical rule

Use the [simultaneous collection identities](../tracking/proof.md). A collection $i$ contains groups of size three through six. Write $g_i$ for its total number of names, $W_i$ for the sum of group sizes minus two per group, $W=\sum_i W_i$ and $L=\max_i W_i$. Put $L=0$ before any collection exists. All pairs of names within one collection are legal. A draw within that collection from two different groups increases its $W_i$ by two. A same-group draw removes that group from the collection, at a loss of at most four to $W_i$, and starts a new collection. A merger of two collections inherits their masses plus two. A draw involving the collection and a name in the remaining list $z$ increases its mass by three.

Write $A_n$ for the number of same-group draws by step $n$, $R_n$ for the number of uses of a separated mixed pair, and $Z_n$ for the current number of remaining names in $z$. The two kinds counted by $A,R$ have at most $C(n+1)$ offers in all, for a numerical constant $C$. They will be called the exceptional draws. The identities give
$$
W_n=2n+8-Z_n+2A_n+2R_n,\qquad Z_n\le 8+4A_n .
$$
The numbers of new collections and of draws outside the interior of a single collection are at most $C(1+A_n+R_n)$. In particular this covers two-collection mergers, even if the collections persist for many steps before merging. For $E_n=\sum_i(g_i-2W_i)_+$ the same identities give
$$
\tfrac32 W_i\le g_i\le3W_i,\qquad E_n\le2A_n,\qquad
\sum_i g_i^2\le4L_nW_n+5L_nE_n.
$$
The proofs below use these quantities as descriptions of legal pairs. Their labels play no role in the draw.

The [eight-name clock proof](../../EIGHT-MAKERS-20261211-001/clock/proof.md) gives a common finite upper bound $C_0$ on the expected sum of the reciprocal offer counts starting from any reachable state with an offer, with all future descendants included. The whole present state can always serve as the starting collection of names. In particular $\mathbb E\sum_{k\ge0}1/M_k<\infty$. We shall need an improvement when a large mixed collection is already present.

We use the following elementary probability facts. For centered successive increments with finite sum of expected squares, their partial sums converge almost surely. Indeed for a finite tail the probability that its maximum absolute partial sum exceeds $a$ is at most its sum of expected squares divided by $a^2$. Stop at the first such crossing and expand the square of the stopped sum, whose cross terms have expectation zero. Choose successive tail starts with expected squares at most $2^{-4j}$ and use thresholds $2^{-j}$. The resulting probabilities have finite sum, so almost surely only finitely many crossings occur. For bounded centered increments $d_k$, applying this fact to $d_k/(k+1)$ and summing by parts gives $n^{-1}\sum_{k<n}d_k\to0$. The same summation by parts applies to any sequence for which $\sum d_k/(k+1)$ converges.

## The largest collection grows past the square root

The expected sum of the indicators of exceptional draws divided by their step numbers is at most $C\mathbb E\sum_k1/M_k$. Hence $(A_n+R_n)/n\to0$ almost surely. The identities give $W_n=2n+o(n)$, $E_n=o(n)$ and $o(n)$ collections, so $L_n\to\infty$. The observed number of draws outside the interior of any single collection is $o(n)$. The conditional probability of an interior draw is
$$
I_n=\frac{\sum_i\binom{g_i}{2}}{M_n}.
$$
Subtracting the bounded centered indicators shows $\sum_{k<n}(1-I_k)=o(n)$ almost surely. A further summation by parts gives $\sum_{1\le k<n}(1-I_k)/k=o(\log n)$.

At each stage with $L=L_n\ge8$ select a predictable maximizing collection $i$, breaking ties by any fixed rule. For a draw between two distinct groups of $i$ put $Y_n=\log(1+2/L)$. For a draw within one group of $i$ put $Y_n=\log(1-4/L)$. Otherwise put $Y_n=0$, also using zero throughout stages with $L<8$. Whenever $L\ge8$,
$$
\log L_{n+1}-\log L_n\ \ge\ Y_n .
$$
Indeed only a same-group draw in this selected collection can cost it mass. If it merges with another collection, the merged collection is available for the new maximum. This lower increment avoids needing a variance bound for a large upward jump at a merger.

The selected collection has $\binom{g_i}{2}$ internal pairs, of which at most $5g_i/2$ lie within one group. Since $g_i\ge3L/2$ and $L\to\infty$, the conditional mean of $Y_n$ is at least $(1-o(1))g_i^2/(L M_n)$. To see this, multiply all its internal pairs by $\log(1+2/L)$ and deduct, for the same-group pairs, $\log(1+2/L)-\log(1-4/L)=O(1/L)$. The leading logarithm is $(2+o(1))/L$. Thus on the probability-one event already obtained,
$$
\mathbb E(Y_n\mid\mathcal F_n)
 \ \ge\ (1-o(1)) I_n\frac{2g_i^2}{L\sum_jg_j^2}
 \ \ge\ \left(\frac9{16}-o(1)\right)\frac{I_n}{n}.
$$
Here $\sum_jg_j^2\le(8+o(1))nL$. Also $\mathbb E(Y_n^2\mid\mathcal F_n)\le C g_i^2/(L^2 M_n)\le C'/M_n$. The centered sum of these increments converges almost surely by the finite-square argument. All sufficiently late stages have $L\ge8$, so summing the lower increments and using the harmonic estimate on $I_n$ proves
$$
\liminf_{n\to\infty}\frac{\log L_n}{\log n}\ \ge\ \frac9{16}.
$$

## Expected remaining reciprocal sum from a large start

Put $S_n=\sum_{k\ge n}1/M_k$. For a common finite constant $K$,
$$
\mathbb E(S_n\mid\mathcal F_n)\le \frac{K}{\max(1,L_n)}.
$$
Here are details of the restart needed for this estimate. Follow one present maximizing collection. At a merger keep the whole combined collection. At a same-group draw keep the old remnant, and disregard the new collection for this estimate. The [tracking identities](../tracking/proof.md#the-largest-collection-and-the-cost-of-internal-errors) show that its mass stays fixed between hits, it retains every internal offer, and it gains at least two at a favorable hit through any sequence of outside changes.

For $l=L_n\ge128$ put $m=\lfloor l/2\rfloor$. After $j$ hits to the tracked names continue while their mass is at least $m+j$. Outside writes preserve the tracked groups. At a stage with at least $a$ hitting offers the probability of a hit on the next draw is at least $a/M$. Summing over stages reached before the first hit shows that the expected sum of $1/M$ to that hit, including the full remaining sum on an endless sequence of outside writes, is at most $1/a$. Likewise, if the fraction of adverse pairs among hitting pairs is at most $q$ at each stage, the probability of an adverse first hit is at most $q$ times the probability of any first hit.

Here $a\ge\binom{m+j}{2}$, and at most a fraction $5/(g-1)<1/12$ of hits are in one tracked group, where $g$ is the combined tracked size. Other hits add at least two to the mass, while an adverse hit removes at most four. Write $D_j$ for tracked mass minus $m+j$. Until it first goes negative, $(5/6)^{D_j}$ has conditional expected next value at most its current value, since
$$
(11/12)(5/6)+(1/12)(6/5)^5<1.
$$
Keep its value at a negative crossing and use zero on an endless sequence without another hit. Direct iteration to each finite hit count bounds the probability of any crossing by $(5/6)^{l-m}$. The expected reciprocal sum up to the crossing or over the whole continuation is at most $\sum_{j\ge0}\binom{m+j}{2}^{-1}=2/(m-1)$. After any crossing there is an actual finite state and the expected remaining sum is at most $C_0$. Together these bounds give $K/l$, and the uniform bound $C_0$ covers smaller $l$.

For concreteness take $\delta=11/20<9/16$. Then $L_n\ge n^\delta$ eventually almost surely. For dyadic $n=2^j$, Markov's inequality gives
$$
\Pr(S_n>n^{-27/50},\ L_n\ge n^\delta)\le K n^{-1/100}.
$$
The probabilities sum over $j$. At every stage from $n$ to $2n-1$ there are at most $Cn$ exceptional offers. On $L_n\ge n^\delta$ their expected number of selections in this interval, conditional on $\mathcal F_n$, is at most $Cn^{1-\delta}$. Another application of Markov's inequality at threshold $n^{23/50}$ gives the same summable bound on this event. Summing the eventual dyadic estimates yields
$$
A_n+R_n+Z_n=O_\omega(n^{23/50}).
$$
The subscript permits a finite sample-dependent constant.

## Tracking the collections present at one sufficiently late stage

For each deterministic dyadic start $N$, tag all collections present then. Preserve a tag through a merger when either old collection had one. A same-group write preserves the old remnant's tag and starts a new untagged collection. Empty remnants disappear. All other new collections are untagged. Let $U_k^{(N)}$ be the total mass of the untagged collections at stage $k\ge N$. At most the original finite number of tagged collections can be present subsequently.

A draw between distinct groups of untagged collections, including within one such collection, will be counted by $D$. It has at most $9U^2/2$ offers. On any interval the [update identities](../tracking/proof.md) imply
$$
(U+3Z)_{\rm end}\le(U+3Z)_{\rm start}
    +16\,\Delta A+4\,\Delta R+2\,\Delta D .
$$
Indeed using a remaining name from $z$ pays for the possible increase in untagged mass. A same-group draw leaves at most four remaining names and starts a collection of mass four. A mixed-pair draw starts one of mass four. A merger between tagged and untagged collections removes the latter's mass from $U$. This bound includes collections present before $N$, newly separated pairs and choices involving an untracked remaining name.

On a dyadic interval $[n,2n)$ with $N\le n$, count in $D$ only draws whose preceding untagged mass is at most $\sqrt n$. The conditional probability of each such draw is at most $9n/(2M_k)$. On $L_n\ge n^\delta$ the conditional expected count over the interval is therefore at most $C n^{1-\delta}$. The probability that it exceeds $n^{49/100}$ while $L_n\ge n^\delta$ is at most $C n^{-1/25}$. There are at most $1+\log_2 n$ dyadic choices of $N\le n$. Even after multiplication by this factor the probabilities sum over dyadic $n$. Almost surely, on every sufficiently late dyadic interval this bound holds **simultaneously for all its earlier dyadic starts**. This is what permits choosing a starting stage after observing that the bounds hold.

On such a sample choose a dyadic $N$ so late that the preceding estimates hold from $N$ onward. Initially $U_N^{(N)}=0$. Suppose $U_n^{(N)}\le\sqrt n/2$ at an epoch start $n$. Up to and including the first draw taking $U$ above $\sqrt n$, every counted draw has met the preceding cutoff. The interval inequality bounds *every* such partial increase by at most
$$
3Z_n+16\,\Delta A+4\,\Delta R+2n^{49/100}
=O_\omega(n^{23/50})+2n^{49/100}=o(\sqrt n).
$$
For all sufficiently large $n$ this is smaller than both $\sqrt n/2$ and $(\sqrt2-1)\sqrt n/2$. There can be no first crossing, and $U_{2n}^{(N)}\le\sqrt{2n}/2$. Induction proves the bound on all subsequent intervals. Summing the interval inequality from $N$, now with every $D$ counted, also gives $U_k^{(N)}=O_\omega(k^{49/100})$.

Write $J_N$ for the number of collections tagged at this finite start. The tagged collections together have mass $W_k-U_k^{(N)}=2k-o(k)$, so $J_N\ge1$ and $L_k\ge(2k-o(k))/J_N$. The legal pairs within a single maximizing collection give $M_k\ge\binom{g_i}{2}$ with $g_i\ge3L_k/2$. This proves the asserted almost-sure quadratic order. It includes all mergers and all outside continuations and does not require two separated factors to act infinitely often.

## A consequence for the later draws

In fact $A_n+R_n+Z_n=O_\omega(\log n)$, and for a sufficiently late finite tagged start as above the untagged mass is $O_\omega(\log n)$. To see this, for any adapted sequence of indicator draws with conditional chances $p_k$, the process
$$
\exp\left(\sum_{k<n}X_k-(e-1)\sum_{k<n}p_k\right)
$$
has initial value one and conditional expected next value at most its current value. This follows from $1+(e-1)p\le\exp((e-1)p)$. Stopping at the first crossing of a fixed level bounds the chance of ever crossing by the reciprocal of that level. Hence almost surely $\sum_{k<n}X_k\le(e-1)\sum_{k<n}p_k+O_\omega(1)$. After the quadratic estimate, the exceptional probabilities are $O_\omega(1/k)$, giving the first bound. For each fixed dyadic tag experiment the chance of a $D$ draw is at most $9U_k^2/(2M_k)$. On the event $U_k=O_\omega(k^{49/100})$ with the proved quadratic offers, these probabilities sum, since $98/100-2<-1$. Only finitely many such draws occur there. Intersect these probability-one implications over the countably many dyadic starts and use the chosen $N$. The interval inequality from $N$ gives the logarithmic bound on its untagged mass. Consequently, by time $n$ all but $O_\omega(\log n)$ of the draws have used two distinct groups within one of the tagged collections then present. The original tag is inherited at a merger.

The resulting reciprocal tail has the exact order $S_n=\Theta_\omega(1/n)$, by summing the upper and lower quadratic bounds. If the uniform draws are embedded using independent unit-mean exponentials $E_k$, the actual auxiliary holding times are $E_k/M_k$. Their tail also has order $\Theta_\omega(1/n)$. Indeed $\sum_{k<n}E_k=n+o(n)$ almost surely, by the finite-square argument above applied to $(E_k-1)/(k+1)$. Summation by parts gives $\sum_{k\ge n}E_k/k^2=(1+o(1))/n$. These waits have no physical interpretation in the logical law.

These claims concern the offers of the specified eight-name law and the stated order. They do not identify a unique surviving tracked collection or a universal leading coefficient for $M_n/n^2$.
