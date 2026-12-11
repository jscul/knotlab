# The product supplies the return and the H advance

Use the [registered product-helper rule](../instrument.md). The
five-seed version uses the directed cycle of seeds for their first
advances. The six-knot comparison uses the separately seeded E for
those five advances. All the arguments below apply to both versions.
Write $H_h=H(h,0)$ and $V_{i,j}=V(i,j)$. A pulse has first block
$V_{i,0}$. Use $F$ for the uncut all-template set in the
[closed return arithmetic](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md).

## Disjoint offers and the physical order

For one core assignment, the older names of a claim determine
at most one operation.

- A meeting pair uses equal counts and one of the declared
  unordered input-kind pairs. Those pairs are all distinct.
- An advance from a non-H signal that was produced by an advance
  uses its actual advancing parent. This pair has one kind and
  distinct counts. An advance from a meeting product uses the
  assigned input of its actual producer. The resulting kind pairs
  are A/B, V/H, P/G, Q/P and R/Q, outside the meeting list.
  The candidate helper is an ancestor of the signal in the
  physical introductions. Two signals cannot be each other's
  helper by these rules.
- The first seed advances use distinct pairs. E is a separate
  seed helper in the comparison. In the cycle version no seed
  follows itself and no pair is used in both directions.
  The only two seeds at equal counts are A and G₀, which are
  outside the meeting list. A pair involving a later signal
  cannot be a seed's first advance.
- For positive $h$, the H helper has the same first count and
  strictly positive second count. Thus it cannot meet $H_h$
  as an ordinary binary meeting. Its kind is A, B, or R, none
  of which uses H as its own advance helper. A terminal R
  with second count zero can meet H and is outside the helper
  condition. A finish pair uses a and the private d of only
  that claim.

In particular a completed signal can be paired with its
recorded helper even if another producer for the signal's
label could have used a different helper. Q₀ at $(4,26)$ is
an example. A recorded meeting there gives P₀ at $(4,26)$
as Q₀'s first advance helper. A recorded advance there
gives Q₀ at $(4,25)$ as helper. The later appearance of a
geometric predecessor cannot change a helper deduced from
the recorded producer.

Two completed signals can occur together in a new knot
only as its old input pair. Since such a pair determines
one target in its reading, it can be written only once.
The pairs with a private d or a shared name are single-use
outside the core, as in the
[closed parsing proof](../../DEFERRED-INPUT-20261211-001/parse/proof.md).
Thus the common pair of the five or six initial knots is
recognizable. The introduction map for all later knots is
unique by that proof. In a fixed core assignment, the
deduction of a claim uses its two older names, their
recorded producers and the static count tests. There is
no guard requiring a third completed signal at that
stage. Global distinctness of claimed targets rules out
double claims. Consequently a later valid reading restricts
to each earlier physical prefix and keeps the same choices
of targets for the earlier knots. The nonempty valid core
assignments form nested finite sets. The
[current-pattern reader](../reading/proof.md) gives the
unordered deduction and eventual role identification in
both versions.

