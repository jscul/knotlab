# Finite replay of single-hit release

The third rule keeps the sibling affiliation of survivors after a double on a five or six. A double on a four leaves two singleton groups in the same part. A double on a triple leaves one name in that part. Only a single hit releasing the last two makes them a new part. The auxiliary register can forget a doubly hit group even when its surviving physical sibling affiliation persists.

## Immediate observations

At rank two the reachable openings are the within-group double on the second birth, with live groups $(4,6,6)$, and the cross on that birth, with groups $(5,5,6)$. Both have parts $(16)$ and priors $5/11$ and $6/11$ in each of the three rules. At rank four A and B are the paper's reached openings with groups $(3,3,6,6,6)$ and $(4,4,5,5,6)$. They each have parts $(24)$. A and B have anonymous opening masses $7/209$ and $387/1672$ in both sibling kernels. These masses sum all histories reaching those openings. The single-hit rule has 11 reachable anonymous states at rank four and the sibling rule has 9.

Here $D$ is the event that the second observed payment uses two of the first issue's slots. An entry $c@s$ counts $c$ competing first pairs whose issue goes into a part of size $s$.

| Rule | Within at rank two | Cross at rank two | A at rank four | B at rank four |
| --- | --- | --- | --- | --- |
| Single-hit | $120@20$, $3/38$ | $120@20$, $3/38$ | $9@24$, $108@26$, $159@28$, $6857/166635$ | $276@28$, $5/126$ |
| Sibling | $6@18$, $114@20$, $27/340$ | $120@20$, $3/38$ | $9@24$, $108@26$, $159@28$, $6857/166635$ | $12@26$, $264@28$, $577/14490$ |
| Eight-name | $120@20$, $3/38$ | $120@20$, $3/38$ | $6@6$, $9@24$, $108@26$, $153@28$, $4993/111090$ | $276@28$, $5/126$ |

All the immediate predictions hold. The single-hit rule gives larger $P(D)$ on A than B and smaller $P(D)$ on A than the eight-name rule. The six choices that use two names within either triple in A no longer isolate the new six. In the within opening at rank two, a double in the four distinguishes this rule from the sibling rule. Both single-hit rank-two openings have exactly the same size consequences indexed by pairs under simultaneous renaming. The first two columns of the eight-name row come from the prior finite comparison. The final two columns were replayed using the paper's standalone checker. [Earlier replay](../../WHY-EIGHT-20261215-001/replay/README.md) · [Paper checker](../../../publication/knotlab/notes/what-survives-complete-replacement/replay.py)

## Full replacement at short gaps

At rank two, knowing the full anonymous single-hit opening gives positive information about $D$ after every opening name has paid by $m=10$ or $m=11$. The one-step size profile is constant across both openings, so it gives zero information. The inquiry about growing information at the paper's deterministic long gaps remains outside this finite check.

| $m$ | Opening | Exact $P(E\mid S)$ | Exact $P(D\mid E,S)$ |
| --- | --- | --- | --- |
| 10 | Within | 1786649535925753/17806994875400117587200 | 403510526459553611/11845486423187742390 |
| 10 | Cross | 4120051133921/38294612635269070080 | 23889111503279/700408692766570 |
| 11 | Within | 3228838463963238697093/1715703956244801329526720000 | 16374342646865957385657505/561498237721671172663169793 |
| 11 | Cross | 9575769864107950685087/4803971077485443722674816000 | 4631695619620037727754335/158593900489355879246410894 |

| Rule and ranks | $P(\text{within}\mid E)$ | $P(D\mid E,\text{within})-P(D\mid E,\text{cross})$ | Information in $D$ (bits) |
| --- | --- | --- | --- |
| Single-hit, $(2,10)$ | 1786649535925753/4085638068653671 | −0.00004289252421 | $9.9183485\times10^{-9}$ |
| Single-hit, $(2,11)$ | 81595195840226248663/185303894729482032256 | −0.00004287536638 | $1.1534182\times10^{-8}$ |
| Sibling, $(2,10)$ | 5260882138484039/11790410605216316 | +0.00000311046458 | $5.1504191\times10^{-11}$ |
| Sibling, $(2,11)$ | 74329202576407148230169/166524222795749531901521 | +0.00000297252971 | $5.4558941\times10^{-11}$ |
| Eight-name, $(2,10)$ | 233360826993110621979/572331249920291355605 | +0.00000498181416 | $1.2978574\times10^{-10}$ |

