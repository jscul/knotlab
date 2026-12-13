# All second targets through a quantified late cutoff

**Standard statement.** Use uniform eligible first names and uniform partners. Condition on an observed finite physical history containing a specified actual loss $h$. Let $Y_L$ count distinct later payments $f$ in its next $L$ global births for which $h\to e\to f$. The first loss $e$ may already belong to the observed history. Let $Y$ count these future payments without a cutoff. Then
$$
 \mathbb E(Y-Y_L)=O_{\,\mathrm{start}}\!\left(
           \frac{1+\log^2(L+2)}{L+1}\right).
$$
Every moment of $Y$ of order below two is finite. At the designated independent six the same estimate holds in services of its entire family with absolute constants, for all first links taken in that family and all their subsequent targets. There the expected number of first losses which actually go on to cause another loss is **strictly below $1/4$**. This latter count charges one per productive first payment.

**Nearest known result.** The [location estimate](proof.md#paying-for-every-service-joining-different-physical-blocks) prices the size prepared at a payment with nonordinary inputs. The [receipt isolation theorem](../review/isolation.md) supplies the extra rate that lets us sum these prices with almost inverse-linear error. The argument with only rate six in the companion proof is independent of that theorem.

## Two stopped size estimates

For the global calculation let $N$ be the initial size and $n_i=N+4i$. While an earlier cause can still have a direct successor, the eight-rate rule stops its test with conditional probability at least $8/n_i$ on the next service. Count a possible loss **on the draw** that first leaves the receipt isolated. Write $\tau$ for this inclusive stopping index, and set $\tau=0$ if already sterile at entry. The probability $u_i=\Pr(\tau>i)$ therefore satisfies
$$
  u_i\le\prod_{a=0}^{i-1}(1-8/n_a)\le(N/n_i)^2 .
$$
In particular every fixed finite starting history has $\sum_i u_i<\infty$. A probability upper bound may use the last expression when a factor vanishes. The rate is conditional on the actual history and includes physical sterilizations leaving all six receipt names unused.

Suppose a set of names is the whole family of one earlier acting menu. Write $y$ for its size. It gains four on a service in that family, with probability $y/n_i$. If its current test is live, the mean of next size times continued liveness is at most
$$
 y(1-8/n_i)+4y/n_i=y(1-4/n_i).
$$
After a deterministic further $t-i$ services its expected still-live size is at most $y(n_i-4)/(n_t-4)$, by telescoping. The expected number of its further family services **through** the terminating service is at most
$$
  y(n_i-4)\sum_{a\ge i}\frac1{n_a(n_a-4)}=y/4.
$$
Thus the expected terminal size, including a possible last gain of four, is at most $2y$. These estimates also hold if the protected receipt is inside the family being priced.

For a triple crossed with another ordinary mixed group, take $y$ instead to be the total number of real marks of its other supplier. Initially it is at most five. A payment with two marks gains four, with one loses one, and with neither leaves $y$ alone. Hence its unconditional positive drift before stopping is bounded by $4y/n_i$, and the same still-live estimate holds. At a cut with $y$ marks, the expected number of future direct losses needing this ordinary payment is at most $y/2$: they require safe marked touches, and half the live count pays for each such touch before the first use of its receipt. A released opposite pair cannot transmit that particular shortening on its own redemption. A free mate leaves no marks. [Marked comparison](../../REBUILD-SPLITS-20261213-001/mark/proof.md#keep-one-changed-predicate) · [Safe-touch inequality](../../RENEW-CAUSES-20261213-001/renewal/price.md#what-one-payment-can-cost)

## Historical preparations and two successive losses

Number new services from $j=1$ at the observed cut. For each already paid $e$ with $h\to e$ whose own receipt test is still live, let $y_e$ count all current names descending from its acting part. Set $B_0=\sum_e y_e$, a finite allowance known at the cut. It is zero if the cut is immediately after $h$. Even when $h$ is already sterile, each such $e$ retains its own deadline. By the stopped size estimate, the expected number of its targets after $L$ is at most $y_e(N-4)/[2(n_L-4)]$. Summing allows the same future target to be covered several times.

At service $j$ which is a first target of $h$, assign weight $w_j$ equal to its initial mark count in the ordinary case. Assign zero to the sterile free-mate case. At every other first target assign the whole size $m_j+4$ of the newly serviced family, even if the payment created many separate parts. Set $w_j=0$ elsewhere. Use a fixed choice of the ordinary descriptions certified by the centroid at a large menu. At smaller menus one can always use the whole family. Each price is decided at the actual payment. The remaining expected number of direct targets of this cause can be bounded by half its still-live size at any later cut, as in the two cases above.

Let $A(b)=\mathbb E\sum_{j>b}w_j$. The location argument gives
$$
              A(b)=O_{\,\mathrm{start}}\bigl((1+\log(b+2))/(b+1)\bigr).       \tag{1}
$$
Here are details for a full historical start, where $H$ can be in the same part as the priced names. Before the next draw, while the test for $h$ is still live, use the complete menu and its fraction $q$ of different-holder pairs having no common physical block. On a large menu all expensive different-holder cases have conditional probability at most $28q$, by [the ordinary group calculation](proof.md#the-price-of-a-further-loss). Sum the expected compensating cost over **all** raw mergers before or on the stopping draw. The terminal raw merger can be included even when it would disqualify the causal test. Small menus, bounded mark prices, and same-holder issuance costs through these local indices cost at most a fixed constant times $\sum_{j>b}u_{j-1}=O_N(1/(b+1))$. In comparing $m_j+4$ to $m_j$ in a large menu the factor is at most $7/6$.

There may already be old components of the graph with a holder deleted. At each initial holder retain its oldest component and give an identity to each of its other components. Let $J$ be the total of these finite initial counts. Each old identity can be lost at most once. Its share at a charge after service $b$ costs at most $2n_b u_b$ in expectation by the terminal-size bound on the entire family, conditional at $b$. At a newly arriving holder all previous holders form a single component on deleting that new holder. Every subsequent new identity is therefore issued by a same-holder double exactly as in the location argument. The charge of such a double at $i$ belongs to its own permission family, whose initial size is $c+4$ for its acting size $c$.

For $i\le b$, the expected size from such a family still live at $b$, including the event of its issue, is at most
$$
          10u_{i-1}\frac{n_i-4}{n_b-4}.
$$
This uses the conditional issuance cost at most ten and the stopped size estimate starting after $i$. Conditional at $b$ a factor two covers the size at any later charge through termination. For $i>b$, the price is simply at most $20u_{i-1}$. These bounds, together with the finite old allowance, prove (1), since $\sum_{i\le b}u_{i-1}n_i=O_N(1+\log(b+2))$. They count potential expensive physical draws irrespective of whether their watched meetings really pass.

For the independent-six version use local size $n_i=6+4i$ and no old identities. The effective stopping events of the outside receipt are exterior. The entire family's independent local tape can be granted a killing clock of rate eight: in the independent physical clock representation the exterior time to its productive stop is independent of this tape and stochastically at most an exponential of rate eight. Writing $s_i$ for the inclusive local survival probabilities of that independent cap gives $s_i=O((i+1)^{-2})$ and $T_i=\mathbb E[n_K\mathbf1_{K\ge i}]=2n_i s_i$. On this free local tape the mean size of an issuing family at deterministic service $k$ is $(c+4)n_k/n_i$. Substitute these $T_i,s_i$ in the [finite-tail charge](proof.md#discarding-a-finite-tail) to obtain (1). After a first target occurs in $Q$ its own stopping hazards all arise in its local receipt menu and have the stated rate per family service. The second deadline is the real one.

For $j\le L$ the first two stopped estimates bound the expected number of targets of the $j$th cause occurring **after** $L$, conditional at its birth, by
$$
                 \frac{w_j}{2}\frac{n_j-4}{n_L-4}.
$$
For $j>L$ half its initial weight suffices. Therefore
$$
 \mathbb E(Y-Y_L)\le \tfrac12 A(L)
       +\frac{(N-4)B_0+(n_1-4) A(0)+4\sum_{j=1}^{L-1}A(j)}
              {2(n_L-4)}.
$$
Every target is covered even if an older receipt has already been used, and the inequality permits multiple explanations of the same target. Summing (1) proves the stated rate. Since $Y_L\le L$, the tail probability $\Pr(Y>2L)$ is at most $\mathbb E(Y-Y_L)/L$. Summing over dyadic $L$ gives the claimed moments. For any fixed starting tape all constants are effective: the finite sums with $u_i\le(N/n_i)^2$, the initially counted $J$ identities and the numerical constants in the centroid estimate give them. Enumerating the finite physical histories with their true individual omissions then approximates the full pooled second mean in expectation.

## A quarter of a productive first payment

At a separate six the independent first deadline just used gives
$$
s_i=\Pr(K\ge i)=\frac{15}{(2i+3)(2i+5)},\qquad
\mathbb E K=3/2 .
$$
Repeat the [three-service depletion calculation](proof.md#the-first-three-local-services) using a killing rate of eight. The valid depletion prices from zero through six remaining names are
$$
  (1,1,1,3/7,1/3,5/27,1/7).
$$
They satisfy the same two endpoint inequalities with eight in place of six. The three values of $B$ in the table become $163/117,5933/5733,6515/5733$, giving $\bar B=97759/85995$. The shares and the depleted counts are unchanged. Therefore the upper bound on **all** first losses is
$$
 s_3\bar B+\frac17(3/2-s_1-s_2)
   -(s_3-s_4)(106/273-128/455)
 =\frac{4224905}{14756742}.
$$
Subtract the same two estimates for sterile third payments as in the companion proof, with $s_3=5/33$. This brings the bound for first payments actually having a child to $2233475749/8927828910$.

One more disjoint event suffices. In the first row of the table the unaffected separate part after the loss is of size two or six, respectively. Suppose the first further family service is in that part and the second service avoids the original new receipt. The former part has had at most two services, which lose no meeting, and the main part has had at most one safe service, which loses none by the same first-row calculation. Thus no direct child has yet been paid. At the third further service the family has size 26. First selection from the receipt alone has chance $3/13$. In the size-two case the additional probability of proving sterility this way is at least $(2/18)(1-10/22)(3/13)=2/143$. In the size-six case the corresponding bound is $(6/18)(1-102/(11\cdot22))(3/13)=70/1573$. The second factors use the still unchanged receipt size and menu at the start of the second service. No future conditioning is imposed on the actual law. Subtraction of
$$
 \frac{5}{33}\frac6{45\cdot91}\left(36\frac{2}{143}
                      +24\frac{70}{1573}\right)=\frac{1648}{4723719}
$$
gives $171566233/686756070<1/4$. This counts productive first causes once each and does not give a bound below one on the number of their distinct children.
