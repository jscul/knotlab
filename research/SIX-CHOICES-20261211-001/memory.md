# What cannot meet again, and what an offer list forgets

These are statements about the [declared decision](instrument.md). In particular every new shared name is hidden. One can compute the current offer list directly from two missing words. We ask what a procedure must retain **to give the next offer list** after seeing the chosen write.

## A separation which cannot be undone by the next binding

Suppose the missing words of a binary binding are a nonempty product $H_1\times\cdots\times H_b$ on disjoint sets of names. The product need not be the finest one. This is a restriction on **missing** words. The allowed words are those in which at least one of the factors fails its own test. Their proper projections are all free. There are no independently observed allowed-state bindings on the factors.

Let a new single binary knot take $k\ge 1$ old inputs. All other names of the new knot are fresh. Fix every observed letter outside the $k$ inputs. The old and new constraints must together exclude all $2^k$ input words for the trial to rule out this observation. By K2 each excludes at most half, pairing assignments by a one-letter flip. In fact equality for one side forces it to exclude a parity class. It must take one end of every pair for **each** possible one-letter flip, so membership alternates along all such changes.

On a factor hit at $k_i>0$ places, at most $2^{k_i-1}$ input words are excluded there too. Otherwise, with the other factors set to any of their missing words, two old missing words would differ at just one name. If inputs touch two or more factors, at most a quarter of all input words are excluded on the old side. The two exclusions cannot cover all inputs. **The trial gives every exterior word.**

A successful trial must therefore take all its old inputs in one factor. The other factors remain unaltered, since a failure of extension requires every one of those factors to be in its missing set, and once that holds the shared-input calculation concerns the touched factor alone. This gives the new factorization directly. Iterating, two families separated this way, including the names their own moves later introduce, never meet again by this operation. This also holds if the number of old inputs varies. It does not cover keeping a shared name observable, an extra constraint between the factors, or changing the permission criterion. The counting argument is specific to binary inputs and a single new K2 relation per write.

## One common write can disclose an entire matching

Take a chain of knots in which each step uses two names of the newest knot. Leave two groups of four, one at each end, and $m$ groups of two between them. The [exact update](proof/proof.md) gives a missing word precisely when all groups have half ones except one group with one more or one fewer. Every pair is offered. In particular two groups can exchange that exception by changing one letter apiece. These statements also follow by induction from the seed: using two letters of opposite values keeps the exception among the earlier groups, and using both equal alternatives transfers it to the fresh four.

Reserve one name at each end. Let those two meet. Any two missing words justifying this meeting must exchange the exception between the two ends. Changing one letter at either end cannot preserve half weight there. Conversely each choice of ordinary words on the intermediate pairs occurs with the same possible missing words on the ends, independently. The next missing set therefore has a separate factor $\{01,10\}$ on **each intermediate pair**. On their combined names the new menu is exactly that matching: exchanging both letters within a pair works, and a one-letter change in each of two factors cannot work. [Literal comparisons](matching/check.md)

For a fixed set of $2m$ distinct intermediate names, any of

$$
(2m-1)(2m-3)\cdots 1 = \frac{(2m)!}{2^m m!}
$$

matchings can occur by assigning those names at their introductions. The old offer table is the same complete table. The two endpoint names, the physical write and all new names can be exactly the same in every case. This is a distinction between assignments of the **same fixed identities** to relationships, not a count of nonisomorphic physical patterns. A procedure for updating the table must return answers on those identities. Renaming the whole input and answers together is permitted.

Even supplying any fixed number $h$ of recent writes and offer tables does not remove this ambiguity. Insert $h+1$ more ordinary two-name remainders near the growing end before the test, continuing by taking the newest two inputs there. The originally permuted names are already present and untouched in this suffix. All suffix offers are complete. Use the same recent introductions and writes, and make the common cross between the two ends as above. The next offers reveal the original matching.

Thus retaining the named pair table and a bounded history still requires at least the base-two logarithm of the displayed count in **additional worst-case bits** for exact updating. The order is $m\log m$: the product is at most $(2m)^m$, and at least the largest half of its terms are at least $m-1$. With $n=2m+O(1)$ available names this rules out a fixed alphabet of individual marks alone, even together with the table and a constant amount of other state. It does not rule out using the earlier physical knots: in this example one can read the matching from co-occurrence at the makers. Arbitrary information in a name or stored references to other names is also outside the finite-mark comparison.

Conversely, references to positions in the list of $n$ current names cost at most $\lceil\log_2(n+1)\rceil$ bits each. The classification gives an update with a bounded number of these references per name to store set membership, the two odd groups when present and the one continuing family. One may retain the representation inductively from the seed. Together with marks specifying the corresponding cases this gives $O(n\log n)$ bits beyond identities for a sufficient description. This is a bound on exact additional information in the stated comparison, with no claim of an optimal running time or of a unique representation.
