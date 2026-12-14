# Reachable loss types and their first fresh returns

The first four services of the whole family after birth 35 give **112 exact
types**, including the fourteen-name loss at 35 itself. Only five types
have a positive fresh-copy mean in their first three services. None exceeds
one at these ranks. A separate bound using the whole family's size excludes
a fresh-copy mean above one for every type in the census through service 6.

## Reachability from 35

The starting family comprises both parts resulting from birth 35, the pair
`(151,152)` and the sixteen `202–206, 208–212, 213–218`. The checker
reconstructs the 35-birth physical prefix. It checks that the full
prepayment factor has 5,640 missing words and that the next missing relation
agrees with the physical product on 2 and 16 names. The omission starts
with the whole prepayment factor, on the original names, while the actual
continuation can choose from either part. [Common start and census scope](../instrument.md) · [Physical prefix](../../CARRY-CAUSES-20261213-001/replay/check.md)

| Family service | Representatives | Named tapes | Probability of any loss on that service | Probability of a reached loss on that service | Newly reached marked types |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 7 | 121 | 0 | 0 | 0 |
| 2 | 73 | 23,055 | 0 | 0 | 0 |
| 3 | 1,099 | 6,367,275 | $51872/562419$ | $13760/562419$ | 17 of width 24 |
| 4 | 21,782 | 2,353,487,985 | $5104875632/34546587075$ | $632237696/34546587075$ | 3 of width 14, 2 of width 22, 2 of width 26, 87 of width 28 |

The weights use a uniform eligible first name and its uniform legal
partner. In a complete menu of size $a$, a particular unordered pair has
probability $2/[N(a-1)]$, where $N$ includes all names in the family. The
checker verifies the decomposition into complete menus and the exact
product of their missing relations after each split. The first four
services include every allocation to the two initial parts. Their
probabilities by number of services using the pair's family, from zero
through four, are $896/1287,256/1287,32/429,32/1287,7/1287$.

Each representative carries its multiplicity. A permutation of unused
names from one interchangeable group preserves the actual relation and
all usable single omissions. Each new set of six names is interchangeable,
including in histories where it is present after omission of an older
birth. Permutations fix already chosen inputs and absent names. At each
cut we partition the legal pairs by their two groups. Within one group a
representative stands for all unordered pairs of its size. Between groups
it stands for the product of the group sizes. The representative carries
its whole multiplicity into each subsequent draw. Thus the number of
named tapes can be obtained without enumerating each naming.

For each older reached birth, the checker keeps its own single omission
and pays every other retained pair on the same names. When a later actual
pair loses surviving meetings, a restoration requires one of those
meetings to be offered both before and after the retained later payment.
An absent input or refused retained payment ends that omission's use.
Reachability counts the target once. A new cause starts a new omission
from the actual state just before its own birth.

A type uses the entire missing relation of its prepayment part and one
marked unordered pair. The checker finds every class of names whose
transpositions preserve the relation. It tries all bijections between
classes of the same size, number of paid names and weight counts, then
tests full relation equality under each remaining name correspondence.
Within a class one pairing of names that preserves the paid subset
suffices, since the transpositions generate every permutation of the
class. For instance, types 0 and 18 both have 5,640 missing words. In
type 0 each paid name lies in a different class of six. Type 18 pays in a
class of size two and a class of size six. [Exact enumeration and matcher](check.py) · [Named representatives and rational ledger](results.json)

### Named controls

Pay `(202,203), (204,208), (205,209), (206,210)` after 35. The
fourth service has both 35 and the third service as genuine sources.
The raw physical check loses and restores `(211,225)` when withholding
35 and `(211,213)` when withholding the third service. At rank 4 the
total probability mass on births with two sources is $3488/8436285$.

A type-41 tape instead pays `(202,203), (204,208), (209,219), (210,213)`.
Withholding just its third service restores `(211,214)` while retaining
the fourth payment. Withholding 35 would make the fourth payment's name
213 absent. A direct control spends `(213,214)` as the first service and
checks that both inputs are absent when 35 is withheld. The raw physical
checker also verifies one named first hit at each newly reached acting
width. [Independent physical input and restoration receipts](results.json)

## Fixed-rank fresh-copy tests

All 112 types were restarted from a named occurrence, with just that
occurrence as the source. Neither of the first two services gives a fresh
copy of the starting type in any restart. Other reached losses do occur
in 24 of the restart laws at service 1 and 71 at service 2.

| Type | Acting names | Fresh mean at service 3 |
| ---: | ---: | ---: |
| 3 | 24 | $1/12236$ |
| 10 | 24 | $1/12236$ |
| 18 | 14 | $16/5577$ |
| 31 | 28 | $1/20976$ |
| 86 | 28 | $1/31464$ |

The other 107 means at service 3 are zero. A new reached copy enters the
stock on its birth. Its stock entry ends on any use of a name in any
of its resulting parts. On a terminal service, a prepayment width or
marked relation different from the source means the service can only
leave the stock alone or remove from it. This shortcut still charges
the full probability of the service and still tests for damage to older
stock. At any cut with an empty stock and no surviving single omission,
all further fresh counts are zero. Likewise, with empty stock, if all parts are too
small to attain the source width before the final service even by gaining
four names at each intervening service, all further fresh counts are
zero. The shorter exact restart census agrees with these calculations
through service 2. [Fixed-rank checker](fresh.py) · [All third-service means](rank-three.json)

