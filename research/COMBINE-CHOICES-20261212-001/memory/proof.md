# What survives forgetting the individual names

**Standard statement.** Fix the initial zero and the named [running-parity prescription](../parity/recipe.md). At a completed round let $k$ count free inputs, $m$ count true inputs, and $s$ count odd running results, including the latest one. Two complete **unlabelled** present relations of the marked prescription are isomorphic exactly when $(k,m,s)$ agree. With the extra double omitted the criterion is exactly $(k,s)$. For fixed $k$ this gives $1+k(k+1)/2$ marked types and $k+1$ unmarked types. A present relation means the entire Boolean table up to a single permutation of available names. Bit values retain their meaning.

**Nearest known result.** The [parity construction](../parity/proof.md) identifies the result with the previous result and the new input combined by parity. The [present-state preference](../selection/parity.md) preserves this output on every tie and counts true inputs by its ten-name parts. Its wider family of preferred histories does **not** have the above isomorphism classification. Even one fixed input word there can have arbitrarily many distinguishable completed states.

## Inventory of the complete missing relation

Write $M_r$ for a group of $r$ named bits required to contain both values; a free place has no such requirement. The detached parts are $O_2$, an opposite pair, $E_6$, a mixed even six, and $T_{10}$, a mixed four and a mixed six of odd joint parity. Inside the large part there may also be an eight-name group $K_8$ on a pair $I$ and a six $V$, with condition

$$M(V)\;\land\;\big(M(I)\ \lor\ p(V)=0\big).$$

Here $p$ is total parity. Take the product of every listed local condition, then require a single total parity on all names of the large part. This describes the **entire** missing set. The allowed relation is its complement. Let $e=1$ for the extra double and $e=0$ for the version without it.

| Kind | Number at the completed cut |
| --- | ---: |
| Detached $O_2$ | $1+6k+s$ |
| Detached $E_6$ | $5k-em$ |
| Detached $T_{10}$ | $em$ |
| Free places in the large part | $4k+s$ |
| $M_3$ | $3+2k-s$ |
| $M_4$ | $2k-e(k-m)$ |
| $M_5$ | $1+4k$ |
| $M_6$ | $4+8k$ |
| $K_8$ | $e(k-m)$ |

The parity of the large part is $1+s+e(k+m)$ modulo two. Indeed the seed's missing parity is even; the eight opening births and each later $32+e$ births switch it once per birth. Each detached pair and ten contributes odd parity, each detached six even. The inventory sums to $40+(128+4e)k$ names.

