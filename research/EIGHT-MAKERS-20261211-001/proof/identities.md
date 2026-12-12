# What a split means and what a meeting changes

Fix the [law](../instrument.md). A mixed word contains both letters. Write $M(X)$ for this condition on a group of names $X$ and $p(X)$ for the sum of its letters modulo two. All missing sets in this argument are on the available names only. They are the complement of the projection of the allowed physical assignments. A product below always describes missing words. The allowed words do **not** factor in this way.

## An exact test before adding anything

The eight-name primitive allows odd weights or a constant word. Every seven letters extend, and the excluded weights are exactly 2, 4 and 6. [Canonical check](../seed/primitive.json) · [Reproduction](../seed/primitive.py). As in the [six-name proof](../../LIVE-READING-20261211-001/proof/proof.md), suppose the old list is bound, with nonempty missing set $H$ of fixed parity $h$. The initial parity is zero. Fix the old letters that remain visible and a fresh six $U$. Denote the two proposed inputs by $x,y$.

If $U$ is constant there are three allowed input pairs. At most two of these can be missing from the old list, by K2. If $U$ is mixed there are exactly two allowed pairs, the two with
$$p(x,y)=1+p(U).$$
Therefore a word is missing on the resulting list exactly when $U$ is mixed and **both** these completions belong to $H$. The new missing parity is $h+1$. A fixed-parity missing set has no two words one letter apart, hence every proper projection of allowed states is free. The all-zero physical assignment always works. K1–K3 are thus equivalent to a nonempty new missing set. Mixed sixes realize either parity. This proves that the pair is legal exactly when **two old missing words differ on those two names alone**. It also calculates the successor from the present binding alone. In any nonempty new missing set the new six can vary over every mixed word of the chosen parity, holding the other letters fixed. Any two places of that six can exchange opposite letters within such a word. Every order can take another step.

After $n$ writes beyond the seed the list has $8+4n$ names. Each physical knot is needed for the binding. For an omission of the newest one, the remaining visible old list is a proper projection, and the fresh six are free. For any earlier omission the inductive hypothesis allows all old letters, so one can fit the new six by choosing a pair of the correct parity. The seed case is immediate. In each test keep the actual observed list fixed. Separating either of the two shared names at the latest write into two hidden copies likewise frees the result, by using K2 on each side. Every old physical solution extends over each new write, by setting the fresh parity. Thus the listed finite projections persist on an infinite continuation. At the all-zero solution a single change of any one physical name preserves every incident knot. Even the finite-change class there realizes every finite solution on a prefix. Extend with fresh zeros except when both consumed letters are one, in which case add just one fresh one. Each such repair decreases the number of available ones. No claim about the finite-change class of every solution follows.

## Separated choices

If $H$ factors exactly on disjoint lists, each nonempty factor has fixed parity. A change of two letters that remains in $H$ must be internal to one factor. By the completion test the untouched factors remain exactly as they were, and the fresh six belong on the side that acted. The same conclusion for arbitrary binary K2 writes with all shared letters hidden is proved in [the separation argument](../../SIX-CHOICES-20261211-001/memory.md). Track a separated part together with all the names introduced by its later choices. No later birth can join two parts once they are separated. When all pairs within a set are offered, that set cannot yet be divided between two such factors.

Suppose a mixed pair has separated as its own factor. Its only use is to meet itself. Its two missing alternatives have parity one. The resulting six must be mixed and even. Call this factor $E_6$ for the calculation. Its words have exactly two or four ones. This is also the **missing** set of the six-name seed, but all writes here continue using eight names.

## Groups that can still meet one another

In any one factor with at least one legal pair, take a description of its missing words of the form
$$p(\text{all})=h,\qquad B(z),\qquad M(G_1),\ldots,M(G_b).$$
Here $z$ denotes all other names, with an arbitrary joint condition $B$. Each tracked group $G_i$ has size three through six. We need no unique description or added physical labels. The argument can start with all names in $z$. Put $W=\sum_i(|G_i|-2)$.

1. **Two different groups.** Shorten each by one and require each remainder mixed. Add a new mixed six. These conditions are necessary and sufficient, since each removed letter must be possible both ways. A mixed two-letter remainder has fixed parity one, so it separates as an independent factor. It contributes zero to $W$. After a cross, $W$ increases by two.
2. **A group and one name in $z$.** Shorten that group by one, require its remainder mixed, add a mixed six and replace $B$ by requiring both values of the consumed letter in $B$ on the same remainder. Again this is exact. A mixed pair separates as before. The increase is three.
3. **Within one group.** Call its remainder $R$. The exact new condition, besides the other groups and the new total parity, is
   $$B(z),\quad M(U),\quad M(R)\ \text{or}\ p(U)=0.$$
   Indeed the two opposite input assignments both make the old group mixed. For the equal inputs 00 and 11 one needs a mixed remainder. Put both $R$ and $U$ among the names described by the arbitrary condition. This costs at most four in $W$.
