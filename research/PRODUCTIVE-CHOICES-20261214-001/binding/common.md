# What a common sequence can transmit from separate predicates

**Standard statement.** Suppose inputs $x_1,\ldots,x_m$ range over a full product and the matched initial missing relations have the form

$$
[p(z)=t]\prod_{i=1}^m I_i(z_i;x_i)\prod_h B_h(z_h).
$$

The named lists at this cut are disjoint. The predicates can be arbitrary. The bit $t$ is common across input values. Follow *exactly* the same legal payments on the same names for every input, allowing arbitrary selections among old names and earlier common receipts. The same type of expression holds afterwards. Each factor then depends on at most one original input. Every proposed payment across two factors has rectangular truth set in the input choices of those factors. With an untouched ordinary mixed spare of size at least three, every proposed payment within a factor also depends on at most one input. In particular a single named proposal cannot read three essential inputs along such a common continuation.

**Nearest known result.** The [separation law](../../EIGHT-MAKERS-20261211-001/proof/identities.md#separated-choices) concerns exact products of missing predicates of individually fixed parity. Such parts can never meet again. The expression above retains a *shared* total parity. Groups that admit single flips can still meet, but the birth does not assign a two-input predicate to the new six.

To prove closure, for a payment within one factor use the two-orientation rule on that factor, with $p(\text{old pair})=1+p(W)$. Enlarge just that factor by its new six $W$ and require $M(W)$. Its dependence on the associated input stays the same. For a payment $(u,v)$ across factors $I,J$, the two backward orientations test both bits of $u$ and both bits of $v$. The exact respective survivors are

$$
(I|_{u=0})\cap(I|_{u=1}),\qquad
(J|_{v=0})\cap(J|_{v=1}).
$$

The new $W$ has only $M(W)$ and common total parity. These formulas also hold for two factors with the same input label. In both cases the new total is $t+1$. Empty lists or constant factors can be retained. Legal histories give nonempty missing sets for each full input. Induction on the common sequence proves the assertion independently of whether any of these artificial factor labels is a minimal physical part.

For a proposed payment across two factors, each chosen slot must admit a local one-slot flip. This is necessary. Conversely choose local witness pairs, fix all other factors to any supporting assignments, and choose one orientation of each marked bit. Each local flip pair contains both bit values, so the starting assignments can be oriented to meet the common total. Flipping both marked bits preserves it. Existence thus requires exactly the conjunction of two separate local properties. If a factorization came from two private bits, neither the complement of a nonconstant two-bit conjunction with three accepting input pairs, nor XOR, can be read by another such single cross. A cross is still able to select *one* of four inputs. For two slots in the same factor the local two-flip witness has a fixed parity. A spare with both parities fits the total. If the proposed slots are both in the spare, an ordinary mixed group of size at least four has such witnesses of either parity: exchange two opposite bits, and fit either parity on the rest. At size three, exchanging opposite bits already leaves the last bit to fit either parity. If just one proposed slot is in the spare, use the preceding cross argument.

The spare qualification for the within-factor conclusion is real. As an algebraic example on four marked slots, allow all even words and the two odd words $0001,1110$. A flip of the first two slots works only at even parity. On each outside two-slot list require parity $x_i$, with common total zero throughout. Every input has a nonempty missing set, and the marked two-slot test now gives the parity of *all* the inputs. This example concerns arbitrary predicates in the stated lemma; physical reachability of this illustrative table is not needed or asserted. Another sufficient condition at a queried factor is an adjustable outside total just for that test. An arbitrary initial global coupling, different initial total bits, input-specific further payments, variable-length or adaptive tests, and nonexistent input names do not meet the hypotheses.

In [the direct realization](proof.md) the paid $J_{ab}$ changes the identity of *both* physical payers as the input changes. It is precisely this change in the continuing history that the common-sequence premise excludes. Its fresh receipt, viewed in isolation, has the same ordinary mixing condition as every cross between these sectors. The later active sixteen uses the survivors of the previously paid alternatives.
