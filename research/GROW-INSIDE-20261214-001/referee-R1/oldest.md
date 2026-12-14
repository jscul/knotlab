# The two oldest names

**Confirmed with fixes.** Birth 30 gives one condition on **130 names**, with **25** compressed variables and **6,341,004** words. The two-completion law gives a proof that the condition stays prime and gains four names at every finite birth of this order. The same local substitution repeats every three births. Each repetition adds two sixes whose parities matter, so the resulting relations differ even after renaming.

Here a word counted by the condition is an assignment to its individual letters and its untouched sixes' parities which contributes to the part's missing words. Every such six must itself be mixed. The spare six comprises names 9 through 14. Its parity supplies the other part of the required total parity. [Law of missing words](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

## Three successive payments from one six

Write $p$ for the old six's parity and $Y$ for the variables of the condition outside that six. After $j=1,2,3$ payments from this six, let $X$ be its $6-2j$ remaining letters and $a_1,\ldots,a_j$ the fresh sixes' parities. A paid pair has opposite letters if its fresh six is even. If its fresh six is odd, both equal-letter completions must work. All $2^j$ completions have the same old parity

$$
f_j(X,a)=j+\sum X+\sum_i a_i \pmod 2.
$$

Every completion makes the old six mixed precisely when

$$
M_j(X,a)=[\text{some }a_i=0]\ \lor\ [X\text{ contains both letters}].
$$

Indeed, one opposite paid pair ensures mixing. If all paid pairs are equal-letter pairs and $X$ is constant or empty, a constant completion exists. Thus any original condition $R(Y,p)$ becomes

$$
R'(Y,X,a)=M_j(X,a)\ \land\ R(Y,f_j(X,a)).
$$

After the first seed payment, the two sixes on 3–8 and 9–14 are mixed with odd total parity. The second seed payment uses 3 and 4. At study births 0, 1 and 2 the condition on the first six's successors is respectively $M_1,M_2,M_3$. At birth 2 its ordered parities, for the sixes beginning at 15, 21 and 27, allow all words except 111. Each group in the condition now comprises six consecutive names. The oldest rule uses one group's three pairs consecutively before taking the next group in issue order. After each full three payments it replaces the oldest parity $p$ by $1+a+b+c$ modulo two and requires $(a,b,c)\ne(1,1,1)$.

## Why the condition stays prime

Prime means that no partition into two nonempty sets of its variables expresses the relation as a Cartesian product. Each $M_j$ excludes a word and has full projection on deleting any one variable. If a fresh parity is forgotten it can be set to zero. If an old letter is forgotten, it can be chosen to ensure that $X$ is mixed whenever necessary. A product would equal the product of its two proper projections, which are both full. Consequently $M_j$ is prime. Both values of $f_j$ occur within $M_j$.

Suppose $R$ is prime and permits both values of $p$. Write $L=(X,a)$. The projection of $R'$ onto $L$ is $M_j$, since for each permitted $L$ some $Y$ realizes $p=f_j(L)$. In any product decomposition of $R'$, all of $L$ must therefore belong to a single factor. Apply $f_j$ to $L$ in that factor, leaving the other variables in place. The image of $R'$ is exactly $R$, since both old parities can be realized. Any proposed second factor would survive this operation, contradicting the primeness of $R$. Every old variable outside the replacement retains both values. The variables in $L$ each take both values by projection onto $M_j$. This proves the induction, including the two intermediate births.

Each untouched six can also be expanded to its six literal letters by this same argument. Use its ordinary parity for $f$ and the mixed six-letter words for $M$. The mixed words have both parities, and every one-letter deletion is free. The condition on its literal names is therefore also prime. Its total parity changes by $j$ modulo two under the substitution, so both total parities remain available. The spare mixed six also has both. The total parity couples these two conditions, and the growing one is the sole joint condition. It cannot be all the mixed words on its names, since a word can be mixed overall while constant within a required six.

The argument works for any choice of untouched six when its three payments are taken consecutively. The one-payment case also applies at every birth of an order that always chooses two names from any untouched six. The issue order determines the numerical recurrence below. For example, finishing the newest available six before selecting the next one gives 280 words at birth 11. Finishing the oldest gives 279.

## Exact count in oldest issue order

At birth $3n-1$, $n\ge1$, the condition has $2n+1$ untouched sixes and zero explicit letters. Let $(E_n,O_n)$ count its words by the parity they reconstruct for the first six on 3–8. Put $(E_0,O_0)=(1,1)$ for an untouched six and $W_n=E_n+O_n$. Count compressed assignments, giving each parity value weight one.

For $n\ge1$, distribute the $n-1$ further full replacements among the first, second and third issued sixes by their issue order. To compute the three counts, choose $h\ge1$ with $C_h=(3^h-1)/2\le n<C_{h+1}$, and put $r=n-C_h$, $s=3^{h-1}$. For $i=0,1,2$, their numbers of replacements are

$$
n_i=C_{h-1}+\min(s,\max(0,r-is)).
$$

All shorter issue histories have been reached. Among the histories of length $h$, the next $s$ start from the first issued six, the following $s$ from the second, and the last $s$ from the third. This gives the formula above.

Writing $(e_i,o_i)=(E_{n_i},O_{n_i})$ for $i=0,1,2$, the parity substitution gives

$$
\begin{aligned}
E_n &= o_0e_1e_2+e_0o_1e_2+e_0e_1o_2,\\
O_n &= e_0e_1e_2+o_0o_1e_2+o_0e_1o_2+e_0o_1o_2.
\end{aligned}
$$

Zero reconstructed parity requires exactly one odd child. One reconstructed parity requires zero or two odd children. These alternatives account for all seven permitted triples.

If a boundary has $A$ words with the next oldest six even and $B$ with it odd, the replacement multiplies those contributions by **(14,16)** at the first payment, **(6,8)** at the second, and **(3,4)** at the third. Hence $W_n=A+B$, $W_{n+1}=3A+4B$, and the counts at births $3n,3n+1,3n+2$ are respectively $8W_n+2W_{n+1},2W_{n+1},W_{n+1}$. This also gives counts 30 and 14 at births 0 and 1 by using $W_0=2$. The ratio $W_{n+1}/W_n=3+B/W_n$ depends on the current relation and on the six chosen.

## Independent checks

I used the previous referee's implementation of the two-completion law. At every birth from 0 through 41, before product normalization, the changed relation matched the formula above as a Boolean function, its set of groups matched, and the separate integer recurrence gave its exact word count. The decision diagram found a single Cartesian factor with all variables present using both the compressed and literal names. Exhaustive enumeration of the two, four or eight possible paid-pair completions checked each local substitution, both old parities, and each one-variable deletion. All 29 archived rows matched in width, variable count, untouched sixes, words, parts and the full recorded signature. The three phases have four, two and zero individual letters respectively. At each fixed phase the number of sixes increases, so every birth has a different recorded signature. [Replay and count code](oldest.py) · [All 42 readings](oldest.json)

| Completed birth | Names | Compressed variables | Words |
| ---: | ---: | ---: | ---: |
| 2 | 18 | 3 | 7 |
| 5 | 30 | 5 | 24 |
| 8 | 42 | 7 | 82 |
| 11 | 54 | 9 | 279 |
| 14 | 66 | 11 | 952 |
| 17 | 78 | 13 | 3,234 |
| 20 | 90 | 15 | 10,935 |
| 23 | 102 | 17 | 37,296 |
| 26 | 114 | 19 | 126,630 |
| 29 | 126 | 21 | 427,923 |
| 30 | 130 | 25 | 6,341,004 |
| 31 | 134 | 24 | 2,917,620 |
| 32 | 138 | 23 | 1,458,810 |
| 35 | 150 | 25 | 4,950,153 |
| 38 | 162 | 27 | 16,717,428 |
| 41 | 174 | 29 | 56,969,406 |

In the ten archived readings with only untouched sixes, the smallest adjacent ratio is $427923/126630=3.379318$ to six decimals. The largest is $24/7=3.428571$. The observed range rounded to two places is **3.38–3.43**. Birth 27 in the archive already has 23 variables. Birth 29 is the last completed archived birth and the attempt at birth 30 exceeds the implementation's nominal limit of 22. The fresh six is added after the size test when two names from one six are used. [Archived oldest run](../results/oldest_13_1_30.json) · [Author's size check](../code/law3.py#L343)

The argument concerns the specified order from the two-payment start, and the numerical recurrence concerns compressed words. The independent finite checks stop at birth 41. The plain drawing and its weighting are evaluated separately in the full referee report.

The following command reproduces the archived referee output from the repository root.

```sh
timeout 20m taskset -c 0 prlimit --as=8589934592 .venv/bin/python -B research/GROW-INSIDE-20261214-001/referee-R1/oldest.py
```