4. **Within the other names.** Apply the two-completion test to $B$ alone, adding the fresh mixed six to its variables. This leaves all tracked groups intact. The fresh parity determines which two completions of $B$ are required. The new total parity guarantees the old one for both completions.

In every case the total parity flips, with the known contribution of each removed separate pair subtracted if it is kept apart. These equalities describe all the words, including constant remainders.

All names in the tracked groups may meet one another. For different groups choose mixed remainders, then choose the shared parity to fit the old total. For one group choose opposite inputs. The parity of the remaining letters can be set either way since that remainder has at least one name and need not be mixed. In both cases choose any word of the nonempty $B$ and fill other groups mixed. A name of $z$ can meet a particular tracked name exactly when $B$ admits both of its letters with the other $z$ fixed. The tracked remainder can be made mixed and the joint input parity chosen as needed. Consequently if there are $g$ tracked names they offer all $\binom g2$ internal pairs. For each tracked name at most five partners are in its own group. In particular groups that release a pair by the first or second move were genuinely able to meet other names just before that release.

## A start from an arbitrary factor

Reset the description to no tracked groups. Any legal write makes a mixed six $G$ with an arbitrary predicate on the remaining names and the specified total parity. To see this, with all older surviving letters fixed the old total parity determines the required two input assignments. Their joint membership in the old missing set is the predicate. The new total parity ensures the fresh six calls for exactly those two assignments. This form persists through moves outside $G$.

At the first hit of $G$, a cross with an outside name gives groups of sizes five and six, with $W=7$. Otherwise case 3 gives $R$ of size four and $U$ of size six with the stated extra condition. **Keep this condition for the next hit.** At each intervening move outside $R,U$ only $B$ and the total parity change. Write $h$ for the then-current old total.

* Any of the 24 pairs between $U$ and $R$ can act, by choosing both remainders mixed. The five left in $U$ must be mixed. For the remaining triple of $R$, mixing suffices but is unnecessary. If that triple is constant, one of the two required completions makes all of $R$ constant, so its parity is zero. Precisely then the extra test requires $p(U)=0$, equivalent in this completion to $p(z)=h$. Thus we can put the triple into $B$ with the extra requirement “mixed or $p(z)=h$”. The five in $U$ and the fresh six give $W=7$.
* Let $m$ count names in $z$ that can change singly within $B$. Every such name can act with any of $U$, by taking $R$ mixed. In this move the changing parity of $U$ requires all of $R$ mixed. The remaining five in $U$, all four of $R$ and the new six are tracked. A name in $z$ acting with any of $R$ must also be among these $m$, since $B$ must hold both ways.

There are therefore at least $24+6m$ favorable touches against at most $45+10m$ total. Their ratio is at least $8/15$. When the first name instead is uniform among those with partners, all ten of $U,R$ are eligible. Given the first is among the ten, it belongs to $U$ with probability $6/10$, with at least $(4+m)/(9+m)$ favorable partner share. For an outside first name conditional on touching either group, at least six of at most ten such partners are favorable. These are bounds at the current draw, independent of the outside history. For uses of them after intervening draws one must still justify that a touch occurs or account for the alternative.

## A finite and a contrasting history

In the initial eight-name seed use any pair. The result has two mixed sixes and odd total parity. Cross them four times, always taking one from each surviving group. Both leave separate mixed pairs. Using either pair produces $E_6$. In $E_6$ one write leaves mixed groups $A,B$ of sizes four and six with odd total parity. Cross them twice, producing fresh groups $C,D$. Cross the remainder of $B$ with $C$ twice. These four crosses release two independent mixed pairs, first from $A$, then from $B$. Spending each releases a new $E_6$. This makes two in **seven writes** starting with the parent factor, leaving other groups still able to meet. The two children repeat the same operation without affecting one another.

In contrast, after the first seed write always cross the two most recently made groups, counting the seed remainder among the initial two. Each group is shortened at most twice. No group drops below four, the tracked names always comprise the whole menu and every pair remains offered. No nontrivial product split ever occurs. This is an order counterexample. It does not eventually use every name.

The probability questions require more than either example. See [uniform early name choice](../names/proof.md) and [uniform pair choice](../clock/proof.md).
