# Two openings reached from the single seed

**Result.** At rank 64 there are two reached openings with identical indexed disagreement counts and identical part sizes. Their differing parts have six and eight names. At rank 74 there is a second pair with both differing parts of size eight. Both arms of each comparison admit complete replacement at its earliest possible cut. The named witnesses include every payment, every living factor, a bijection matching the tables, and every pair in one successful replacement history. These ranks are upper bounds for the constructions. [Six and eight](six-eight.json) · [Eight and eight](eight-eight.json) · [Arbitrary even target size](certificate.py)

All factors below describe **missing** words after existentially forgetting the spent inputs. Write $M(G)$ for a group containing both letters and $p$ for parity. A free letter in the description has only the stated total parity condition. Whenever a payment issues a mixed six $U$, the two old assignments of parity $1+p(U)$ must both have been missing. This is the exact projection of the written rules. The seed and every following nonempty missing set have fixed total parity, so every one-name erasure is free. The all-zero physical assignment witnesses coexistence. [Two-completion identity](../../EIGHT-MAKERS-20261211-001/proof/identities.md)

## Creating the two starts and the common part of twenty

Number the seed 1 through 8, and issue each fresh six in increasing order starting at 9. Pay $(1,2)$. The missing words are mixed on each six with odd total. Pay $(3,9),(4,10),(5,11)$. A payment across two mixed groups shortens both, leaving each remainder mixed, attaches a new mixed six, and reverses total parity. Indeed both old values of either payer must succeed, which requires a mixed remainder in each old group. The accumulated requirements are now even total and mixed groups of sizes 3,3,6,6,6.

Double a triple by paying two of its three names. The new six must be mixed and even. For even fresh parity both old fillings use opposite letters, so the surviving old letter is free within the reversed old parity. Odd fresh parity requires both equal fillings, one of which makes the triple constant. This detaches an independent even mixed six, denoted $E_6$. Pay $(6,7)$ and $(12,13)$ in this way. The two separated starts are 33–38 and 39–44. The remaining common part has the two free names 8 and 14, three mixed sixes 15–20, 21–26 and 27–32, and even total parity. All subsequent payments leave those twenty names alone until the opening.

## Making any even number of mixed triples as a whole part

Start one of the $E_6$ parts. Double it to get a mixed four $X$ and a mixed six $Y$ with odd total. For opposite old completions the four has odd weight, which is already mixed. For equal completions the four has even weight and must be mixed so that both completions avoid constants.

The notation $XY\to A$ below spends one member from each indicated group and calls the new six $A$. Pay

\[
  XY\to A,\quad YA\to B,\quad YB\to C,\quad AB\to D,\quad AB\to E.
\]

This leaves four mixed triples $X,Y,A,B$ and three untouched mixed sixes $C,D,E$, all under one total parity. For each extra two triples, take any two untouched sixes and cross them three times with each other. Both become triples and the three new issues remain intact. For any even $d\ge4$ this uses $t=(3d-2)/2$ crosses after the initial double and leaves $d$ triples and $k=d/2+1$ intact sixes. The total parity is $1+t$ modulo two.

### The five payments that set one old six's parity

On one intact six $K$, use the five-payment test for an odd entrance. In the order below, subscripts refer to positions in the original issue.

| Payment | New issue |
| --- | --- |
| $K_1,K_2$ | $P$ |
| $K_3,K_4$ | $S$ |
| $P_1,P_2$ | $T$ |
| $K_5,P_3$ | $W$ |
| $S_1,T_1$ | $V$ |

