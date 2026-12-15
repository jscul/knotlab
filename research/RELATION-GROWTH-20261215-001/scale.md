# How many families must be included?

Two steps connect the local rules to free growth. We can start a fixed large collection in many different parts. We can also bound how many large readings anyone else can produce. Both estimates price every draw, including those in competing parts.

## Supplying large starts by the actual drawing

Fix one arbitrarily large size \(S=10+4h\), h a nonnegative integer. A released pair pays to make the standard whole six and then, with positive probability, the required ordinary four and six. Cross one member of each. Then cross the two most recent groups, using the just issued six and the preceding six which has only been shortened once. Repeat for h crosses. The original four is shortened only once, each six at most twice. There is no released pair during this construction and the single collection contains all members. A finite prescribed sequence of these internal pairs has a positive probability depending only on S. The prescription is used to count events of free growth, never as the initial state of the process or a change to its draws.

Here is a uniform supply argument adapted from [the earlier restart proof](../WHICH-SEPARATION-20261214-001/free/supply.md). At deterministic rank b mark for the proof each issue born between ranks \(b/16\) and \(b/8\). Round endpoints to integers. We show that each has probability at least \(p_S>0\) to give a distinct such starting part at b. A protected list of at most K names is avoided in one step with probability at least \(1-2K/N_j\). Throughout this range a bounded list can be protected for any fixed subinterval of these ranks at a cost bounded below by a positive constant, from the product of these lower bounds. A specified kind of payment with conditional probability at least \(a/N_j\) throughout a fixed positive fraction of these ranks can be made once, with all competing hits on the list forbidden during the interval, at a fixed positive price. Sum the disjoint choices of its rank with the preceding and following protection products. The next protected list may depend on the outcome. This argument allows arbitrary outside work.

Keep the marked issue intact until \(b/8\). Give the remainder of the construction finitely many disjoint windows each of a fixed positive fraction of b, depending on S. While the intact six is attached to other names, at part size \(s\ge7\) a payment of one of its members with an outsider has probability \(12(s-6)/[N_j(s-1)]\ge2/N_j\). If the six becomes isolated before this touch, keep it intact to the next window. More explicitly, until a touch or such isolation the chance of neither for a whole window is bounded above by the product of \(1-2/N_j\). Of the competing touches or isolations, a fixed fraction are favorable since all touches together cost at most \(12/N_j\) and isolation without touch also counts as favorable. Then protect the survivors. On the isolated alternative let the whole six pay to create a ten with the new six attached. Protect the ten to the next window and insist on one cross from this new six to the remaining four. These bounded-size payments have fixed positive prices on their windows. We now have a five and its new six in the same collection on either route.

After each protected single, keep the r remaining members, \(r=5,4,3\), and their latest six untouched until their window. They cannot separate while both are untouched. A cross from the r to anyone outside the r in the same part costs at least \(12r/[N_j(r+5)]\) since the part has size at least r+6. All interfering touches together cost at most \(2(r+6)/N_j\). Replace the protected six after each cross. The last cross releases a separate two. Redeem that two and execute the finite local construction above, using one window per payment and retaining the resulting S until rank b.

For counting distinct successes the protected issue can be replaced by a new one only on the whole-six route, after the marking interval. Two such routes cannot adopt the same new issue, since that payment consumes two names in a single whole six. A released pair counted for an issue consists solely of surviving members of its own protected group, even when two pairs are released on one payment. The counted pairs therefore differ and their families never join. By linearity the number of successful starts has expectation at least \(a_S b\), and is at most \(N_b/S\). Hence for some \(e_S,p'_S>0\) at least \(k=\lfloor e_S b\rfloor\) such starts exist with probability at least \(p'_S\) for every sufficiently large b. Their selection uses only the prefix. No uniform lower bound in S is claimed.

## One calculation for every part