**Derivation.** In a product of local requirements with one total parity, a cross between distinct ordinary mixed groups requires their shortened groups mixed and adds a mixed six. A double on one group, leaving $r$ old names and making $D$, imposes exactly $M(D)$ and $M_r$ or $p(D)=0$. With zero or one old names, $D$ is a detached $E_6$ and a lone survivor is free. If a letter of $D$ then successfully crosses to an ordinary outside group, both parities of $D$ must work at the same remainder. This forces $M_r$ exactly. At $r=2$ those old positions detach as an opposite pair. These identities follow by requiring the two old orientations of the spent pair. The opening leaves one such pair, three unused mixed triples and its fresh receipt six beside the ready five and three sixes. This gives the initial inventory. [Two-completion rule](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

In one round write $a$ for the incoming result, $b$ for the new input and $c=a\mathbin{\mathrm{XOR}}b$ for the paid result. In counting additions keep apart the four old ready groups and their four replacements of the same sizes.

1. The three crosses on the reserves give the two triples $G,Z$ and three full groups. The cross on $Z$ and the free choice on $G$ leave two detached pairs. Their fresh groups are the new reserve and the free choice receipt. On each of the two input sources, the two common crosses and doubles leave a detached even six and a free old singleton on the short side. The two actual deliveries on the long side force its two old survivors opposite and leave its flexible six as an ordinary mixed four. The four deliveries produce four fresh receipt sixes. With the mark, $b=1$ replaces the disabled $E_6$ of the new input by $T_{10}$. At $b=0$ the two deliveries can be calculated first; the mark doubles the resulting ordinary four, replacing it by $K_8$. Those are the only changes.
2. In a two-input preparation let $x$ count deliveries to $H$ out of the two, the others going to $J$. After the four common births, the old remainders at $W,V$ have sizes $3-x$ and $x$. Pay the enabled source once. At $x=0$ the remainders give one ordinary triple. At $x=1$ or $2$ they give one detached pair and one free singleton. In each case the disabled output is a detached even six, the paid source leaves an ordinary mixed five, and its payment makes a receipt six. For the first two preparations the counts are $a+b$ and $2-a-b$ as integers. Exactly $1-c$ of them have $x=0$. The third count is one or two, so it always gives a pair and a singleton. The three preparations together therefore add $2+c$ detached pairs, $2+c$ free singletons and $1-c$ ordinary triples, besides their three even sixes, three fives and three receipts.
3. The shared spare $S$ finishes as an ordinary triple. $F_2$ supplies a single additional spare letter and finishes as a mixed five. $T_2$ and the first reserve replacement give the next two reserve sixes; $F_3,T_3$ give the five and six for the incoming result. The other receipts persist as unrestricted mixed sixes subject only to the total. This accounts for every surviving slot of the recipe. In particular one unmarked round adds $6+c$ pairs, five even sixes, $4+c$ free places, $2-c$ triples, two fours, four fives and eight sixes outside the next ready groups. Summing and applying the one marked substitution gives the table.

The detached groups are the actual components of their respective sizes in the two-letter permission menu. The remaining names all belong to one larger component. Each ordinary or free letter can flip with a letter of an ordinary six, with mixed tails and a spare mixed six fitting the parity. A letter of $I$ in $K_8$ can do this with $V$ even, and a letter of $V$ can do it with $I$ opposite. Within $E_6$ every pair can flip, and the two mixed groups of $T_{10}$ can also flip together across their division. Any cross between distinct factors would violate their fixed parities. Thus $k$ is read from the width, $s$ from the number of two-name parts, and $m$ in the marked version from the tens. Conversely if the indicated statistics agree, pair every group with one of the same kind, respecting the two subgroups of $K_8$ and $T_{10}$, and pair the free places arbitrarily. This single bijection preserves each local predicate and the large part's parity. [Complete physical menus](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus)

## Exact information and opposite outputs

Starting with $c_0=0$, the running word $c_1\dots c_k$ determines the input word by $b_i=c_{i-1}\mathbin{\mathrm{XOR}}c_i$. Hence every running word occurs. In the unmarked case there are $k+1$ possible weights $s$, with $\binom{k}{s}$ input words at one type. In the marked case $m$ is the number of transitions of the running word including its initial zero. At $m=0$ only $s=0$ is possible. At $m>0$ the running word has $\lceil m/2\rceil$ positive runs of ones and $\lfloor m/2\rfloor$ required positive runs of zeros, besides an optional leading zero run. Thus

$$
 \lceil m/2\rceil\le s\le k-\lfloor m/2\rfloor .
$$

Every integer in the interval occurs. There are $k-m+1$ such values and $1+k(k+1)/2$ types in total. More precisely the multiplicity at $m>0$ is $\binom{s-1}{\lceil m/2\rceil-1}\binom{k-s}{\lfloor m/2\rfloor}$. At fixed $k$ the two type counts give the exact worst-case fixed-length summary costs for the complete unlabelled state, the ceilings of their base-two logarithms.

* Inputs $11$ and $01$ give running words $10$ and $01$. Both have $s=1$, so their full **unmarked** completed relations at 296 names are isomorphic although the latest actual outputs are opposite. Supplying the pair of named final carriers or the matched receipts distinguishes which role was paid.
* Inputs $110$ and $011$ give $100$ and $010$. Both have $(k,m,s)=(3,2,1)$. The full **marked** states at 436 names are isomorphic, including all the detached parts. At $k=2$ the four inputs still give four different marked types.

Every input position can reverse the final result when changed, even though the latest answer alone is one bit. A reader receiving all raw bits in any order can accumulate this single answer with one bit of state; it needs all $k$ raw bits for every input. A reader given only the present unlabelled marked relation obtains the answer as $m\bmod2$. The unmarked collision precludes such a rule from the unlabelled relation alone. The whole ordered list of actual parity reports has $2^k$ possibilities and costs $k$ bits to retain. With the supplied labels and the fixed recipe, the unspent member of the two candidate $G$ slots at each earlier free decision persists in its detached pair, so even the named surviving roster can identify those $k$ earlier choices. That uses the correspondence to their producing roles.

## A change of matching at the current-state preference

Use two ordinary marked rounds with inputs $11$, then take the input $0$ in the third. The incoming bit in round three is $a=0$, and the new bit is $b=0$. The actual ten count is two. The [preference](../selection/parity.md#a-fixed-rule-applied-to-each-present-relation) after the free decision tests only $a\mathbin{\mathrm{XOR}}b=m\bmod2$ besides the local template and the physical permission. At cut 19 of this round, after paying the first intermediate $F_1$, **both** local templates $00$ and $11$ can match the entire present relation on their respective positions.

Here is the substitution at the level of exact local predicates. By cut 18 both deliveries from each input source have been paid. The $00$ template has $E_6$ and $K_8$ on the marked source and the $11$ template has $T_{10}$ and an ordinary $M_4$ in their place. The older two rounds supply a full detached ten and a spare ordinary four. Use them in the $11$ match, leaving the $00$ marked-source $E_6,K_8$ outside. The other differences exchange the roles of $H,J$ in each intermediate preparation. The first $F_1$ crosses one letter of each, so at cut 19 the actual $H_1,J_1$ survivors have sizes $5,3$ and can serve as the alternative $J_1,H_1$ of sizes $5,3$. All other local predicates and group sizes then coincide. A match assembled from entire factors and ordinary groups in this way is exact at every exterior: its unrestricted local product is precisely the template's, and the physical total parity selects the required section. Outside ordinary sixes still admit two settings differing in one name when the local parity is adjusted, as the preference requires.

Pay birth 20, $T_1$, in this $11$ match. It now consumes one letter from the actual five instead of the actual three, and one from the same ordinary spare $S$. The fresh six and shortened spare are as before. The other two groups now have sizes four and three in the main part. The prescribed $00$ move would have left a five in the main part and a detached opposite pair. At cut 20 choose a $00$ match again, this time using an old ordinary five and an old detached opposite pair in those two positions. Restore the actual marked-source groups; the borrowed ten and four were untouched by birth 20. Put the new ordinary four and triple outside. There are enough of all these groups among the first two completed rounds, and further ordinary sixes witness both exterior parities. Follow this last match through the endpoint, taking its actual permitted receipts. Both changes of match are allowed by a test of the entire relation. The result bit is still zero.

The endpoint differs from the fixed-recipe endpoint by the substitution

$$ \text{one ordinary five and one detached opposite pair}\quad
 \longmapsto\quad \text{one ordinary four and one ordinary triple}. $$

The parity of the large part adjusts to its one fewer detached odd pair. The usual word $110$ ends with 20 detached opposite pairs; this preferred route with that same word has 19. Thus no relabelling equates the two full states. For an arbitrarily long example, use inputs $11$ followed by $r$ zeros. In each subsequent round one may choose this substitution once or use the prescribed round. The old true inputs leave their tens available. Each ordinary round contributes four spare fives and at least six spare opposite pairs beyond the next ready groups, so both choices can continue even when every preceding opportunity was used. There are at least $r+1$ inequivalent endpoints for this **same** input word, distinguished by the opposite-pair count. This refutes the same classification under all ties without changing the all-ties parity and renewal theorem. An exact classification of all additional preferred states is left open.

## Full-relation checks

The [checker](check.py) physically conjoins and eliminates at each birth. At the prescribed endpoints it compares the full missing Boolean function to the inventory on the actual names, then constructs one bijection for each proposed collision and compares the entire transported predicate. This confirms the opposite outputs at 296 names and the equal marked states at 436. For the change-of-matching control it also reconstructs the local two-parity tables at cuts 19 and 20 from their own entrance, checks both entire relabelled tables with their exterior predicates, and tests the constrained deliveries and final offers on the changed physical route. The third round's twentieth pair was $(2213,2233)$ on the fixed recipe and $(2213,2227)$ on the alternative. The resulting inventories had 20 and 19 detached opposite pairs, respectively, and two tens each. [Exact controls](check.json)

From the repository root run `PYTHONPATH=tools .venv/bin/python -B research/COMBINE-CHOICES-20261212-001/memory/check.py`. The one-round pilot took 0.45 seconds. The complete control took 7.16 seconds and peaked at 75,784 KiB under a 768 MiB cap.
