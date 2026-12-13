# All the ways to refill the triples, with one intervening loss

**Theorem.** Use [physical causal links](../instrument.md), drawing an eligible first name uniformly and then a legal partner uniformly. Call a loss ordinary when the payment crosses an ordinary mixed triple with an ordinary mixed group of size three through six. The missing table of the acting part must have one total parity and otherwise separate predicates on these and any remaining names. Recognize this from the actual pre-birth table and inputs. If there are several descriptions use a fixed one at the birth, for example the first in physical order. All other work is unrestricted.

Follow a line from one such loss $e$ to the next ordinary loss. Allow either a direct link or **one intervening loss of any other kind**. This limits links on the line, never the number of physical births, affected payments, intervening losses off the line or waiting times. We count every way through simultaneously, including repeated splits and choices made after seeing the entire history.

Use the following test for the intervening loss $f$. Mark the other group's $q=s-1$ surviving names as in the [expiry proof](../information/expiry.md). Mark the six outputs on two marked inputs, spend the one mark on a single and preserve all marks on other payments.

* Inside a separate marked part, or on two marks still in the menu of the receipt $W$ of $e$, allow **every** route. This includes the next loss happening entirely [outside those marks](../replay/outside.md).
* If $f$ spends just one mark there, remove the total by projecting out the untouched receipt $W$. Keep the projected marked predicate and the mixing predicate of $W$ separate. Write $s_*$ for the least size of a factor containing the partner in the remaining unmarked predicate, with no parity condition shared between these factors. Use the whole unmarked remainder except $W$ if necessary. Allow every route with $s_*\le6$. For a larger list give this two-link route the weight $5/(s_*-1)$ instead of one. This is a weight on a proof count. The physical draw is unchanged.

