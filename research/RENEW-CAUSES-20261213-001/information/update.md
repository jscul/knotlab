# What to retain about a historical payment

**Standard statement.** The actual missing relation and one set of exceptional words for each still-testable earlier loss suffice to decide every possible immediate direct successor, update the comparisons after the actual draw, and propagate the ancestry of the losses actually paid. An empty exception set certifies permanent direct sterility from the present cut. The [matched construction](proof.md) shows that these answers can encode arbitrarily many independent bits on one exactly identical named present.

**Nearest known result.** The [two-completion law](../../EIGHT-MAKERS-20261211-001/proof/identities.md) updates the actual relation. The [previous matched histories](../../REMEMBER-CAUSES-20261213-001/merge/proof.md) separate particular later intervention answers behind that relation. Here a separate retained set describes each unpaid comparison at every cut and gives the exact menu of possible next direct successors.

## One omitted birth

Write $e=(x,y)\to H$. The two inputs are ordered for this record only. Let $C$ be every actual available name except the six in $H$. Until the first use of $H$, the omitted tape has exactly $C,x,y$ available, and $|C|$ is even. The missing relation on either tape is invariant under complementing every letter and has fixed total parity. These two properties hold at the seed and are preserved by the two-completion update, which flips the total parity at each payment. If $t$ is the omitted total, a word $c$ on $C$ determines $x+y=t+p(c)$. All sums are modulo two.

Let $P(c)$ record acceptance by the **omitted missing relation** with $x=0$ and $y=t+p(c)$. The other restored orientation belongs to that relation precisely when $P(\bar c)$ holds. Write

$$K(c)=P(c)P(\bar c),\qquad E=\{c:P(c)=1,\ K(c)=0\}.$$

The paid missing relation is exactly

$$M(H)[p(H)=1+t+p(c)]K(c).\tag{1}$$

At the birth this is the two-completion formula. At a later payment $f=(a,b)\to W$ on common names, update a predicate $D$ by

$$ (L_fD)(z,w)=M(w)\,D(z,0,1+p(w))\,D(z,1,p(w)),$$

where the last two arguments refer to $a,b$. Apply this to $P$ and $K$ and increase $t$ by one modulo two. The old two orientations have the same sum, hence the same restored values of $x,y$ at fixed $c$ parity. The operation commutes with intersection and global complement recoding. This proves (1) at every cut. It also proves that every actual allowed payment avoiding $H$ remains legal in the omission. If an input from $H$ is used, the literal comparison ends at that payment. For a new loss $f$, initialize its own $P$ from the actual **pre-payment** relation by the same formula for the restored input values.

Both parities admit a mixed six. Consequently $K$ is the projection of the actual missing relation onto $C$, and $P=K\cup E$. Either store $P$, or store only $E$ and reconstruct $K$ from the actual state. Reversing the input order is an allowed change of bookkeeping when the corresponding slices are recoded. With an order fixed, the actual state, one exceptional set and the known total recover the complete omitted predicate. No claim of minimal representation for predicting permissions is needed.

## All candidate next losses at once

For a pair $f$, let $\tau_f$ flip its two letters. A pair is offered by $D$ precisely when $D$ contains $z,\tau_f z$ for some $z$. For disjoint pairs $f,m$, a joint witness is one word $z$ for which

$$z,\quad\tau_f z,\quad\tau_m z,\quad\tau_f\tau_m z\quad\hbox{all belong to }D.$$

The watched pair $m$ is offered after actually paying $f$ precisely when this joint witness exists before paying it. The physical proof takes the two backwards completions for $f$ on each of the two rows for $m$. Conversely choose a mixed receipt with the parity of the common input sum plus one. The untested letters and the receipt keep a single setting throughout.

Thus the complete test for $e\to f$ at this cut is that **some** disjoint watched pair $m$ satisfies all three conditions below.

1. Both $f$ and $m$ use common names and are offered in $K$.
2. There is no joint witness for them in $K$.
3. There is a joint witness for them in $P$.

For $K$ this holds because all four rows have the same common parity, so (1) supplies the same setting on $H$. In the omitted relation a witness with restored $x=1$ can be complemented to give one with $x=0$. The other restored letter is fixed across the four rows by parity. Condition 3 supplies the required precondition for $m$ on the omitted tape as well. Non-common test names would have no matched comparison. Pairs $m$ disjoint from $f$ are exactly the old pairs that remain available after $f$. Taking the union over such $m$ counts target payments once even when many distinct meetings are restored.

If $E$ is empty then $P=K$ under every further receipt-preserving payment. The last two conditions can never both hold. Spending the receipt ends eligibility altogether. More generally (1) characterizes the empty-set case by equal omitted sections under flipping the two restored inputs together at every common exterior. This is a sufficient test for permanent sterility. A complete converse characterizing all sterile cases by immediate comparison of $E$ to the empty set has not been established here.

## Retrospective lines

At each actual birth $f$, determine its actual losses among surviving old pairs. Apply the three conditions to the **pre-payment** records, retaining all qualifying predecessor identities and, if wanted, the restored pairs. If $f$ is a loss, give it the ancestor set consisting of $f$ and the union of the ancestor sets of these predecessors. Induction on the paid chronology proves that set contains exactly the births having a realized line of direct losses to $f$, including the zero-length line. For one designated initial birth a single reachable flag per recorded loss suffices in place of the sets. Then update the unexpired records, discard any expired at this payment, and initialize the new record when needed. Already transferred ancestry remains on its recipients. Previously stored ancestry sets answer retrospective queries about past payments; for predicting future continuation it suffices to retain that ancestry with active records. An empty $E$ permits retiring the corresponding direct comparison early.

This is finite bookkeeping at each finite cut. The future draw remains random. Where $\mathcal F$ is the set of qualifying next payments, uniform legal pairs give $|\mathcal F|/|\mathcal L|$, for the actual menu $\mathcal L$. Uniform eligible first names give the sum over qualifying unordered pairs $\{a,b\}$ of $(1/\deg(a)+1/\deg(b))/n_{\rm elig}$. These expressions price a realized next step without selecting it. Finite continuations can similarly be searched to a specified depth. A positive finite witness can be found by enumerating depths. The register supplies neither a uniform horizon for such witnesses nor an infinite-line probability.
