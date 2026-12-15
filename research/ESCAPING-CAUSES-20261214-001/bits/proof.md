# A finite information bound for a complete retirement

Let \(X\) be any random choice of a reachable finite past with a fresh six marked, or any information about that past. From its chosen start draw an eligible first name uniformly and then a legal partner uniformly. At the birth that spends the last one or two names of the original six, let \(Y_1\) be the **whole current missing relation of the part containing its issue**, with the new six marked, up to one renaming. Define \(Y_d\) by applying this passive rule \(d\) times along the same physical history. Random choices used to select the past may not anticipate the future draws. Under every such prior,

\[
   I(X;Y_d)\ \le\ \frac{121}{2}
          (1-32/765765)^{\lfloor(d-1)/2\rfloor}\quad\text{bits},
                   \qquad d\ge1 .                                    \tag{1}
\]

This estimate is uniform in the old part size, the number of different histories under consideration, and the entropy of the input. In particular it applies to an arbitrary prior over the different newest roles in a **fixed whole unmarked state**. The constant comes from an explicit code. It is an upper bound, with no claim here that the channel can transmit even one full bit. [Frozen observation](../plan/bits.md)

## What to describe when the old six starts to pay

All pairs in a physical permission part are legal. Other parts factor from it in the missing relation, cannot supply partners, and have autonomous local futures under this drawing. If the part divides, one can simulate every part of its family using the same drawing among that family's eligible names until the appropriate issue is observed. The resulting local birth order has the correct law whatever happened in the old exterior. Every available name is eventually spent almost surely, since its conditional first-name probabilities \(1/(N+4j)\) have divergent sum. [Complete parts and their parity](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) · [Family service law](../../EIGHT-MAKERS-20261211-001/names/proof.md#waiting-for-a-local-choice)

Initially the marked six \(R\) appears as \(M(R)F(p(R),e)\) in the missing relation. Here \(M\) is mixing, \(p\) is parity and \(e\) contains all other names. Work outside \(R\) preserves this form. If a payment takes just one member with an outside name, both old orientations must work, so the new residual \(R'\) must itself mix. The two old orientations inspect its other contribution only through \(p(R')\). Explicitly, with issue \(U\), old marked payer \(x\) and outside payer \(y\), one has \(x+y=1+p(U)\). In the two completion conditions substitute \(b=p(R')+x\). They depend on \(p(R')+p(U)\) and the surviving exterior. Thus the same form on the residual originals holds through any number of singles, including after arbitrary intervening births. The residual names are interchangeable, and while at least two remain they can meet one another by exchanging opposite letters in a mixed word. Consequently they are in one current part until the first double in two residual originals. A newly issued six elsewhere can separate or be spent during a wait; the proof uses the part that exists at the actual hit. [Two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Single-use and interruption checks](../../CROSSED-RETURN-20261214-001/profiles/passive.md)

After four consecutive single uses of the originals, the two that remain must mix. Their parity is fixed at one and their two opposite orientations are interchangeable, so they are an independent opposite pair. Their eventual payment issues a separate mixed even six \(E\). In this case \(Y_1=E\) exactly. Otherwise let \(D\) denote the event of a first original double **before** four single uses, and \(S\) the size of its paying part just before that double. Set \(S=0\) off \(D\). We need only this part and which of its names are still originals. The distribution of \(S\) includes the probability of reaching this double.

## Expected size charged to the first double

Suppose \(r=6,5,4,3\) originals remain before their first double. Given the entire prefix immediately before their next hit, and given that this next draw hits them, each unordered pair incident to them in their current part of size \(s\) has the same weight. Indeed its global chance is \(2/[N(s-1)]\). The exact conditional double probability is

\[
          p_r(s)=\frac{\binom r2}{\binom r2+r(s-r)}
                =\frac{r-1}{2s-r-1}.                                \tag{2}
\]

Here \(s\ge r\) is even. The physical missing relation is invariant under complementing every letter. Every independent projected part is therefore complement-invariant and has fixed parity, which requires even size. This gives \(s\ge4\) when \(r=3\). We allow every possible change of \(s\) before this hit.

