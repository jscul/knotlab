# Two earlier fours pay for the same later return

Two different changes through earlier fours can directly require the same $G$ and can each directly cause exactly the same later division $f$. Every target newly separated at $f$ then occurs in both predecessor counts. Their subsequent tapes and the new protected receipt at $f$ are identical. This supplies a physical reason for counting the union in [the estimate](proof.md).

Use $L=j=3$ at the [interior cross](../../REBUILD-SPLITS-20261213-001/short/wide.md#crossing-the-newest-six-or-an-earlier-four). Number $B_1$ as the slot spent at this $G$. The two earlier fours $R_1,R_2$ and $B_{2:6}$ are ordinary. Pay the following rows.

| Inputs | Receipt |
| --- | --- |
| $B_2,B_3$ | $S$ |
| $R_{11},B_4$ | $C$ |
| $R_{12},S_1$ | $D_1$ at $h_1$ |
| $R_{21},C_1$ | $U$ |
| $R_{22},S_2$ | $D_2$ at $h_2$ |
| $S_3,C_2$ | $V$ |

Each $h_i$ reduces its indicated mandatory mixed triple to an opposite pair. Its watch is $(R_{i3},S_3)$. Before $h_1$ the first two rows have given the three, then two, surviving $B$ letters the condition that they be mixed or $S$ be even. Take those last two opposite; $S$ can flip a single place at a mixed tail. At $h_1$ both orientations of $S_1$ force the last two $B$ letters opposite, and the remaining five in $S$ are an ordinary group. The same flip with $R_{23}$ therefore works before $h_2$ as well. Each watch fails just afterwards because the indicated $R_i$ pair is opposite.

Withholding $G$ restores the original $B_1$ and the spent letter in $R_3$. Keep the original source pair opposite. Then $a_0,b$ are opposite parities in all backward orientations, as required by the prepayment table. For the watch at $h_i$ set the suffix parity $a_i=0$ by the untouched tip; the displayed payments through $h_i$ use no original place after index $i$ and no descendant of such a place. The guard on a constant $R_i$ now always passes. Keep the other earlier quartet mixed; for $h_2$ use its two surviving $R_1$ names opposite. Keep two surviving original $B$ letters opposite too, and all unmarked tails of the issued sixes mixed. Flipping $R_{i3}$ and $S_3$ changes $a_0,b$ together, preserves their sum and leaves the tested suffix parity fixed. The physical watch is restored after each $h_i$. With the other $h$ withheld but $G$ retained the two single uses of the tested $R_i$ still force the pair opposite. The fresh $D_i$ can meet $S_3$ on the actual continuing part.

On $V$ pay a high tree with $m\ge2$ terminal sixes. Pre-double a pair in each. Use $f=(S_4,N_1)$, with $N$ the first-double receipt in a chosen terminal. Its two orientations toggle that terminal's effective parity, so the [at-most-one-odd support](../../REBUILD-SPLITS-20261213-001/mark/rebuild.md#all-the-departures-and-their-renewal) forces every *other* terminal even. Each separates as an independent prepared ten, and its usual two payments yield another sixteen requiring $f$. These are the same $m-1$ physical targets for the two routes. One can instead make the wider terminal preparations in untested terminals as in the cited interior construction. Withholding $f$ allows one odd terminal at any desired position for a later restoration, ruling out two such restorations paid jointly.

Watch $(S_5,C_3)$ at $f$. The four single uses of $S$ at $h_1,h_2$, the $V$ preparation and $f$ force the last pair $S_5,S_6$ opposite, while the triple prior to $f$ could meet the remaining mixed $C$ four. With just $h_1$ withheld, $h_2$ still forces the original $B$ pair opposite as soon as $S_2$ is used. Keep the unspent $R_1$ names mixed. The physical $S_1$ survives as a third $S$ letter after $f$. With just $h_2$ withheld use the corresponding restored $S_2$ and keep the $R_2$ survivors mixed. In either case this additional $S$ letter can be opposite $S_6$ while $S_5$ flips with $C_3$. The other terminal preparations work in their complete even slices. The fresh comparison using a name of $f$'s receipt instead of $S_5$ works in the actual table. With only $G$ withheld the issuing row of $S$ and all four single uses survive and force $S_5,S_6$ opposite. Thus both $G\to h_i\to f$ paths are genuine and the older direct control at $f$ is a defined refusal.

For $m=2$ the [literal replay](reuse.py) uses the eight-name seed and the common nine-row high cell. All retained births passed, including each fresh control on the actual tape. All five pre-payment watches were positive in every comparison; the digits are the post-payment answers at rows 12, 15, 17, 30 and 32 ($G,h_1,h_2,f$, then the terminal cross).

| Omission | Answers |
| --- | --- |
| None | 00000 |
| $G$ | 11100 |
| $h_1$ | 01010 |
| $h_2$ | 00110 |
| $f$ | 00011 |

The full missing relation factors into the proposed ten and the exact rest at $f$. The no-cell pilot took 0.64 seconds. The complete five named tapes took 1.60 seconds and 51,788 KiB peak under a 512 MiB cap. Conditional on prescribing its finite rows the construction has positive probability under either drawing. No survival-frequency statement follows from the reuse witness.

    prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/REMEMBER-CAUSES-20261213-001/shared/reuse.py
