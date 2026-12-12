# The free counting limit on a fixed growth order

**Theorem.** Fix one infinite order starting with one knot. Each later knot uses two distinct earlier names, each previously used once, and makes fresh names. At each knot the allowed binary words are the odd words and the two constant words. Its arity may be any finite even number at least six, independently at each birth. Give equal weight to all satisfying assignments on the physical names of a finite set of knots, with every name at its boundary free. Every increasing finite induced exhaustion of the order gives the same limiting probability on each finite prescription. These probabilities determine one free counting law on infinite assignments. The theorem also applies to orders restricted by an additional test of which meetings are legal.

The error from a free cutoff decreases geometrically in the number of successive layers of knots sharing names that it includes around the observed prefix. The geometric factor below is uniform over arities and orders. The prefactor depends on the observed prefix and its interface. There is no rate here in elapsed births. All assertions condition on the growth order itself.

## Deleting a knot

Take a finite set $H$ of knots. Include exactly their names, retaining identities whenever a name occurs twice. Call a name loose if it occurs once in $H$. At its remaining knot it is **incoming** if this knot consumed it at birth and **outgoing** if this knot made it. These two roles are read from the fixed order, even after knots have been deleted. The seed made all its names. Write

$$
 \chi_S(x)=(-1)^{\sum_{z\in S}x_z},\qquad
 m_H(S)=\mathbb E_H\chi_S,\qquad m_H(\varnothing)=1 .
$$

The expectation uses the uniform satisfying assignments on $H$. The all-zero assignment makes this count positive. Initially $S$ will consist entirely of incoming loose names. For the induction allow any set of loose names with at most two selected outgoing names at each knot. Every knot already has at most two incoming names in total. Put $A=2/5$, $B=5/4$ and give $S$ weight $w(S)=A^{i(S)}B^{o(S)}$, where $i(S),o(S)$ count its incoming and outgoing names respectively. The empty set has weight one.

For nonempty $S$ take the earliest knot $v$ carrying a selected name. Its arity is $r$. Of its $p$ loose names, let $k$ be selected, so $1\le k\le p$. Write $R$ for the selected names elsewhere, $J$ for the $d=r-p$ names used both at $v$ and at a knot of $H'=H\setminus\{v\}$. These $d$ distinct names become loose in $H'$. In the next formulas the moments on the right are on $H'$.

Fix the letters on $H'$. There are $2^{p-1}$ odd completions at $v$. Their sum of signs on the $k$ selected loose names is zero when $k<p$, by flipping one selected and one unselected name. When $k=p$ it is $-2^{p-1}\chi_J$. For each $c=0,1$ there is in addition one constant completion if all letters on $J$ are $c$, with sign $(-1)^{kc}$. If $J$ is empty both constant completions count. Thus the normalized denominator is

