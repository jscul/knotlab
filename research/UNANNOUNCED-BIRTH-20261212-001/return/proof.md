# A refusal inside any intact six and the shortest return

**Standard statement.** Choose any six names supplied by one earlier legal birth, all six still available. Six births using only those names and their descendants give two consecutive, wholly available groups $R,T$ for which all 36 cross pairs are refused. For every fixed original exterior supporting a missing word, either parity on $R$ is attained, and $T$ is a separate mixed-even factor. Three more births give a meeting between both final groups on all 36 pairs. Either final group can be the starting six for another full construction.

More generally, from **any** refused comparison on two distinct wholly available birth sixes, three is the least number of additional births that can use both old groups and produce two wholly available, consecutive, newly born groups that can meet. Intervening legal births before the starting comparison are permitted as long as none used any of its twelve names. The lower bound allows arbitrary other names in the proposed return. The upper bound works with either old group supplying the last two births and regardless of which parities it admits.

**Nearest known result.** The [two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything) characterizes one legal birth. The [five-birth return](../../MEETINGS-AND-RETURNS-20261212-001/use.md#five-births) uses a particular odd missing word. The [earlier recovery](../../RHYTHM-RECOVERY-20261212-001/recovery/proof.md#why-every-choice-works-on-the-full-binding) makes a mixed-even group after an interruption by using specific available groups. Here a single intact birth six suffices for the refusal and the optimal return holds for any intact refused pair. [Registered growth law and comparisons](../instrument.md)

## A calculation on an arbitrary intact six

Write $M(L)$ when the letters of a list $L$ are mixed, $p(L)$ for their sum modulo two, and $E(L)$ for $M(L)$ with $p(L)=0$. The tables below concern the **missing** words on the available names. At a birth with two inputs and new six $N$, a word is missing precisely if $M(N)$ and both old assignments to the inputs with sum $1+p(N)$ are missing at that same assignment of the surviving names. At least one new missing word certifies a legal birth. All old and new missing tables have fixed total parity, giving K2. The physical all-zero solution gives K3. Equivalently, a pair is legal when two missing words differ on exactly its two names. [Binding criterion](../../EIGHT-MAKERS-20261211-001/proof/identities.md#an-exact-test-before-adding-anything)

Let $P$ be the chosen six and fix **all** other current names to any setting $z$ admitting a missing word. At this setting the exact missing slice on $P$ is all mixed words of one parity $q$. Indeed at its birth $P$ enters the two-completion formula only through mixing and parity. Each later write avoided its names and the same formula preserves this dependence. Fixed global missing parity then determines $q$ at $z$. Both values of $q$ must be allowed for in the proof. They need not both occur in a particular physical record.

Use two names of $P$ together to make $D$. The surviving $P_4$ and fresh $D$ have total parity $q+1$, and the exact further conditions are

$$
                 M(D),\qquad M(P_4)\ \text{or}\ q=1.
$$

In fact the raw condition on $P_4$ is mixing or $p(D)=0$. Opposite inputs always make $P$ mixed, while the two equal-input completions work together precisely when the remainder is mixed. A constant $P_4$ has parity zero, in which case $p(D)=0$ is equivalent to $q=1$.

Use one name of $D$ with one surviving name of $P$, making $C_1$. Then use one surviving name of $D$ with one of the latest six three more times, making $C_2,C_3,C_4$. Write $R=C_4$. After $j$ such crosses, $1\le j\le4$, the following description at the **same** $z$ is exact.

* The $6-j$ survivors of $D$, the six of $C_j$, and the five survivors of each $C_i$ for $1\le i<j$ must be mixed.
* The three remaining names of $P$ must be mixed when $q=0$ and have no further mixing requirement when $q=1$.
* The total parity of all these internal names is $q+1+j$.

For the first cross $D$ must permit either value of the removed letter, so its five survivors must be mixed. The same reasoning shortens the mixing requirement on $P_4$ if it was present. Any free remainder of $P$ stays free apart from total parity. At each later cross, both former mixed groups must permit either value on their removed name. Their remainders being mixed is necessary and sufficient. The fresh six is mixed and the parity toggles at every write. Each displayed table is nonempty since a fresh mixed six realizes either parity. Just before the fourth cross the three names on $D$ and the latest six can still meet across any of their 18 pairs.

Finally spend the remaining pair of $D$ together, making $T$. Let $O$ collect the three survivors of $P$ and the three lists of five from $C_1,C_2,C_3$. Write $L_q(O)$ for their mixing requirements just displayed. The remaining pair of $D$ had to be mixed and hence had odd parity. Both of its required old completions work precisely when $T$ is mixed even. After these six births the full slice is

$$
             L_q(O)\ M(R)\ E(T)\ \mathbf1\{p(O)+p(R)=q\}.
$$

This gives a nonempty slice at every original $z$ admitting a missing word. Each retired list of five can be mixed at either parity. Thus every mixed word on $R$, including odd ones, occurs at this original setting with suitable $O$. The factor $E(T)$ is identical and independent throughout all slices, so it is an actual factor of the full missing table. Flipping one member of $T$ and one of $R$ always fails. The last cross and the final double have made consecutive, untouched $R,T$. Both descend from $P$, and no exterior name was spent.

## Three births from either side of any comparison

Let $R,T$ now be **any** two distinct intact sixes from earlier births. Since both entire sixes remain available, their births did not spend each other's names and later births avoided both sets. The same two-completion argument gives their exact joint missing table in the form

$$
                   M(R)M(T)\,B(z,p(R),p(T)).
$$

Here $z$ is every other available name, with no independence assumption on the predicate $B$. Choose any pairs of names required by these three writes:

1. Spend two on $T$, making $U$.
2. Spend two on $R$, making $V$.
3. Spend two other names on $R$, making $W$.

Write $T_4,R_2$ for the remainders. The three consumed pairs are disjoint. For fixed $U,V,W$ the old parities in every backward completion are

$$
       t=p(T_4)+1+p(U),\qquad r=p(R_2)+p(V)+p(W).
$$

The new table requires $M(U)M(V)M(W)B(z,r,t)$ and precisely two further conditions,

$$
  [M(T_4)\ \text{or}\ p(U)=0]\,
  [M(R_2)\ \text{or}\ p(V)=0\ \text{or}\ p(W)=0].
$$

For $T$ all permitted assignments give a mixed old group when its remainder is mixed or its discarded pair is necessarily opposite. In the remaining case a constant completion matching the remainder exists. For $R$ the same test applies to its two discarded pairs independently. A mixed remainder or an opposite pair ensures mixing in every completion. If all three terms in the second bracket fail, both discarded pairs admit equal inputs and may match the constant remainder. This proves the formula including its necessity.

Fix any $z,r,t$ previously admitted by $B$. Keep $T_4$ mixed and choose a mixed $U$ of the parity giving $t$. This permits the first double even when $T$ is the isolated factor $E(T)$. For example, take two ones on $T_4$ and one on $U$ when $t=0$. Give the two unspent names on $R$ opposite bits. Both brackets now hold, and $V,W$ need only be mixed with

$$
                            p(V)+p(W)=r+1.
$$

For any one specified name on each of $V,W$, give the other five letters in each group a mixed word. Choose the two specified bits to fit this joint parity. Flipping both then preserves everything required, with exactly the same $z,T_4,U,R_2$ and the same other ten letters. Hence all 36 pairs can meet. This works at every originally admitted $z,r,t$, even if $R$ admits only even words in the whole record. Nonemptiness of the terminal table gives nonemptiness at each preceding write, by pulling a word back through the two completions.

$V,W$ are wholly available sixes of two consecutive births. Each descends directly from $R$ and the continuation also actually used $T$ to make $U$. Either choice of old group for the role $R$ works. On the constructed refusal the two initial groups lie in separate parts, so the two final groups have come from one part and its partner part has also made a birth. The earlier separation persists. Either $V$ or $W$ can now be used as the arbitrary intact $P$ in the first construction, regardless of all other current names. The two corresponding knots can even be exchanged by a physical symmetry at this instant: both share just two names with $R$ and retain their own six. Thus any number of repetitions exists without an odd-parity assumption on the chosen side.

## Why two further births cannot suffice

The lower bound uses just the missing-word identity and permits other available names in any of the choices. First, a surviving pair that is legal after a write was already legal before it. Indeed the two successor witnesses that differ only on this pair have the same fresh six, hence the same required sum on the consumed pair. Choose an identical permitted completion in both witnesses. They pull back to two old missing words differing only on the designated surviving pair.

Next consider two successive writes on pairs $I,J$ whose two output sixes are still wholly available. The second write used none of the first output's names, and $I,J$ are disjoint old pairs. Suppose one name from each output can meet. Two successor missing words witnessing this flip change the parity of each fresh six and agree on all old survivors. Pick **any** $i\in I$ and $j\in J$. In the two backward completions keep the other name of each input pair fixed at the same bit. Each required sum toggles between the two words, so only $i,j$ change. Both assignments are old missing words because **all** permitted completions were required at both writes. Every such old $i,j$ could therefore already meet.

Start at a complete refusal between $R,T$. If the final comparison is achieved within two births, those births must supply both fresh final groups, which cannot use each other. No pair comprising one name from $R$ and one from $T$ could have been spent in the first write. Such a pair cannot be spent in the second write either, by the surviving-pair argument. If both old groups have supplied a name, an $R$ name was therefore in one input pair and a $T$ name in the other. An affirmative final comparison contradicts the backward argument. This proves the sharp minimum of three without assuming one old six was an isolated mixed-even factor.

## Physical control and scope

There is a short control in which neither refused six is itself a separate factor. At the constructed refusal, double once on $R$ and once on $T$, and compare their two fresh outputs. They cannot meet, since the $T$ part was separate and one birth occurred in each part. Yet each fresh output admits both parities: keep four old survivors mixed and choose their parity to fit the selected original parity and either new parity. A separate factor consisting of that six alone would have fixed parity because the full missing table has fixed total parity. Thus both sixes instead belong to larger parts. The three-birth return and the lower bound apply to this pair in either order. In standard eight-place growth distinct complete menus themselves give separate factors of the missing table. [Physical menu theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

The nine-birth construction starts once a particular intact six is available to the preference. Every choice of actual names on the designated groups works, since the formulas use only mixing and parity on their remainders. This proof gives the sharp number of births **after** the refusal. The minimum number needed for the preceding refusal was not tested. Recognition of a starting six from the unordered interrupted record and in the available budget is a separate obligation of the registered preference. The existence of repeated continuations gives no probability or selection law for unrestricted growth.
