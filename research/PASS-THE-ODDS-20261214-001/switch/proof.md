# A lost meeting can be needed at every later return

**Standard statement.** In a nonempty missing relation of fixed global parity, suppose a chosen six is required to mix and its exterior sees only its parity. Four payments spend all six of its names and produce a new six on which the same test can be performed. Start with a separate mixed even six. For any finite number of returns, there is a matched legal history for each string of two alternatives at the third payment. At a further fixed test, the same surviving meeting disappears exactly when every earlier alternative was a cross. In that history, literally omitting any one earlier cross preserves the final meeting. A single bit suffices to predict this outcome at every depth. The exact repeated sequence has probability zero under unrestricted draws, even allowing waits in already separated parts.

**Nearest result.** The nine-birth construction already gives the same logical update, an arbitrarily large number of individually necessary earlier choices, and literal single omissions on the same later inputs. Its two disjoint rival offers cannot both be paid, and one of the watched sixes supplies its next test. Here three payments expose a loss and a fourth redeems the released pair itself for the new independent six. This shorter return has explicit probabilities for the next loss and for the same class of payment causing no loss. Our shared-payer comparison does not establish the earlier result about disjoint, jointly incompatible offers. A separate calculation supplies the parity description when all three disjoint pairs of a six are spent. [Nine-birth construction](../../FREE-CAUSE-20261212-001/cost/proof.md) · [Earlier replacement calculation](../collective/proof.md) · [Frozen test](../rounds/two.md)

## The two alternatives

Write $M(S)$ when a word on $S$ contains both letters and $p(S)$ for its parity. Assume throughout that the **missing** relation is nonempty, has one fixed global parity and has the form $M(S)F(p(S),e)$ for a six $S$ and all other names $e$. Thus at a viable fixed exterior $e$ exactly one source parity $q$ is possible. Different exteriors can permit different parities. Every reachable history has the fixed-global-parity property. Define $b=1$ if some $e$ admits $F(1,e)$, and $b=0$ otherwise. A legal pair has a witness of two missing words differing exactly on that pair. A word after payment is missing exactly when the new six is mixed and both completions of the two old payers are missing. Those completions have payer parity one plus the new six's parity. All additions below are modulo two. [Law and two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

Dropping the parity hypothesis can invalidate the first update. Formally take all mixed words on $S$ missing and allow both parities at the same empty exterior. Hold four surviving old letters mixed. Every old completion is then missing. Even a **constant** fresh six has no allowed extension over those four letters, contradicting the required $M(U)$ in the update. This example lies outside reachable eight-name growth.

Pay two names of $S$ for $U$, then two of the four remaining names of $S$ for $V$. The two old names left form $T$. Put $t=p(T)$, $u=p(U)$, $v=p(V)$. Apart from $M(U)M(V)$ the exact condition is

$$
 (t=1\ \lor\ u=0\ \lor\ v=0)\ F(t+u+v,e). \tag{1}
$$

An opposite pair in the old six guarantees its mixing for every completion. If $T$ is constant and neither paid pair is forced opposite, the old constant filling is possible for one of the required completions. This proves the first factor. The two old payer parities are $1+u,1+v$, which give the second factor. Both payments are legal. One can leave the first four survivors mixed, then leave $T$ opposite and choose $u,v$ to fit any incoming parity $q$ with $F(q,e)$. Every fresh six can realize either parity while remaining mixed.

For the third payment use either a cross, one $U$ with one $V$, or a double in $U$. The symmetric double in $V$ is another control. Keep a fixed member of $T$ and a fixed member of $U$ alive on all three routes. For example, cross $(U_1,V_1)$ or double $(U_1,U_2)$ or $(V_1,V_2)$ and watch $(T_1,U_3)$. Both names are present and offered before every alternative. In (1), keep $v=0$ and leave the other $U$ letters mixed. Flipping the watched letters preserves $t+u+v$ and the condition on the left.

* **Cross.** The two remainders $U',V'$ are mixed fives. Write $W$ for the new mixed six and $n=p(U')+p(V')+p(W)$. The old sum $u+v$ is $1+n$. If $t=0$, the two completions must avoid $(u,v)=(1,1)$. They do so exactly when $u+v=1$. The full new condition, in addition to mixing of the three groups, is

  $$ (t=1\ \lor\ n=0)\ F(1+t+n,e). \tag{2} $$

  If only $q=0$ is available, this requires $t=1$ and $n=0$. The two names of $T$ form a separate opposite pair. If $F(1,e)$ is available anywhere, set $t=n=0$ there and flip the watched names, leaving the $U'$ remainder mixed. Both values $t=n$ pass (2). Thus the cross is always legal and it separates this watch exactly when $b=0$.