The single-hit contrast reverses sign relative to the controls at $(2,10)$. At $(4,16)$ the single-hit probabilities given complete replacement are approximately $0.0230282329$ (A) and $0.0229659724$ (B). The sibling probabilities are approximately $0.0232162407$ (A) and $0.0232200984$ (B). These differ at equal opening sizes and on two genuinely reachable anonymous opening states. The comparisons at $(4,16)$ give probabilities conditional on A or B and do not attach a manufactured prior to that pair of openings. No eight-name gap calculation at $(2,11)$ or $(4,16)$ was run.

The finite recurrence keeps only the disjoint current parts and the sizes of living sibling groups inside them. Each group has an opening-name flag in the calculation of $E$. New groups receive a false flag. This is a calculation mark that the rule, opening and recording do not see. Pairs in a part of size $s$ cost $2/[N(s-1)]$. The same physical part may occur multiple times. Its multiplicity is included. The first diagnostic payment is unrestricted, and the price of the 15 fresh-fresh choices for the second payment is $30/[N'(s'-1)]$, with $N'$ the total and $s'$ the size of the part with the new six. A branch is removed from the calculation of $E$ only if more than two opening names per remaining gap payment would have to be spent. Thus the shortest gaps use two opening names every time and the one-extra-payment gap includes alternative spend types. Each full menu sums to one before pruning.

## One-payment register

In one part of size $s$, select a tracked collection with $x_r$ groups of size $r$ for $3\le r\le6$. Let $M=\sum r x_r$, $u=s-M$, and $K=\sum \binom r2 x_r$. For a fixed group of size $r$, exactly $r(s-r)$ pairs hit it once and $\binom r2$ hit it twice. Singles shorten it or release its pair and remove it from tracking. Doubles remove it from that collection. A fresh group joins this collection precisely when the payment hits at least one of its groups once. The number of such pairs is $M u+\binom M2-K$, since a pair using two different tracked groups still attaches only one fresh six.

Write $e_r$ for the unit count of groups of size $r$, with $e_2=0$. Then $N$ times its mean count change is

$$
\frac{2}{s-1}\left[
\sum_{r=3}^6 x_r\left(r(s-r)(e_{r-1}-e_r)-\binom r2 e_r\right)
+\left(Mu+\binom M2-K\right)e_6
\right].
$$

The result equals the published leading matrix applied to $x$, plus

$$
\frac{\sum_{r=3}^6 r(r-1)x_r(e_r-2e_{r-1})+(Mu-2K)e_6}{s-1}.
$$

The latter term has sum of absolute values at most $40+2u$, using $2K\le5M$ and $M/(s-1)\le2$. This is an exact drift calculation for one chosen collection. It leaves open the supply of large collections, a uniform competing-size bound and an observer's ability to recover the signal in the long window.

The literal stress replay prices 64,778 pairs from 280 configurations, including payments in two competing parts and 1,344 double-fours, 672 double-threes, and 280 released-pair payments. It matches the formula and verifies that a chosen collection can be tracked as a subset of the groups kept in the full register. It also checks covered groups $(3,6)$ versus $(4,5)$ on three outside payments and 135 protected-outside payments whose protected remainder has size at least three. These are finite tests of the register and the covering operation.

The masking control uses two names from the same four in a part whose other group has six. Misclassifying the double as two single shortenings would produce sizes $(2,12)$. The literal update gives $(14)$ and two singleton survivors still in the continuing part. A double on a triple leaves one continuing name. Taking one name from each of two triples releases two separate pairs. Paying a separate pair gives a whole six, and paying that six gives one ten in groups $(4,6)$.

## Commands

Run from the repository root.

~~~sh
python3 -B research/RELATION-GROWTH-20261215-001/replay/finite.py --pilot
python3 -B research/RELATION-GROWTH-20261215-001/replay/register.py --pilot
python3 -B research/RELATION-GROWTH-20261215-001/replay/finite.py
python3 -B research/RELATION-GROWTH-20261215-001/replay/register.py
python3 -B publication/knotlab/notes/what-survives-complete-replacement/replay.py
~~~

The three-payment pilot took 0.03 seconds. The 30-configuration register pilot took 0.06 seconds. The full replays took 0.41 and 1.29 seconds, under 16 MiB each. The paper checker took 0.27 seconds. The sibling exact probabilities and state counts at both rank-two gaps match the prior comparison.