$$
 D=1+2^{1-p}\sum_{c=0,1}\mathbb P_{H'}(J=c)\ \ge 1 .
$$

Expand each single-word indicator as $2^{-d}\sum_{T\subseteq J}(-1)^{c|T|}\chi_T$. With $\delta=2^{2-r}$ the exact identity is

$$
 m_H(S)=
 \frac{\displaystyle
 \delta\!\sum_{T\subseteq J,\ |T|\equiv k\ (2)}m_{H'}(R\cup T)
       -\mathbf1_{k=p}\,m_{H'}(R\cup J)}
 {\displaystyle 1+\delta\!\sum_{T\subseteq J,\ |T|\ \mathrm{even}}m_{H'}(T)} .
 \tag{1}
$$

For an isolated knot this gives $D=1+\delta$ as required. The numerator for $k=p$ includes its full-$J$ moment *twice* before combination. Since $r$ is even, $d$ then has parity $k$, and the resulting coefficient is $\delta-1$.

In every numerator query $R\cup T$, an earlier neighbor of $v$ had no selected name before the deletion, by the choice of $v$. Its new selected outgoing names came from among the two names that $v$ consumed. A later neighbor acquires only incoming names. In a denominator query $T$ all old selections are dropped. Consequently every query on the right still has at most two selected outgoing names per knot. This includes a double use from one earlier knot, uses from two different knots, the seed and missing neighbors in a finite induced set. No independence of neighboring assignments is being assumed.

## A uniform contraction

Write $i,o$ for the incoming and outgoing counts among the $k$ selections at $v$. Write $u$ for the number of names in $J$ going back to earlier knots and $l=d-u$ for those going to later ones. In $H'$ the former get weight $B$ and the latter $A$. The possible counts satisfy

$$
 0\le i,o\le 2,\quad 1\le k=i+o\le p\le r,\quad
 0\le u\le\min(2-i,r-p).
$$

Let $E,O$ be the sums of $w(T)$ over even and odd subsets of $J$. They are, respectively, half the sum and half the difference of these two products.

$$
 (1+B)^u(1+A)^l,\qquad (1-B)^u(1-A)^l .
$$

Write $P_k=E$ for even $k$ and $P_k=O$ for odd $k$. The absolute weighted numerator sum divided by the weight of the selections at $v$, and the absolute weighted sum of the **nonconstant** denominator terms, are

$$
 \alpha=\frac{\delta P_k+\mathbf1_{k=p}(1-2\delta) B^u A^l}{A^iB^o},
 \qquad \beta=\delta(E-1).
 \tag{2}
$$

Here the full-$J$ coefficient was combined before taking absolute values. The normalization $D\ge1$ is a count of actual physical completions. Bounding its signed expansion term by term from below is unnecessary.

For every admissible tuple,

$$
 \alpha+\beta\le \rho=\frac{39089}{40000}<1.
 \tag{3}
$$

The small arities give the following exact maxima over the displayed integer ranges, allowing tuples even if a particular history cannot realize them.

| Arity | Maximum for $k<p$ | Maximum for $k=p$ | Maximizing $(p,i,o,u)$ overall |
| --- | --- | --- | --- |
| 6 | $1969/3200$ | $39089/40000$ | $(2,2,0,0)$ |
| 8 | $100957/320000$ | $3681237/8000000$ | $(1,1,0,1)$ |
| 10 | $5063977/32000000$ | $180101673/800000000$ | $(1,1,0,1)$ |

The following finite arithmetic reproduces both maximum columns with rational numbers.

```text
for r in {6, 8, 10}:
    delta = 2^(2-r)
    partial = full = 0
    for p from 1 to r:
        for i, o independently from 0 to 2:
            k = i+o
            skip unless 1 <= k <= p
            for u from 0 to min(2-i, r-p):
                l = r-p-u
                plus  = (1+B)^u * (1+A)^l
                minus = (1-B)^u * (1-A)^l
                E = (plus+minus)/2
                P = (plus+(-1)^k * minus)/2
                value = delta*P/(A^i*B^o) + delta*(E-1)
                if k < p: partial = max(partial, value)
                if k = p: full = max(full, value+(1-2*delta)*B^u*A^l/(A^i*B^o))
```

For even $r\ge12$ the two subset sums in (2), before their factors, are each at most $(1+B)^2(1+A)^{r-3}$, since $u+l\le r-1$, $u\le2$ and $B>A$. Also $A^iB^o\ge A^2$. When $k=p$ the exceptional term is at most $B^2 A^{r-6}$, since $l-i=r-(i+u)-(i+o)\ge r-6$ and $B^{u-o}\le B^2$. Hence

$$
 \alpha+\beta\le
 (1+A^{-2})\,2^{2-r}(1+B)^2(1+A)^{r-3}
       + B^2 A^{r-6}.
$$

At $r=12$ the right side is $95609822843/128000000000<3/4$. Increasing $r$ by two multiplies its two summands by $(7/10)^2$ and $(2/5)^2$ respectively. This proves (3) without a ceiling on arity.

First, induction on $|H|$ in (1) gives

$$
                  |m_H(S)|\le w(S).
 \tag{4}
$$

For nonempty $S$, each numerator query has weight $w(R)w(T)$, and $w(S)=w(R)A^iB^o$. The inductive bound and $D\ge1$ give at most $\alpha w(S)$. The empty query is exact, including in the empty history.

Second, take an ambient set $G$ of knots of the fixed history, with two knots regarded as neighbors when they share a name. Compare any two finite induced sets $H_1,H_2\subseteq G$ containing all carriers of $S$, where $S$ is loose in both. Suppose both contain every knot reachable from a carrier by at most $L$ successive neighbor steps in $G$. Then

$$
       |m_{H_1}(S)-m_{H_2}(S)|\le 2w(S)\rho^L .
 \tag{5}
$$

For $L=0$ use (4). If $L\ge1$, both sets agree on the entire incidence of the earliest carrier $v$. Delete $v$ in both. In any of the queries in (1), each carrier that remains is an old carrier or a neighbor of $v$. Its $(L-1)$-step neighborhood within $G\setminus\{v\}$ belongs to both smaller sets. The two copies of (1) have identical coefficients. Write their numerators and denominators as $N_j,D_j$. Subtract as

$$
 m_{H_1}(S)-m_{H_2}(S)=
 \frac{(N_1-N_2)-m_{H_2}(S)(D_1-D_2)}{D_1}.
$$

The normalized numerator difference costs at most $2\alpha\rho^{L-1}$ by induction. The constant denominator terms agree, and (4) bounds the multiplier of the denominator difference, giving at most $2\beta\rho^{L-1}$. Equation (3) proves (5). Empty queries always have difference zero. This comparison is between free counts on the same order.

## Recovering the law of the physical prefix

Fix an initial finite prefix $K$. Let $U$ be the names in $K$ that also occur at a later knot in the full history. This is a finite list, possibly empty. Once a finite induced cutoff contains $K$ and the later carriers of $U$, write its other knots as $H$. Every name in $U$ is loose and incoming in $H$. For any assignment $t$ on $U$ its probability in $H$ is

$$
 f_H(t)=2^{-|U|}\sum_{S\subseteq U}\chi_S(t)m_H(S).
 \tag{6}
$$

Apply (5) in the ambient remaining history, with $L$ complete neighbor steps around the later carriers of $U$. For two such cutoffs the difference of any entry of (6) is at most

$$
 C_U\rho^L,\qquad C_U=2^{1-|U|}\big((1+A)^{|U|}-1\big).
 \tag{7}
$$

The empty term agrees exactly. Every fixed number of neighbor steps involves finitely many knots, even when arities are unbounded along the order.

Write $\Omega_K$ for the satisfying assignments on all physical names of $K$. Gluing along shared identities gives the actual cutoff law exactly:

$$
 \mathbb P_{K\cup H}(x_K=\sigma)=
 \frac{\mathbf1_{\sigma\in\Omega_K}\, f_H(\sigma|_U)}{Z},\qquad
 Z=\sum_{\tau\in\Omega_K}f_H(\tau|_U)
   =\frac{\#\Omega_{K\cup H}}{\#\Omega_H}.
 \tag{8}
$$

There is a uniform positive lower bound for $Z$. Reinsert the knots of $K$ in reverse birth order. At each nonseed insertion both consumed names are new variables in the current set, since their makers have yet to be reinserted. Every current assignment therefore has an odd completion at this knot. At the seed the same argument works if any seed name is still new. Otherwise all its $r_0$ names are present, loose and incoming at later knots. In the uniform count just before this insertion, (4) bounds their full parity moment by $A^{r_0}$. The fraction of odd seed words is at least $(1-A^{r_0})/2$. In every case

$$
                     Z\ge c_0=(1-A^{r_0})/2>0 .
$$

In particular the gluing works even if no name remains loose in the infinite history. From (7) and (8), the total variation difference on the fixed prefix is at most $|\Omega_K| C_U\rho^L/c_0$. Indeed normalizing two nonnegative lists of masses with sums at least $c_0$ costs at most their sum of absolute differences divided by $c_0$ in total variation. When $U$ is empty the prefix law is already exact.

Every finite induced exhaustion eventually includes the required finite neighborhoods for each $L$. The prefix marginals are Cauchy, and intercomparing any two exhaustions by the same bound gives identical limits. The limits for different prefixes agree under restriction by finite summation. They give an infinite probability distribution, for instance by successively partitioning a unit interval into subintervals with these prefix masses and sampling a uniform point. The endpoint exceptions form a countable null set. Each physical knot is satisfied with probability one, hence so are all countably many. Finite cylinders determine the probability distribution on the sigma algebra they generate. Its uniqueness here is among free counting limits for the given history.

## What finite changes preserve

For bounded arities the free limit almost surely has the following property. Every globally possible prescription on finitely many names is realized by changing finitely many letters of the sampled assignment. For constant arity this follows at once because the [source theorem](../../SOURCE-CHOICE-20261211-001/weightings.md) covers every subsequential chronological free limit.

Here is why its conditional bound also covers varying arities. For a finite chronological cutoff count completions beyond a given stage as a function $z$ of its available letters. For every subset $T$ of them, with all others pinned, the source proof gives $|\sum\chi_T z|\le2^{-|T|}\sum z$. Its backwards induction is pointwise in the number $q$ of fresh names at the current birth. The factors for one or two free inputs are at most $2^{-q}+(3/4)^q$ and $2^{-q}+((3/4)^q+(1/4)^q)/2$, respectively. They are at most $1/2$ and $1/4$ for every $q\ge4$. Thus with arbitrary such $q$, each letter has probability at least $1/4$ for either value under the normalized future counts, even upon fixing other available letters. An allowed fresh tuple consequently has conditional probability at least $4^{-q}$ given the whole past. First use the one-letter bound successively on all fresh tuples, then restrict to the permitted tuples. The same inequality holds for the ratio of its cylinder mass to that of the past in the free limit, by taking limits of the finite-cylinder inequality. The same argument at the seed, restricting the future counts to permitted seed words, also gives positive mass to each such word. Consequently the free limit has positive mass on every allowed finite physical prefix even for variable finite arities.

If $q\le Q$ throughout, the tuple bound has a common positive lower bound $4^{-Q}$. To extend any replacement of a prefix through the sampled future, retain the sampled fresh letters when possible. When necessary, changing any one fresh letter of a forbidden word makes it odd. Two differing consumed inputs thus decrease the number of available disagreements by at least one. With one differing input this number cannot increase. In the last case one input pair is equal, say $cc$, and the other is mixed. The specific fresh tuple all $c$ fits both and gives a decrease, with conditional probability at least $4^{-Q}$. Thus the expected total number of later steps touching any disagreement is at most the initial number of disagreements times $4^Q$, by summing the conditional decreases up to arbitrary horizons. It is finite almost surely. Permanently unconsumed differences require no further repair. Take the countable intersection over all finite prefixes and replacements to obtain the assertion, including both values of every individual name.

**An unbounded-arity order with a different source conclusion.** Begin with a six-name seed. Pair its names. Repeatedly take the first waiting pair for the next knot, give this knot an even number $q_n=2n+4$ of fresh names at its $n$th nonseed birth, pair them, and append these fresh pairs to the end of the waiting list. The number of pairs already waiting is finite at every birth, so each pair is consumed after finitely many births. Each pair meets just its maker and one child. Every fresh list has at least two pairs.

Verify legality at every finite prefix. Within any finite descendant family one can force either parity of its input pair by prescribing its remaining loose letters. Choose one or two mixed outgoing pairs and require all the others equal. Choose the number of mixed pairs so that the desired input parity makes the total odd. A mixed pair excludes the two constant words, so this forces the input parity, and both orientations of that parity extend. For each already consumed pair impose its chosen parity recursively at its child. Distinct child families have disjoint fresh names, giving the assertion by induction, down to directly prescribed loose pairs. At the seed force two pairs mixed and the rest equal. Its word would be nonconstant even, so the full loose list has a missing word.

If one loose name is omitted, any prescription of the other loose letters extends. Root the finite family at the knot with the omitted name. Working toward that knot, each other knot can take its last choice on the pair shared with its neighbor toward the root. Set one name of that pair arbitrarily and the other to make the knot odd. At the root choose the omitted name to make it odd. This includes the one-knot prefix. The all-zero solution is allowed. These are K1, K2 and K3 on the loose names at each prefix. Every allowed physical prefix extends along the infinite order by choosing fresh letters that give odd total together with the inputs at each subsequent knot.

As a finite check, encode each disallowed local word by its single forbidding clause and forget the two shared names at the first use. The canonical `knotlab check` with erasure by forgetting finds K1, K2 and K3 for both the seed (34 of 64 words) and the seed followed by the first eight-name knot (592 of 1,024 loose words).

Fix a nonseed $v$ with $q$ fresh names. Take cutoffs containing $v$, its parent and every one of its children. Delete $v$. All its $q$ outgoing names are now loose incoming names, two at each child. In the count after deletion, the probability that every outgoing pair is equal is at most

$$
  2^{-q/2}\sum_{j=0}^{q/2}\binom{q/2}{j}A^{2j}
      =\big((1+A^2)/2\big)^{q/2}.
$$

This expands the product of the pair-equality indicators $(1+\chi_{\{a,b\}})/2$ and uses (4) on each term. The two original inputs are now loose outgoing names at the parent. Hence (4) bounds the parity moment of **all** $q+2$ sites by $B^2 A^q$. Reinserting $v$ introduces no new name and accepts at least the odd fraction $(1-B^2 A^q)/2$. Consequently, in the actual free limit $\mu$,

$$
  \mu(\text{no mixed outgoing pair at }v)
  \ \le\ \frac{2(29/50)^{q/2}}{1-B^2 A^q}.
 \tag{9}
$$

Each such local event passes to the limit through its finite marginal. The bounds (9) are summable over $n$. By the union bound on the events after $n$, almost surely every sufficiently late knot has a mixed outgoing pair. The same result holds for any even fresh counts $q_n\ge4$ on this paired order with $\sum_n(29/50)^{q_n/2}<\infty$, including $q_n=4+4\lceil\log_2(n+1)\rceil$.

Fix an assignment with this property. Every sufficiently late pair keeps its parity through all finite alterations. Otherwise take the last pair of changed parity among it and its descendants, ordered by creation. Its child lies after the finite exceptional prefix and retains every outgoing pair parity, including at least one mixed pair. Both old and new child words must then be odd. Their incoming parities differ, a contradiction. At every sufficiently late birth, at least one of its just-created loose pairs is mixed. The all-zero solution realizes equality on this pair. The finite-change reading on the entire loose list therefore fails K2 at every sufficiently late prefix, since even the proper two-name projection misses equality.

Every individual name can still change within this same finite-change class. There are only finitely many constant knots, since any with a mixed outgoing pair is nonconstant. Complement all names on the constant knots at once. This is a finite change, sends each such word to the other constant, and changes a union of whole pairs at any other affected knot, preserving odd parity there. For a pair incident to no constant knot, simply flip both its letters, preserving odd parity at its two knots. This covers every name. Thus the failure concerns joint prescriptions, despite full support of the free limit and individual finite changes.

The same arity sequence also admits an order with every finite prescription accessible from every solution. Spend one pair from the newest knot each time and leave the other fresh names there permanently unspent. Its finite prefixes are legal by the same parity and omission arguments. After replacing any given finite prefix, only finitely many later knots consume names changed in the prefix. At each such knot keep its other letters, flipping one of its permanently unspent fresh names if necessary to make the word odd. The repair ends there. This distinguishes dependence of the source property on the order from convergence of the free law on each order.

## An atomless reading from outside every finite list

Return to the waiting-list order with $q_n=2n+4$. Its free law has a sequence of signs measurable outside every finite set of physical names. The distribution of this sequence gives zero probability to each individual infinite sign sequence. As a consequence there are distinct infinite laws on this same order that give exactly the same uniform conditional rule for every finite set of sites.

For a paired name list $P=\{a,b\}$ set $s_P=(-1)^{x_a+x_b}$. Let $D_0(P)=\{P\}$, and form $D_{L+1}(P)$ by replacing each pair of $D_L(P)$ by all the fresh pairs at its child. Let $M_L$ count the knots used in these replacements up to level $L$. At an odd knot the product of its incoming and outgoing pair signs is $-1$, and at a constant knot it is $+1$. Multiplying over these $M_L$ knots cancels each intermediate pair sign twice. Thus, if $C_L$ of them are constant,

$$
         (-1)^{M_L}\prod_{Q\in D_L(P)}s_Q=s_P\,(-1)^{C_L}.
 \tag{10}
$$

There are almost surely only finitely many constant knots. The left side eventually stabilizes at a sign $T_P$. For a definition everywhere use its limit superior on all assignments. For every finite set of physical names all sufficiently late $D_L(P)$ avoid that set, since pair generations are disjoint. Hence $T_P$ is measurable in the sigma algebra generated by the names outside each finite set. This intersection is the tail sigma algebra. Choose one fixed fresh pair $P_n$ at each birth, before sampling any letters. Almost surely $T_{P_n}=s_{P_n}$ for every $n$ beyond the last constant knot, simultaneously for all those $n$.

Fix any actual past, meaning a satisfying assignment on all physical names just before birth $n$. Every such past has positive probability. Each sign of $s_{P_n}$ has conditional probability at least $1/16$ given this past, uniformly in $n$. To see this at a finite chronological cutoff including the birth, pin the untouched old letters in the count of its future completions. Before imposing the present knot, temporarily pin all its fresh letters except one in $P_n$ and a third fresh letter outside $P_n$. Choose the former to give the desired sign, with conditional probability at least $1/4$ by the source contrast, averaging over the third letter. Given this choice, require the third letter to make the whole knot odd, again with probability at least $1/4$. Averaging over the temporary pins gives probability at least $1/16$ to this sign together with an odd word. Conditioning on the present knot being allowed yields the claimed lower bound for the actual count. Its finite-cylinder inequality passes to the free limit. Both signs have the bound, so each has conditional probability at most $15/16$.

For any fixed sequence $t_n$ of signs and any $N$, repeated conditioning on the full past makes the probability that $s_{P_n}=t_n$ for every $N\le n<N+j$ at most $(15/16)^j$. Let $j$ tend to infinity and take the countable union over $N$. Even eventual agreement with $t$ has probability zero. Since $T_{P_n}=s_{P_n}$ eventually almost surely, the tail vector $(T_{P_n})_{n\ge1}$ gives zero mass to each sequence. In particular at least one of its coordinates takes both signs with positive probability, since otherwise the whole vector would be fixed almost surely.

For completeness, take any finite set $F$ of physical names. Given the names outside $F$, let $K_F(a)$ be the fraction of fillings of $F$ satisfying every incident knot that equal the specified filling $a$. It depends only on the other names of the finitely many incident knots. Give it any value where no filling exists, a null event under a law supported on solutions. If $B_0$ specifies any finite list outside $F$, at every cutoff containing those names and all knots incident to $F$, uniform counting gives

$$
   \mathbb E[\mathbf1_{B_0}\mathbf1_{x_F=a}]
       =\mathbb E[\mathbf1_{B_0}K_F(a)] .
$$

Both sides are finite-cylinder expectations, so the identity passes to the free limit. As finite measures of $B_0$, the two sides agree on the generating outside cylinders, hence throughout the outside sigma algebra. Choose a tail event of probability strictly between zero and one, for example a sign at a nonconstant coordinate of the tail vector. Both it and its complement are measurable outside every $F$. Intersecting $B_0$ with either event and dividing by its probability proves the same uniform conditional identity under each of the two conditional laws. They are distinct, being concentrated on disjoint events. The free-cutoff theorem still selects one specific probability law among the laws obeying these local conditional rules.