At a fixed surrounding assignment, an even mixed entrance has no missing word after the fifth payment. An odd entrance has precisely the following descendant factor. Its free letter is $K_6$. Its mixed groups are $P_{4:6},S_{2:6},T_{2:6},W,V$, of sizes 3,5,5,6,6, and its total is even. To see this, an odd six is automatically mixed. After the first two payments $P$ and $S$ are mixed and the two remaining old letters are subject only to total parity. After the third payment the extra condition is that $P_{3:6}$ is mixed or $T$ is even. The fourth requires $P_{4:6}$ mixed or $T$ even. The last requires both old values on $T_1$, forcing $P_{4:6}$ mixed. It also requires the remainders of $S$ and $T$ mixed. There are no other restrictions by the two-completion identity. The previous odd-entrance proof supplies the obstruction for an even entrance. [Fixed-parents test](../../FIXED-PARENTS-20261212-001/criterion/proof.md#how-outside-writes-can-erase-the-difference)

An exact check also assigns every hidden letter in these five physical copies. For 1 through 5 local payments, the numbers of remaining missing words from an even entrance were 432, 5,640, 83,328, 803,520 and 0. For an odd entrance they were 496, 7,688, 115,072, 1,660,608 and 20,757,600. At the last payment the entire odd table agreed with the displayed 26-name factor. [Results](checks.json)

Apply this test on each of the $k$ intact sixes. At any full setting of the other live letters, the old six is mixed at a single parity. The test retains exactly the settings giving odd parity, with the same separate descendant factor on each such setting. All $k$ can be odd together, since a mixed triple can supply either parity. The surviving triples therefore have parity $1+t-k=d-1$, which is odd. All their mixed words of that total occur. Each of the $k$ 26-name factors is separate. Every prescribed prefix is legal, witnessed by a missing word of its successful continuation. Each named history has strictly positive probability at the original uniform-name, uniform-partner prices.

## Spending different triples

Do the preceding construction independently in the two starts. A final double in a selected triple leaves one free letter, reverses its part's parity, and issues one independent $E_6$. If $j$ out of $d$ triples pay, the resulting part has $j$ free letters, $d-j$ mixed triples and parity $1+j$ modulo two.

| Opening | Starting triple counts | Triples doubled | Two resulting parts |
| --- | --- | --- | --- |
| Six and eight, A | 6, 4 | 6, 2 | 6 free at odd total. 2 triples and 2 free at odd total. |
| Six and eight, B | 6, 4 | 5, 3 | 1 triple and 5 free at even total. 1 triple and 3 free at even total. |
| Eight and eight, A | 8, 4 | 8, 2 | 8 free at odd total. 2 triples and 2 free at odd total. |
| Eight and eight, B | 6, 6 | 5, 5 | 1 triple and 5 free at even total, in each of two parts. |

The rank-64 opening has 264 names. In both arms the remaining factors are the twenty, seven copies of the twenty-six, and eight copies of $E_6$. The rank-74 opening has 304 names. It has the twenty, eight copies of the twenty-six, and ten copies of $E_6$. In each displayed factor every pair is offered. In one mixed group choose the designated two letters opposite. Between groups make each relevant mixed remainder mixed, so both values are possible at the designated places. Free letters can take either value before imposing total parity. Select the required total and flip both designated letters. The $E_6$ case can put an opposite pair among its four surviving names also. Between two factors a flip of one letter of each violates both fixed parities. Thus these factors give exactly the complete parts used by the draw.

## A fixed law can hide a difference from arbitrarily large marginals

Take any even $s\ge8$. Prepare starting triples $(s,s-4)$ in A and $(s-2,s-2)$ in B. Double $(s,s-6)$ and $(s-3,s-3)$ triples, respectively. Both remaining parts have size $s$. In A they are the odd-parity part of $s$ free letters and an odd part with two mixed triples and $s-6$ free letters. In B each is an even part with one mixed triple and $s-3$ free letters. The common spectators are the twenty, $s$ copies of the twenty-six and $2s-6$ copies of $E_6$. Therefore $N=40s-16$ and $n=10s-6$. The two new parts' missing counts in units of $2^{s-5}$ are 16 and 9 in A, versus 12 and 12 in B. The multiset of part counts is an invariant of the complete relation. Common spectator counts cancel even when one has the same arity as a new part.

Use a single bijection matching each spectator with its copy. In the two varying parts match the two mixed triples to the two mixed triples and the pooled single letters to one another, without respecting their assignment to parts. Both letters at a free name are equally numerous. A mixed triple likewise has three words at each parity. Pin letters on at most $s-5$ positions anywhere. Each of the two varying parts in either history contains at least $s-4$ groups when free letters count individually. Each part therefore has an untouched group with equal parity counts. Imposing the required total retains exactly half of all extensions of the mixed-group conditions in that part. The product before the two halvings is identical under the fixed bijection, and all spectator contributions agree as well. This proves equality of the full **counts** of missing extensions for every such partial word. Subtracting from the full number of fillings gives equality of the allowed extension counts, in particular the complete indexed disagreement table. The same argument gives agreement through three positions for the unequal-size prototype.

The order is sharp for this bijection in the equal-size construction. In A's two-triple part pin its $s-6$ free letters to zero and one specified letter to zero in each triple. This fixes $s-4$ letters. Each restricted triple gives one even and two odd completions. To have odd total, the pair of triples has four completions. The other part contributes $2^{s-1}$. In B both parts still have an untouched group because each contains $s-2$ groups. They give $9\cdot2^{s-2}$ joint completions after the two halvings. The difference in missing counts on the varying names is $2^{s-2}$ in magnitude, multiplied by the positive common spectator count on the whole roster. At the next even size, $s=10$, direct counting with six letters pinned gave 2,048 versus 2,304 completions at rank 94. This is a family of finite counterexamples. It gives no bound on their frequency under the draw.

## Actual complete replacement

For every displayed factor choose one pair of opposite letters inside each mixed group. Pair the remaining letters in that factor arbitrarily. At least one further pair remains. Set that last pair's parity so that the sum of the chosen pair parities equals the factor parity. Every orientation of each chosen pair, independently, then gives a missing word. The common twenty and twenty-six satisfy the same argument, including their free letters. Prescribe payments on these disjoint old pairs. For a pair of parity $q$, choose as its new issue a mixed word of parity $1+q$. The two-completion test works in all orientations at every paid pair. The resulting missing word witnesses the final payment and every prefix. Thus paying only opening names has positive probability under the actual draw. This is a support statement, with no assertion that the conditioned probabilities match.

The named receipts give those pairs and parities explicitly. The earliest possible replacement cut is $m=n+N/2$, since each payment spends only two names. This is rank 196 for the first comparison, rank 226 for the second and $30s-14$ in general. Under the supplied match of names the openings have the same part sizes, whatever probability the draw assigns to the replacement event.

## Reproduction

The small pilot covered two local payments from both entrances, a canonical clause check and the 14-name comparison. It took 0.0002 seconds for those physical projections, 0.072 seconds for two canonical calls and 0.024 seconds for the 14-name signed-sum calculation. The full entrance has 14,112 weight tuples and 1,024 hidden fillings at its last payment. At most 32 distinct three-letter checks, two data lists of 14 and 16 names, and at most 8,192 old-pair orientations per distinct factor put the full check below ten seconds at the pilot rate. Peak memory is limited to 512 MiB. The full run took about 1.3 seconds. Its 4,536 mixed-cross and 28 triple-double local checks use the four shared physical assignments. The canonical command checked all 31 possible fixed-parity three-letter sections, including the free section, and rejected a negative control with adjacent missing words. Such sections cover every one-name erasure of the larger fixed-parity tables. The finite checks directly compared every order of signed sums on the two varying rosters, with first difference at four in both displayed examples. The uniform marginal statement follows from the counting proof. [Pilot](pilot.json) · [Checks](check.py)

```sh
prlimit --as=536870912 python3 -B research/PAIR-FORECAST-20261215-001/build/certificate.py
prlimit --as=536870912 python3 -B research/PAIR-FORECAST-20261215-001/build/certificate.py --size 8
prlimit --as=536870912 python3 -B research/PAIR-FORECAST-20261215-001/build/check.py
```