A finite reachable pattern has a legal continuation in any
of its readings. Use the largest completed j of the seed's
V stream at $i=1$. If $V_{1,j+1}$ is pending, its finish
is offered. Otherwise the advance pair is offered, with its
seed helper or the recorded parent, since every such helper
is already complete. This works even while H is waiting.
Fair physical orders exist by the
[finite-predecessor ranking of single-use pairs](../../DEFERRED-INPUT-20261211-001/fair/proof.md#no-stop-and-fair-existence).

In any fair physical history, choose for the proof an
assignment that survives throughout. Its pending finish
pair stays offered until used. A legal claim pair in that
reading stays offered until used or until some rival
claims its target. In the latter case the rival's finish
stays offered. Unique actions in the surviving reading
mean that the physical write taking either pair supplies
the indicated operation. This explains why taking a
physical pair listed by several readings, or claiming a
disputed target through a rival, cannot starve a
completed label.

## The two supplies at every pulse

Every completed label in an intact history belongs to
$F$. Forget the extra input of each advance. Each actual
template is then an old allowed operation on the same
counts. This also gives an upper bound for the comparison
that admits all rival producers. All added repair facts
below are labels in $F$, so this bound is still valid
after those facts are added.

In $F$ the pulses have first counts $i=2^n$. For each let
$e=n\bmod2$, $g=g_e$, and $z=(i,gi)$. At z write $Y$ for
the arriving A/B signal, $X$ for the new opposite-kind
product, and P and Q for the guide signals. The arriving
labels at this pulse have $j=3i+2+6u$, $0\le u<i$.
For $i>1$, A arrives on $u<i/2$ and B on $u\ge i/2$.
The pulse at $i=1$ has only the arriving A seed at $u=0$.
The unused opposite-kind labels at each arrival are
first blocks, as proved in the closed label calculation.
At $z$ this is B on an even $n$ and A on an odd $n$.
Its predecessor of that kind is absent even in $F$.
The arriving Y is advanced or seeded. A reverse meeting
into Y needs the new X at those counts, whose only
possible producer needs Y already complete. This is a
cycle with no finite proof from its own premises.

An R of this interval has the form

\[
  R_h=R_e\bigl(h,g(2i-h)\bigr),\qquad i\le h\le 2i.
\]

The invariant $j+g h=2g i$ separates the streams of a fixed
R kind. The interior helper test $0<j<g h$ for this R is
equivalent to $i<h<2i$. Each positive integer h lies
either at a pulse index or inside one such interval.
The H supplies in $F$ are thus disjoint:

| First count of current H | Its only eligible helper |
| --- | --- |
| $h=i$ | The new guide product X |
| $i<h<2i$ | The one interior R at first count $h$ |

The terminal R on the previous interval has $j=0$ at
$h=i$. An R born at $h=i$ has $j=g i$, outside the
interior test. A meeting-produced A or B can occur only
at a pulse. Its second count is $3i+2$ modulo 6, so
$5i$ requires $i\equiv1\pmod3$ and $7i$ requires
$i\equiv2\pmod3$. This selects the correct guide without
an extra presence test for G. The actual meeting condition
is necessary here. At $h=5$, the stream $A_3$ has advanced from
$(4,32)$ to $(5,35)$. Its counts coincide with the G₁
guide. There is no V at $i=5$ in $F$, so no rival can
produce that A by a meeting. Without the meeting condition
it would offer an extra helper at $h=5$, competing with
the interior $R_0(5,15)$. Cutting $R_0(5,15)$ could
then be bypassed for the advance from $H_5$ to $H_6$.

The two ways X is used, for every $i$, are

\[
 X,P\to Q,\qquad H_i,X\to H_{i+1}.
\]

Q first occurs at the guide only if its actual meeting
produces it. P starts there and advances to greater j,
so Q cannot have a made predecessor at the guide.
Later off-guide Q producers cannot supply the guide Q.
The first R is produced by G and Q. For its first
advance it uses Q as helper, and every subsequent R
advance uses its own preceding R as helper. Therefore
once guide Q is made, the whole R stream follows by
the recorded advances. After $H_{i+1}$ is made, each
interior R supplies its corresponding H advance,
ending with $H_{2i}$. The terminal meeting
$R_{2i},H_{2i}\to V_{2i,0}$ uses both supplies.

For progress, H₁ follows from H₀ and its seed helper,
and $V_{1,0}$ and A are seeded. Given $H_i$ and $V_{i,0}$,
V can advance to the guide using its seed or actual
parents. The already produced G seed stream reaches
the guide, and Y is seeded or is the previous
selected X continued along its own stream. All those
non-H helpers are complete when their advancing signals
are complete. The selected product X therefore completes,
enabling its two uses. Both terminal supplies complete
and the next pulse follows. Each step uses persistence
and completion of the corresponding claim from the
fair-order argument, including when an available rival
claims some auxiliary target first. Such a rival changes
the helper available for that auxiliary signal but
cannot change the forced producer of a selected X or
of an interior R. This proves all
pulses and all H blocks. With those H blocks available,
every finite old template proof also completes in a fair
history: non-H advances carry their completed helpers,
and binary meetings have the same availability. Thus
the completed labels are exactly $F$.

| $i$ | Selected product | Interior H helpers in increasing $h$ | Terminal R |
| --- | --- | --- | --- |
| 1 | B at $(1,5)$ | none | R₀ at $(2,0)$ |
| 2 | A at $(2,14)$ | R₁ at $(3,7)$ | R₁ at $(4,0)$ |
| 4 | B at $(4,20)$ | R₀ at $(5,15)$, $(6,10)$, $(7,5)$ | R₀ at $(8,0)$ |

Every A/B stream in the uncut history therefore makes
infinitely many partners as in the closed proof. The X
stream at one guide advances to the next guide as Y.
Its extra first advance input is its own completed
arriving parent, then each advance uses the preceding
signal of that same stream. The selected ancestry grows
by one product meeting per pulse, and each selected
product supplies both of the indicated uses.

## Freezing the roster and comparing rival producers

With $a=b=t$, read a primary signal as made when its
value is forced to $1-t$. A claim and its finish
$(c,u,d),(d,a,r)$ project to $c,u\to r$ on made signals.
If both inputs are $1-t$, the first knot forces $d=t$
and the finish forces $r=1-t$. Otherwise choose
$d=1-t$, allowing either output. Each d is private.
Incomplete claims place no condition on the old names.
Thus the exact made set is the least Horn closure
of the seed facts under the recorded producer
conditions. The seeds and optional E are forced by
their own knots. Omitting either private write
removes that condition. New facts below are constraints
on the old names after the omission. These comparisons
do not choose offers in a damaged pattern.

For the comparison with rivals use the full intact
label set and all its permitted producer options,
then omit the designated producer condition. Helper
options refer to the eligible old producer types.
A fact added on an existing name retains the old
role of that name. In particular the extra fact on
selected X can satisfy its existing H use. For
auxiliary targets such as off-guide Q, include all
helpers that any original choice of producer
could supply. Even forgetting the extra helper
conditions on advances gives a subset of $F$ and
the old no-recovery result for a cut A/B birth.

For clarity, if a selected product's birth is cut,
it cannot be recovered on that A/B stream at
larger i. Away from pulses it would need its
missing predecessor. At a higher pulse its
opposite-kind partner is originally new there.
A derivation via that partner would require
the missing arriving block again. This rules
out finite proofs with all rivals, even if
some original V pulses are added as facts.
In particular the next selected Y still fails.
On the other hand, the allowed H helpers in the
table are unique within $F$. An R of the same
label can only have its guide birth or its
own earlier advance as producer, by the
invariant above. The guide Q has its single
producer, and a V first block can only use
its return at $j=0$. Its first advance uses
the H of that actual meeting in every reading.
These facts give the absence conclusions below
with all admissible rival producers.

## Cuts and repairs

**Cut the selected producer of X.** Y, the old pulse at i,
P and $H_i$ remain. The missing X disables the guide Q
and the first H advance. All later pulses disappear.
The whole selected A/B stream is missing, with no
alternative source for the next selected arrival.

| Fact added on the old roster | What the repair buys |
| --- | --- |
| X | All original made readings, by replacing the cut condition's use with its output fact |
| Guide Q | The whole R stream, including $R_{2i}$. The first H advance still needs X |
| Terminal $H_{2i}$ alone | That H block. Terminal R still lacks the Q supply |
| Terminal $R_{2i}$ alone | That R block. A terminal R is ineligible for any H advance |
| Both terminal facts | The full next V stream. The following pulse still lacks the selected A/B supply |
| $V_{2i,0}$ alone | Just that V first block. Its first advance still needs the missing $H_{2i}$ |

With the two terminals made, the next V first block and
its first advance follow, and each later V advance
uses two now-available consecutive V blocks. The
next guide still lacks its arriving Y because this
repair never restores the selected A/B stream
rooted at X. This prevents the following pulse and
its two supplies. With Q alone, the R repair reaches
all interior R blocks as well. None can supply
$H_{i+1}$, which needs X at $i$. Therefore the
H stream still ends at $H_i$.

**Cut X's actual use in $H_i,X\to H_{i+1}$.** X and
its entire non-H continuation survive, as do Q and
the whole R stream. The old H stream ends at $H_i$,
so the next pulse fails even with terminal R. Facts
on X, Q, or terminal R leave this loss in place.
Fixing $V_{2i,0}$ alone still leaves its first advance
without the H helper. The fact $H_{i+1}$ restores the whole original
reading, by replacing the removed implication's
output. Fixing only terminal $H_{2i}$ supplies
the full next V stream. Here the next Y has
arrived from the surviving X, so all later
returns and H blocks from $2i$ onward recover.
For $i>1$ the skipped H blocks at
$i<h<2i$ still lack their first missing H
advance. No original non-H producer uses these
interior H blocks: H supplies V only at a return
and serves as an initial helper only at the seed.
Thus this repair restores all primary readings
except those skipped H blocks. For $i=1$ the
first and terminal missing H block coincide.

**Cut the guide use $X,P\to Q$.** X and $H_{i+1}$
remain. The R chain disappears. If $i>1$, H
also needs the first interior R to pass
$H_{i+1}$. Repairing Q restores both supplies
and all original readings. Repairing only the
terminal R leaves the loss of terminal H for
$i>1$. At $i=1$ there is no interior R, so
H₂ is already made and terminal R repair
does restore the return.

**Cut an interior R, then repair the terminal.**
At $i=2$ cut either private write of the
advance from $R_1(2,14)$ to $R_1(3,7)$.
X, Q, and $H_3$ remain. The only H advance
into $H_4$ needs $R_1(3,7)$. Even after
fixing terminal $R_1(4,0)$, $H_4$ and
$V_{4,0}$ stay absent. The control that keeps
the old always-made H helper E and the
same other helper choices makes $V_{4,0}$
after the same R cut and terminal fact.
In the five-seed variant the corresponding
control uses $H_0$ for all positive-h H
advances and retains the cyclic first advance.
For another control, cut the last R advance
into $R_1(4,0)$ instead. Then $R_1(3,7)$
and $H_4$ are already made, and terminal R
repair suffices for the return.

**Cut an unselected A/B birth.** For example, cut
the B first block at $(2,8)$. It and its
canonical A/B descendants are lost. All
selected pulses survive. Their producers
and the extra non-H helpers use the
selected ancestry, the old H supplies,
the guides, and the local P, Q and R,
with the same-stream continuations shown
above. They never need this unselected
branch. Every other A/B stream with a
surviving canonical parent still has its
first block and all continuations.
An auxiliary off-guide Q reading can
depend on which producer was recorded.

The arithmetic and repair results concern the
supplied counts and fixed rules. They hold
for all selected intervals in both bootstrap
versions and give a stronger comparison than
a loss caused by suppressing an arbitrary
first producer. The six-knot version still
uses E for every initial seed advance. Cutting
its seed knot releases those five advances
together in the anchor-equal reading. The
remaining seeds cannot meet, so even allowing
rivals leaves only those five signals made.
The five-seed cycle gives the variant without
a separately seeded E.
