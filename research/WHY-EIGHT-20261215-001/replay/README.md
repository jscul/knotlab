# Independent finite replacement replay

At opening rank $n=2$, all 16 names occupy one part. The second birth pays either two names from the same living group (within) or one from each of two groups (cross). The prior probabilities are $5/11$ and $6/11$ respectively. At $m=10$, complete replacement $E$ requires that every payment in the gap use two of the opening names. The two-birth diagnostic $D$ records whether the second observed birth uses two outputs from the first. It requires only recognition inside the observed window.

| Process | Opening | $P(E\mid\text{opening})$ | $P(D\mid E,\text{opening})$ | $P(\text{opening}\mid E)$ |
| --- | --- | --- | --- | --- |
| Sibling | Within | 169705875434969/787510179193033296000 | 182492751051349/5260882138484039 | 5260882138484039/11790410605216316 |
| Sibling | Cross | 14225552215103/63824354392115116800 | 5888480881783637/169767740135039202 | 6529528466732277/11790410605216316 |
| Eight-name | Within | 602999552953774217/14534326889578842746400000 | 61784221211812351154804394265/1790641007718914093248460228274 | 233360826993110621979/572331249920291355605 |
| Eight-name | Cross | 182046414031783423/3624995385349309651680000 | 16063781411828815575729235/465630526588067907082462446 | 338970422927180733626/572331249920291355605 |

Both differences in the diagnostic are positive. Given $E$ and the opening part sizes, the sibling diagnostic shares $5.1504191\times10^{-11}$ bits with the opening. The eight-name diagnostic shares $1.2978574\times10^{-10}$ bits. The sibling process thus reproduces the finite qualitative phenomenon. These are calculations at the shortest possible replacement gap, where full replacement has low probability under uniform first-name, uniform-partner weighting. They establish no lower bound that grows with rank.

The full anonymous openings differ in both processes. The sibling group sizes are $(4,6,6)$ and $(5,5,6)$. Literal existential joins give 28,704 and 27,900 missing words for the eight-name openings. These counts are invariant under simultaneous renaming. In the eight-name process all 120 pairs have the same hypothetical successor size list $(20)$ in both openings, and the same offer probabilities. The pair-indexed profile up to simultaneous renaming is therefore identical and conveys zero information at this opening rank, even after conditioning on replacement. The sibling cross opening also gives $(20)$ on all 120 pairs. Its within opening gives $(2,18)$ on the six pairs inside the group of four and $(20)$ on the other 114. Thus the sibling finite signal is visible in this one-step size profile, and the eight-name finite signal requires more of the opening.

## Derivation

The cross opening requires even total parity and three mixed groups. The within opening also has even parity. Its first group $A$ has four names. Its groups $B,C$ have six each and must both be mixed. The additional condition is that $A$ is mixed or $B$ has even parity. In the within case $B$ is the second issue. The program can compare each formula directly with joins from the eight-name truth table.

Every gap issue $U_i$ stays intact under $E$. It is mixed in a missing word and fixes the old payer parity $q_i=1+p(U_i)\bmod 2$. A word after part of the gap is missing exactly when the opening missing predicate holds under both orientations of every already paid pair with its designated parity. All old paid pairs are disjoint, so these choices are independent. The opening total parity is that of the sum of surviving old weights and the $q_i$. Each original group can be made constant exactly when its surviving old names are constant or empty and it has no internal paid pair with $q_i=1$. Any cross-group paid pair permits either letter on its endpoint in that group.

For the within opening, first enforce the mixed requirement in $B,C$. When $A$ can be constant, even parity in $B$ is necessary for every orientation that makes $A$ constant. An already paid $B,C$ pair then makes this impossible because its $B$ letter is free. Otherwise the parity in $B$ is the sum of surviving $B$ letters, the parities of payments internal to $B$, the parities of $A,B$ payments, and the common $A$ letter times the number of $A,B$ payments. If $A$ has no survivor and that last number is odd, either $A$ letter can occur, so the condition again fails. These are direct tests on opening weights and counts of odd payment parities by unordered opening pair type. They allow exact merging of histories with the same pair types because each fresh issue is still intact and anonymous.

A pair $x,y$ is offered when some missing word $w$ stays missing after flipping both. A remaining name $z$ can meet a member of the next issue after that payment exactly when $w,w^{xy},w^{xz},w^{yz}$ can all be missing together. Indeed the first two words are both completions before flipping $z$, while the last two are both completions at the opposite payer parity afterwards. An inside-window member can flip to supply the opposite parity while its own issue remains mixed. In any untouched gap issue with at most three queried names, the other names can contain both letters and set either parity. Thus its weight can be compressed to parity for these tests. Witnesses determine degrees, which supply the uniform-first-name, uniform-partner prices. At the diagnostic payment the probability conditional on the freshly issued six belonging to a part of size $s$ is $30/[52(s-1)]$.

The sibling replay keeps only the size and opening status of live sibling groups in each part. Its release step separates any group hit down to two. The opening status is a calculation mark used to enforce $E$, with no signal to either observer and no influence on the transition rule.

## Controls

In the size-only process, recast the state at opening as sizes plus exchangeable names, all marked as old. The conditional joint law of $E$ and any future anonymous tape is then a function of the sizes alone. This proves zero information after conditioning on the sizes and $E$, even for any richer opening history. From the designated eight-name seed the size-only process always has one part, since the part starts at eight and increases by four. At $n=2,m=10$, multiplying the uniform pair chances with both payers old gives $P(E)=1/6710641920$. All 48 names available at rank 10 occupy that part, so $P(D\mid E)=5/442$.

At the extra ranks $n=1,m=7$, both processes have a single anonymous opening, so the diagnostic contains zero opening information. The sibling values are $P(E)=4632923/285998194944$ and $P(D\mid E)=1096620467/23850287604$. The eight-name values are $P(E)=99289/29058640128$ and $P(D\mid E)=1294888781/28112687460$. Differing diagnostic probabilities between processes need not imply opening information within either process.

## Reproduction

Run from the repository root.

```sh
python3 -B research/WHY-EIGHT-20261215-001/replay/replay.py --literal-opening
python3 -B research/WHY-EIGHT-20261215-001/replay/replay.py --extra --literal-opening
```

Three-payment pilots took 0.06 and 0.02 seconds. The full calculations including the literal opening checks took 0.66 and 0.03 seconds with under 22 MiB resident memory. After the independent calculation was complete, the exact probabilities, differences and per-depth state counts matched the sequential checks at $n=2,m=10$. The information values here use 55-digit decimal arithmetic. [Eight-name replay](../checks/logical.json) · [Sibling replay](../checks/turnover.json)
