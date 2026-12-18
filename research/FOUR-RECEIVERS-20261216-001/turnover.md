# The turnover test: the restriction after every receiving name is spent

**After all 24 receiving names are spent, the restriction "U and P are never odd together" is still present on four new issues, and a paid reading still shows it.** On the first history all sixteen payments of the frozen transfer are legal. The table after them is exactly what the first test's lists fix. The sixteen groups have 5,376 parity vectors, the four outputs allow ten sign lists, and the totals over each issue's 22 descendants are the six collected lists. Each output passes the four-payment odd test on a fresh copy. On one copy the output of U read odd and then the output of P is refused at its last trial. U then Q pays, and so does U then R. U, Q, then R is refused at the third reading. The proof of prediction 8, in the form with an exterior, is complete for any state with full one-letter erasures and any sets Σ(x). One of its sentences needs a hypothesis that was left out: at one setting of the companions, every companion group must be mixed. Three of the four registered controls hold. The fourth does not: one payment between a companion of U and a companion of P leaves descendant parts of 6, 6, 36 and 44, not the advisor's 6, 6, 6, 16, 22 and 36. That one payment, with no output paid and no reader, still shows the role. After it neither output of the excluded pair can be odd, and Q and R stay one part of 44. After the same payment with a companion of Q instead, P's 22 descendants split off as 16 and 6 with sign 0. So the outputs are not the only names that hold the restriction. The second history is the first with P and Q exchanged in every number, a check of the code. Numbers are computations unless marked as proofs. [Code](turnover.py) · [Output](turnover.json) · [Free draw](draw.md)

## The entrance

The [frozen test](test.md) may start when the collection of the [first test](design.md) worked on both histories, with issue membership and roles fixed by the four final payments. The first test found that it did ([collection](collection.md)). On both histories U = 465–470, P = 471–476, Q = 477–482 and R = 483–488 are one separate part of 24 among 328 names, every issue mixed. They allow six sign lists (u, p, q, r): the even lists without u = p = 1 on the first history and without u = q = 1 on the second. The [independent check](review/internal.md) upholds these lists on both histories, with fixes, none a block. The gate in [the entrance note](entrance.md) is passed. I recomputed the cut from the seed with the first test's builder: the 80 payments, the named and origin products of `collect.json`, the 21 parts, and the six lists over all 2,401 weight vectors of the receivers, all identical (`turnover.json`, "cut").

