# Learning the receiving groups from the births

**Result.** Even if neither receiving group has been picked in advance, the [direct comparison](../binding/proof.md) cannot keep repeating along one line under a uniformly drawn eligible first name and then a uniformly drawn legal partner. This holds with extra uses of the shorter group and even with a choice among several votes after seeing the history. It matters which sixes have to be the actual outputs of individual births. A different way of assembling the groups remains open.

## What may change

At a report there are five names left on the group just used, and six on its untouched companion. Start with any such observed pair of groups. Require the first two touches of the longer group to cross the shorter one, and its next touch to double internally, producing the active six $D$. Other activity on the shorter group is permitted. Call a touch of one name from a group a single and of two names from that group a double. Keep the two doubles producing the two alternatives on the left in the direct comparison, and the two doubles followed by their children's first mutual touch which produces $K$ on the unspent alternative. In each case use the first two touches of the parent for the doubles, and keep the children of the latter two intact until their mutual touch. Our counts allow unsuccessful uses as well, so long as every real success appears on the list.

The [first two crosses](proof.md#even-if-unrelated-activity-takes-a-spare-name) have conditional probability at most $24/65$. Ignore the cost of the identifying double. Each internal double of $D$ can supply an alternative $E$ in a left role. Each single on $D$ can identify a direct comparison in a right role. Its other payer identifies the issuing six $A$, the parent that doubled to make it and at most one sibling $E$. If the second sibling has yet to be made, wait for the required second double. Of $s$ singles and $d$ doubles on the six original names, $s+2d\le6$. There are at most six nominations, **summed** over the two roles, regardless of all the other payments that might be called part of this comparison.

Each nomination identifies at most one physical $K$ by the two doubles of $E$ and their children's first touch. Work on $E$ can predate the right contact. Count votes using names of $K$ only after the nomination, with the right contact already made for the right role. This is a requirement about when earlier work can matter. We never look forward to identify which of several future uses of the same group will succeed and count only that one. At a vote the other payer identifies a previously intact issued six $O$. Its five remaining names will work with another six $H$ to produce the two groups for the next report.

## Charging one fresh vote

With just the first touch of $K$ as a possible vote, require the next two touches of $O$ to be crosses with the same group $H$. Its first payer identifies $H$. Keep the first cross result $F$ intact. The [full relation check](../arms/audit.md#both-receiver-identities-may-be-learned-from-the-draws) shows that the remaining four of $O$ and the fresh six $F$ are in a common menu while untouched. They have both mixing conditions and their combined parity inside an arbitrary exterior predicate. At the first touch of these ten the part has even size $m\ge10+j$, where at most $j\le5$ of its other names belong to $H$. The second cross has conditional share at most

$$
 \frac{4j}{45+10(m-10)}\le\frac4{21}.
$$

For $j=1,2,3,4,5$ the minimum sizes are $12,12,14,14,16$. The bound pays for an actual second cross even if work on $H$ is permitted in between. Its second result $T$ and $F$ have just one first touch between them, hence at most one report. This gives a mean at most $6(24/65)(4/21)=192/455$ for the next reports in this case.

## Charging every possible vote

Now allow **all six** names of the identified $K$ to vote in actual later births. Each voter may reach a different intact $O$. Other uses of $O$ are allowed between its vote and the required crosses, or between the crosses. Charge every possible $H$ whose own first two touches are crosses with those remaining names of $O$. At most two such groups can be identified, as each needs two of the five names. Register each candidate at its second cross. Its $F$ must still be intact and $T$ is just issued.

To continue, the four names left on $H$ must double at their next touch, while $F,T$ stay intact. A name of this double's issued six must give a report against one of $F,T$ at their first touch, leaving their five and six **in the same part**. Otherwise the two crosses needed to continue are impossible. This last check uses only the current relation at the report. It implies that all sixteen names of the four, $F$ and $T$ had to be in one part until the required double. The four have permutation symmetry, and their double can only produce names in their own part or a factor of it. Two parts once separate cannot meet later. If the menu separates too early, discard the candidate.

In fact the [independent calculation](../arms/audit.md) gives the joint menu even without the continuation test. The two crosses on $H$ leave its four names and both outputs mixed with the remaining predicate depending on them only by their combined parity. The next double keeps both outputs together, and the report leaves the next five and six together.

In a part of size $m\ge16$, the share of touches of the sixteen paying that double is at most
$$
 \frac{\binom42}{\binom{16}2+16(m-16)}\le\frac1{20}.
$$
Afterwards, if $j\le6$ possible reporting names from its result remain with both intact groups, the share at the first touch of either group paying a report is at most
$$
 \frac{12j}{66+12(m'-12)} \le \frac{72}{66+72}=\frac{12}{23},
 \qquad m'\ge12+j .
$$
Here $m'$ is the current size, which may have changed. Outside draws and waits can change the menu. The inequalities hold just before every possible deciding draw, so summing over the time of its first occurrence preserves them. Counting even coincident nominations separately gives an upper bound on the mean number of **continuable** reports,
$$
       r= \frac{24}{65}\cdot6\cdot6\cdot2\cdot\frac1{20}\cdot\frac{12}{23}
       =\frac{5184}{7475}<1.
$$

Every next registration is recognized at the report and has exactly the five and six needed to apply the same estimate. Conditional expectation at these successive observed births bounds the probability of at least one line of $h$ further continuable reports by $r^h$. No independence of nominees or fresh supply is needed. Taking the union over the countably many possible starts proves the result even if the observer selects a line after seeing all the draws. This is a constraint on repeated **roles**. It leaves unrestricted preparations that combine names from several issuers into a new carrier, reuse already touched reporting groups, or replace this comparison by a different one outside the test.