* **Double in $U$.** Write $A$ for its four-name remainder, $w=p(W)$ and $k=p(A)+w$. The old $u=1+k$ is the same in both completions. The exact condition is

  $$ M(V)M(W)[M(A)\lor w=0]\ [t=1\ \lor\ k=1\ \lor\ v=0]\ F(1+t+k+v,e). \tag{3} $$

  To keep the watch offered, take $v=0$, leave the unwatched members of $A$ mixed and fit $w$ to the required $q$. Flipping the watch changes both $t$ and $k$. The double in $V$ also keeps the watch. In its exchanged formula set the corresponding $k=1$, leaving $U$ free to flip its watched letter. The alternatives are legal for either value of $b$. These are rivals at the third payment. When $S$ is the independent even six, the 14-name part has no older intact six before that payment. The rival supplies a different legal use of these actual groups.

## Paying the last old pair

Pay the same $T$ on every route and call its new six $X$. With $x=p(X)$ the two completions have $t=1+x$. All three preceding predicates saw $T$ only through $t$. Thus the last payment adds $M(X)$ and substitutes $1+x$ for $t$. It is legal even when $T$ is already a separate opposite pair. Suppressing the unchanged mixing factors, (2) and (3) give

| Third payment | Condition including the incoming parity test | Incoming parities $q$ compatible with $x=1$ |
|---|---|---|
| Cross | $[x=0\lor n=0]F(x+n,e)$ | Exactly $q=1$ |
| Double in $U$ | $[x=0\lor k=1\lor v=0]F(x+k+v,e)$, with $M(A)\lor w=0$ | Every $q$, by taking $v=0$, $k=1+q$ and $A$ mixed |
| Omit just the third payment | $[x=0\lor u=0\lor v=0]F(1+x+u+v,e)$ from (1) | Every $q$, by taking $u=0$, $v=q$ |

The double in $V$ has the exchanged row. Every row admits $x=0$ at every viable original exterior. These statements hold for each $q,e$ with $F(q,e)$, choosing the other group words there. The complete successor is again $M(X)F'(p(X),e')$, where $e'$ includes all surviving names outside $X$. This is an identity for missing words on the actual roster. The possibility of odd $X$ requires a witness at one exterior, with that exterior fixed for both words in a later watched flip.

Let $r=0$ for a cross and $r=1$ for a double. The new bit is **$b'=b\lor r$**. Omission gives $b'=1$. The starting even six has $b=0$. Use the same named first, second and fourth payments in every block, matching each issue by its physical birth and slot. In a new block use only the last $X$ and its newly issued groups. Inductively every setting of the earlier alternatives is legal. With $j$ completed blocks, a further third-payment cross takes away its watched meeting exactly when all $j$ earlier choices were crosses. At that setting, changing any one earlier third payment to the legal double keeps the later watch. If an earlier double remains elsewhere, changing a different choice leaves the later watch offered. Changing which available siblings fill the prescribed roles also leaves the bit unchanged. A comparison on physical names keeps its watch and all later required inputs unspent.

The omission row proves the stronger comparison on the all-cross history. Delete just one earlier third payment, keep $T$ and redeem it with exactly the original two names. The omitted payment's $W$ is never used later. The new $X$ on $T$ and all later receipts retain their slots under matching of the surviving **births**. Their numerical indices may shift in a replay that numbers births afresh. All later payments and both final watch names exist, the final watch is offered before its test, and it remains offered afterward. The same proof works with arbitrary work interleaved in parts independent of this entire family. It does not omit a producer and silently replace a later missing input. In particular, omitting the payment that issues the next $X$ would remove a later input.

On the actual all-cross history the last $T$ released by each loss pays for a fresh independent even six. The six $W$ issued at the loss itself is left behind. The four payments spend **every** member of the preceding $S$, while the other descendants continue to exist. In a setting allowing odd $X$, its odd words may require suitable values on those descendants. The earlier decisions are sequential interventions on a single continuing family. Their growing number of individually necessary choices is compatible with this one-bit update for the declared watch.

## Full drawing prices