Use the register begun empty, including every subsequent new issue. When analyzing a newly selected family separately we can instead start with the indicated ordinary collection. Use \(a_2=0,\ a_6=1,\ (\lambda+2i)a_i=i(1+2a_{i-1})\) for \(3\le i\le6\). The [matrix calculation](growth.md) gives \(3<\lambda<4,\ \alpha=\lambda/4\). In each part of size c write
\[
 V=\sum_{i=3}^6 a_i X_i + z/4,
\]
where these counts refer to this **full** register and z counts all other names, including members of already separate pairs. Then \(c/10\le V\le c/4\). On service exclude just the one or two new pairs, if any, due to single shortenings. The sum of remaining child weights is \(V+D\), with D bounded. Before correcting doubles put \(D=1-\delta(x)-\delta(y)\), where \(\delta=a_i-a_{i-1}\) in a group of size i and \(1/4\) outside. Each group member has chance \(2/c\) of paying at that service, so
\[
 \mathbb E[D_{\rm provisional}\mid\text{part chosen}]
 =[\lambda(V-z/4)+z/2]/c\le\lambda V/c.
\]
A double in the same group changes this by a bounded amount on an event of conditional probability at most \(5/(c-1)\). This includes the third law's retained two and the sibling law's separate two. A split elsewhere can divide the remaining weight but cannot increase its sum. Thus \(\mathbb E D\le(\lambda V+C)/c\) at service. Adding back the singly released pairs costs at most \(2(1/2)^2\) in squares. The sum \(F=\sum V^2\) therefore satisfies
\[
 \mathbb E_j F_{j+1}\le(1+2\lambda/N_j)F_j+C.
\]
This is the [earlier square argument](../MANY-MAKERS-WIDTH-20261211-001/rates.md#all-complete-menus-together), now independent of the disposition of the double remainder.

## A uniform count without having to explain each large division

The square bound alone from rank zero can be wasteful. Begin the estimate at b without restarting the register. Write \(P_{b,j}=\prod_{i=b}^{j-1}(1+\lambda/N_i)\asymp ((j+2)/(b+2))^\alpha\) and put
\[
 \phi(x)=\begin{cases}x^2&0\le x\le1,\\2x-1&x\ge1.\end{cases}
\]
Its derivative is nondecreasing, at most \(2x\), and has Lipschitz constant two. Thus \(\sum\phi(x_i)\le\phi(\sum x_i)\) for nonnegative inputs, by integrating the derivative. At b the sum of \(\phi(V)\) is at most twice the total weight, hence \(O(b+1)\).

Set \(P'=P_{b,j+1}\) and \(u=V/P'\). At rank j+1 every part is scaled by the same new denominator. For a chosen part the increase over \(\phi(u)\) from service at that denominator is at most
\[
       \phi'(u)D/P'+C/(P')^2
\]
by the preceding sum inequality and the derivative bound, with the extra pairs charged separately. This upper bound allows a negative D. Multiply the conditional mean by the part's service probability \(c/N_j\). The term \(\phi'(u)\lambda V/(N_jP')\) is paid in full by the decrease in scaling since
\[
 \phi(V/P_{b,j})-\phi(u)\ge \phi'(u)\lambda u/N_j.
\]
The other drift term is at most \(2CV/[N_j(P')^2]\). Sum over parts, using \(\sum c=N_j\). The expected increase of the entire scaled sum is at most \(C/(P')^2\). Since \(2\alpha>1\), the sum of these errors to infinity is \(O(b+1)\). We have proved for all \(j\ge b\)
\[
 \mathbb E\sum_p\phi(V_p/P_{b,j})\le C(b+1).
\]

In particular the expected number of disjoint measured collections of size at least \(\eta ((m+2)/(b+2))^\alpha\) at a deterministic rank between m and \(K(m+2)\) is \(O_{\eta,K}(b+1)\). Each is contained in one true part, and even if its register started at m the earlier weight of that part at the measurement rank is at least its full size divided by ten. For a part with q such collections the argument of \(\phi\) is at least \(a_{\eta,K}q\), so its contribution is at least \(q\phi(a_{\eta,K})\). This pays for **all** rival observations. No assumption about limiting sizes of other parts, a largest surviving individual, or bounded sizes at separation enters this count.
