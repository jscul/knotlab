# Which written claims record a choice?

**Theorem.** On any finite reachable record of either registered start,
take the two signal names of each written claim, including unfinished
claims. Keep an ordered pair $(h,x)$ when both are completed outputs and
the shortest succession of direct making uses from $h$ to $x$ has at
least three uses. A succession must exist. The retained pairs are exactly
the written claims advancing H with its selected meeting product at the
doublings $2,4,8,\ldots$. Each is oriented from that H to its selected
product. [Design](../instrument.md) · [Growth rule](../../PRODUCT-HELPER-20261211-001/instrument.md)

Consequently a single observation after the finish of $H_4$ recovers the
entire set used by the initialized reader. Take the union of its starting
requirements with all the $x$ just found. The fixed readings B(2) and B(4)
give the initial A and the products at the first two meetings. The claim at
2 is already written at initialization, so finding that product again adds
no extra member. Every later product enters exactly at the claim advancing
H with it. [Starting requirements](../../WHOLE-CHOICE-20261211-001/recovery.md)
· [Earlier initialized reader](../../WHOLE-CHOICE-20261211-001/recurrence.md)

## Reading every maker and every claim at once

The unique pair repeated in several knots gives the starting knots and their
third names. Once a finish exists, exactly one member $a$ of that pair
occurs in a knot outside the starting collection. The other member is used
only at the start. Before the first finish there are no completed outputs
to compare. The first completed return has already determined the roles in
both versions by the stated initialization. [Uniqueness of the common pair](../../PRODUCT-HELPER-20261211-001/supply/proof.md#disjoint-offers-and-the-physical-order)
· [Roles after the first return](../../CANDIDATE-BINDINGS-20261211-001/saved/proof.md#offer-agreement-and-order-limits)

Assign each name outside the common pair one of two types, signal or private,
subject to these simultaneous requirements on the given set of triples.

1. Every original third is a signal.
2. In every noninitial triple containing $a$, the two other names consist
   of one private name and one signal. This triple finishes that signal.
3. Every other noninitial triple has one private name and two signals. It
   claims from those two signals. Each private belongs to exactly one claim
   and to at most one finish. Each noninitial signal belongs to exactly one
   finish as its output.

The actual types satisfy these constraints. To prove uniqueness, take any
legal order witnessing reachability. The starting thirds already agree in
every solution. When a claim is added, its two old signals already agree,
forcing its fresh name to be private. At a finish the old private name is
therefore known, forcing the new signal. Induction gives agreement
everywhere with the actual typing, including each private still awaiting
a finish. The order is used only in this proof. The constraints on the
current record determine the typing without finding an order. In particular,
every completed output has a unique pair of making inputs, and both inputs
of an unfinished claim are available in the same decoding.

Write $uDv$ if $u$ is one of the two actual inputs that made $v$. Compute
its strict transitive closure $D^+$ on the current record. For **every**
written input pair try both orientations. Keep $h,x$ if both have a finish
and

$$
(h,x)\in D^+,\qquad (h,x)\notin D,\qquad
\text{there is no }z\text{ with } hDz\text{ and }zDx .
$$

Every use in $D$ goes from an older input to a newly finished output, so
the two orientations cannot both pass. In particular, sharing a maker
input does not establish either orientation. The reader can evaluate the
whole relation and all pairs simultaneously. It supplies no seed-role
assignment, count, chronological ordering or stored choices.

## What can depend on a signal at the same first count?

For the proof only, use a consistent interpretation of the typed present.
The two counts, kinds and availability arguments below come from the
registered rule. A noninitial signal of first count $i$ can never help
make a signal of smaller first count. Every meeting uses equal counts.
On an advance the source first count stays fixed or increases. Its other
input is a same-count H helper, an input already used to produce the
source, or an original third on a seed advance. In the middle case a
noninitial input already had first count at most that of the source by
induction. An original third cannot descend from a completed output.
This proves the assertion for every succession of making uses.
[Actual helpers](../../PRODUCT-HELPER-20261211-001/instrument.md)
· [Count rules and meetings](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md#1-allowed-states-including-a-missing-knot)

Three consequences describe the relevant equal-count comparisons.

* For $i\ge2$, the two inputs of $H_i$ have first count $i-1$. Every
  interior or terminal R of first count $i$ is a positive advance on its
  return. Its inputs have smaller first counts, including the actual Q
  helper at its first advance. Thus neither $H_i$ nor such an R can be
  an ancestor of the other.
* At a pulse $i\ge2$ the initial V of that pulse uses $H_i$ and the
  preceding terminal R. Its first advance uses that H again. Later V
  advances use only earlier V names at $i$. It follows from the first
  observation that a noninitial A/B, G or P at first count $i$ cannot be
  an ancestor of a V there. At $i=1$ V starts from a seed. Its first
  advance reads another original third and all later V advances read
  earlier V names, giving the same exclusion for noninitial signals.
* At any pulse the A/B input of an **actual product meeting with V** is
  the arriving A or B. It is seeded only at the first pulse. Otherwise
  its advance reads signals at smaller first counts. The opposite kind is
  new there and has no incoming advance. A reverse meeting cannot make
  the arrival because it would already need the new product. After that
  meeting both kinds can be present at the same counts. These facts apply
  at off-guide meetings too. [Unique productive meetings](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md#2-each-return-tests-the-product-at-one-index)
  · [Actual supplies at every pulse](../../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse)

## Exhaustion of written pairs

**Advances.** A first advance of a seed has two original inputs. In a
non-H advance of a nonseed signal, its helper is a direct making input
of that signal. Both cases fail the test. A positive-count H advance has
exactly the possible partners described by the supply proof. At an interior
count it takes the advancing R of that count. The two names are incomparable
by the first observation above. At a pulse its only possible helper is the
meeting-produced A/B at the guide, denoted $X_T$ when the first count is
$T$. [H partners in all orders](../../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse)

At the first pulse $H_1$ comes from its seed advance. $X_1$ comes from the
initial A and the V at that first guide. The first V is seeded and reaches
the guide independently of $H_1$. Neither $H_1$ nor $X_1$ helps make the
other. At a later pulse $T$, the V at the guide descends from $H_T$ through
the V of the return. That guide V makes $X_T$. The other input of $X_T$ is
the arriving A/B of first count $T$. It has two inputs of smaller first
counts. The guide V has undergone at least two advances and has two V inputs.
Thus $H_T$ is neither a direct input of $X_T$ nor the direct input of
either of its two making inputs. Every written $H_T,X_T$ pair for $T\ge2$
qualifies.

**A/B with V making the opposite kind.** If the arrival is a starting
name it is excluded. Otherwise its two actual inputs are from smaller
first counts, so the current V cannot be its ancestor. The arriving
A/B cannot be an ancestor of this V either, by the equal-count V
observation. This excludes every written pair of this form, at and away
from the guide.

**G with V making P.** A G that is an original third fails the completed
output requirement. An advanced G of first count $i$ has only older G
inputs of strictly smaller first counts, or starting thirds at its first
advance. No V at $i$ can have supplied it. A noninitial G at $i$ cannot
have supplied the V either, by the equal-count V observation.

**A/B with P making Q.** A P at $i$ is first made from G and V at the guide
and then advanced with G or preceding P names. A same-count noninitial A/B
cannot have made the guide G or V, hence cannot have made this P. Conversely
the A/B is an arrival or a new product. A same-count P cannot have supplied
an arrival. The new product uses that arrival and a same-count V, and neither
can descend from P. At the first guide a seeded arrival adds no such
dependence. This argument also covers a Q actually made by a meeting
away from its guide, where its P might have advanced arbitrarily far.

**Q with G making R.** This meeting requires the actual guide counts.
There P is necessarily produced by $G,V$ and Q by $X_T,P$. P starts at
the guide, so Q has no predecessor below it to advance from. Consequently
$G D P D Q$. This is exactly the excluded two-use case. An off-guide Q
cannot meet its G, whose second count at this first count is fixed.
[Forced producers of the guide Q](../../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse)

**Terminal R with H making V.** Its two inputs are incomparable by the
first equal-count observation. They can have common earlier inputs.
This completes the list of legal claim kinds. The argument uses only
the inputs of the written claim and their makers. It applies also to a
claim whose own private name has no finish.

## Controls on the exclusions

* **Admit original thirds.** In the five-seed start let $A_*$ be the
  initial A and $V_j$ the V of second count $j$ at the first pulse.
  The written pair $A_*,V_5$ makes $X_1$. The V seed uses $A_*$ in
  its first advance. This gives $A_* D V_1 D V_3 D V_5$. No
  shorter succession works, since the inputs of $V_5$ are $V_3,V_4$,
  neither of which has $A_*$ as a direct input. Dropping the initial-name
  exclusion therefore wrongly marks $V_5$. In the six-knot comparison the
  first V uses E, and that A has no succession of making uses to $V_5$.
* **Admit two uses.** At the guide with first count 4, G is itself a
  completed advance in both starts. Q uses the newly made A/B and P,
  neither of which is G. The actual claim making R therefore has two
  completed inputs with $G D P D Q$ and no direct use $G D Q$. If two
  uses are allowed this also marks Q. The first use of the eligible
  A/B in making Q itself is an incomparable pair with P.
* **Require the finish of the tested claim.** At any selected guide
  $T\ge2$, compare the last stage before the claim on $H_T,X_T$ with
  the very next stage having just that claim. The two stages have identical
  completed outputs and maker inputs. The H advance is now claimed and $X_T$
  belongs to the updated requirements immediately. A scan of only
  finished operations misses this change until a further birth.

**How many direct uses can intervene?** Write $T=2^n\ge2$ and
$g=5+2(n\bmod 2)$. In the V sequence at this pulse let $d_j$ be the
least number of direct making uses from $H_T$ to $V_j$. Both $V_0$ and
$V_1$ use $H_T$ directly. For $j\ge2$ the maker inputs are exactly
$V_{j-1},V_{j-2}$. Hence $d_0=d_1=1$ and
$d_j=1+\min(d_{j-1},d_{j-2})=1+\lfloor j/2\rfloor$. The arriving
A/B at $T$ cannot descend from $H_T$, so the shortest succession to
$X_T$ must use $V_{gT}$. It has exactly $2+gT/2$ direct uses. The first
four values are 9, 12, 30 and 42. Thus a search for the actual succession
with a fixed maximum number of uses eventually misses a written choice.
This bound concerns witnessing ancestry by following uses. A different
test of the local maker inputs can use different information.

**Scope.** The result concerns membership in the previously selected set
for these two growth rules. Renaming the distinctions or reordering the
triples preserves every incidence and
every test above. The reading starts afresh at the stage supplied to it.
It can use memory to compute the closure for that finite stage.