For the drawing prices assume a reachable history. The first name is uniform among all $N$ available names and its partner uniform among its legal partners. Inside a part of $s$ names every unordered pair costs $2/[N(s-1)]$. All names are eligible. [Complete menu theorem](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md)

Let $s$ be the size of the source six's part at entry. During the following table take consecutive global draws. Put $D_j=N+4j$. Alternatively take consecutive services of the **entire family** started at an independent six. In this case $D_j=f+4j$ where $f$ is the number of all its currently available descendants, including every detached part. The full price of a route is the product of its rows. A rival's price is separate.

| Actual next payment | Number of unordered choices | Price per choice |
|---|---:|---:|
| Any initial double in $S$ | 15 | $2/[D_0(s-1)]$ |
| Any double in the four old survivors | 6 | $2/[D_1(s+3)]$ |
| Cross $U,V$, or double in the specified $U$ | 36, or 15 | $2/[D_2(s+7)]$ |
| Redeem the fixed $T$ after a cross with $b=0$ | 1 | $2/D_3$ |
| Redeem the fixed $T$ otherwise | 1 | $2/[D_3(s+11)]$ |

For these sizes, an exterior letter meets the starting six when it has two exterior settings differing only there at complementary permitted source parities. Before the third payment every internal pair can meet and the same exterior names can meet any internal name. After the first double keep the four old members mixed, with room to flip the tested names, and use the parity of the new six to fit $q$. After the second double use $t=1$ for pairs within $U,V$ and use (1) with the other group even for a pair involving one $T$ name. Flipping a single internal letter with an exterior one works by the same choices at complementary $q$. Opposite words on $T$ witness its internal pair. Conversely an exterior flip against an internal name must change $q$, so no exterior partner is added. This gives part sizes $s,s+4,s+8$ for the first three rows.

After the third cross with $b=0$, $T$'s two members can meet only each other. Otherwise every internal survivor meets $T$. For the cross choose $F(1,e)$, and in (2) flip $t=n$ together. For the double choose $v=0$ when flipping $T$ with $A$ or $W$, or $k=1$ when flipping $T$ with $V$. To pair a $T$ flip with an allowed exterior flip, take $n=0$ for the cross, or $v=0$ for the double. No exterior meeting can appear without its old complementary-$q$ witness. This gives the last two rows. After redemption the source part for the next block has size six in the $b=0$ cross case. Otherwise its size is $s+16$. In the cross row of the redemption table use $q=1$ and toggle $x,n$ together to meet any of the other internal names. In the double row hold $v=0$ or $k=1$ according to which internal name flips. For a flip of $x$ with an exterior letter take $n=0$, or $v=k=0$. In the omission row the size is $s+12$. For $X$ with an internal name, hold the other group even. For a flip of $x$ with an exterior letter take $u=v=0$. This accounts for all 18 internal names and the same exterior partners as before.

**What the next unrestricted draw can do.** At the matched third-payment cut let $N_*$ be its current global count and $s$ the part size at the start of that block. Its 36 possible $U,V$ crosses have total price $72/[N_*(s+7)]$. With $b=0$, $s=6$, since an always-even $S$ has no exterior partner. Exactly 20 old meetings disappear on every cross, each joining a surviving member of $T$ to one of the ten survivors of $U,V$. The two fives remain together by (2). With $b=1$, every surviving member of the old part can still meet $T$, as proved above. The complete menu theorem puts them all in the same part. Other parts are independent. Thus **no old meeting anywhere disappears** on any of the 36 crosses with $b=1$.

| Earlier history reaching the matched cut | Next global draw crosses $U,V$ and separates old survivors | Next global draw crosses $U,V$ and separates no old survivors |
|---|---:|---:|
| All earlier third payments were crosses, starting from the even six | $72/(13N_*)$ | 0 |
| At least one earlier third payment was doubled or omitted | 0 | $72/[N_*(s+7)]$ |

These are conditional on reaching the respective prefixes. Each entry includes **all** competing pairs on its next unrestricted draw. Conditioning again on the next draw being a cross would instead give zero or one. When one physical watch $(T_1,U_3)$ is specified in advance, only 30 crosses preserve its two inputs, giving numerator 60 in that narrower event. The other six spend $U_3$. For a specified cross such as $(U_1,V_1)$ the numerator is two.

