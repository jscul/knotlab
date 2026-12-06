# All active ten-step views have finite representatives

**Finite bound.** Every active ten-step view of an unordered paying pair on
the uniform-start nine-label reference occurs by completion of ring 40.
The statement includes the chosen third when it is old, and whether a fresh
third is required. The reference has 6,561 squares through that ring.
The first ternary half of the origin is already present at the start.
Include the three initial payers and the two second-stage payers, followed
by the one payer at each later reference stage. Considering the actions
immediately before every subsequent half through completion of ring 40
suffices. [Physical reference and its uniform start](../../WEAVE-MEMORY-20261206-001/nine_labels/proof.md)

## What is read

From either endpoint of a physical pair held in one written knot, keep
all names within ten co-knotted steps. Retain exactly the written ternary
knots with all three names in this union. Forget the nine control values
and all integer coordinates. A rooted isomorphism may exchange the paying
endpoints. For an old third, preserve its image under the isomorphism;
if the rooted roster has a symmetry, all its images must be accounted
for. [Previous definition and exact canonicalization](../../READ-PAIRS-20261206-001A/rooted.py)

## Local dependence of a reference action

Use integer addresses only in the proof of coverage. Let $q=(x,y)$ be
the lower-left corner of the *target* square into which a half is about
to be written. Its two halves have common diagonal of displacement
$(1,1)$. Before the first half, the written roster consists of both
halves of exactly the squares earlier than $q$. Before the second,
it additionally contains the chosen first half of $q$. The original
physical proof shows that the earlier square sharing each old side
is one of the four neighbors of $q$. These earlier sides determine
the first half and its payer. If two sides are available, the first
half is the one containing both when possible; otherwise it is the
one on the horizontal old side. The horizontal old side is the
launch payer when available. The second-half payer is the shared
diagonal. Old corners can be identified from these actual old sides.
Thus this part of an ordinary active action is determined locally by
the previous-square indicators and the half to be added.

Every step in a written knot changes each integer component by at most
one. Both paying endpoints are corners of $q$. Every name on a walk
of length at most ten from either endpoint lies in
$q+[-10,11]^2$. In particular any knot supplying a step from a name at
distance at most nine has all three names in this range: its third
name itself is at most ten steps away. Each written knot lies in a
square whose lower-left address differs from any one of its names by
at most one in each component. Consequently knowing all written halves
of squares in

$$W(q)=q+\{-12,-11,\ldots,12\}^2$$

determines all names and written knots of the actual induced ten-step
view. A path leaving this range cannot reach any further candidate
within the allowed number of steps. All relevant old-third identities
are in the view itself; a held third is already attached along an old
side to a paying endpoint. The proof uses the actual co-knotted steps
when extracting the view, not every name and pair in the address window.

## Translating all later occurrences

Order each completed square first by its ring $m=\max(|x|,|y|)$,
then by its side, then by its position on that side. In order, the
right side is $x=m,\ y>-m$ and runs in increasing $y$; the upper side
runs in decreasing $x$; the left in decreasing $y$; the lower in
increasing $x$. Take the first applicable side at a shared corner.
This is the archived arrival order with its last and first sides treated
separately. A square $p$ is present before $q$ exactly when $p$ precedes
$q$ in this order. [Archived order](../../../proofs/GROW-FACE-20261110-001A/GROW-FACE-20261110-001A-P001_accretion_needs_a_named_face/proof.md)

For any target on ring $m>40$, translate $q$ and every address in
$W(q)$ by one of the following two translations.

* If the magnitudes of its components differ by at least 25, send $q$
  to the midpoint on the same signed side of ring 40. Throughout the
  original window the dominant magnitude is at least $m-12$ and the
  other at most $m-13$. At the representative these bounds are 28 and
  12. All addresses lie on the same signed side in each window. Ring
  number and the along-side component each change by a constant, so
  the entire arrival order is preserved.
* Otherwise both magnitudes of $q$ are at least $m-24$. Subtract
  $m-40$ from both magnitudes of $q$, preserving their signs, and
  translate the whole window by the resulting vector. Every address
  in the translated window has both magnitudes at least
  $40-24-12=4$. The signs do not change and each magnitude decreases
  by $m-40$. Every side and every side tie therefore persist, including
  the sharp distinction between $x=m,y=-m$ and the first site of the
  right side. Ring differences and comparisons along each side are
  preserved.

In either case the translated target lies on ring 40. The indicators of
all earlier squares in the two windows coincide by translation. This
also identifies the first half of the target, both possibilities for
the current phase, the paying pair, and the third. Hence it provides
an actual physical isomorphism of the two rooted views with the same
action. Absolute residue labels need not survive this translation:
they were erased, and the earlier proof already determines the
physical reference action at each such target. Both seed menus are
included explicitly. All six uniform bootstrap histories are related
by physical renaming, so one representative with the complete initial
menus covers all six.

## The exact dictionary and its physical anchors

The finite calculation gives **461 rooted views**, each with one allowed
third image. The first 578 written stages supply 422 of them. The 39 added
views comprise 19 fresh and 20 old actions. No old view acquires another
action. The [dictionary](active_language.json.gz) maps each complete
canonical byte string to its allowed image. The [enumeration](enumerate_active.py)
and its [receipt](summary.json) cover 13,124 positive physical payer
occurrences at 6,561 square targets, including the full bootstrap menus.
The [window check](coverage.json) compares all 625 earlier-square
indicators at every target on rings 41 and 80 with the corresponding
ring-40 representative.

The [historical check](anchor.json) compares each of the 578 archived
physical stages to its predicted payer, old third or fresh label, phase and
canonical action. Each added class has a [first physical donor](donors.json.gz)
at a stage from 592 through 860, inclusive. Every donor contains the payer,
third, actual write and induced view; the same file includes the entire
chronological tape needed to rebuild each prefix. A second check evaluated
the original uniform-seed label-reading rule at each of those 39 active
sites and obtained the same payer, phase, physical write and fresh label.
[Donor replay](donors.py) · [Uniform-seed rule check](check_anchor.py) ·
[Result](donor_anchor.json)

## Fair continuation

The reference path is weakly fair for the law admitting all these
positive views and their transported historical actions (and also for
a larger action menu if it permits each reference action and requires
a singly held payer). In the limiting full weave every co-knotted
pair occurs in exactly two knots. Both appear at finite stages, since
the square spiral visits every square. Each particular physical pair
therefore has only a finite interval in which it is singly held and
could pay. Any still-unused alternative at that pair eventually
becomes disabled. Extra offers cannot stay continuously enabled
forever. If fairness is stated per physical name, each old name
likewise completes its entire six-knot cycle at a finite stage.

In particular, when a reached whole unlabelled roster is isomorphic
to a reference prefix, carry that isomorphism through the subsequent
reference births, matching a newly allocated name at each fresh birth.
Every required view, old-third match and test based on the current
roster is transported. This yields an actual infinite fair continuation
from the common state; any finite preceding wait cannot change weak
fairness. If two whole rosters are merely isomorphic to one another,
one can transfer a fair infinite continuation once such a continuation
of either is known. Their isomorphism alone supplies no such existence,
and equality of one rooted local view supplies no whole-roster match.
