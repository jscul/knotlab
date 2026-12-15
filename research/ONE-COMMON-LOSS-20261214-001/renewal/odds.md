# One separating payment changes the odds of a fixed event far into the future

[Question and controls](../plan/renewal.md) · [Checks](../checks/losses.md) · [When the payment happens freely](chains.md)

Draw an eligible name uniformly and then a uniform legal partner. At any future rank t, observe two consecutive payments. On the first, two old survivors each lose precisely the same \(b>2\) former partners, these b lose just those two, and no other meeting of old survivors is lost. The second payment uses at least one of the b. Call this event \(E_t\) with rank counted just **before** the first payment. No group, first payer, future time of service, numerical target or order within a pair is marked. If unrelated work gets the next turn, the event fails.

Put \(N_t=4(t+2)\). Let \(L_i\) be the [ordered limiting part sizes](../unmarked/free.md) in units of \((t+2)^\alpha\), \(Y=\sum_i L_i^2\), \(h=2\tau(1-\tau)>0\) with \(\tau\) the [limiting fraction of members of ordinary triples](../unmarked/read.md). Write \(\mathcal F_n\) for the whole payment history through rank n. We will prove that at every fixed finite cut
\[
      (t+2)^{2-2\alpha}\Pr(E_t\mid\mathcal F_n)
              \longrightarrow (h/16)\,\mathbb E[Y\mid\mathcal F_n].
\]
This is a difference in **leading coefficients** of probabilities which themselves decay to zero.

## From an observable payment to the sum of squares

Let \(p_C\) be the conditional chance of the first loss pattern given service in a present part C of size c. On a success \(c=b+4\). Indeed the b and the two must lie in one old part and in two different new parts, with no third surviving name outside their union in that old part. The b remain together. They can have at most six new partners. Conditional on the actual split the next first name is in the b with probability \(b/N_{t+1}\). The extra chance of using one of them second after a fresh first name is at most \(6/N_{t+1}\). Thus
\[
 \Pr(E_t\mid\mathcal F_t)
      =\frac{\sum_C c^2 p_C+O(N_t)}{N_t(N_t+4)}.
\]
Almost surely \(p_C\to h\) on every persistent largest-child succession by the [single-release calculation](../checks/losses.md). Boundedness by one and convergence of the whole size list with its squared tails give the claimed limit at the moving cut, with \(Y\) in place of its expectation.

For integrability use \(F=\sum V^2\) as in the [whole-system estimate](../../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together). For the acting part, before dividing the remaining total weight among children, that proof bounds \(F_{t+1}\) above by \(F_t+G\), where \(G=2VD+D^2+1/2\), D the bounded increment excluding released pairs. The upper bound is nonnegative, \(\mathbb E_t G\le 2\lambda F_t/N_t+C\), and \(G^2\le C(1+F_t)\). Hence
\[
 \mathbb E_t F_{t+1}^2\le(1+4\lambda/N_t) F_t^2+C(1+F_t).
\]
Since \(\mathbb E F_t=O((t+2)^{2\alpha})\), dividing by the product growing as \((t+2)^{4\alpha}\) gives summable errors as \(2\alpha>1\). The moving-cut expressions therefore have bounded second moments, since \(c\le10 V\). Their convergence also holds in mean. Taking expectations on every finite history, each of positive probability, proves the formula.

There is a direct free-history reading. On ranks \(n\le t<2n\), sum the actual indicators and divide by \(n^{2\alpha-1}\). This tends almost surely to \(hY\int_1^2 u^{2\alpha-2}du/16\). The conditional expectations have that limit by the moving-cut result. Separate even and odd start ranks to make the bounded centered differences successive with respect to the histories just before and two draws after each start. The conditional exponential moment of each is at most \(\exp(Cz^2)\) for \(|z|\le1\) by Taylor expansion. The probability of a centered error above \(\epsilon n^{2\alpha-1}\) in either direction is at most \(4\exp(-c_\epsilon n^{4\alpha-3})\), summable since \(\alpha>3/4\). This uses the two actual unordered payments, including every failure.

## A uniform comparison at a large ordinary part

An ordinary part here has mandatory mixed groups of sizes three to six and one total parity, without another constraint. At a large such part of size s containing a positive fraction of each of the sizes three, four and six, compare