For $j$ completed blocks without omissions, from a source at global count $N_0$ the next third-payment cut has $N_*=N_0+16j+8$. If the first switch was a double in block $i$ then $s=6+16(j-i+1)$. With only one omission, in block $i$, the cut instead has $N_*=N_0+16j+4$ and $s=6+12+16(j-i)$. These formulas concern consecutive global payments. At consecutive services of the whole family substitute its own count. For example, starting at the 32-name cut below, after one earlier block and two common preparations the three nonzero next-global-draw entries are $9/91$ on the all-cross history, $9/203$ after the rival double, and $18/325$ after the omission. The corresponding whole-family service prices are $12/65$, $12/145$ and $36/325$. The omission is a causal comparison. Realizing its shortened tape as consecutive free draws has its own price from its first actual payment.

At family service, the waiting time for that family has been summed out. With no family birth for $m$ global draws, its next service chance is $f/(N+4m)$. The sum of these hazards diverges, so a next service occurs almost surely. Given service, the first name is uniform on the entire family and its partner has all its original legal alternatives. In particular a previously released part with 16 names continues to compete on every such draw.

For an independent even six put

$$ A(n)=\frac6n\frac{12}{9(n+4)}\frac{72}{13(n+8)}. $$

This is the aggregate price of preparing two groups and using the cross to cause the loss on the third consecutive draw. The price of the trigger, redemption and the next such loss on draw seven is $A(n)[2/(n+12)]A(n+16)$. Use the full global count $n=N$, or the full family count $n=f$, respectively. Retirement of the second $T$ costs a further $2/(n+28)$. At the next actual all-cross block the entire family has grown by 16 even though the new six is independent. The counts 15, 6 and 36 treat a loss of **some surviving** $T$–$U$ meeting as an event. When the watched $U$ is named before the third payment, only 30 crosses leave that name. If the watched old name of $T$ was already named before either preparatory payment, just 10 initial and three second doubles retain it. A completely named tape has one choice at each payment. These different prices retain competing draws and count each actual payment once.

For the rival with a double in $U$, the corresponding seven payments are all possible. The last watch stays offered. Their aggregate price from the same independent even six is

$$
 \frac6n\frac{12}{9(n+4)}\frac{30}{13(n+8)}\frac{2}{17(n+12)}
 \frac{30}{21(n+16)}\frac{12}{25(n+20)}\frac{72}{29(n+24)}.
$$

The first redemption costs less because $T$ still has 16 other partners besides its mate. The next source shares a 22-name part with its predecessors. Both features enter the price even when the next proposals are held fixed.

The omission comparison itself adds no draw to the actual history. Its shortened six-payment tape can also occur freely. Redeeming $T$ immediately after the two initial preparations, then taking the two preparations and cross on the new $X$, costs

$$
 \frac6n\frac{12}{9(n+4)}\frac{2}{13(n+8)}
 \frac{30}{17(n+12)}\frac{12}{21(n+16)}\frac{72}{25(n+20)}.
$$

This is the probability of the entire specified sequence of payment classes from entry, including its last cross with no old loss. Its final factor alone is the next-draw probability at a prefix that has already been reached.

For a positive finite entry price from the eight-name seed, pay any seed pair, then cross the two remaining sixes four times using their old survivors. Their sizes before the crosses are $(6,6),(5,5),(4,4),(3,3)$. Each remaining two becomes a separate opposite pair. Redeem the one from the seed remainder. For example, a named route is $(1,2),(3,9),(4,10),(5,11),(6,12),(7,8)$. The issued six is independently mixed even, the global count is 32, and its family count begins at six. The aggregate probability of this entry is $(6/11)(5/24)(8/95)(3/92)(1/14)$. The individual named route costs $1/(28\cdot66\cdot120\cdot190\cdot276\cdot14)$. Other entries can also exist. [Reachable even six](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

There is also a bound allowing extra waits. On the actual all-cross route, let any work occur in previously detached parts, and require only that the first three services of the new six's developing part use these three kinds of payment. The conditional chance is $1\cdot(6/45)(36/91)=24/455$. The released $T$ is eventually served almost surely and then makes the same independent start. The chance of $j$ repetitions under this relaxed timing is exactly $(24/455)^j$. Therefore this specific perpetual route has probability zero. This bound even allows work on detached descendants whose inputs need not exist in the omission comparison. It addresses neither alternative ways of renewing a fixed loss nor the survival chance from all its competing continuations.