For a direct arithmetic check on type 18, one sufficient path works
inside its six. The first double is arbitrary, the next double uses
two of the old four, and the last pair uses one of the old two and one
of the twelve new names. Including the choices of the acting part, this
event has probability
$$
\frac{6}{18}\frac{10}{22}\frac{6}{45}\frac{14}{26}\frac{24}{91}
=\frac{16}{5577}.
$$
The exact third-service enumeration gives this entire mean.

At service 4 the five returning types and all four fourteen-name types
were checked, with type 18 belonging to both sets.

| Type | 0 | 3 | 10 | 18 | 19 | 20 | 31 | 86 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh mean | $8/27885$ | $3/30590$ | $3/30590$ | $512/306735$ | 0 | 0 | $1/19228$ | $1/28842$ |

The named first returns of the six types with a positive mean in this
table were replayed independently from the seed, withholding the
reported source alone. The largest exact mean found across the tested
ranks is $16/5577$, for type 18 at service 3. [Selected fourth-service results and named returns](rank-four-selected.json)

### A size bound

A first service using any of the six names issued by the source ends the
source omission immediately. There can be no reached replacement on
that service or afterward on that tape. Its probability $p$ is read
from the starting complete menus. If $v$ is the size of the whole family
at the restart, $v+4n$ names are present at service $n$. All fresh copied
families occupy disjoint sets of exactly $v$ names. Therefore
$$
m_X(n)\le (1-p)\left\lfloor\frac{v+4n}{v}\right\rfloor.
$$
The first ranks at which this elementary bound permits a mean greater
than one are 7 for 19 types, 8 for 89 types and 9 for the four
fourteen-name types. The underlying first-service probabilities are in the
candidate rows of the ledger. [Fresh-family criterion](../../CARRY-CAUSES-20261213-001/accumulation/finite.md) · [Receipt-use probabilities](results.json)

## Charged preparation of several fresh copies

Starting at 35, the known two-copy continuation can replace one prepared
root by two. After making $m$ roots, prepare two complete fourteen-name
parts inside each and withhold their final crosses until the common
cut. The checker verifies the full type, both orders of payment,
literal restoration by the local high, the preservation of all resulting
parts, and the 36 symmetric pairs in each complete target. The
preparation starts at 35 and charges each specified pair using the
current size of the whole family. At its end, if $N$ names and $2m$
targets remain, the chance that the next $2m$ draws all take distinct
targets is
$$
\prod_{i=0}^{2m-1}\frac{72(2m-i)}{13(N+4i)}.
$$
This uses the already proved independence of the different actual parts.
The literal high omission is checked against both local payments in
each order. Outside work remains in parts already independent before
that high.

| Roots prepared | Preparation service | Qualified pairs on that tape | Common final service | Copies on the event | Rounded-down lower bound for the fresh mean |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 14 | 72 | 16 | 2 | $2.6899\times10^{-35}$ |
| 2 | 44 | 144 | 48 | 4 | $2.3578\times10^{-123}$ |
| 3 | 74 | 216 | 80 | 6 | $2.4717\times10^{-220}$ |

The exact lower bound multiplies the entire preparation probability,
the conditional completion probability and the copy count. The numbers in
the table are rounded down from the exact rational bounds in the ledger.
They come from one specified preparation per row and all eligible final
orders and name choices. [Construction and all charges](parallel.py) · [Exact rational ledger and named tapes](parallel.json)

## Reproduce

Run from the repository root with the existing Python environment. The
rank-1 discovery pilot took 0.47 s and about 49 MiB. Rank 3 took 1.83 s,
rank 4 took 35.08 s, and the full rank-4 discovery with raw controls and
all two-service restarts took 148.69 s at about 169 MiB. The full
fixed-rank-3 check took 113.89 s at about 228 MiB. The fourth-service
pilot on types 0, 18 and 86 took 23.34 s at about 120 MiB. All eight
selected types took 54.41 s at about 119 MiB. The parallel
preparation pilot took 0.63 s, and all three values took 1.53 s and
about 52 MiB.

```sh
set -o pipefail
part=research/OFFERED-RETURNS-20261214-001/roster
prlimit --as=2147483648 -- env PYTHONPATH=tools timeout 240s \
  .venv/bin/python -B "$part/check.py" --rank 4 --fresh-rank 2 --raw | cmp - "$part/results.json"
prlimit --as=2147483648 -- env PYTHONPATH=tools timeout 210s \
  .venv/bin/python -B "$part/fresh.py" --rank 3 | cmp - "$part/rank-three.json"
prlimit --as=2147483648 -- env PYTHONPATH=tools timeout 210s \
  .venv/bin/python -B "$part/fresh.py" --rank 4 --types 0 3 10 18 19 20 31 86 --witness \
  | cmp - "$part/rank-four-selected.json"
prlimit --as=2147483648 -- env PYTHONPATH=tools timeout 90s \
  .venv/bin/python -B "$part/parallel.py" | cmp - "$part/parallel.json"
```
