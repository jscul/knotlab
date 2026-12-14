# Paying two names of the newest six

**Confirmed with fixes.** All 50 recorded histories completed four inside births with 21 variables and stopped on the fifth attempt, which needed 25. The referee's decision diagram kept the same condition through birth 30. It reached 130 names, 125 variables and 4,983,198,430,482,464,693,828,139,505,239,982,080 compressed words. The argument below proves that every finite run of this order keeps a single prime condition. Its signature changes at every birth. The newest clauses of P1 and P2 hold. The newest clause of P3 fails. [Frozen instrument](../instrument.md) · [Referee code](newest.py) · [All 31 readings, including the start](newest.json)

## The relation at each birth

Number the inside births from the declared start, after the two preparatory births. Let $S$ be the mixed six numbered 9 through 14, $Q_0$ the four remaining seed names 5 through 8, and $U_0$ the mixed six numbered 15 through 20. At inside birth $j\ge1$, pick any two names in $U_{j-1}$, write $Q_j$ for its four surviving names, and let $U_j$ be the new mixed six. Write $M$ for having both letters and $p$ for parity. On a compressed word at birth $t$, write $e_t=p(U_t)$ and reconstruct one bit per earlier six by

$$e_{j-1}=1\mathbin{\oplus}p(Q_j)\mathbin{\oplus}e_j,\qquad j=t,t-1,\ldots,1.$$

The condition on the four-name sets and the newest parity is

$$F_t=\bigwedge_{j=0}^t\bigl(M(Q_j)\ \lor\ e_j=0\bigr).$$

On physical names the condition also requires $M(U_t)$. The part's complete missing relation requires this condition, $M(S)$, and total parity $t\bmod 2$ on all its names. At $t=0$ this is the stated “if the new six is odd, the four are mixed” start. For the induction, the old paid letters must take both completions with parity $1\oplus e_j$. Therefore the old six has parity $p(Q_j)\oplus1\oplus e_j$. If $e_j=0$ the paid letters are opposite, so either completion makes the old six mixed. If $e_j=1$ they are equal, and both completions make the old six mixed exactly when $Q_j$ has both letters. The fresh six itself must be mixed and the total parity flips. These are exactly the displayed requirements for the next birth. [Two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

## Why the condition stays prime

Choose any letter $x$ of any $Q_j$. Fix the other three letters of its four at zero, and fix every other four to a mixed word. Only the requirement for $Q_j$ can now fail. The later fours are fixed, so $e_j$ equals either $e_t$ or its complement. Exactly one of the four assignments to $(x,e_t)$ fails. A product separating these two variables would admit a product after the other variables were fixed. A binary relation of size three admits no such split. Every letter in every four must therefore belong to the same product factor as $e_t$. This proves primeness on all $4(t+1)+1$ compressed variables.

For the physical reading choose any letter of $U_t$ and fix its other five letters to a word containing both values. The chosen letter can change $e_t$ either way and the six stays mixed. The same three-of-four test now joins each letter of each $Q_j$ to each letter of $U_t$. The physical condition is prime on $4(t+1)+6=10+4t$ names. Its admitted assignments have both total parities, since making every four mixed leaves $e_t$ open. It differs from all mixed words of that width, since it excludes a constant $U_t$ even when the other names are mixed.

The companion six $S$ realizes both parities as well. Forgetting $S$ in the full missing relation leaves the entire physical condition, and forgetting the condition leaves all mixed words of $S$. The mixed words of a six are prime. For any proposed split, put a single 1 on each side in separate words. Combining the zero choices on both sides gives the excluded constant word. Any product of the whole part projects to a product on each list it splits. Consequently it must keep both the whole condition and the whole companion six intact. Separating those two lists would permit the wrong total parity. This proves that the same condition continues in one part beside its spectator six, for every finite $t$.

There is consequently one joint block and one grouped six eligible at every step. The implementation samples two names without replacement in that six. Its width and word-count tiebreak and its fallback for a block with no grouped six are never needed. The growth depends only on the four names left by each paid pair. A permutation of the six identifies the results for any two pair choices. Applying the appropriate permutation for each successive six identifies any two complete newest-order runs of the same length. [Study's sampling code](../code/inside.py)

## Word counts and signatures

Let $a_t,b_t$ count compressed words with newest parity zero and one. The start gives $(a_0,b_0)=(16,14)$. When the next parity is zero, all 16 words on the new four work, eight of each parity. When it is one, the four must be mixed, with six even words and eight odd words. The old parity identity gives

$$a_{t+1}=8a_t+8b_t,\qquad b_{t+1}=6a_t+8b_t.$$

Thus $N_t=a_t+b_t$ satisfies $N_{t+2}=16N_{t+1}-16N_t$, starting at 30 and 448. Every explicit name has value one in $N_t/2$ words, because complementing its whole four preserves mixing and parity. The group bit is one in $b_t$ words. Both total parities of the compressed words occur. This specifies the instrument's complete signature, with a strictly increasing variable count even though one recursive rule generates every member.

| Inside births | Physical names | Compressed variables | Compressed words |
| ---: | ---: | ---: | ---: |
| 0 | 10 | 5 | 30 |
| 1 | 14 | 9 | 448 |
| 2 | 18 | 13 | 6,688 |
| 3 | 22 | 17 | 99,840 |
| 4 | 26 | 21 | 1,490,432 |
| 5 | 30 | 25 | 22,249,472 |
| 10 | 50 | 45 | 16,495,193,096,192 |
| 30 | 130 | 125 | 4,983,198,430,482,464,693,828,139,505,239,982,080 |

The checker applied the preceding referee's two-completion law from the seed, factored each changed relation before normalization, and compared the resulting decision diagram to the displayed formula. At every birth it counted the full signature, tested each three-of-four witness, expanded the mixed six into physical letters, verified both projections of the whole part and tested the physical products directly. All 15 pair choices agreed with the formula after births 0, 7 and 29. The independent replay matched all 200 completed readings in the 50 registered runs and all 20 in the five pilot runs, including every recorded marginal. Pair identities were reconstructed from the seed; the archive records the resulting readings. The eight-birth check took under one second. The full check took 1.41 seconds on one core and peaked at 165,988 KiB. [Independent law](../../DEEP-PARTS-20261214-001/referee-R1/law.py) · [Executable checks](newest.py) · [Recorded results](newest.json)

The plain weighting gives the whole family one part of $16+4j$ names after $j$ consecutive newest births. Its next pair is uniform on that part. Exactly 15 pairs pay two of the newest six, so the chance that the first $k$ births follow this particular order is

$$\prod_{j=0}^{k-1}\frac{15}{\binom{16+4j}{2}}.$$

It is $1/8$ for one birth, about $7.03\times10^{-16}$ for ten, and $1.31\times10^{-64}$ for thirty. The instrument's “both names inside the widest condition” event also includes the other eligible pairs of that condition.

To reproduce from the repository root, run

    timeout 20m taskset -c 3 prlimit --as=8589934592 .venv/bin/python -B research/GROW-INSIDE-20261214-001/referee-R1/newest.py --births 30 --pair-check-after 0 7 29 --archives
