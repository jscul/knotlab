# Two-payment prices before and after replacement

At the opening let there be $N=8+4n$ living names. The event $D$ says that both payers at the second observed meeting came from the six issued at the first. Let $E$ be complete replacement during the next $Q=N/2$ meetings. The cut after this gap has $3N$ names. At either observation cut the observer needs to recognize names only within its two payments. Opening names used to count $E$ are calculation marks. [Fixed design](../design.md)

For each even $s\ge8$ the two arrangements below have different prices for $D$ immediately **and** conditional on $E$, with opposite ordering. The proposed unequal-size arrangement at six and eight distinguishes the immediate price but has *identical conditional laws for the whole future*. The calculation applies to the specified missing sets. Positive-probability histories reaching them from the seed are a separate obligation.

## Prices from the missing words

Write $H_{s,g,h}$ for the missing words on $s$ names of parity $h$, with $g$ disjoint specified triples required to be mixed (contain both letters). The remaining $s-3g$ letters are free subject to the total parity. Independent factors throughout are products of **missing** sets. In the two arrangements the two special factors are

| Arrangement | First factor | Second factor |
| --- | --- | --- |
| $A_s$ | $H_{s,0,1}$ | $H_{s,2,1}$ |
| $B_s$ | $H_{s,1,0}$ | $H_{s,1,0}$ |
| Original $A$ | $H_{6,0,1}$ | $H_{8,2,1}$ |
| Original $B$ | $H_{6,1,0}$ | $H_{8,1,0}$ |

Common independent spectator factors may accompany either side. All calculations use uniform first name and then uniform partner in its part, before any conditioning.

For the eight-name rule a payment of $x,y$ leaves a word missing exactly when the new six $U$ are mixed and *both* old completions with $p(x,y)=1+p(U)$ are missing, where all parities are modulo two. Thus $x,y$ can pay if $w,w^{xy}$ are missing for some $w$, where superscripts toggle those letters. A surviving name $z$ can then meet a member of $U$ exactly when $w,w^{xy},w^{xz},w^{yz}$ can all be missing. The first two supply the old completions and the other two supply both completions at the opposite payer parity after flipping $z$ and one new name. The new six can realize that flip while staying mixed. In an intact mixed six with at most three queried letters, the unqueried letters can ensure mixing and either stipulated total parity. This justifies tracking its parity alone in the finite replay below. A pair crossing independent fixed-parity factors can never pay. Paying inside a factor leaves every other factor unchanged by the two-completion test. [Payment identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md) · [Earlier replay](../../WHY-EIGHT-20261215-001/replay/README.md)

