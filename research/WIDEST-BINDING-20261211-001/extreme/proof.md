# The widest physical binding at six and eight

**Standard statement.** Fix $r=6$ or $r=8$. The seed has $r$ distinct binary names. Each further knot takes two distinct once-used names and $r-2$ fresh ones. Its allowed words are the odd words and the two constant words. Require the projection onto all once-used names to satisfy K1–K3 at every birth. At size $n$, counting the seed, let $L_n=(r-4)n+4$ be the number of once-used names and $W_n$ the maximum number of distinct physical names in any projected relation satisfying K1–K3. Names already used twice are eligible for that observation. Write $D_n=W_n-L_n$.

**Nearest known result.** The [characterization of the physical bindings](../../BOND-WIDTH-20261211-001/bonds.md#allowed-assignments-first) identifies their name lists. The [parity certificate for a missing word](../../ODD-EXCEPTIONS-20261211-001/messages/proof.md#necessity) describes the assignments on links into one component after a holder is removed. Together these give a sharp maximum over legal histories, including at sizes between completed repetitions of the construction.

| Arity | Largest $D_n$ at size $n$ | First $n$ with $W_n>L_n$ possible | First birth whose once-used width can equal the width of an earlier binding |
|---|---|---|---|
| Six | $2\lfloor(n-1)/3\rfloor$ | $4$ | $5$ |
| Eight | $4\lfloor(n-1)/5\rfloor+2\mathbf1_{\{(n-1)\bmod5=4\}}$ | $5$ | $7$ |

At each arity one fixed infinite legal order attains the displayed maximum at **every** size. These are extremal statements about permitted orders. They require no weighting.

## Charging the names incident to omitted holders

Use the ordinary holders and their shared names as a multigraph $G$ for the count. A separate outside symbol is incident to each name occurring once. For a nonempty set $S$ of ordinary holders, write $\partial S$ for the names with exactly one end in $S$, including once-used names there. By the physical-binding theorem the eligible lists are exactly those $\partial S$ for which $S$ is connected and the complementary side, including the outside, is connected. In particular this applies to all sets of names with K1–K3, regardless of when their names were spent.

Fix a missing word on the once-used list of the full legal history. For a holder $v$ and any ordinary component $C$ of $G-v$, at most $r-2$ names of $v$ lead into $C$. To see this, retain the pins of the missing word. Independently fill the other components with their interfaces to $v$ free, then fix the interface words they supply. Such a filling exists because a connected component with one free name can be filled by K2 along a spanning tree. On the links from $v$ into $C$, the feasible words offered by $C$ and the words permitted at $v$ with all outside letters fixed are disjoint and each projects fully on forgetting any one link. Every pair differing in one bit therefore contains one word of each kind. The two sets are complementary parity classes. All odd rows at $v$ are allowed. If it had at most one slot outside the interface, one of its two constant rows would also respect every fixed outside letter. As $r$ is even, this row realizes the opposite interface parity from the odd rows. This contradicts the parity-class conclusion. This argument applies to both constant exceptions, including when there is no outside slot.

Let $O$ be the $k=n-|S|$ omitted holders, $e(S)$ and $e(O)$ the numbers of shared names internal to the two sets, and $c$ the number between them. There are $2(n-1)$ shared names in all. For $v\in O$, the whole connected set $S$ lies in one component $C_v$ of $G-v$. Charge every name joining $S$ and $v$ to $v$. For a name joining two omitted holders $v,w$, choose an ordinary path from $S$ up to its first encounter with $\{v,w\}$. If it first meets $v$, then $v$ lies in $C_w$ and the name may be charged to $w$. The other case permits charging to $v$. Charge the name exactly once, also when there is a parallel name with the same holders. Every charge to $v$ thus uses a distinct slot leading into its one component $C_v$. The preceding bound gives

$$
                 e(O)+c\le (r-2)k .
$$

The width gain from observing $\partial S$ can be written in two ways:

$$
  |\partial S|-L_n
     =2[e(O)+c]-rk
     =4(n-1)-rk-2e(S).
$$

The first expression gives at most $(r-4)k$. In the second, $e(S)\ge |S|-1=n-k-1$ by connectivity. The gain is consequently at most

$$
        \min\big\{(r-4)k,\ 2(n-1)-(r-2)k\big\}.                 \tag{1}
$$

Write $n-1=(r-3)b+j$ with $0\le j<r-3$. The two terms cross at $k=(n-1)/(r-3)$. For integers $k\le b$ the first gives at most $(r-4)b$. For $k\ge b+1$ the second gives at most $(r-4)b+2j-(r-2)$. Thus the bound for $D_n$ is

$$
           (r-4)b+\max\{0,\ 2j-(r-2)\}.                         \tag{2}
$$

The second summand vanishes in all three residue classes at six. It is two precisely at $j=4$ at eight. The bound also determines the possible number of omissions at a maximum once attainability is shown. It must be $b$ if $2j<r-2$, $b+1$ if $2j>r-2$, and either $b$ or $b+1$ at equality. Both options at equality occur in the single construction below. In a complete repetition size, $j=0$, equality in both terms of (1) is necessary. The kept holders have exactly $|S|-1$ internal names, and the charged slots total $(r-2)k$.

## One order attains the bound at every size

Begin with the seed $u$. In each repetition, first make $d$ on two available names made by $u$. Put $x_0=u$. For $1\le i\le r-4$, make $x_i$ using one available name made by $d$ and one made by $x_{i-1}$. Continue with the last $x_{r-4}$ as the next $u$. Distinct selections at any maker use distinct names. Each completed $d$ has two input names, $r-4$ outputs spent in its repetition, and two outputs still loose. A holder starting the next repetition needs only three of its fresh names for that repetition.

First verify the growth rule. In any connected prefix the all-zero assignment is a solution. After freeing any one once-used letter, every prescription on the other once-used letters extends. Leave the chosen free name and the shared names of a spanning tree undecided, fill the rest arbitrarily, then apply K2 toward the chosen name. It remains to exhibit a missing exterior word. It suffices to do so after arbitrarily many *complete* repetitions. If an earlier exterior were completely free, after one more birth every word on the new exterior would extend: with all fresh letters given, choose the two consumed letters to satisfy the new knot by K2, and complete the earlier exterior. Freeness would persist. The following missing words at completed repetitions therefore also certify every intermediate prefix. For the seed alone, any nonconstant even word is missing.

**Eight places.** Every holder has at least two loose letters. The repeated starting holders other than the seed have two names leading into them and three leading out, leaving three loose. The other holders satisfy the same lower bound of two, including each $d$. The final $x_{r-4}$ has six loose letters. At every holder pin a zero and a one to exclude both constant words. The final six loose letters allow either total parity while retaining both letters. Choose the parity of the whole once-used word different from $n\bmod 2$. If a completion existed all $n$ holders would be odd, but each of the shared names occurs twice in the sum, giving a contradiction.

**Six places.** Each repetition makes $d,x_1,x_2$ and ends at $x_2$. The next repetition uses that $x_2$ as $u$. At such an intermediate $u$ only one exterior letter remains. We force its two entering bits to be mixed. In the first repetition, give the seed's three loose letters weight one, the two loose at $d$ weight one, and the three loose at $x_1$ weight two. These mixed visible words force all three holders $u,d,x_1$ to be odd. Summing their equations cancels their internal names. Their exterior letters have total weight four, so the remaining pair, entering $x_2$, has odd parity and is mixed.

In every subsequent repetition, give the single loose letter at $u$ value one, the two loose at $d$ weight one, and the three loose at $x_1$ weight one. The entering mixed pair at $u$ excludes both constants there, and the loose letters exclude both at $d,x_1$. In the sum of these three odd equations, the entering pair has odd parity and the loose letters have odd total parity. The exiting pair must again have odd parity. Finally give the four loose letters at the last $x_2$ weight one. Its entering pair is mixed, so this last knot would have to be odd. The four letters of weight one and the mixed pair have even total weight. This gives the missing word for any positive number of completed repetitions.

As a local check using the allowed words directly, enumerate the six bits on the three names sent by $u$, the two names sent by $d$ and the one sent by $x_1$. With the indicated first pins the counts by exiting word $00,01,10,11$ are $(0,4,4,0)$. The same four counts hold at the later pins for each of the incoming words $01,10$. Neither exiting mixed word fits the last holder's four prescribed bits. A one-repetition pilot took under 0.001 seconds, as did the two later input checks combined, with a 192 MiB address-space cap.

Now choose the list to observe in the prescribed order. In every completed repetition omit only its $d$. In the last partial repetition, if any, first keep all its holders. Every omitted holder has two loose letters, so it is joined to the outside on the complementary side. They have no shared names with one another. The kept holders form a connected set. Thus its boundary is an actual K1–K3 list. Each completed omission contributes $2(r-2)-r=r-4$ to its gain, by the first width identity. If the partial repetition has length $j\ge1$, we may also omit its $d$. This keeps both sides connected: the kept $x_i$ form their original chain from $u$, and the partially used $d$ still has loose letters. It shares exactly $2+(j-1)=j+1$ names with the kept holders. Its additional gain is $2(j+1)-r$. Taking the larger of the two readings attains (2), including all remainders.

## Earlier readings and essential holders

An extension preserves **every** earlier projection on its original names, including earlier twice-used names. Given any complete earlier assignment, its two selected inputs admit some fresh tuple at the next knot by K2. Restricting any new solution also gives an old solution. Iterating the two inclusions gives equality of the earlier projected relation at every later stage. On an infinite continuation, choosing a permitted fresh tuple successively extends the same finite solution forever. This is an equality of projections of allowed assignments. Hence $W_n$ already includes the widest binding at any strictly earlier stage. Since $L_{n+1}=L_n+(r-4)$, birth $n+1$ beats every binding at every earlier stage exactly when $D_n<r-4$.

At six the earliest equality is $W_4=L_5=14$. At eight it is $W_6=L_7=32$. The first time an earlier reading can be **strictly wider** than the new exterior is birth eight at six places and birth eleven at eight. The doubly linked chain gives the opposite control: every new holder takes two names from the immediate predecessor. It is legal by mixed loose pins with the wrong total parity. Every connected set $S$ has $2(|S|-1)$ internal names, giving boundary size $(r-4)|S|+4\le L_n$. Thus strict increase relative to all earlier readings can persist indefinitely along a different legal order.

There is also an exact answer when every written knot must matter to the chosen projection. On the fixed list $\partial S$ the outside of $S$ can complete every prescribed boundary word independently of the inside: each component of omitted ordinary holders has a free once-used name by the connectivity of the complementary side with the outside. Consequently deleting any omitted holder leaves the projection unchanged. Deleting any one holder of $S$, on the other hand, frees the entire list. Every remaining component of $S$ has a formerly shared unpinned name at the deleted holder and can be completed toward it. The same independent completion works on the omitted side. If $S$ is a singleton there is no inside component left to fill. Thus exactly the holders in $S$ are essential, and the only eligible list requiring **all** written holders is the once-used one. The width test over all physical lists and the test for the joint contribution of separately grown parts are distinct.