* X, a member of a triple with a member of a four,
* Z, a member of a different triple with a member of a six.

Each specified physical choice costs exactly \(2/[N(s-1)]\) at whole size N. Both separate one opposite pair and leave a main part of size \(s+2\), with the same number of groups. The two surviving members of the first triple lose their meetings with every common main survivor under X. They keep them under Z. Both main parts are ordinary. If \(H=\sum a_j X_j\) is the ordinary weight of the groups before the service, each group of size j contributing \(a_j\) as in the [estimates](../unmarked/estimates.md), the gain under Z exceeds the gain under X by
\[
           \delta=(a_4-a_3)-(a_6-a_5)>0.04.
\]
Indeed \(a_6=1\), and substitution at \(3.495<\lambda<3.496\) gives \(0.04<\delta<0.05\). The number of opportunities to be served next agrees exactly. The two main **group size lists** differ.

Here and below use local ranks for a whole family started at size v, measuring its own limiting sizes by dividing by the local rank plus \(v/4\), raised to \(\alpha\). For an ordinary start of weight H and size v let \(p_v\) be the limit of its product \(P_\lambda(j)\) divided by \((j+v/4)^\alpha\). It is comparable with \(v^{-\alpha}\) by summing the logarithms with error \(O(\sum (v+4j)^{-2})\). The [two-sided estimate](../checks/losses.md#one-scalar-whose-conditional-mean-changes-in-every-exterior) gives
\[
   (H-C)_+^2\ \le\ \mathbb E Y_{\rm local}/(d^2p_v^2)
        \ \le\ H^2+C'v,
\]
with absolute constants and \(d\) the limiting ratio of ordinary size to weight. In brief, erase the tracked ordinary weight on its first small-stock exit. That costs another bounded multiple of \(1/N\) in its lower drift. The squared bound gives convergence in mean of this weight normalized by its product. Squaring its limiting mean bounds the contribution of this succession from below. Above, the same size-to-weight ratio holds eventually on each succession. Use the whole squared bound on finitely many of them and then let their number increase. No estimate of a small child's later choices is assumed.

Take a **fixed** sufficiently large integer B. Starting at the given stock, use B disjoint choices of types X or Z on pristine groups, without using any output. Here first compute conditional means in the main part at common size \(v=s+2B\). Compare all X with all Z. Their final weights differ by \(B\delta\), and the smaller exceeds \(v/10\). Choose B so that
\[
       (H+B\delta-C)^2-(H^2+C'v)\ge c_0 v
\]
for every such smaller H and large v, with fixed \(c_0>0\). This is possible since \(2H\ge v/5\). Telescope over the B individual switches. Some adjacent counts differ in **local mean** by at least \(c_1 v^{1-2\alpha}\) in favor of Z. Commute the differing comparison to the end. For each count of X and Z, the final ordinary relation up to renaming depends only on those counts. Each operation changes the total in the same way, replaces the same kinds of groups according to its type, and issues a common mixed six. No later operation of this block touches those particular groups. Only the count, never specific names, was used in this existence calculation.

For a global cut just after that last payment the two principal parts have size v. All other parts agree up to renaming, including the size-two releases. Under future free growth an individual part of size v gets a limiting share p of family activity, independent of its internal draws, with mean \(v/N'\) for current whole size \(N'\). Its contribution to Y is \(p^{2\alpha}Y_{\rm local}\) by the [whole-family choice calculation](../unmarked/free.md#why-a-finite-list-of-limiting-values-has-a-joint-density). Other contributions cancel in expectation. Convexity gives \(\mathbb E p^{2\alpha}\ge(v/N')^{2\alpha}\). The single last change therefore increases the global conditional mean by at least
\[
                         c_2\,s/(N')^{2\alpha}.
\]
Any unchanged work outside the main part before the final choice is permitted. This comparison holds at **that payment**, with unconditioned future competition. It follows that the same fixed event has higher probability on Z at every sufficiently late future rank for this comparison. The rank from which this holds can depend on the cut. We do not condition these probabilities on a later chain succeeding.

The bound is existential in the count of short preparations. There are at most B possible counts. The [occurrence proof](chains.md) charges the full probability of realizing an appropriate one. It does not direct growth to take one. The first choice above is the one followed in that proof.