An upper bound \(F_r\) on the expected charge starting with \(r\) originals satisfies \(F_2=0\), with the choices in the table below. At a double the charge is exactly \(s\). At a single the future conditional expectation is at most \(F_{r-1}\), including when that single changes the part. Hence it suffices to bound \(p_r(s)s+(1-p_r(s))F_{r-1}\) at *each* possible pre-hit cut. Summing over all waiting prefixes uses the actual conditional hazard at each cut. A hit eventually occurs, so no censored probability is discarded.

| Originals remaining \(r\) | Upper bound \(F_r\) | Maximizing size in the bound |
|---:|---:|---|
| 2 | 0 | The four-single case already determines the output |
| 3 | 2 | \(s=4\) |
| 4 | 4 | \(s=4\) |
| 5 | 6 | Limit as \(s\) increases |
| 6 | \(17/2\) | Limit as \(s\) increases |

For the algebra, write the expression as \(F_{r-1}+(r-1)(s-F_{r-1})/(2s-r-1)\). Its derivative in \(s\) has the sign of \(2F_{r-1}-r-1\). This proves the four entries over all admissible integer sizes. The bound permits different sizes at successive hits. Its maximizing sequence need not be physically attainable. In particular \(\mathbb E[S\mid\text{any fixed starting past}]\le17/2\).

## A prefix code and a sufficient observation

Call the following random description \(Z\). Give it the single bit 0 on the four-single case. On \(D\), begin with 1 and encode the full normalized local relation of the \(s\) names just before the double, marking **all** \(r\) remaining originals. No other previous name or part is included.

