# What the written knots remember about the next paid birth

For the nine-label law starting from one uniformly labelled knot, at
every completed odd square after the bootstrap, the complete unlabelled
roster admits **four possible physical next paying pairs** on histories of
the existing nine-label law. Exactly two remain if the original knot is
marked as an unordered triple. There is one next roster up to isomorphism
in either observation. The number of turns, the number of births, and the
complete binary allowed states do not distinguish the two remaining pairs.

## Observation and compatibility

Keep every physical name and every unordered written ternary NAE knot.
Forget the nine control labels, the order of writing and the chosen payers.
In the second observation keep the original knot as a distinguished
unordered subset. A possible next pair means a pair paid by *some reached
labelled history of the specified law* giving exactly this observation.
On each such history after the first two births just one physical pair is
enabled. An isomorphism of the observation is a permutation of the names
preserving these knots and, when applicable, the distinguished subset.
It also preserves the full set of binary allowed states by permuting
their names. [The nine-label law and its uniform seed](../../WEAVE-MEMORY-20261206-001/nine_labels/proof.md)

**Orbit lemma.** At any post-bootstrap prefix, fix one reached history
whose observed roster is $X$, with next paid birth $a$. The possible
physical actions are exactly the images of $a$ under the automorphisms of
$X$, interpreting a fresh name up to renaming. In particular, this same
orbit gives isomorphic next rosters.

For one inclusion, apply an automorphism to the whole reached history,
including its hidden labels. All offers commute with physical renaming.
This presents exactly $X$ again and executes the transported next birth.
For the converse, two histories with exactly $X$ have the same number of
births, since each birth adds one new written knot. The six bootstrap
choices are conjugate by permutations of the three seed names, and all
subsequent births are unique. Thus an isomorphism of the entire histories
extends through that many births, taking one next action to the other.
On the common observation its restriction is an automorphism of $X$. It
preserves the original knot as a set even if that knot is marked.

The lemma concerns an actual history of this law. It neither selects one
pair from a nonsingleton orbit nor assigns an action to an arbitrary
ternary roster.

## The first post-bootstrap clash

Immediately after the two bootstrap births the knots are $ABC,ACD,BCF$.
The unique labelled continuation pays on $BF$ and introduces a fresh
name. The permutation $(A\ B)(D\ F)$ fixes $C$, the original knot $ABC$
as a set, and the whole written roster. It carries $BF$ to $AD$.
Consequently the same marked observation admits histories on which
$AD$ pays and $BF$ is idle, and histories with the opposite outcome.
These are three written knots, the earliest stage with the bootstrap
choices completed. The two successor rosters are exchanged by the
displayed permutation extended to their fresh names.

## A clash at every completed ring

Use integer labels for this proof only. The two halves of each unit
square have common diagonal in direction $(1,1)$. In ring $r\geq1$
there have been $(2r+1)^2$ completed squares; their lower-left corners
are $[-r,r]^2$ and their physical distinctions are $[-r,r+1]^2$.
The historical last square has lower-left $(r,-r)$ and the next square
has lower-left $(r+1,-r)$. On this first square of the new strip only
its left side is old. The next action therefore introduces a fresh name
on the physical pair

$$
P=\{(r+1,-r),(r+1,1-r)\}.
$$

The involution $T(x,y)=(1-y,1-x)$ preserves the entire finite array
and its diagonal splitting. For the seed names $A=(0,0), B=(1,0),
C=(1,1)$, it exchanges $A,C$ and fixes $B$. It preserves both the
original knot and the first actual paying pair $AC$. Yet

$$
T(P)=\{(r+1,-r),(r,-r)\}\ne P.
$$

Thus the whole roster admits an alive/idle pair arbitrarily far from
the original knot. For example, its common corner is at least $r$
co-knotted steps from every seed name, because each step changes any
one coordinate by at most one. Both offers use genuine boundary pairs.
Their different paying pairs also give different attachments to the
individually existing names, even after forgetting the identity of the
fresh distinction. The complete successor rosters are isomorphic on
forgetting the names and are isomorphic with the original knot marked
setwise.

**Exact count.** The corners on the split diagonal of this full array
have degree three. The other two corners have degree two; every
noncorner boundary distinction has degree four. The pairs lying in one
written knot form a single boundary cycle. An automorphism preserves
this cycle and the two opposite pairs of distinguished corners. At most
four cycle symmetries do so. Its action on the cycle determines its
action on the whole roster: a fixed boundary pair fixes the third name
in its sole knot when the boundary is fixed pointwise. Across any shared
pair, fixing one of its two knots pointwise fixes the third name of the
other. All knots are connected by these shared pairs.

The four transformations are the identity, $(x,y)\mapsto(y,x)$,
$(x,y)\mapsto(1-x,1-y)$, and $T$. Each preserves the split. They take
$P$ to four distinct physical boundary pairs. Exactly the identity and
$T$ preserve the marked $ABC$, so its compatible payer orbit has size
two. These counts use the orbit lemma and classify the finite observation;
they are not a weighting of its possible histories.

## What the timing count misses

Transporting a whole hidden history by $T$ leaves every step number,
turn number and the stage of the spiral untouched. A stage counter can
identify the reference next *shape*, because this particular growth has
one history up to renaming. It cannot place that reference action on the
observed physical names when the payer orbit has size two or four.

Conversely the identities of the two initial physical paying pairs,
together with the original knot, specify its effective roles $A,B,C$:
$C$ is the common member, $A$ belongs only to the first pair and $B$
only to the second. This is sufficient to locate the whole *known*
history at any attained later stage. Its number of knots specifies the
stage, and one can match the canonical reached roster there to the
observation preserving these effective roles. Existence follows from
the original law. The match is unique since fixing the seed knot
pointwise propagates through shared pairs to every knot. Thus the
classifier needs a way to transport the reference action to the physical
names; the argument does not imply that retaining nine values per name
is necessary. Three distinguished seed names with their effective roles
specified are stronger information than the unlabelled seed knot.

## Finite certificate

The checker enumerates every possible image of one written knot, with
all six assignments of its names, and propagates each candidate through
all shared pairs. It checks the full physical rows for every surviving
map. With the ordinary reading of the seed's effective labels, it runs
the nine-label rule to find its unique actual payer. It also transports
the labels under each surviving map and reruns the actual rule on the
same unlabelled roster, checking the payer, third and supplied fresh
label. This independently confirms the two compatible payments on the
three-knot prefix. On rings 1, 2, 3 and 4, with respectively 18, 50, 98
and 162 written knots, it confirms exactly four unmarked possibilities
and two seed-marked possibilities at every size. The all-ring result
uses the boundary-cycle proof, independently of the finite cutoff.
[Checker](check.py) · [Finite certificates](checks.json)