The first test also found that the two registered histories are one set of payments in two orders ([collection](collection.md#one-history-in-two-orders)). So, as [entrance.md](entrance.md#what-changes) registers, the second history is reported only as a check of the code, no transfer of a choice between matched preparations is claimed, and the result is stated for the first history. Wherever the revision of entrance.md ("Revised before the run") differs from its first layer, the revision is the reading used here.

## The law and the instrument, as used

The law of the brief agrees with the records. A state is a table of missing words on the living names. A payment of two living names issues six fresh names. It joins the payers and fresh names by the rule that allows every odd word and both constant words on those eight names, and then forgets the payers. So $(s,y)$ is missing afterwards exactly when $y$ is mixed and $(s,p)$ was missing for both payer fillings $p$ of parity $1+\pi(y)$. A payment is legal exactly when some word is still missing afterwards. The original seed misses the even words with two, four or six ones. The free draw is a uniformly drawn eligible first name, then a uniformly drawn legal partner. An unordered legal pair $i,j$ has chance $(1/e)(1/d_i+1/d_j)$. The implementation is the program's exact update ([`words.py`](../COMBINE-AGAIN-20261215-001/words.py)), reached through the first test's [`prepare.py`](prepare.py). The paragraph of the brief agrees in every respect with `collection.md`, "The law and the inputs", with the copy record and with the update's code (`words.pay`, `words.step`), with six fresh names at every payment. I found no difference.

Functions of the first test relied on, and how each was checked where it is used:

* `prepare.preparation` and `prepare.Run` build the cut. Checked against `collect.json`: the named and origin products, part sizes and lists agree.
* `prepare.Plan` writes every schedule before any table is computed. The transfer, every reading and every control are planned in full first, and a refusal ends a schedule without changing a later name.
* `words.step` and `words.menu` give legality and prices. At every payment of this note legality is tested three ways, and the three always agree: the menu offers the pair, the update leaves a missing word, and two missing words differ on exactly that pair (`words.witness`). Every living name was eligible at every state.
* `prepare.parity_projection` gives the parity vectors. Checked by an exact count. At one exterior the missing words on the 88 descendants number 10,972,037,895,634,800,000,000,000. That is exactly the sum, over the 5,376 vectors, of the products of the numbers of mixed words of each group's parity. No missing word has a constant group, so the table on the descendants is every mixed word of those vectors and nothing else.
* `prepare.by_weights` reads the weights on the outputs, with 40 random symmetry tests inside groups.
* `prepare.menu_parts` gives the parts. Each part was a complete menu wherever it is used for a price: every name's legal partners are the other names of its part.

The instrument as [refereed](../ANCESTRAL-USE-20261215-001/decision.md#after-the-referee) is used here. **Convention:** a six *admits an odd word* at a setting of the other names when some missing word at that setting is odd on the six. **Hypotheses of the reader and of the copy:** the six is an intact issue; the rest of the state is any state with full one-letter erasures; no payment between the four uses a name of the six or of the four payments' own births. Every copy and every reader below has its four payments consecutive in its schedule, so these hold. **A completed reading selects:** it leaves exactly the settings of the other names at which the six admitted an odd word. Every reading below says whether it is on a fresh copy or follows another reading on the same copy. The copy's one-issue table is re-derived below from the definition of a payment, and is not cited.

The first test's check left three fixes that bind this wording: the three-issue baseline holds for its stated class of growth; the rule for which issue is set apart with U holds for schedules in which exactly one receiving pair consists of two names of one birth, whose own payers come from two births; "exactly four kinds" of table on four issues is conditional on the stated rules for the paying names. None of the three is used as a premise here.

## The frozen transfer on the first history

In the order U, P, Q, R: double the issue on its first two names and on its next two, pay the first name of each new issue together, then pay the issue's last two names. The fourth birth is the output. With $x_1\ldots x_6$ the issue, the payments are $(x_1,x_2)\to A$, $(x_3,x_4)\to B$, $(a_1,b_1)\to C$, $(x_5,x_6)\to D$. Every living name is eligible at every state, and the payers' part is a complete menu at every state. So a pair in a part of size $c$ costs $2/[e(c-1)]$. The family is the 24 receiving names with all their descendants, and its price is $(1/n_f)(1/d_i+1/d_j)$ ([reading](reading.md#the-readings)). "Origin pairs" counts the living pairs with the same two payer births.

| # | Payment | Pair | Legal | Living $e$ | Part $c$ | Named | Family $n_f$ | Family price | Origin pairs |
|---:|---|---|---|---:|---:|---|---:|---|---:|
| 1 | U double 1 | (465, 466) | yes | 328 | 24 | 1/3772 | 24 | 1/276 | 15 |
| 2 | U double 2 | (467, 468) | yes | 332 | 28 | 1/4482 | 28 | 1/378 | 6 |
| 3 | U cross | (489, 495) | yes | 336 | 32 | 1/5208 | 32 | 1/496 | 36 |
| 4 | U output | (469, 470) | yes | 340 | 36 | 1/5950 | 36 | 1/630 | 1 |
| 5 | P double 1 | (471, 472) | yes | 344 | 40 | 1/6708 | 40 | 1/780 | 15 |
| 6 | P double 2 | (473, 474) | yes | 348 | 44 | 1/7482 | 44 | 1/946 | 6 |
| 7 | P cross | (513, 519) | yes | 352 | 48 | 1/8272 | 48 | 1/1128 | 36 |
| 8 | P output | (475, 476) | yes | 356 | 52 | 1/9078 | 52 | 1/1326 | 1 |
| 9 | Q double 1 | (477, 478) | yes | 360 | 56 | 1/9900 | 56 | 1/1540 | 15 |
| 10 | Q double 2 | (479, 480) | yes | 364 | 60 | 1/10738 | 60 | 1/1770 | 6 |
| 11 | Q cross | (537, 543) | yes | 368 | 64 | 1/11592 | 64 | 1/2016 | 36 |
| 12 | Q output | (481, 482) | yes | 372 | 68 | 1/12462 | 68 | 1/2278 | 1 |
| 13 | R double 1 | (483, 484) | yes | 376 | 72 | 1/13348 | 72 | 1/2556 | 15 |
| 14 | R double 2 | (485, 486) | yes | 380 | 76 | 1/14250 | 76 | 1/2850 | 6 |
| 15 | R cross | (561, 567) | yes | 384 | 80 | 1/15168 | 80 | 1/3160 | 36 |
| 16 | R output | (487, 488) | yes | 388 | 84 | 1/16102 | 84 | 1/3486 | 1 |

Each payment acts in the one part that holds the receivers and their descendants. That part grows from 24 to 84 names before the last payment, and every other part is untouched. Products from the cut: named $1/1{,}408{,}597{,}319{,}911{,}073{,}517{,}211{,}818{,}995{,}713{,}545{,}312{,}334{,}566{,}859{,}237{,}679{,}431{,}680{,}000{,}000\approx7.0993\times10^{-64}$; with origins $\approx7.8234\times10^{-50}$; family $\approx2.7668\times10^{-50}$ (exact fractions in `turnover.json`).

**After the transfer.** There are 392 living names in parts 2×4, 6×6, 26×10 and 88. All 24 receiving names are spent: 465–488 are not living, checked before any reading. The 88 are the sixteen groups:

| Issue | First new issue, untouched five | Second new issue, untouched five | Third new issue | Output |
|---|---|---|---|---|
| U | 490–494 | 496–500 | 501–506 | 507–512 |
| P | 514–518 | 520–524 | 525–530 | 531–536 |
| Q | 538–542 | 544–548 | 549–554 | 555–560 |
| R | 562–566 | 568–572 | 573–578 | 579–584 |

The first three groups of each row are that issue's 16 *companions*.

## The table after the transfer

All of the following is read from the factored table of the whole state (`turnover.json`, "table after the transfer"), not from the composition. Each line is compared with `entrance_check.json`. The work followed the registered order: these parity vectors first, then the payment between companions (below), then the readings and the rest. The script runs them in that order.

| Quantity | Actual state | entrance_check.json | Agrees |
|---|---|---|---|
| The 88 descendants form a separate factor | yes: one part of 88; the exterior factor is one diagram node | (control: one part of 88 among 392) | yes |
| Parity vectors of the sixteen groups | 5,376, exactly the union over the six lists of the products of the one-issue vector lists | 5,376 | yes |
| Pairs (companions' totals, output signs) | 21 | 21 | yes |
| Sign lists the outputs allow | 0000, 0001, 0010, 0011, 0100, 0101, 0110, 1000, 1001, 1010 | the same ten | yes |
| They are exactly the lists below a collected list | yes | yes | yes |
| Lists of the companions' totals | the same ten | the same ten | yes |
| Totals over each issue's 22 descendants | 0000, 0011, 0101, 0110, 1001, 1010 | the collected six | yes |
| Output lists at one list of companions' totals | at most 6, one total parity each; at all-even companions the six collected lists | 6; one parity; the six | yes |
| Weight vectors on the four outputs | 292, exactly the vectors with weights 1–5 whose parities are one of the ten lists | 292 | yes |
| Distinct sets of companions' totals left by an output list | 5 (and 5 distinct remaining tables by weight vector) | 5 | yes |
| Smallest sets of outputs never odd together | UP, UQR, PQR | UP, UQR, PQR | yes |
| Sets of outputs some allowed list makes all odd | none, U, P, Q, R, UQ, UR, PQ, PR, QR | the same | yes |

The output lists at each list $\kappa$ of companions' totals are:

| $\kappa$ | Output lists | | $\kappa$ | Output lists |
|---|---|---|---|---|
| 0000 | 0000, 0011, 0101, 0110, 1001, 1010 | | 0101 | 0000 |
| 0001 | 0010, 0100, 1000 | | 0110 | 0000 |
| 0010 | 0001, 0100, 1000 | | 1000 | 0001, 0010 |
| 0011 | 0000 | | 1001 | 0000 |
| 0100 | 0001, 0010 | | 1010 | 0000 |

In every case they are the lists $s+\kappa$ for the collected $s$ that are odd wherever $\kappa$ is (computation, all ten). The sets of companions' totals left by an output list are: by 0000, the collected six; by 0001, {0010, 0100, 1000}; by 0010, {0001, 0100, 1000}; by 0100 and by 1000, {0001, 0010}; by each of the five two-odd lists, {0000}.

**One supporting joint exterior at each old sign** (the frozen "at each source sign verify support on one joint exterior"). For each issue and each sign it can carry, I took one missing word of the whole table: one setting of all 392 names. In it the issue's 22 descendants have that total. I then fixed every other name as in the word and counted the missing words left on the 22.

| Issue, old sign | Sign list of the word | Missing words on the 22 at that exterior | Parity vectors (untouched five, untouched five, third, output) | One-issue table of entrance_check.json |
|---|---|---:|---|---|
| U, 0 | 0000 | 837,000 | 0000, 0110, 1010, 1100 | agrees |
| U, 1 | 1001 | 1,729,800 | 0001, 0010, 0100, 0111, 1000, 1011, 1101, 1110 | agrees |
| P, 0 | 0000 | 837,000 | as for U, 0 | agrees |
| P, 1 | 0101 | 1,729,800 | as for U, 1 | agrees |
| Q, 0 | 0000 | 837,000 | as for U, 0 | agrees |
| Q, 1 | 0011 | 1,729,800 | as for U, 1 | agrees |
| R, 0 | 0000 | 837,000 | as for U, 0 | agrees |
| R, 1 | 0011 | 1,729,800 | as for U, 1 | agrees |

**The old bit as the total over the new descendants** (the frozen question): preserved. At every exterior the totals over each issue's 22 descendants are the issue's old sign, and the six collected lists are held by these totals (computation; proof below).

## Proof of prediction 8

Notation. $\pi$ is parity, $M(w)$ says the word $w$ is mixed (neither all zero nor all one), sums are modulo two. For a payment of $a,b$, $P(v)$ is the set of the two fillings of $(a,b)$ with parity $1+v$. Both fillings of $P(v)$ give each payer both values: $P(0)=\{01,10\}$, $P(1)=\{00,11\}$. The update is
$$(s,z)\ \text{missing after}\iff M(z)\ \wedge\ \forall p\in P(\pi(z)):\ (s,p)\ \text{missing before}.$$
Everything in this section is proved from this definition alone.

**Fact 0 (full one-letter erasures persist).** If no two missing words differ at exactly one name before a payment, the same holds after it. *Proof.* Let $(s,z)$ and $(s',z')$ be missing afterwards and differ at exactly one name. If $z=z'$, then $s,s'$ differ at one name, and for $p\in P(\pi(z))$ the words $(s,p),(s',p)$ were both missing: a contradiction. If $s=s'$, then $z,z'$ differ at one letter, so $\pi(z)\ne\pi(z')$. All four fillings of the payers are then missing at $s$, among them $00$ and $01$, which differ at one name: a contradiction. The seed misses only words of weight 2, 4, 6, any two of which differ at two names or more. So every state reached by payments from the seed has full one-letter erasures.

**Fact 1 (intact issues).** Let $X$ be an intact issue: six names issued at one payment of a state with full one-letter erasures, all still living. At every setting $t$ of the other names, the missing words on $X$ are none, or all 32 odd words, or the 30 mixed even words. *Proof.* At birth, fix the setting $s$ of the old names other than the payers. By full erasures the fillings $p$ with $(s,p)$ missing contain no two at one letter's difference. Every even filling differs from every odd one at one letter, so the missing fillings lie inside $\{00,11\}$ or inside $\{01,10\}$. A mixed $y$ of parity 1 needs both of $P(1)=\{00,11\}$, and a mixed even $y$ needs both of $P(0)=\{01,10\}$. So at $s$ the missing $y$ are none, all mixed odd words, or all mixed even words. On six letters every odd word is mixed, so "all mixed odd" is all 32 odd words. Persistence: under a payment of $c,d\notin X$ with issue $Z$, fix the other names $s'$ and a word $z$ on $Z$. The set of missing words on $X$ at $(s',z)$ is empty if $z$ is constant. Otherwise it is the intersection, over the two $p\in P(\pi(z))$, of the sets at $(s',p)$. Each of these is $\emptyset$, the odd words or the mixed even words, and so is the intersection of two of them. (The [refereed record](../ANCESTRAL-USE-20261215-001/decision.md#after-the-referee) states the same fact; its hypotheses hold here, but the proof above does not need the citation.)

**Fact 2 (several intact issues at one exterior).** Let $X_1,\ldots,X_k$ be intact issues and $x$ a setting of all other names. Let $\Sigma(x)$ be the set of sign lists occurring among the missing words at $x$. Then the missing words at $x$ are exactly the words with every $X_i$ mixed and sign list in $\Sigma(x)$, and no two members of $\Sigma(x)$ differ at exactly one issue. *Proof.* A missing word has every issue mixed by Fact 1. Given $\sigma\in\Sigma(x)$ with a missing word $w$, replace $w_1$ by any mixed $w_1'$ of parity $\sigma_1$. The section of $X_1$ at $(x,w_2,\ldots,w_k)$ contains $w_1$, so by Fact 1 it is the whole class of parity $\sigma_1$ and contains $w_1'$. Repeat issue by issue. If $\sigma,\sigma'\in\Sigma(x)$ differ only at issue $i$, take $w$ missing with list $\sigma$. By the first part, the section of $X_i$ at $(x,w_{-i})$ then contains a mixed word of each parity, against Fact 1.

**Lemma 3 (a payment between two descendants of one issue acts on that issue's factor alone).** Suppose the living names are $Y\cup D_1\cup\cdots\cup D_k$, with fixed sets $T_i^0,T_i^1$ of words on $D_i$. Suppose every word of $T_i^b$ has total parity $b+c_i$ over $D_i$ for a constant $c_i$. Suppose also that at every setting $x$ of $Y$ the missing words are $\bigcup_{\sigma\in\Sigma(x)}T_1^{\sigma_1}\times\cdots\times T_k^{\sigma_k}$. Pay two names $c,d\in D_j$, issuing $Z$. Then the new state has the same form, with the same $\Sigma(x)$: $D_j$ becomes $D_j'=(D_j\setminus\{c,d\})\cup Z$, $T_j^b$ becomes
$$T_j'^{\,b}=\{(u,z):M(z),\ (u,p)\in T_j^b\ \text{for both}\ p\in P(\pi(z))\},$$
and $c_j$ becomes $c_j+1$. *Proof.* Fix $x$, words $v_i$ on $D_i$ for $i\ne j$, $u$ on $D_j\setminus\{c,d\}$ and $z$ on $Z$. By the update the word is missing after exactly when $M(z)$ and, for both $p,p'\in P(\pi(z))$, some $\sigma(p),\sigma(p')\in\Sigma(x)$ have $v_i\in T_i^{\sigma_i}$ for $i\ne j$, with $(u,p)\in T_j^{\sigma_j(p)}$ and $(u,p')\in T_j^{\sigma_j(p')}$. The sets $T_i^0,T_i^1$ have different totals, so they are disjoint, and each $v_i$ fixes $\sigma_i$: $\sigma(p)$ and $\sigma(p')$ agree off $j$. The two fillings have the same parity, so $(u,p)$ and $(u,p')$ have the same total over $D_j$ and fix the same $\sigma_j$. Hence $\sigma(p)=\sigma(p')=\sigma$, and the word is missing exactly when some $\sigma\in\Sigma(x)$ has $v_i\in T_i^{\sigma_i}$ ($i\ne j$) and $(u,z)\in T_j'^{\,\sigma_j}$. For $(u,z)\in T_j'^{\,b}$, $\pi(u)=b+c_j+\pi(p)=b+c_j+1+\pi(z)$, so the total over $D_j'$ is $b+c_j+1$. The other names $Y$ play no part, whatever $\Sigma(x)$ is.

**Lemma 4 (the copy's one-issue table).** Start from $T^b=$ the mixed words of parity $b$ on $x_1\ldots x_6$, and make the four payments of the copy. Write $a',b',c,d$ for the parities of the untouched five of $A$, the untouched five of $B$, all of $C$ and all of $D$. The result is
$$C^b=\{(A',B',C,D):\ M(A'),M(B'),M(C),M(D),\ a'+b'+c+d=b,\ (b=1\ \text{or}\ d=0)\}.$$
*Proof, every case of the split.*

1. *Payment $(x_1,x_2)\to A$*, with $r=x_3\ldots x_6$. The word $(r,A)$ survives when $M(A)$ holds and both fillings $p\in P(\pi(A))$ give mixed words $(p,r)$ of parity $b$. Parity: $\pi(r)=b+1+\pi(A)$. Mixedness: if $\pi(A)=0$ the fillings are $01,10$ and $(p,r)$ is always mixed. If $\pi(A)=1$ they are $00,11$, and $(00,r)$, $(11,r)$ are both mixed exactly when $M(r)$. So $T_1=\{M(A),\ \pi(r)+\pi(A)=b+1,\ \pi(A)=0\ \text{or}\ M(r)\}$.
2. *Payment $(x_3,x_4)\to B$*, with $r=(q,t)$ and $t=x_5x_6$. Both $q\in P(\pi(B))$ must give words of $T_1$. Parity: $\pi(q)=1+\pi(B)$ gives $\pi(t)+\pi(A)+\pi(B)=b$. $M(A)$ does not involve $q$. The guard needs $\pi(A)=0$ or $M(q,t)$ for both $q$. If $\pi(B)=0$ the fillings $01,10$ make $(q,t)$ mixed. If $\pi(B)=1$ the fillings $00,11$ make both mixed exactly when $t\in\{01,10\}$, that is $\pi(t)=1$. So $T_2=\{M(A),M(B),\ \pi(t)+\pi(A)+\pi(B)=b,\ \pi(A)=0\vee\pi(B)=0\vee\pi(t)=1\}$.
3. *Payment $(a_1,b_1)\to C$ (across).* Write $A=(a_1,A')$ and $B=(b_1,B')$. Both $(a_1,b_1)\in P(c)$ must give words of $T_2$. Mixedness: over the two fillings $a_1$ takes both values, and $(0,A')$, $(1,A')$ are both mixed exactly when $M(A')$; likewise $M(B')$. This is where the five-name remainders must mix. Parity: $\pi(a_1)+\pi(b_1)=1+c$ gives $\pi(t)+a'+b'+c=b+1$. Guard, with $\pi(A)=a_1+a'$ and $\pi(B)=b_1+b'$: if $\pi(t)=1$ it holds. If $\pi(t)=0$, both fillings must avoid $\pi(A)=\pi(B)=1$. For $c=0$ the fillings $01,10$ need $(a',1+b')\ne(1,1)$ and $(1+a',b')\ne(1,1)$, that is $a'=b'$. For $c=1$ the fillings $00,11$ need $(a',b')\ne(1,1)$ and $(1+a',1+b')\ne(1,1)$, that is $a'\ne b'$. In both cases the guard is $a'+b'+c=0$. So $T_3=\{M(A'),M(B'),M(C),\ \pi(t)+a'+b'+c=b+1,\ \pi(t)=1\vee a'+b'+c=0\}$.
4. *Payment $(x_5,x_6)\to D$.* Both $t\in P(d)$ have $\pi(t)=1+d$, and $T_3$ reads $t$ only through $\pi(t)$, so both fillings ask the same. Parity: $a'+b'+c+d=b$. Guard: $\pi(t)=1$, that is $d=0$; or $a'+b'+c=0$, that is $d=b$ by the parity. So the guard is $d=0$ or $b=1$.

Mixedness of $C$ and $D$ comes from the law's "$z$ mixed". With $\kappa=a'+b'+c$: at $b=0$ only $(\kappa,d)=(0,0)$; at $b=1$, $(1,0)$ or $(0,1)$. Counting mixed words (15 of each parity on five names; 30 even and 32 odd on six) gives 837,000 words at $b=0$ and 1,729,800 at $b=1$. These match the literal computation in `entrance_check.py` and the counts at the supporting exteriors above.

**Theorem 5 (prediction 8, with an exterior).** Take a state with full one-letter erasures holding $k$ intact issues of six, a setting $x$ of all other names, and $\Sigma(x)$ as in Fact 2. Apply the across copy to every issue: the $4k$ payments in any order, with no other payment among them. Then:

* (i) every payment is legal when some $\Sigma(x)$ is nonempty;
* (ii) at $x$ the missing words on the descendants are $\bigcup_{\sigma\in\Sigma(x)}\prod_iC^{\sigma_i}$;
* (iii) the outputs allow at $x$ exactly the lists below a member of $\Sigma(x)$;
* (iv) the totals over each issue's 22 descendants are exactly $\Sigma(x)$;
* (v) at a setting of the companions *in which every companion group is mixed*, with totals $\kappa$, the outputs show exactly the lists $\sigma+\kappa$ for the $\sigma\in\Sigma(x)$ that are odd wherever $\kappa$ is.

*Proof.* By Fact 2 the state has the form of Lemma 3 with $T_i^b$ the mixed words of parity $b$ and $c_i=0$. Apply Lemma 3 at each of the $4k$ payments, each of which pays two descendants of one issue. This gives (ii), with each issue's factor carried through Lemma 4 and $c_i=4\equiv0$. (iv) follows since $\kappa_i+d_i=\sigma_i$. For (iii), the pairs allowed for $\sigma_i=0$ give $d_i=0$, and those for $\sigma_i=1$ give $d_i\in\{0,1\}$ with $\kappa_i=1-d_i$. So $d$ is allowed exactly when $d\le\sigma$ for some $\sigma\in\Sigma(x)$, and every such $d$ occurs, since every class used is nonempty. For (v), with the companion words fixed and mixed, $d_i=\sigma_i+\kappa_i$, which needs $\sigma_i\ge\kappa_i$. For (i), the final table is nonempty, and a missing word after a payment pulls back to two missing words before it. So each intermediate table is nonempty, and each payment left a missing word.

*Hypotheses here.* The four receivers are intact at the cut: births 77–80, all 24 living. The cut was reached from the seed by legal payments, so it has full erasures (Fact 0). The sixteen payments each pay two descendants of one issue, with nothing in between. On this state the receiving part is a separate factor, so $\Sigma(x)$ is the six collected lists wherever the exterior is supported ([collection](collection.md#what-each-stage-leaves)). Theorem 5 then gives exactly the ten, the six and the lists by $\kappa$ that the computation found.

**A sentence of the revision that is false as written, and its correction.** The revision says: "at one setting of the companions with totals κ the outputs show exactly the lists s − κ for the members s of Σ(x) that are odd wherever κ is". It needs every companion group mixed at that setting. If one group is constant nothing is missing there, because $C^b$ requires $M(A'),M(B'),M(C)$. *Smallest counterexample* (computation, `turnover.json`, "the sentence on one setting of the companions"): one intact issue, five payments from the seed. Pay $(1,2)$ to issue 9–14, then copy it: $(9,10)$, $(11,12)$, $(15,21)$, $(13,14)$. At the exterior 3, 4 = 1 and 5–8 = 0, $\Sigma=\{1\}$. Set the first untouched five to 00000 and the other two companion groups to mixed even words, so $\kappa=0$. The sentence predicts the output list 1, and no word is missing. With the first untouched five mixed even instead (still $\kappa=0$), the output shows exactly list 1. *Corrected:* "at one setting of the companions in which every companion group is mixed, with totals κ". The same qualification applies to the revision's sentence "At one setting of the companions with totals κ, the outputs show the lists s − κ …". The composition in `entrance_check.py` works with the pairs (κ, d) and is not affected. This is a narrowing of a sentence, not a failure of a prediction.

**The two replaced consequences.**

*Corollary 6 (the second replacement).* After one copy each output is an intact issue: six names issued at one payment, all living. The state has full erasures (Fact 0). Apply Theorem 5 to the outputs, with exterior $x'=(x,w)$, where $w$ sets the first companions. By (v), $\Sigma'(x')=\{\sigma+\kappa(w):\sigma\in\Sigma(x),\ \sigma\ge\kappa(w)\}$ if every group of $w$ is mixed, and $\emptyset$ otherwise. The second outputs allow, over all $w$, $\bigcup_w{\downarrow}\Sigma'(x')={\downarrow}\Sigma(x)$. Every $\sigma-\kappa$ lies below $\sigma$, and $\kappa=0$ gives $\Sigma(x)$ itself. Here ${\downarrow}$ is the set of lists below a member (the literature's lower set, or downward closure). For one issue, the triples $(\kappa^1_i,\kappa^2_i,d^2_i)$ are $(0,0,0)$ at $\sigma_i=0$, and $(1,0,0)$, $(0,1,0)$, $(0,0,1)$ at $\sigma_i=1$. Each triple fixes $\sigma_i$, so the number of triples of lists is $\sum_\sigma3^{|\sigma|}=1+5\cdot9=46$ for the six collected lists.

*Corollary 7 (any number of replacements).* After $n\ge1$ replacements the outputs at $x$ allow exactly ${\downarrow}\Sigma(x)$. Induction uses Corollary 6's step and ${\downarrow}{\downarrow}={\downarrow}$. The withdrawn sentence is empty as written. If a nonempty $\Sigma$ is closed under going below and has a member with a 1 at issue $i$, then that member less issue $i$ also lies in $\Sigma$, and the two differ at exactly one issue, against Fact 2. So only $\{0000\}$ qualifies. What every replacement passes to the outputs is ${\downarrow}\Sigma(x)$. It is fixed by its smallest excluded sets, here UP, UQR and PQR: the excluded lists are 1100, 1101, 1110, 1111, 1011 and 0111, and the smallest are 1100, 1011 and 0111. The signs themselves stay in the totals over all descendants.

**The verdicts of the readings follow.** Take the reader's refereed statement: it completes exactly when the six admits an odd word at some setting, and then leaves exactly those settings. Then Theorem 5 gives the verdicts below without the computation. The reader on the output of $X$ completes exactly when some collected list has $X$ odd, which holds for all four. After the output of U is read odd, the remaining settings have $d_U=1$, so $\sigma_U=1$ and $\kappa_U=0$, so $\sigma\in\{1001,1010\}$ and $\sigma_P=0$. Then P's output admits no odd word anywhere and its reader is refused. Q's output can be odd in 1010 and R's in 1001. After U and then Q are read odd only 1010 remains, so R's reader is refused.

So the proof of prediction 8 is complete. Every step is proved from the definition of a payment, with one sentence corrected by the added hypothesis. The computation on this state agrees with every clause.

## The readings after the transfer

Each reading starts from a fresh copy of the state after the sixteen payments: 392 names, all eligible. The reader on a six $x_1\ldots x_6$ pays $(x_1,x_2)\to A$, $(x_3,x_4)\to B$, $(x_5,a_1)$, then tries $(x_6,b_1)$. "Family" is the 88 descendants and everything they issue.

**Each output alone, each on a fresh copy.** All four pay, at the same prices. For the output of U the payments are (507, 508), (509, 510), (511, 585) and (512, 591), at 1/17052, 1/18018, 1/19000 and 1/19998, in parts of 88, 92, 96 and 100 among 392 to 404 names. The family prices are 1/3828, 1/4186, 1/4560 and 1/4950. Products: named 1/116,740,640,448,432,000; family 1/361,693,908,576,000; with origins 1/18,015,530,933,400. What each reading leaves (descendant parts only):

| Output read odd | Parts left |
|---|---|
| U | 44 (Q and R), 22 (the reader's remainder), 16 (U's companions), 16 (P's companions), 6 (P's output) |
| P | 44 (Q and R), 22, 16 (P's companions), 16 (U's companions), 6 (U's output) |
| Q | 66 (U, P and R), 22, 16 (Q's companions) |
| R | 66 (U, P and Q), 22, 16 (R's companions) |

Reading P's output odd sets U's output apart exactly as reading U's sets P's apart. The table holds an unordered pair: the six lists are unchanged by exchanging U with P, and by exchanging Q with R.

**U then P, on one copy** (the second reading follows the first and selects with it). The U reader pays as above. Then:

| # | Pair | Living | Part | Degrees | Named | Family |
|---:|---|---:|---:|---|---|---|
| 5 | (531, 532) | 408 | 6 | 5, 5 | 1/1020 | 1/260 |
| 6 | (533, 534) | 412 | 10 | 9, 9 | 1/1854 | 1/486 |
| 7 | (535, 609) | 416 | 14 | 13, 13 | 1/2704 | 1/728 |
| 8 | (536, 615) | 420 | — | 11, 5 | **refused**: 536 in a part of 12, 615 in a part of 6 | 0 |

Both trial names are alive. The refusal comes at the last trial of the second reading, payment 8.

**U then Q, on one copy** pays: (555, 556) 1/8772, (557, 558) 1/9682, (559, 609) 1/10608, (560, 615) 1/11550, in parts of 44, 48, 52 and 56. Products over the eight payments: named 1/1,214,790,167,692,638,907,584,921,907,200,000; family 1/18,700,512,026,807,996,708,843,520,000; with origins 1/28,930,188,035,661,458,513,968,000. **U then R** pays at exactly the same prices. **U, then Q, then R, on one copy**, is refused at its twelfth payment. The R reader pays (579, 580) 1/1060 in a part of 6, (581, 582) 1/1926 and (583, 633) 1/2808. Its trial (584, 639) is refused: 11 partners against 5, parts of 12 and 6. **U, then P, then R** stops at P's refusal, payment 8.

**Where the permissions first differ.** Here only one history counts, so the comparison is between readings. At the state after the transfer, and after each of the first three payments of the U reader, the menu is unchanged by exchanging the 22 descendants of P with those of Q, of P with those of R, and of Q with those of R. After the U reader's fourth payment, the exchange of P with Q and of P with R no longer preserves the menu, while Q with R still does. So the permissions first differ just after the reading of U completes, before any payment touches P, Q or R. The first named price that differs between U then P and U then Q is payment 5: 1/1020 against 1/8772.

## The registered controls

| Check | Predicted (advisor, by hand) | Actual | Verdict |
|---|---|---|---|
| The part that holds the four outputs after the transfer | one part of 88 among 392 | one part of 88 among 392, a separate factor | **held** |
| After the output of U is read odd: parts | 6 (P's output), 16, 16, 22, 44 | P's output 6; P's companions 16; U's companions 16; the reader's remainder 22; Q and R 44 (408 names) | **held** |
| … a name of P's output with a name of R's | refused | (531, 579) refused: 5 and 43 partners | **held** |
| … a name of Q's output with a name of R's | offered | (555, 579) offered at 1/8772 | **held** |
| … one named pair inside P's output; inside Q's | 1/1020; 1/8772 | (531, 532) 1/1020; (555, 556) 1/8772; inside R's (579, 580) 1/8772 | **held** |
| One payment between a companion of U and a companion of P, no reader | parts of 6, 6, 6, 16, 22, 36 | parts of 6 (U's output), 6 (P's output), 36, 44 (Q and R) | **failed** |
| The same with a companion of Q | parts of 6, 6, 6, 16, 58 | parts of 6 (U's output), 6 (Q's output), 6 (P's output), 16 (P's companions), 58 | **held** |

The descendant parts are listed. The exterior parts 2×4, 6×6 and 26×10 are unchanged throughout. For the companion payments I used every pairing of one name from each kind of companion group: the first name of the untouched five of $A$, of the untouched five of $B$, and of $C$, so nine pairs for each of U with P, U with Q and U with R. For example (490, 514), (496, 520) and (501, 525) for U with P, and (490, 538) for U with Q. Every one of the 27 is legal at 1/17052. Within each of the three pairings of issues all nine give the same parts, so **the result does not depend on which companions are taken.**

**Why the U, P payment gives 6, 6, 36, 44 (proof, from the law).** Pay $a$, a companion of U, with $b$, a companion of P. A surviving word needs both fillings of $(a,b)$ of one parity to be missing. Between the two fillings both letters flip, so the companions' totals $\kappa_U$ and $\kappa_P$ flip together, and with them the old signs $\sigma_U,\sigma_P$. The outputs are untouched. So $\sigma$ and $\sigma+1100$ must both be collected lists, which leaves 0101, 0110, 1001 and 1010: $\sigma_U+\sigma_P=1$ and $\sigma_Q+\sigma_R=1$, in all four combinations. The pair $(\kappa_U,d_U)$ must be allowed at $\sigma_U$ and $(\kappa_U+1,d_U)$ at $\sigma_U+1$. With $d_U=1$ that needs $(1,1)$ at some sign, which never occurs, so $d_U=0$. In the same way $d_P=0$. So the outputs of U and P become two separate mixed even sixes. The rest of U's and P's companions and the new issue (15 + 15 + 6) form one part of 36, and Q's and R's 44 descendants stay one part, tied by $\sigma_Q+\sigma_R=1$. With a companion of Q instead, $\sigma$ and $\sigma+1010$ must both be collected, which leaves 0000, 0011, 1001 and 1010. So $\sigma_P=0$ throughout. P's companions (total 0) and P's output (even) split off as 16 and 6, and the outputs of U and Q become even sixes. The rest is 15 + 15 + 6 + 22 = 58, tied by $\sigma_U+\sigma_Q+\sigma_R=0$. The computation agrees. After the U, P payment the outputs allow only 0000, 0001 and 0010. After U with Q they allow 0000 and 0001, and after U with R 0000 and 0010.

**What the failed value means.** The advisor's hand calculation for the U, P payment was wrong, and the corrected value is 6, 6, 36, 44. This is the registered reading of such a failure: it corrects the advisor's calculation and is not a failure of the law's prediction. The control's purpose holds, and more strongly. One payment between companions, with no output paid and no reader, shows the role: after it with a companion of P no issue's descendants are set apart, and after it with a companion of Q or of R, P's 22 descendants split off with sign 0. The outputs are not the only names that hold the restriction.

## The controls of prediction 6 (as revised)

In the copy of one issue at a time, replace the third payment by a payment inside its first new issue, $(a_1,a_2)$. The companions are then the four untouched names of $A$, all of $B$ and $C$.

| Within choice in the copy of | 16 payments legal | Parity vectors (= composition) | Output lists | Outputs of U and P odd together | Three odd together | Totals over each issue's descendants | Reading U's output, then P's (one copy) |
|---|---|---:|---:|---|---|---|---|
| U | yes | 7,040 (yes) | 14 | yes | yes | the collected six | pays, named product 1/12,211,780,481,570,026,108,954,647,244,800,000 |
| P | yes | 7,040 (yes) | 14 | yes | yes | the collected six | pays, 1/107,664,698,915,041,635,579,244,032,000,000 |
| Q | yes | 6,528 (yes) | 12 | no | yes | the collected six | refused at payment 8, (536, 615) |
| R | yes | 6,528 (yes) | 12 | no | yes | the collected six | refused at payment 8, (536, 615) |

The within choice in U's copy gives the ten lists and 1011, 1100, 1101, 1110: every list except 0111 and 1111, the two with P, Q and R all odd. In P's copy it gives the ten and 0111, 1100, 1101, 1110: every list except 1011 and 1111, the two with U, Q and R all odd. In Q's copy and in R's it gives the ten and 0111, 1011. The totals stay the six in every case. What the within choice releases is the issue's output from its old sign. The copy of U matters exactly as much as the copy of P (computation; the composition with the within one-issue tables of `entrance_check.json` gives the same vector sets).

## The alternative explanations the frozen test names

**By counting.** *Reading adopted:* the brief's. The ordinary rule with links of [the issue-size study](../ISSUE-SIZE-20261216-001/design.md), as implemented in its `release.py`, is given the actual roster and parts. I compare its parts with the law's before every payment of the transfer and of the readings. *Other reading considered:* counting as counts only (population, part sizes, payment counts), which the first test already showed cannot tell P from Q ([controls](controls.md#the-parity-only-explanation)). After the reading of U the part sizes do set apart a six, but counts cannot say whether that six is even or odd.

| Start given to the rule | Its parts agree with the law's | Its first refusal | The law there |
|---|---|---|---|
| The actual parts at the cut, then the transfer | before payments 1 and 2. Before payment 3 it has set U's last two names 469, 470 apart as a part of two (30 + 2 against 32) | none: it pays all sixteen, at different prices from payment 3 on; the output payment (469, 470) costs 1/170 against the law's 1/5950 | pays all sixteen |
| The actual parts after the transfer, then any of the nine readings | before the first two payments of the first reader | the first reader's third payment, e.g. (511, 585) for U's output, and the same for every output | pays |
| The actual parts after the U reader, then P's, Q's or R's reader | before its first two payments, at the law's prices (1/1020, 1/1854 in P; 1/8772, 1/9682 in Q or R) | the third payment, (535, 609), (559, 609) or (583, 609) | pays all three; refuses only P's fourth |

So the rule does not reproduce the refusal. It refuses earlier, at the same step for P, Q and R alike. Before its refusal it agrees with the law only on the first two payments of each reader. As in the first test, it separates a shortened group of two that the law keeps with the new issue. The referee of the issue-size study found the rule differs from the law quickly off its registered construction ([decision](../ISSUE-SIZE-20261216-001/decision.md#after-the-referee)), so this failure is judged step by step and is a failure of this rule only.

**By the surviving companions.** *Reading adopted:* the 64 companions are the explanation if the restriction lies in them alone, so that a reading confined to them, or their state, decides the refusal. The refusal should then not survive spending one of them first. *Other reading considered:* "explained by them alone" as "the companions alone hold the same sets that can be odd together". That is true and decides nothing: their totals show the same ten lists as the outputs.

* *They hold the same family of sets.* The lists of the companions' totals are the same ten.
* *They do not decide the refusal.* After the output of U is read odd, P's output is a separate part of six, mixed even. Its evenness does not depend on any companion setting. A reading confined to the companions shows nothing: the reader on the intact third new issue $C$ of each issue pays alone, and $C$ of U then $C$ of P pays on one copy (named product 1/12,211,780,481,570,026,108,954,647,244,800,000). By Lemma 4, $c$ can be odd at either old sign.
* *The refusal survives one companion spent first inside one issue.* Each of these is paid at 1/17052 and is followed on one copy by U's reader and P's reader: a double inside U's $C$ (501, 502), inside P's $C$ (525, 526), inside U's untouched five of $A$ (490, 491) and inside P's (514, 515). Each time U's reader pays and P's last trial, (536, 621), is refused at payment 9. This follows from Lemma 3: such a payment acts on that issue's factor alone and keeps its total, and $d_U=1$ still forces $\sigma_U=1$.
* *Spending one companion with a companion of another issue changes the verdict earlier.* After (490, 514), U with P, or (490, 538), U with Q, U's own reader is refused at its fourth payment, (512, 597). The output of U can no longer be odd.

So the refusal is not explained by the companions alone. The companions carry the same sets, and one payment between companions of two issues shows the role, but the refusal itself is read from the outputs through the totals.

**By a route that avoids the output groups** (the frozen "path that avoids these output groups"). *Reading adopted:* the revision's. One payment between a companion of U and a companion of another issue, with no output paid and no reader. *Other reading considered:* a reading made only of companion groups. Only $C$ is an intact issue among them, and it admits an odd word at either sign, so such a reading cannot show the role (above). Result: the role shows (controls above). With a companion of P the descendants stay in parts of 6, 6, 36 and 44. With a companion of Q or of R, P's descendants split off as 16 and 6. Without rank names, a describer who makes this one payment with a companion of U learns from the parts which issue is never odd with U.

## The run registered beyond the frozen stop: a second replacement

The four outputs were copied once more in the same order, U, P, Q, R. All sixteen payments are legal. They are (507, 508), (509, 510), (585, 591), (511, 512) for U's output at 1/17052, 1/18018, 1/19000, 1/19998, and so on through (583, 584) at 1/33222. All four first outputs are spent, and 456 names remain, the descendants in one part of 152. Over all missing words there are **46 triples** of first companions' totals, second companions' totals and second outputs, and the second outputs allow **the same ten lists**. Both agree with `entrance_check.json` and with Corollary 6. The totals over each first output's 22 descendants are the ten lists the first outputs allowed.

## The predictions

**Frozen predictions and questions of [test.md](test.md).**

| Frozen item | Result | Deciding number |
|---|---|---|
| Entrance: the collection worked on both histories with roles fixed by the final payments | **held** (the gate), with the deviation of entrance.md: one history is reported | the independent check upholds the six lists on both histories |
| All four transfers work on both histories with no outcome-dependent choice | **held** | 16 of 16 payments legal on each history; every schedule written before any table |
| Every original receiver name spent before any read on these outputs | **held** | 24 of 24 spent |
| At each source sign, support on one joint exterior | **held** | 8 of 8 exteriors, each with 837,000 or 1,729,800 words on the 22, as the one-issue table |
| The old bit preserved as the total parity over the new descendants | **held** | the totals are exactly the six collected lists |
| The four new outputs can each pass the odd test | **held** | 4 of 4 readers pay on fresh copies, each at 1/116,740,640,448,432,000 |
| The same two readings as at collection, one further group as control | **held** | U then P refused, U then Q pays; control U then R pays |
| A live final pair refused on one side only, verdict reversed on changing P to Q | **held** | (536, 615), both alive, refused after U then P; (560, 615) pays after U then Q. On the second history the reverse. The reversal is the renaming (below) |
| Marks identify the same roles once | **held**, nothing more than the renaming | on each history exactly one output is never odd with U's: P's on the first, Q's on the second |
| Two different uses on copies of the cut, not a first read undone | **held** | every reading on a fresh copy; on one copy the second reading selects (P alone pays on a fresh copy, after U it is refused) |
| With origins pooled, an exchange of P and Q may identify the laws completely | **held**: the exchange identifies the two tables completely | the second history after the transfer is the first's with the descendants of P and Q exchanged (below) |
| The last-birth control treats one role differently | **held**, nothing more than the renaming | record chances 866,767,861/245,682,715,446 and 3,075,896,389/908,697,821,850; the second state is the first's with Q's output newest (below) |
| Do not infer anonymous detectability from inequivalence alone | observed | see [draw.md](draw.md) |
| Alternative explanations by counting, by companions, by a route avoiding the outputs | run | the rule fails; the companions do not explain the refusal; one companion payment shows the role |
| Stop at a checked distinction after one turnover, or the first incompatible step | reached the first (checked by the authors; the independent check is pending) | no step failed to fit |

**Predictions of [entrance.md](entrance.md), as revised.**

| # | Prediction | Result | Deciding number |
|---:|---|---|---|
| 1 | All sixteen payments legal, no choice depending on an answer | **held** | 16 of 16 |
| 2 | The outputs allow exactly ten lists; the readable sets are none, any one and the five pairs other than UP | **held** | 10 lists; 10 readable sets |
| 3 | Each output passes the odd test on its own copy | **held** | 4 of 4 |
| 4 | U then P refused at the last trial of the second reading; U then Q and U then R pay; U, Q, then R refused at the third | **held** | payment 8 refused; payment 12 refused |
| 5 | At each supporting exterior the total of an issue's descendants is its old sign; the six lists held by the totals | **held** | totals = the six |
| 6 | Within choice in U, P, Q, R: 14, 14, 12, 12 lists; U and P together only for U and P; totals still the six; reading U then P pays only for U and P | **held** | 14, 14, 12, 12 |
| 7 | Second history = first under the exchange (tables, verdicts, prices from the cut on) | **held** (the prices by computation, see below) | every compared number equal |
| 8 | Proof in the form with an exterior | **proved**, with one sentence narrowed (mixed companion groups) | Theorem 5; counterexample of five payments |
| — | Replaced consequences: second replacement ten lists; 46 triples; the "passes exactly when" sentence empty | **held / proved** | 10; 46; Corollary 7 |
| — | Registered controls | three **held**, one **failed** (an error in the advisor's hand value) | U with P: 6, 6, 36, 44 against 6, 6, 6, 16, 22, 36 |

## The second history, as a check of the code

Everything above was run on the second history with the same code (`turnover.json`, "second history"). Under the exchange of P and Q on the four issues, every compared number equals the first history's. That covers:

* the ten output lists, the companions' lists, the six totals, 5,376 vectors, 21 pairs, the count of missing words, 292 weight vectors and the 5 remainders;
* the 16 named and family prices of the transfer, payment by payment;
* all nine readings: U then P on the second equals U then Q on the first, and so on;
* the parts after U's reading and the offers;
* the 27 companion payments, with P and Q exchanged;
* the counts of prediction 6, with P and Q exchanged;
* the 46 triples.

None of this is more than the renaming.

**A nuance on prediction 7.** The frozen transfer order U, P, Q, R is by rank name, and the exchange does not keep it. On the second history it copies the S,T issue second and the issue from V's doubles third, so under the exchange it corresponds to the first history's order U, Q, P, R. Two things were checked:

* The table (proof and computation). By commutation (`review/internal.md`, "Commutation") the order of copies changes the table only by renaming the issued names. The second history's state after the transfer is the same diagram node as the first history's after U, Q, P, R. That state has the same exterior factor as the first's after U, P, Q, R, and the same parity vectors once the blocks of P and Q are exchanged. Without the exchange they differ.
* The prices (computation only). They agree payment by payment because every payment of the transfer lies in one complete part whose size does not depend on which issue is paid. The renaming does not give this.

So "every price counted from the cut on is the first's under that exchange" holds here. For the transfer the reason is this computation, not the renaming, because the two orders are different schedules. The advisor's own warning applies: "tables commute; prices need not". The first history collected as U, Q-pair, P-pair, R is the second cut (same node, rechecked).

**The frozen items that concern both histories.**

* *Marks identify the same roles once.* On each history the birth marks of the copies identify one output never odd with U's, P's on the first and Q's on the second. This is only the renaming.
* *Two different uses on copies of the cut.* On each history U then P and U then Q are two uses on fresh copies with different verdicts. On one copy, the second reading selects after the first. Only the renaming separates the histories.
* *With all earlier origins pooled, an exchange of P and Q may identify the laws completely.* It does. Pooling the origins and exchanging the descendants of P and Q maps the first history's table after the transfer exactly onto the second's (node identity and exact tables, above).
* *The last-birth control.* The first test collected AB last. Here the copies are made in the order U, Q, R, P, so that the output of P is the newest birth (579–584). The newest output is read with the four-payment reader (1/17052, 1/18018, 1/19000, 1/19998, both histories). Then comes the first test's record: whether both payers of the second of the next two global draws were issued at the first. Its chance is 866,767,861/245,682,715,446 ≈ 0.0035280 on the first history (269 classes of first pairs, two representatives each) and 3,075,896,389/908,697,821,850 ≈ 0.0033849 on the second (304 classes). The difference is 1,509,788,269/10,554,472,976,775. After the reading, the first history leaves 44 (Q and R), 16, 16, 22 and U's output as an even six; the second leaves 66, 16, 22. But the second history's state is the same diagram node as the first history's with the copies in the order U, P, R, Q and Q's output newest. So the difference compares reading the output of the issue excluded with U against reading another output, on one table. It is nothing more than the renaming.

## Corrections and points found in the entrance files

* **entrance.md, controls table, and entrance_advice.md §2: the U, P companion payment.** The predicted parts 6, 6, 6, 16, 22, 36 are wrong; the law gives 6, 6, 36, 44 (proof and computation above). The predicted value for U with Q, 6, 6, 6, 16, 58, is right.
* **entrance.md, revision, prediction 8 and "The table after the transfer is already fixed": the sentences on one setting of the companions** need "every companion group mixed" (counterexample above).
* **entrance.md, prediction 7: "every price counted from the cut on".** For the readings, the renaming carries this. For the transfer it holds by computation only, since the frozen order is by rank name (above).
* **entrance_check.py and entrance_check.json:** I found nothing wrong. Every number agrees with the actual state, including the one-issue tables at all eight supporting exteriors and the vector sets of the within choice.
* **entrance_advice.md §§1, 2, 4:** every other value checked holds: 5,376; ten; the same ten; the six; 292; 5; 46; the parts after U's reading; 1/1020; 1/8772; 14, 14, 12, 12; "third refused"; and every fraction of the free draw at the cut ([draw.md](draw.md)).

## Deviations

* **Inherited from entrance.md.** The result is stated for one history, and the second is a check of the code.
* **Where the permissions first differ.** The frozen comparison between histories is a renaming, so I compare readings on one history: the exchange symmetry of menus. Recorded as a choice.
* **The last-birth control.** The copies are made in the order U, Q, R, P instead of the frozen U, P, Q, R, for that control only, on fresh copies of the cut, so that one output is the newest birth. The frozen transfer itself is unchanged.
* **Beyond the registration, as checks only:** the companion payment of U with R; the reading U, P, R; the companion doubles and the readers on $C$; the five-payment counterexample.

## Assumptions and scaffolds

* **Scaffold, from the frozen test and entrance.md:** the copy (across choice) and the within choice as control; the order U, P, Q, R; the fourth birth as the output; the four-payment reader; R as the control group; the first history as the one reported; the second replacement and its order. All are supplied choices, and every result is about this supplied preparation.
* **Scaffold: the companion names.** The first name of each kind of companion group (untouched five of $A$, of $B$, and $C$). Every pairing of kinds was tried and gives the same parts. The derivation of the U, P payment uses only that each payer is a companion of its issue, so the parts do not depend on which companions are taken.
* **Scaffold: the companion payments "spent first".** Doubles of the first two names of $C$ and of the untouched five of $A$, for U and for P, and two crosses. Chosen by the authors.
* **Scaffold: the last-birth order** U, Q, R, P, and the newest output read alone, as in the first test.
* **Default: the reading of "by counting"** is the brief's, the ordinary rule with links given the actual parts. Counts alone are considered and set aside.
* **Default: the reading of "by the surviving companions".** Adopted: whether the companions alone decide the refusal, and whether it survives one of them spent first. Considered: whether they hold the same sets that can be odd together (they do).
* **Default: the reading of "a path that avoids these output groups"** is the revision's one companion payment. Considered: a reading made only of companion groups.
* **Default: "support on one joint exterior"** is one missing word of the whole table per issue and sign, with the table on the issue's 22 descendants at that exterior compared with the one-issue table.
* **Default: "where the permissions first differ"** is the first state at which the menu is no longer unchanged by exchanging two issues' descendants.
* **Default: the family** for family prices is the 24 receiving names and all their descendants, as in the first test.

## Use of the advisor

Not consulted in this ticket. The coordinator's earlier consultation, [entrance_advice.md](entrance_advice.md), was read first. Every one of its values used here was checked by computation on the actual state, and one was found wrong (above).

## What was not run

* Arrival at any of these states by a route other than the exact schedules. The prices are lower bounds.
* Any other continuation, including the advisor's open question: whether some schedule inside one issue, with no reading, makes an output hold the sign exactly. It is not pursued (my reply notes what is seen nearby).
* The free draw on the second history beyond the check that it is the first under the exchange (in draw.md).
* An independent implementation: this is the authors' run, and the independent check is pending.

## Compute and reproduction

A pilot of the cut and the transfer took 0.9 s. The full run took 101 s and 1.6 GB peak under an 8 GiB address cap. Of that, 86 s is the two-draw record of the last-birth control, and `--no-record` skips it (13 s).

```sh
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/turnover.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/draw.py
```