The all-history reconstruction covers every such local relation. With \(s\ge4\) its reduced tree has \(s\) named leaves and internal sites of degree at least three. Each internal site has one of four types: ordinary parity, exactly one zero, four invariant places with zero excluded, or changing places with two rows excluded. Branch sizes determine the changing places. The local targets and opposite or equal link conventions are fixed by the types and their neighbors. Thus tree shape, site types and leaf identifications determine the exact missing relation. The case of the lone opposite pair has already been treated by the zero branch. [Complete reconstruction and signs](../../OLD-MEETS-NEW-20261212-001/general/proof.md#what-follows) · [Local table conventions](../../TWO-COUNTS-20261212-001/reduced/normal.md)

Root the tree at an internal site and order the children, then give its leaves temporary names in traversal order. Among legal choices take the lexicographically least complete description. With \(t\) internal sites the degree sum gives \(t\le s-2\). Record its rooted ordered shape with one opening and one closing bit for each of its \(s+t\) nodes. Stop parsing the shape at the closing bit of its root. Then record two bits for each internal type in traversal order and one bit per leaf to designate the surviving originals. The shape already gives both counts. This is a prefix code, including the initial bit distinguishing its two branches. The branch beyond the 1 costs

\[
               2(s+t)+2t+s=3s+4t\le 7s-8 .                          \tag{3}
\]

The exponent in the corresponding count of descriptions is linear in \(s\). No order of old physical names is coded, and no claim about efficient decoding is required. By the prefix-code inequality the countable description entropy is at most its mean length. For example, assigning each used codeword a mass proportional to \(2^{-\ell}\) and applying the log-sum inequality proves this directly even for infinite input support. Equations (2) and (3) give

\[
                 H(Z)\le 1+7\mathbb E[S]\le 121/2\text{ bits}.       \tag{4}
\]

Conditional on a double in the recorded part, its payers are a uniform pair of the designated \(r\) names. This follows at every prefix from their identical pair prices. The code is chosen from the pre-payment relation and residual subset alone. Therefore this sampling law persists after conditioning on the code and needs no additional input specifying the particular double. Apply the birth and track the \(r-2\) still surviving originals through every subsequent local draw. The decoder simulates the whole paid family if it divides, then retains precisely the new part and six at the last use. All other original names were spent before the recorded double. The rule and the weighting commute with the temporary renaming. This constructs one probability kernel from \(Z\) to the required output, valid conditional on every starting choice \(X\). The zero branch outputs \(E\) directly. Hence \(X\to Z\to Y_1\) is a Markov chain and \(I(X;Y_1)\le H(Z)\). Even if the final relation has many more names than the part encoded, its later random growth carries information about the past only through this sufficient description.

## Successive retirements

Write \(P\) for the autonomous transition on complete local marked relations. The proved common two-step return gives

\[
       P^2(y,\cdot)=\delta\,\delta_E+(1-\delta)R(y,\cdot),
       \qquad \delta=32/765765,
\]

for one probability kernel \(R\). Represent this transition with a fresh independent coin. Its first outcome always gives \(E\). Its other outcome applies \(R\) to \(y\). Even if the decoder were also shown the coin, the mutual information about \(X\) after these two steps is at most \((1-\delta)I(X;Y_d)\), by conditioning on the coin and data processing for \(R\). With the coin hidden the bound still holds. One ordinary step cannot increase mutual information either. Starting with (4) proves (1), independently of whether the initial entropy was finite. Future local observations generated from \(Y_d\) by the same unclocked rule obey the same bound. The analytic coin does not select any physical birth. [Uniform two-retirement result](../../CROSSED-RETURN-20261214-001/marked/passive.md#consequences-at-equal-generation)

For example, (1) is strictly below one bit by generation 200,001 for **every** prior. There are 100,000 two-generation factors then, \(100000\delta>33/8\), and \(e^{33/8}\ge e^4(1+1/8)>121/2\). The last inequality already follows by summing the first ten terms of the exponential at four. This numerical cutoff is sufficient and need not be sharp.

The estimate applies conditional on any initially supplied information, by applying it separately to each resulting prior, provided later draws still follow the specified law. In particular it bounds \(I(\text{old role};Y_d\mid\text{old unmarked part})\). Writing \(Y_d=(H_d,R_d)\) for its unmarked part and current role, the information chain rule gives the same upper bound on \(I(R_0;R_d\mid H_0,H_d)\), averaged over the unmarked outputs \(H_d\). Conditioning separately on one rare specified output part can change that bound. The [matched-role examples](../../AFTER-RESET-20261214-001/successor/guarded.md) prove a strictly positive signal at the first retirement. They can give arbitrarily many different response distributions while one observed output still has limited mutual information. The earlier one-bit result for fillings inside one six at a fixed exterior is a different experiment.

## Why the clock and discarded surroundings matter

The conclusion changes if the sole additional observation is the **number of elapsed global births** \(D_N\) to that retirement, starting at a global population \(N\). While any one original name survives, its exact hazard per global birth is \(2/(N+4j)\) after \(j\) births. It is equally exposed as first or second payer because its part is complete. Thus its chance of surviving \(m\) births is \(\prod_{j<m}(1-2/(N+4j))\). In particular the chance that it pays within \(\lfloor N/32\rfloor\) draws is at most \(1/16\) by the union bound. For an upper tail use \(1-x\le e^{-x}\) and sum over all six names. The left Riemann sum for \(2/(N+4j)\) dominates its integral. Consequently

\[
 \Pr(D_N\le N/32)\le1/16,\qquad
 \Pr(D_N>m)\le\frac6{\sqrt{1+4m/N}}.
\]

The waiting count lies in \((N/32,2304N]\) with probability at least \(7/8\). Choose any finite number \(M\) of reachable starting sizes so widely separated that these intervals do not overlap. They can all have one complete part and an actual newest six. From the first seed payment, cross a slot of each of the two newest mixed groups, always leaving both shortened groups with at least four names. Every prefix has only mandatory mixed groups at one total and all pairs meet. This supplies arbitrarily large starting sizes with the same eight-name law. Give the \(M\) choices equal prior mass. The interval decoder using only the elapsed count recovers the initial local size with error at most \(1/8\). Conditional on its success flag there are at most \(M\) possibilities on errors and one on success, so \(I(X;D_N)\ge(7/8)\log_2 M-1\). There is **no universal prior-independent information bound with this clock retained**.

Even the unmarked size of the entire global roster at retirement, without a time record, is \(N+4D_N\). With probability at least \(15/16\) it lies in \([N,9217N]\). Widely separating the starting sizes again gives unbounded information. Both controls vary the starting size. They leave the fixed-common-present question about the capacity of an old role separate. The uniform bound (1) is about a new **local** relation observed when its last original name or names pay, with all elapsed global counts discarded.
