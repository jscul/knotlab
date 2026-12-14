# A finite description and a charge from the present table

**Standard statement.** Every complete part reached at any finite cut has a virtual initial incidence description on which the physical two-name update gives the same future named tables. Only the restrictive sites of this initial description can contribute a rank charge. Their directly available names are counted at the cut. A description with $n\ge4$ available names requires at most $n/2-2$ sites with zero directly available names, even after expanding a one-zero restriction into three-place restrictions. Where an earlier live receipt lies wholly outside, this gives an all-history conditional upper bound on the number of actual direct successor payments in the family's future. It need not be below one.

**Nearest known result.** The [normalized cover](../../OLD-MEETS-NEW-20261212-001/bound/proof.md) has 69 descriptions on ten names and 283 on twelve. It is a necessary superset of the reachable tables. The [earlier rank bound](../../FIRST-DEPARTURE-20261213-001/restart/proof.md#a-bound-from-the-present-missing-table) starts from one virtual supplier. Its [known mixed-list extensions](../../REBUILD-SPLITS-20261213-001/mix/proof.md) cover particular destinations. Here the entire supplied small table, including its internal restrictions, can serve as the initial data for the charge.

## Realizing the reduced description for calculation

Use the [reduced tree](../../TWO-COUNTS-20261212-001/reduced/proof.md#why-the-descriptions-cover-every-age). A restrictive site $C$ requires even sum and excludes its zero row and its complement-change row. The latter changes every direct letter and exactly those internal bits with odd branch width. An ordinary site $P$ has only a parity equation, of target $d-1$ when it has $d$ restrictive neighbors. Signs on a link are equal for $C,P$ and opposite for $C,C$. An isolated ordinary pair uses the earlier pair result. For $n\ge4$ suppress two-place transmissions. If using the normalized cover, expand a one-zero site of arity $s$ to $s-2$ trivalent restrictive sites with opposite links. Exactly one zero remains on the outside and every possible position of that zero has a unique filling. The invariant four-place restriction is already a $C$. [Normalization proof](../../TWO-COUNTS-20261212-001/reduced/normal.md)

Build a virtual physical graph. Give each site its direct exterior letters. Join each two adjacent sites with **two** hidden binary names when either side of that division has even width, **three** when it has odd width. Both sides have the same width parity. The virtual holder has even arity because its direct count plus all incident width parities sums to $n=0\bmod 2$. At a $C$ take all odd words and the two constants as the allowed local relation. At a $P$ take all even words. The virtual hidden names are only used to prove equality of projected tables. Future actual payments take the real named exterior letters and use the unchanged eight-name law.

Here is a direct check of the signs. Give virtual holder $v$ default allowed parity $t_v$, equal to one at $C$ and zero at $P$. At prescribed exteriors, the ordinary parity equations extend precisely at total $\sum_v t_v$. For the opposite total and a link toward branch $B$, its endpoint bit is
$$
              h_{vB}=p(\text{exteriors in }B)+\sum_{w\in B}t_w.
$$
The two bits of a link add to one. At a holder their sum plus its directly available letters has parity $1+t_v$. A constant exception at $C$ is possible precisely if the direct letters are that constant and each incident $h_{vB}$ agrees with the sum of that constant over the two or three hidden names there. For a single exception this follows by solving the ordinary equations separately in each attached branch. For any solution with several exceptions, an odd number are exceptional. Choose an exceptional holder at an end of a minimal connecting subtree in a spanning tree. Each component after deleting this holder contains an even number of the other exceptions, so its same constant can serve as the sole exception, by the same parity solution. This is the [physical parity argument](../../MANY-MAKERS-WIDTH-20261211-001/growth/proof.md#why-the-physical-menus-are-disjoint-complete-menus) with the indicated targets.

Thus the virtual missing words impose the reduced even equation and both required exclusions at $C$. At $P$, reverse the bit at its end of each link. This gives agreement with the $C$ end and changes its target from one to $1+d=d-1\bmod2$. Between two $C$ ends opposition is retained. These are exactly the initial named missing words of the supplied part. Missing-table equality persists after every common named payment by the two-completion rule. The physical local incidence proof still applies after adding any future eight-name payments. It uses a fixed default parity, at most two exceptions per holder, and complement symmetry. The virtual even holders have no exceptions. The all-zero physical word remains a solution.

## How many holders can be relevant?

Let $C_{\rm out}$ be the number of actual parts in this family at a finite cut. Removing the exclusions from the virtual and subsequent incidence tables leaves just one exterior parity equation. Substituting fixed bits can yield at most one independent new pin per restrictive original site or subsequent physical supplier. It requires at most two directly available letters of that supplier remaining. Indeed a free internal bit and three unspent exterior letters give at least four candidate rows of each value after imposing parity, beyond the available two exclusions. After one independent pin, the responsible table is already affine on its surviving places. Summing the final, disjoint part equations gives
$$
 C_{\rm out}-1\ \le\ \#\{\text{initial restrictive sites or new suppliers with at most two loose names}\}.
$$
A virtual $P$ has no charge, including when it has no direct letters. Since each split increases the part count and no split is reversed, this bounds all earlier loss payments in the family. It includes payments failing the literal omission test.

There is a size limit on the initial sites with **no** direct letters in this reduced description. If there are $z>0$, connect them by their minimal subtree. The sum of their degrees within that subtree is at most $2(z-1)$ because all other vertices in it have degree at least two. Each selected site has physical-description degree at least three. Thus at least $z+2$ disjoint branches hang from selected sites outside the connecting subtree, also for $z=1$. Each such branch contains at least two exterior names because every retained site has at least three places counting its direct letters. It follows that $2(z+2)\le n$. The intermediate parity blocks conveying opposition have no exclusions and are not counted as reduced sites. This bounds a representation of the present, even for a true history with unbounded earlier work. The historical number of actual suppliers with no names left need not satisfy it.

For a disjoint, still live outside receipt, use the [rate-eight comparison stop](../../PAY-RETURNS-20261213-001/accounting/universal.md#two-deadlines) under uniform eligible first name. It dominates all eligible direct-successor opportunities in this family without requiring independence of the physical omission. For the enlarged independent stop the expected number of family services is at most $n/4$. At family size $a$, local service at rate $a$ adds four names, in competition with rate eight. The allowance $a/4$ satisfies $a(1+(a+4)/4)/(a+8)=a/4$. Finite truncation and passage to the limit suffice.

Set $v_0=v_1=v_2=1$. For $r\ge3$ put
$$
v_r=\max_{d=0,\ 2\lfloor r/2\rfloor}
  \frac{(2r-2d)v_{r-1}+d v_{r-2}}{2r+8-d}.
$$
The single and double service rates on these names are $2r-2d,d$ with double rate in the interval shown. Maximizing a linear fraction uses an endpoint. This is the [supplier stopping estimate](../../PAY-RETURNS-20261213-001/accounting/universal.md#control-counting-every-separated-pair-at-full-price) for reaching two loose names, and $v_6=1/7$. Conditional at the initial cut, an upper bound for all future direct successor payments within this incoming part and all descendants is therefore
$$
                           \frac n{28}+\sum_{v:\,C}v_{r_v},                 \tag{1}
$$
where $r_v$ is its initial number of directly available names. Register the price $v_6$ of a fresh physical supplier when it is actually born. Conditional expectation and the count of services suffice. No older physical supplier has to be identified. For the entire odd class the sum vanishes, giving $5/14$ on ten and $3/7$ on twelve even with as many distinct historical suppliers as available names. For an ordinary-list table use one restrictive site per list and a single ordinary equation joining its parity bits and the free names. A single list with no free names, or an all-free table, can use one site directly. The [ordinary preparations and live omissions](proof.md) show these cases actually occur. Formula (1) concerns one outside receipt only. A receipt inside the part needs its own clock and available names.

## A restriction on the reachable subset and finite controls

At any normalized four-place all-invariant $T$, at least two incident branches have **unequal** counts of assignments in their two port states. For an original four-incidence physical holder, each incidence spends two of its eight names. At most one component after deleting the holder has earlier knots. In any other component the earliest knot must receive both names from this holder, exhausting the incidence. The two-name block reverses the strict bias of the new knot side. When $T$ instead comes from splitting a two-changing holder, the three old invariant incidences likewise exhaust six names, with the remaining two letters directly available. At least two of those old arms are again strictly biased. These observations and the proof that the bias survives reduction are in the [physical four-place calculation](../../OLD-MEETS-NEW-20261212-001/decompose/four.md#why-at-most-one-unbiased-marginal-can-be-invisible). For example a $T$ on four pure ordinary groups of sizes $2,2,2,4$ is in the ten-name cover but each of its branches has equal counts. Uniqueness of normalized descriptions by the [finite comparison](../../OLD-MEETS-NEW-20261212-001/bound/proof.md) rules out that table under any alternative physical description.

[check.py](check.py) reads the normalized finite generator, counts the two conditional port sets of every $T$ directly and rejects descriptions with three or more equal-count arms. Its other controls evaluate (1), count partitions and compare the two guarded masses from the companion proof.

| Names | Cover | Excluded by this physical condition | Remaining candidates | Remaining with (1) below one | Largest (1) among remaining |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 69 | 4 | 65 | 14 | $47/14$ |
| 12 | 283 | 25 | 258 | 17 | $31/7$ |

The maximum number of restrictive sites with zero direct names in the remaining descriptions is three and four, respectively. The [constructive lower bounds](proof.md) give at least sixteen and twenty-four distinct reachable live types, counting one additional guarded table at each size. Candidates passing the bias test still require reachability analysis. A large charge in (1) can result from allowances already paid for a site at the starting cut. It supplies no matching lower bound on future losses. A conditional upper bound for an entry also leaves open how many entries the earlier payment created.

From the repository root the finite control took 0.02 s and less than 14 MiB:

~~~sh
timeout 8s prlimit --as=134217728 -- python3 -B research/SMALL-RETURNS-20261213-001/parts/check.py
~~~
