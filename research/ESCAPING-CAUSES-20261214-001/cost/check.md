# First-double cost and a prefix bound for the retirement observation

The observer marks a newly issued six and follows it until the last marked name or pair pays. The output is the entire current relation in the part of that payment's new issue, with that issue marked and its names considered up to one renaming. Elapsed counts and discarded surroundings are excluded. The drawing is a uniform eligible name followed by a uniform legal partner. The [frozen question](../plan/bits.md) allows any initial prior independent of future draws.

## Checking the charged size

If the first four marked uses are singles, the last two original names are an independent opposite pair. Their compulsory payment produces the same separate mixed even six under every outside continuation. Charge zero to this case. Otherwise charge \(s-b\) at the first marked double, where \(s\) is its whole paying menu and \(b\) is a fixed offset. The cost without offset is the expected paying size weighted by reaching this double.

Before this double, all \(r\) remaining original names span one part of even size \(s\ge r\). Given a hit on a marked name at a specified cut, the fraction of hitting pairs that are doubles is
\[
 p_r(s)=\frac{r-1}{2s-r-1}.
\]
At fixed cut every unordered pair in the part costs \(2/[N(s-1)]\), with \(N\) eligible names, and there are \(\binom r2\) doubles and \(r(s-r)\) singles. The same conditional calculation applies at each possible first hit, after summing every intervening history. The next hit is almost surely finite because each retained name keeps first-draw probability at least \(1/(N+4j)\) after \(j\) further births. With \(u\) a bound after a single, the cost at a first hit is at most
\[
 F_r(s)=p_r(s)(s-b)+(1-p_r(s))u.
\]
Its derivative has the sign of \(2(u+b)-r-1\). For \(b=0\) and starting the induction from zero at \(r=2\), the maxima over even sizes give \(2,4,6,17/2\) at \(r=3,4,5,6\). This checks the original relaxation. The last two entries are suprema at large sizes. Charging the two-name redemption would give a different bound.

## Use the newest six after a single