The conditional expected sum of weights arriving at ordinary losses one such passage later is **less than $19/20$**, uniformly over all reachable starting histories. A payment that is already ordinary ends that passage, regardless of how else one could describe it. A direct link uses weight one, with no partner restriction. Thus almost surely **no** infinite line eventually follows these rules with weight one throughout. The statement includes arbitrarily wide preparations [rebuilding the original competition](../paired/successor.md#a-return-involving-actual-new-losses), with any intervening work. It also bounds the cost in large partners on a putative exceptional route.

**Nearest result.** The [earlier first-link price](../../REBUILD-SPLITS-20261213-001/mark/proof.md) bounds the mean number directly requiring an ordinary loss by $8/15$. The [two-list return result](../../REMEMBER-CAUSES-20261213-001/union/both.md) prices specified ways of issuing and enlarging parts. Here we pay for all descendants one further link after an intervening loss, including in the part containing the intervening receipt, without requiring any particular entrance, first payment in a new part or bound on its width.

## What one payment can cost

At each actual $f$ needing $e$, use one unit if it is ordinary. Otherwise charge an upper bound on the conditional expected weighted number of all $g$ needing $f$, including when $W$ has been used by then. In the following calculation, “rate” means probability at the current physical step multiplied by the current total number $N$ of names. All uses of a receipt terminate its own comparison on that very draw.

**Whole part.** If $f$ acts on a menu of size $c$, the expectation of all further services in its entire family before its own receipt expires is at most $(c-2)/2$. Indeed immediately afterwards there are $c-2$ names in that family other than its new six. With $b$ such names, safe service has rate at most $b$, adding four, and expiry has rate at least six, discarding all. Half the live count therefore pays one per safe service in expectation. This even allows services with no causal effect.

**One mark and an outside partner.** Suppose $r$ marks are in the menu of $W$. They have their own predicate apart from the total. This follows by projecting away separately detached parts of fixed parity in the [virtual description](../../REBUILD-SPLITS-20261213-001/mark/divisions.md#actual-and-virtual-parts). Use the least outside list in a decomposition keeping that marked predicate and $W$ separate. There is no uniqueness requirement. At this cross the receipt of $f$ is a fresh mixed group entering only through the total. For the omission of $f$ itself, track the $r-1$ surviving marks of its acting part and the $s_*-1$ survivors of its partner list together. All other predicates in this part are common necessities. As in the [one-list argument](../../REBUILD-SPLITS-20261213-001/mark/proof.md#keep-one-changed-predicate), update the union as one predicate, adding the six on an internal draw and spending one on a cross. A loss restored by withholding $f$ must touch this union. A flip outside that fails its own condition cannot be restored, and the new untouched six can fit either total if only the outside flip is at stake.

For $b$ such names let $i,x$ be the safe internal and single rates. The two uniform endpoint marginals give $2i+x\le2b$. Half the count pays for **every** safe touch, since the drift plus the payment rate is at most
$$
             2i-x/2-3b+i+x=3i+x/2-3b\le0.
$$
After weighting, at most $(r-1)/2+5/2$ suffices. This buys one direct ordinary loss as well, as alternatives at $f$. When the marked predicate is a pure triple, its remaining pair cannot transmit the effect of its own shortening, so only $5/2$ is needed. Indeed its redemption would have to support both equal orientations at the same restored third letter, which is impossible. No restriction is placed on the number of preceding external preparations.

## How one extra protected name pays for overlapping attempts

For each separate marked part of size $m$ keep
$$
                         D(m)=m(m+4)/8.
$$
The [expiry result](../information/expiry.md) supplies a rate of at least eight, although $W$ itself has only six names. Stop with no remaining value when the original comparison becomes sterile. Charge the current loss first if a useful payment makes it sterile. For bounding the drift, use just touches of $W$ and, when its menu has eight names, any other service in that menu as the guaranteed stops. These particular services are never a direct successor.

A separate part has rate $m$. Without division, $D(m+4)-D(m)=m+4$, so that full increase is covered by $8D(m)$. Any actual loss splits the acting part. With children of even sizes at least two and sum $m+4$, the saving from counting the children separately is at least
$$
             D(m+4)-D(2)-D(m+2)=(m+2)/2.
$$
It pays the whole-part price, or the single unit for a direct ordinary loss. Thus we can **keep every earlier opportunity alive** and charge every new one at once. We neither retire a part on the first successful test nor assume that the later uses of overlapping opportunities have independent chances.

## The marks still with the receipt

Let $r$ be their current number, $z$ the other names in this menu besides them and $W$, and $c=r+6+z$. The other parts keep their separate prices. Keep a value $V(r)$ for these $r$ marks. If $r=0$ the comparison is finished everywhere. With $r=1,2$ only already separated marked parts can contribute, and their existing prices suffice by [the low counts](../information/expiry.md). Thus take $V(0)=V(1)=V(2)=0$. Outside services can change $z$, but do not change the single flips of these marks, since $W$ fits either total. A marked payment in a separate part also leaves their projected predicate unchanged by product independence.

At an internal double let $b=r+4$, and at a cross let $b=r-1$. Suppose $t$ of these $b$ marks are now outside the continuing menu of $W$. The new separate parts consist of marks only on that side, as the variables entered through disjoint predicates. Additional unmarked parts detached by the partner do not contribute further successors **of $e$**. When $t=b$ all later contributions from $e$ cease. Otherwise the total new price for these $b$ marks is at most
$$
      A(b,t)=V(b-t)+D(t)\mathbf{1}_{t<b}.
$$
A direct successor must have $t>0$. When $t=0$ every surviving old mark can still flip singly with $W$ and hence with every other name still in that complete menu. No failure on the unmarked side alone could be restored by withholding $e$. Here $t$ is always even.

On a double add $(r+4+z)/2$ when $t>0$. This is the **whole** acting menu price $(c-2)/2$. On a cross add $(r-1)/2+5/2$ when $t>0$. Use upper bounds $I+pz/2$ and $X$ on the resulting charges including $A$, averaged over the double pairs and the single marked inputs respectively. The parameter $p$ bounds the share of doubles giving $t>0$. The following price therefore suffices before the draw,
$$
 B_r(I,X,p)=\max_{z=r\bmod 2,\ \infty}
 \frac{\binom r2(I+pz/2)+rzX}
      {\binom{r+6}2+(r+6)z}.
$$
The denominator counts pairs touching a mark or $W$ here. The missing possibilities are expirations. The ratio of the two affine expressions takes its supremum at the indicated endpoints. The inequality is valid at **each** cut, without conditioning on a later payment type. For every separate part the same receipt expiry can be used simultaneously in its own drift inequality, since all those values disappear together. Adding the inequalities proves the total drift bound through any wait.

### Certificate at every size

For the generic inequality take $p=1$, maximizing the charges at $z=0$ separately over all even $0\le t\le b$. The [exact rational certificate](certificate.py) gives a simultaneous solution $B_r\le V(r)\le D(r)$ for $3\le r\le17$, taking $V=D$ above 17. This directly checks the fractions.

For $r\ge18$ convexity gives
$$
 I\le D(r+3)+D(1)+(r+4)/2,\qquad
 X\le D(r-1)+(r-1)/2+5/2.
$$
Indeed for a nonempty proper separation both arguments in the double are at least one. The no-separation price $D(r+4)$ also fits this allowance. Using these upper expressions, the slack at zero after clearing twice the denominator, and the slack in the coefficients of $z$, are respectively
$$
 r(2r^2+46r+162)/8,\qquad r(2r+13)/8.
$$
Both are positive, proving the tail.

### The first few uses

Keep each of the following early shapes at its own tighter price only until the indicated test. Then revert to the generic prices. Write $T$ for the old names still available, $U$ for the first marked six and $K$ for the second. The [five-name calculation](../paired/successor.md#every-first-and-second-marked-payment) gives the initial predicates. Each column gives the number of payments at each $t$, first for a double and then for a single use with one fixed outside partner. The [finite verification](../replay/shapes.md) checks both old orientations of every representative. On a double with output $Y$ retain the other letters $x$ when both words $(x,0,1+p(Y))$ and $(x,1,p(Y))$ belong, with $Y$ mixed. On a single retain $x$ when both $(x,0)$ and $(x,1)$ belong. Count a name in $t$ if no retained word also belongs after flipping it alone.

| Predicate just before the test | Double counts at $t=0,2,6,12,16$ | Single counts in the same order | Upper price, rounded up |
|---|---|---|---:|
| Two old names after doubling a mixed four | 16,0,0,12,0 | 0,6,2,0,0 | 6.936 |
| Separate mixed triple and five | 10,15,3,0,0 | 5,3,0,0,0 | 6.110 |
| Five doubled, second double on $TT$ | 30,0,12,0,36 | 1,0,12,0,0 | 18.678 |
| Five doubled, second double on $TU$ | 55,0,1,0,22 | 0,11,0,2,0 | 18.157 |
| Five doubled, second double on $UU$ | 78,0,0,0,0 | 13,0,0,0,0 | 16.714 |

For a pure triple, the double releases a mixed even six and leaves one free name. No pair of older names is lost on that double. Its single costs at most $5/2$ with no principal marks left. Thus use $B_3(D(6),5/2,0)$. At a pure four use the first row for a double and the pure triple for a single. A double on five leaves nine marks. At nine the three double types have multiplicities $3,18,15$ and the two single types $3,6$, leading respectively to the last three and first two rows. Average their **already maximized** prices with those multiplicities. At the initial five use that nine for a double and the pure four for a single. These earlier payments at four, five and nine separate no marks, so all three uses of $B$ have $p=0$. A starting payment on two triples instead has zero possible direct successors by the opposite-pair argument.

| Starting marks $q$ | Bound |
|---|---:|
| 3 | $5/6$ |
| 4 | $356/385$ |
| 5 | $80744019401/85667662080$ |

## Iteration without choosing in advance

At each candidate $f$ the charge is decided by its actual prefix. Bound the proper conditional expectation of its future outputs there. Sum the charges on the original tape through a finite horizon. The preceding drift inequalities telescope to the initial price. Increasing the horizon for nonnegative counts includes every candidate, even when different candidates use the same later birth. Counting a path repeatedly can only increase this upper bound. At each actual ordinary endpoint, restart on its own prefix. Conditional expectation gives at most $(19/20)^j$ for the sum of products of the weights through $j$ passages. In particular the chance of even one undiscounted path of this length is at most that quantity. Countably many possible finite starts prove the eventual exclusion.

More generally an infinite line of these passages would almost surely have to satisfy
$$
 \liminf_{j\to\infty}\frac1j\sum_{\text{discounted crosses through passage }j}
     \log((s_*-1)/5)\ \ge\ \log(20/19).
$$
For any fixed smaller exponent the probability that some path beats it at depth $j$ is bounded by a summable geometric sequence, by the expected sum just proved. Take a countable sequence of exponents approaching the bound. This applies to the existence of a line selected in hindsight. The weights describe a necessary cost, not probabilities of the individual payments.

Two possibilities remain. The succession may repeatedly have **two or more consecutive nonordinary losses**, or a cross can bring in a sufficiently large other predicate. The [prepared partner](../../REMEMBER-CAUSES-20261213-001/union/stock.md) is a physical reason to keep this second possibility. The proof does not say the new price can be set to one there. No claim of independence between continuations has been used.

    prlimit --as=134217728 -- python3 -B research/RENEW-CAUSES-20261213-001/renewal/certificate.py

## Length with growing preparation

The [paired-history length result](../paired/lines.md) allows a stronger upper bound on the class of paths. Keep its same first payment after $G$, a cross of an original triple with an intact ordinary six, with the restored watch on the triple. Subsequently allow any full-weight passages of this proof. The expected number of possible first payments over the whole history is at most $C\log(2+r)$ by the [wait calculation](../paired/wait.md). At each such payment use the conditional bound just proved. Thus the chance of even one such start followed by $j$ full-weight passages is at most
$$
                 C\log(2+r)(19/20)^j .
$$
Each passage has at most two links. A terminal incomplete passage can add at most one more. The earlier lower construction uses only direct ordinary links. It follows that the largest length in this enlarged class still has order $\log\log r$ with probability tending to one under uniform eligible first names followed by uniform partners. No uniform estimate on producing $r$ paired groups from an earlier fixed loss enters this conditional result.