Consider a cut with $T$ names. If an unordered pair lies in a complete part of size $c$, its price is $2/[T(c-1)]$. If the six issued by that payment have $d'$ possible partners per member, the chance the next payment takes two of them is $6\cdot5/[(T+4)d']$. Accordingly the probability of $D$ is $30/[T(T+4)]$ times the sum over all eligible unordered pairs of $2/[(c-1)d']$. Call the contribution to this sum from a given starting factor its score. It is additive over factors and is allowed to exceed one.

## Immediate price

Every initial factor in the table is one complete part. Two names within the same triple can take opposite letters and exchange them. If they belong to different triples, keep the two unqueried letters in each touched triple opposite. When either name is free its choice has no mixed requirement. An unchanged letter or the queried letters can fit the required total parity. In the same-triple case the third letter of that triple is available for this purpose.

For three distinct names $x,y,z$, the four required words exist exactly when each specified triple contains at most one of them. With two queried letters in one triple and the third query outside, the four words realize all four assignments to those two letters with the third group member fixed. One assignment makes the triple constant. With all three queries in one triple, the four words exhaust one parity class there, including a constant. Conversely keep the two unqueried letters opposite in any hit triple, fill all other triples mixed, then choose the queried letters to fit total parity. All four words meet all constraints.

When $x,y$ belong to the same triple, the new six have only five partners per member. Otherwise let $a$ be the number of distinct triples hit by $x,y$. Of the $s-2$ old survivors exactly $2a$ are excluded as partners of a new name. Thus $d'=s+3-2a$. Counting pairs inside a triple, between triples, between a triple and a free name, and between free names gives the immediate score

$$
u_g(s)=\frac{2}{s-1}\left[
\frac{3g}{5}+\frac{9\binom{g}{2}}{s-1}
+\frac{3g(s-3g)}{s+1}+\frac{\binom{s-3g}{2}}{s+3}
\right].
$$

The second difference in $g$, evaluated at zero, is

$$
u_0(s)+u_2(s)-2u_1(s)
=\frac{18}{s-1}\left[\frac1{s-1}-\frac2{s+1}+\frac1{s+3}\right]
=\frac{144}{(s-1)^2(s+1)(s+3)}>0.
$$

The probability difference $P(D\mid A_s)-P(D\mid B_s)$ is this expression times $30/[N(N+4)]$. The common immediate spectator score cancels. For the original uneven sizes the score difference is instead $-452/40425$.

## Exactly what survives the shortest replacement gap

At the shortest gap $E$ requires every one of the $Q$ payments to take two opening names. Thus the pairs paid inside any one opening factor are disjoint, every gap issue remains intact, and that opening factor of size $s$ contributes exactly $q=s/2$ payments. Write $p_i$ for the parity of gap issue $i$ in a missing word.

For any prefix of an ordered matching the missing words are determined by the following requirements.

1. Every gap issue seen so far is mixed.
2. The sum of unspent opening letters and all $1+p_i$ so far is $h$ modulo two.
3. In each original constrained triple, either the surviving letters include both values or some spent pair internal to that triple has $p_i=0$.

To prove the description, iterate the two-completion test. With the issue parities specified, all orientations of the spent pairs having those parities $1+p_i$ must give an original missing word. The pairs are disjoint, so all these orientations may be chosen independently. Total parity is constant over the choices. A triple can never become constant if two survivors differ or if a spent pair within it is forced opposite. Otherwise choose its one possible internal pair equal to a common letter, and choose the same letter for each endpoint in the triple of a pair going outside. This witnesses failure for that triple, even when other triples constrain the same orientations. Universal satisfaction of a conjunction is equivalent to universal satisfaction for each triple. This proves both directions.

With no opening letter left, a triple must therefore contain an internal pair. It has exactly one, and that pair's distinct issue has even parity. Each such issue forms a separate factor $E_6$, the even mixed words on six names. Every remaining issue is mixed and all remaining issues together have just one parity constraint of value $h+q$. Thus the terminal law in the family is the product of $g$ copies of $E_6$ and one part of $q-g$ mixed sixes with total parity $h+q$. It depends on the matching and ordering only through renaming. Conversely any perfect matching with an internal pair per triple has a missing terminal word of this form because $q-g\ge1$ here. It is legal in every order. Indeed a terminal witness and the prefix description witness every preceding completion step, and an empty missing set cannot yield a later nonempty one. Such matchings exist by first choosing one of the three internal pairs per triple and then pairing the rest.

In a part made of $r\ge1$ mixed sixes subject to just one total parity, all pairs are eligible. Moreover any three distinct queried names can be toggled in the four indicated combinations, while keeping two untouched letters opposite in each affected six and fitting the total parity. After a payment each new name therefore has $6r+3$ partners. The part contributes

$$
f(r)=\frac{6r}{6r+3}=1-\frac1{2r+1}
$$

to the score for $D$. Each separate $E_6$ contributes $f(1)=2/3$. These prices hold for either parity.

In $A_s$ the two ordinary parts contain $q,q-2$ issues and have total parity $q+1$ each. In $B_s$ they contain $q-1,q-1$ issues and have total parity $q$ each. Each arrangement also has two separate $E_6$ factors. Consequently the conditional score difference is

$$
f(q)+f(q-2)-2f(q-1)
=-\frac{8}{(s-3)(s-1)(s+1)}<0.
$$

The conditional probability difference at this cut is the displayed quantity times $30/[3N(3N+4)]$. The conditional spectator law is the same in both arrangements by the interleaving calculation below.

In the original $6+8$ comparison, both arrangements end with two $E_6$ factors, one two-issue mixed part of odd total parity, and one three-issue mixed part of even total parity. This gives the same score $314/105$. More strongly, the terminal missing sets of the two special factors together agree up to renaming. The conditioned spectator law also agrees. Coupling by the renaming at this cut and using corresponding draws and issues at every later step gives **the same entire anonymous future law conditional on earliest replacement**.

## Conditioning prices including all competition

For any opening factor $F$ of even size $2q_F$ define

$$
Z(F)=\frac1{q_F!}\sum_{\text{legal ordered complete old matchings in }F}
                 \prod_{t=0}^{q_F-1}\frac{2}{d_t}.
$$

Here $d_t$ is the actual number of partners of the next chosen old payer immediately before its payment in the full local history. It includes any eligible newly issued name. The denominator $N+4j$ for the global first-name draw is handled below. A factor of odd size or with no legal matching makes $E$ impossible.

There is an explicit formula for $Z_g(s)=Z(H_{s,g,h})$ independent of $h$. Take the $3^g(s-2g-1)!!$ perfect matchings with one internal pair in each designated triple. For an ordering of one of these matchings and a prefix of length $t$, let $i_t$ count triples whose internal pair has already paid. Let $j_t$ count triples whose third member has paid in an external pair while the internal one still awaits payment. Their surviving old pair is then its own mixed two-name part. The $i_t$ even issues have separated. All other names lie in one part of size $c_t=s+4t-6i_t-2j_t$. To see this, apply the prefix description. Each separated pair or even issue has its own fixed parity. On the remaining names there is one overall parity and just the independent requirements that intact triples and unpinned gap issues be mixed. Any two such names can pay by the same witnesses as for the initial part. Within any one group, take opposite payer letters and fit total parity with a third name of the group. Between two groups, keep the unqueried members mixed and use a payer letter to fit parity. Free names also work, including when both are free. The independent parts cannot meet one another.

It follows that $d_t=1$ if the next step pays one of the $j_t$ separated pairs and $d_t=c_t-1$ otherwise. The resulting finite expression is

$$
Z_g(s)=\sum_{\text{indicated perfect matchings }M}
    \frac1{q!}\sum_{\text{orders of }M} \prod_{t=0}^{q-1}\frac{2}{d_t}.
$$

Every term is positive. For instance $Z_0(s)=(s-1)!!\prod_{t=0}^{q-1}2/(s+4t-1)$. The factors $Z$ are unnormalized weights and can exceed one.

Fix one successful ordered local history for *each* opening factor, including spectators. They can be interleaved in $Q!/\prod_F q_F!$ ways. Every such ordering gives the same local factors since payments never change an independent factor. Its global first-name denominators multiply to $\prod_{j=0}^{Q-1}(N+4j)$ regardless of ordering. Summing over local choices gives the full event probabilities

$$
K=\frac{Q!}{\prod_{j=0}^{Q-1}(N+4j)}
       \prod_{F\ {\rm spectator}}Z(F),\qquad
P(E\mid A_s)=KZ_0(s)Z_2(s),\qquad
P(E\mid B_s)=KZ_1(s)^2 .
$$

For a comparison with positive spectator weights both probabilities are positive. With $K$ calculated using that comparison's actual $N$ and spectators, the same formula applies to the original trade using $Z_0(6)Z_2(8)$ and $Z_1(6)Z_1(8)$. Conditioned on $E$, local ordered histories in all opening factors are independent, weighted by their local products. In particular the expected sum $S_E$ of spectator scores at the observation cut is common to the two arrangements. For each side separately its joint price $P(D,E)$ is its above $P(E)$ times

$$
\frac{30}{3N(3N+4)}\,[S_E+\text{that side's terminal special score}].
$$

Thus the conditional difference is a difference in the continuation even after accounting for the unequal chances of replacement.

## Exact checks at the two finite trades

| Factor | Immediate score | $Z_g(s)$ | Terminal score given $E$ |
| --- | ---: | ---: | ---: |
| Six free, odd | $2/3$ | $8/39$ | $6/7$ |
| Six, one mixed triple, even | $466/525$ | $128/105$ | $22/15$ |
| Eight free, either parity | $8/11$ | $16/209$ | $8/9$ |
| Eight, one mixed triple, either parity | $1048/1155$ | $1360/3003$ | $32/21$ |
| Eight, two mixed triples, either parity | $9032/8085$ | $22144/8085$ | $32/15$ |

| Trade and side | Immediate special score | $P(E)/K$ | Terminal special score |
| --- | ---: | ---: | ---: |
| Original $A$ | $14422/8085$ | $177152/315315$ | $314/105$ |
| Original $B$ | $10366/5775$ | $34816/63063$ | $314/105$ |
| $A_8$ | $14912/8085$ | $354304/1689765$ | $136/45$ |
| $B_8$ | $2096/1155$ | $1849600/9018009$ | $64/21$ |

At $s=8$ the raw score differences are $16/539$ and $-8/315$. The conditions refer to the shortest possible gap only. They provide no average information lower bound over the probabilities of reaching the two openings.

The direct finite replay applies the two-completion rule to every old pair at every step and calculates actual degrees from flip witnesses, including young competitors. Its partial two-payment pilot took 0.03 seconds with under 15 MiB resident memory. The final calculation of both parities at size eight took 0.04 seconds with under 15 MiB. An independently implemented sum over labelled perfect matchings reproduced all five rows of the factor table. Its six-name pilot took 0.02 seconds, and the full check took 0.03 seconds with under 14 MiB. Deliberately charging every payer for the whole family at every step changes the eight-name one-triple weight from $1360/3003$ to $48/1463$. [Direct recurrence](replay.py) · [Exact results](results.json) · [Matching check](check_matchings.py)