Immediately after a single the residual mark and the new receipt are both mixed and enter the rest of the relation only through their combined parity. This is the [two-completion calculation](../../CROSSED-RETURN-20261214-001/marked/passive.md#four-single-payments-give-a-common-return). Until a payment touches either group, this form persists. For \(r\ge3\), a marked name can flip with a receipt name while keeping the other letters of each group mixed. The combined parity stays fixed. Both groups therefore stay in one current part until this joint first touch.

At that touch the fraction involving a marked name is
\[
 a_r(s)=\frac{r(2s-r-1)}{(r+6)(2s-r-7)},\qquad s\ge r+6\text{ even}.
\]
The numerator and denominator count unordered pairs touching the mark and touching the union, respectively, multiplied by two. If the next union hit uses a mark, its future charge is bounded by \(F_r(s)\). A hit avoiding the mark can be bounded by the general fallback \(B_r=\sup F_r\), even if it splits the part. Thus immediately after a single we can use
\[
 J_r=\sup_{s\ge r+6\text{ even}}\{B_r+a_r(s)(F_r(s)-B_r)\}.
\]
Use \(u=J_{r-1}\) at the next stage. The expectation includes every competing birth. All relevant first hits occur almost surely, and the affine quotients above reach their suprema at the least admissible size or in the limit at infinity.

| Offset \(b\) | \(B_3\) | \(J_3\) | \(B_4\) | \(J_4\) | \(J_5\) | Initial bound \(B_6\) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 2 | \(5/3\) | 4 | \(11/3\) | \(17/3\) | \(49/6\) |
| \(3/2\) | \(5/4\) | \(7/6\) | \(8/3\) | \(8/3\) | \(14/3\) | \(43/6\) |
| \(25/16\) | \(39/32\) | \(55/48\) | \(127/48\) | \(127/48\) | \(223/48\) | \(343/48\) |

For example at offset zero the assisted expressions for \(r=3,4\) reduce to \(2-(s-4)/(3(s-5))\) and \(4-2(s-4)/(3(2s-11))\). Both increase to the displayed values. The original \(17/2\) bound loses charge by forgetting the fresh receipt at these two stages. Neither calculation establishes a maximizing reachable history.

## Sufficiency, including every residual original name

At the first early double, store the complete normalized part just before that payment, with the original names that still survive marked as a set. The [normalized description](../../OLD-MEETS-NEW-20261212-001/general/proof.md#what-follows) specifies the full relation by a tree, the four site types and its named leaves. Changing places follow from the branch sizes. The local parity targets and the link signs follow from the site types. The [normalization identities](../../TWO-COUNTS-20261212-001/reduced/normal.md) preserve the whole relation. No site carries an uncoded exterior choice.

At the stopping payment, conditional on the designated pair being a double, choose its pair uniformly among the surviving marked names. This remains its law conditional on the unlabelled code, since it holds at every pre-hit cut. Applying the law gives the post-payment relation and the remaining marks. No previous output has to be remembered in order to apply another birth. A code for the four-single branch can produce the separate even six directly.

The residual originals remain interchangeable even after the first double. Their transpositions fixed every consumed name and preserve each intervening update. If two residual originals were in different current menus, transposing them while fixing a partner of one would contradict the common menu relation. Thus they are always in one part, until zero marks remain. One can continue by retaining only that part through later splits, and at the final use take the part containing the new issue. A simulator retaining every descendant part of the paying part would also be sufficient. The next hit inside any still untouched retained part is uniform on its pairs regardless of its global waiting time, and other parts never rejoin it. Hence the same code yields one output law for every initial state that could generate it. Time, name order, identities before the cut and the amount of exterior work contribute no side information to this output law. The code describes a conditional law without selecting any physical payment.

## A prefix code below 38 bits in mean

Root the normalized tree at a marked leaf and omit that leaf, remembering that it is marked. Order the children and give the surviving leaves traversal indices. Canonicalize by taking the least resulting description. With \(n=s-1\) remaining leaves, every internal site in the rooted tree has at least two children. Each takes one of four types. Every leaf takes one of two symbols for its mark. Include even the resulting plane trees that violate physical constraints when counting possible descriptions.

Let \(T(x)\) count all these plane trees by leaves. The recursive count is
\[
 T(x)=2x+4\frac{T(x)^2}{1-T(x)}.
\]
At \(x=1/36\), counting successive bounded depths by iteration from zero gives \(T(x)\le 1/10\), since \(1/10\) is a fixed point. The one- and two-leaf counts are 2 and 16. Every early-double code has \(n\ge3\). Consequently the sum of \(36^{-n}\) over possible nonreset descriptions is at most \(1/10-2/36-16/36^2=13/405\).

Reserve a one-bit code for the reset case and give an early-double description of size \(s\) length
\[
 \ell(s)=\left\lceil(s-25/16)\log_2 36\right\rceil-1.
\]
The sum of \(2^{-\ell}\), including the reset, is at most
\[
 \tfrac12+2\,36^{9/16}\tfrac{13}{405} < \tfrac{404}{405} < 1.
\]
For the strict inequality use \(36^9 4^{16}<31^{16}\). The countable Kraft construction from increasing lengths applies because there are finitely many codes at any specified length. The ceiling-minus-one makes each early code's length at most \((s-25/16)\log_2 36\). The mean-length bound and the charge table give
\[
 H(Z)\le 1+\frac{343}{48}\log_2 36 <38\quad\text{bits}.
\]
The final inequality holds since \(36^{17}<2^{88}\). Alternatively, assign each nonreset description mass \(36^{-(s-3/2)}\) and the remaining mass to reset. Its reset mass is at least \(109/135\), so cross entropy gives \(H(Z)\le\log_2(135/109)+(43/6)\log_2 36<38\). These bounds cover all priors and say how much one new observed state can reveal, rather than how many distinct input histories or output laws exist.

The starting choice, this stop description, and the observed new relation form a Markov chain. Data processing transfers the bound to mutual information between the initial choice and one output. Repeating the observation gives a Markov chain on complete local marked relations. The [common two-retirement return](../../CROSSED-RETURN-20261214-001/marked/passive.md#consequences-at-equal-generation) of mass \(\delta=32/765765\) then multiplies the information bound by at most \((1-\delta)^{\lfloor(d-1)/2\rfloor}\) at the \(d\)-th retirement. This follows by revealing the independent analytic coin for the common reset and using data processing on its other outcome. The proof applies to one present local output and priors chosen before drawing. It allows unbounded support or entropy of the initial state. It gives no uniform per-output-length guarantee and no one-bit capacity conclusion. Retaining a time record, allowing a choice of marks made after seeing future draws, or conditioning on an individually selected rare output changes the question.

## Exact arithmetic check

```bash
ulimit -v 262144
/usr/bin/time -f '%e s, %M KiB' timeout 10s python3 -B research/ESCAPING-CAUSES-20261214-001/cost/check.py --bound 12
/usr/bin/time -f '%e s, %M KiB' timeout 10s python3 -B research/ESCAPING-CAUSES-20261214-001/cost/check.py
```

The script checks the affine-quotient extrema, evaluates the uncombined rational formulas through the chosen even size, and checks the tree series and Kraft inequalities with integer arithmetic. The pilot through 12 took 0.02 seconds and 12,440 KiB. The check through 64 took 0.02 seconds and 12,416 KiB. These are arithmetic checks of the proof. The affine-quotient argument covers all even sizes.
