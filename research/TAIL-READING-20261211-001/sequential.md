# Successive uniform choices forget each finite prefix

Fix the order of births. Give the allowed seed words equal weight. Given the old letters, at each birth give its allowed fresh words equal weight, with fresh randomness. Suppose each birth has an even number $q\ge4$ of fresh letters. For bounded $q$, **every event determined by the letters outside each finite set has probability zero or one**. This holds on every order, including ones where earlier names wait arbitrarily long or remain unused forever.

More generally the conclusion holds if on **every infinite chain of uses** the sum of
$$
                  p_q=1/(2^{q-1}+1)
$$
diverges. In a chain of uses the next birth uses some fresh letter of the previous one. Condition on an order independently of the assignment. The proof does not assume that the two letters consumed at a birth come from the same knot.

## A coupling with loss at a single disagreement

Suppose two input pairs disagree at one place. One pair is $cc$ and one is mixed. Put $h=2^{q-1}$. The equal input allows the odd fresh words and one additional word $c^q$. The mixed input allows the even fresh words. Match $c^q$ to itself with probability $1/(h+1)$. Couple the remaining mass using pairs of words that differ at one letter.

To see that this is possible, measure mass in units of $1/[h(h+1)]$. Each odd word supplies $h$. Each even word needs $h+1$ except $c^q$, which still needs one. There are $h$ of each parity. The total demand is $h^2$. Join words that differ in one place. Every nonempty proper subset of $s$ odd words has at least $s+1$ even neighbors. Each word has $q$ neighbors, so equality at $s$ would use up all incidences at the neighbors and disconnect the set and its neighbors from the rest. Flipping one letter at a time connects the whole list. The demand at the neighbors is at least $(s+1)(h+1)-h\ge sh$.

These inequalities give the integer assignment directly. Make one copy per unit of supply or demand. Each subset of supply copies has at least as many neighboring demand copies by the count just made, including full support. If a largest matching misses a supply copy, follow all alternating paths from this copy, taking unmatched links forward and matched links back. Reaching a free demand copy would increase the matching. Otherwise every reached demand copy is matched to a reached supply copy and the original supply copy is extra, contradicting the neighbor count.

For two different input places interpolate through a pair one flip from each. Draw its output, then the other two by the two conditional couplings. The expected number of fresh differences is at most $2(1-p_q)$ by addition, and there are never more than two. Identical inputs can always give identical outputs.

## What survives in the whole outside?

Start with any two valid assignments on a common finite prefix. Couple the continuations as above. If a birth consumes $d$ disagreements, the expected drop in the number of disagreements among the names used once is at least $d p_q$, conditional on the past. The actual number never increases. Hence the expected sum of $d p_q$ over all future births is at most the initial count. That sum is finite almost surely. Infinitely many touched disagreements would give an infinite chain of them. Each comes from a finite initial list and each touched birth has at most two differing successors. Following a successor with infinitely many descendants proves the assertion. This would contradict divergence on that chain. Thus the full two assignments differ in only finitely many places, including any permanently unspent differences.

Each outside event therefore has the same conditional probability at every assignment of the prefix. This is true on every finite prefix. Independence from the finite cylinders gives independence from the generated events, including the event itself, proving the claim. Equivalently approximate the event in probability by finite cylinders and take limits. For events measurable only up to null sets, compare outside versions for the countably many initial lists. All these versions agree almost surely in each conditional law used above.

## Summing along the order alone does not suffice

Take one seed with three pairs. Below one pair use the [increasing example](../LIMIT-WEIGHT-20261211-001/proof/proof.md#an-atomless-reading-from-outside-every-finite-list), with $q_j=2j+4$ at its $j$th birth. Always spend the first waiting pair in this part, pairing all fresh letters. Alternate these births with paired four-fresh-letter births in the other two parts. The earlier forced-parity test works on each part at each cutoff, so the combined order is legal. Its chronological sum diverges.

With successive uniform choices the chance of a constant tuple at birth $j$ in the first part is at most $p_{q_j}$, hence almost surely only finitely many occur there. For each pair in this part multiply the signs $(-1)^{a+b}$ of all descendant pairs exactly $l$ generations below, correcting by $-1$ per intervening knot. The result equals the original sign times $-1$ for each intervening constant. It converges, and its limit can be read beyond every finite list. The limits equal the actual signs at every sufficiently late pair. For a designated fresh pair of each birth either prescribed sign has conditional probability at most $(h/2+1)/(h+1)\le5/9$, since exactly half the words of either parity have this sign. No deterministic infinite sequence of these limits has positive probability, by multiplying the bound for the actual signs after any fixed index and taking the union over indices. This gives an atomless outside observation. The [free-count argument](../LIMIT-WEIGHT-20261211-001/proof/proof.md) also applies on the increasing part, since its local summable bounds need only the child knots of that part. These examples do not decide necessity of the chain test.
