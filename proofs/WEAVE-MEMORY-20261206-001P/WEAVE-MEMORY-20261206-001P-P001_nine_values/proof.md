# Nine labels grow the six-regular weave one ternary knot at a time

**Theorem.** There is a time-independent rule on finite rosters of ternary
not-all-equal knots with nine immutable labels per distinction. From one
specified labelled knot it enables exactly one birth at a time, up to the
name of a fresh distinction. Every maximal order with weak fairness grows
the endless simply connected six-regular weave. Every birth uses a physical
pair in exactly one previous knot and a third distinction, fresh or
already present. All finite rosters read faithfully, and the whole limiting
roster also has exactly its written ternary knots under the faithful
reading. A radius of eight co-knotted steps from a paying endpoint suffices.

**Uniform-seed strengthening.** With paying pairs as action sites, the
same nine physical labels also suffice when all three initial labels are
$(0,0)$ and remain so forever. Three first choices and two second choices
give six isomorphic histories. After these two births there is one enabled
paying pair at every prefix. A radius of ten co-knotted steps suffices.
This strengthening arose after the prospective labelled-seed design.

The November result supplies a fixed finite table recognizing the last
square of a spiral of completed squares, together with its next direction.
The table reads a square's label and its oriented radius-two neighborhood
among present squares joined across a whole side. Its 77 head views never
occur at a different square of the same prefix. The proof's Lemma S gives
a finite way to specify the table from the historical prefixes. The new
rule must implement each square by actual ternary births and must also
work between the two births. [November theorem, G2′ and Lemma S](../../GROW-FACE-20261110-001A/GROW-FACE-20261110-001A-P001_accretion_needs_a_named_face/proof.md)

## What is supplied

The nine labels form $({\mathbb Z}/3)^2$. Write $u=(1,0)$, $v=(0,1)$
and $w=u+v$. In the construction every oriented co-knotted pair has one
of the six distinct residue differences $\pm u,\pm v,\pm w$. Thus the
labels of two *physically adjacent* names identify their step. For an
integer displacement along an observed finite path, add its unit steps
over the integers. A repeated residue alone never identifies two physical
names. The labels guide births and impose no condition on the binary
not-all-equal assignments.

For specifying the rule and verifying its result, a square with first
corner $a$ has other corners $b=a+u$, $c=a+w$ and $d=a+v$. Its two
written knot types are $abc$ and $adc$. In each type the oriented pair
$a,c$ has difference $w$. Call a square complete only when both physical
knots share that physical pair and have the prescribed opposite corners.
Two complete squares are neighbors only when they actually share the same
two names on an axial side. The label of the first corner serves as the
square's value in the November table. Squares and the last square are
readings of the current written knots. The rule stores neither as an
extra object.

Use the single unordered NAE knot on names with labels $0,u,w$. Every
permutation assigning these labels to three abstract seed names gives an
isomorphic labelled seed. Starting with $0,v,w$ also works, since the
first birth in both cases completes the very same first square. The
oriented residue frame, the fixed split along $w$, the November table and
the indicated initial phase are supplied by the law. A bare seed has all
six permutations of its names as symmetries. No deterministic assignment
of three distinct labels to it commutes with all six permutations.

## The rule on paying pairs

1. If the paying pair is a diagonal occurring in exactly one half-knot,
   attach the other half on that diagonal. Inspect the two axial sides
   from the diagonal endpoints to its prescribed third corner. If an old
   corner appears there, reuse its physical name. Otherwise introduce
   one fresh name with its prescribed residue. Thus the seed starts
   without a counter or a special seed test.
2. At an axial paying pair, look for a complete square $H$ whose
   completed-square view passes the November head test. Let $Q$ be its
   indicated next square. The launch requires that neither half of $Q$
   is written. Read its axial sides already present. If there is just
   one, choose its half. If two old sides belong to the same half, choose
   that half. If they belong to different halves, choose the half on
   the side of direction $\pm u$. Pay on an old $\pm u$ side of that
   chosen half if available, otherwise on its old $\pm v$ side. Only
   this physical paying pair enables the action. Write the chosen half,
   reusing its third corner when present along an old side and introducing
   a fresh name with the prescribed label otherwise.

To compute a fresh label, add the appropriate residue difference to the
label of an observed corner. The diagonal orientation and the two half
types determine that difference uniquely. An old third is selected by
the observed incidence at its prescribed offset. All these operations
commute with arbitrary renaming of physical distinctions. One way to
define the rule also on malformed views is to reject contradictory
displacements, ambiguous physical matches or more than one applicable
offer at the rooted pair. For a rule rooted at a single distinction,
orient the payer so its difference is one of $u,v,w$ and enable only
its first endpoint. It scans the incident paying pairs and acts when
there is just one qualifying offer. The induction below excludes all
ambiguities on every reachable view. Thus it also gives one enabled
root in the single-distinction version.

## Which births occur

In the integer representation used for the proof, the completed square
prefix is either a rectangle or a rectangle together with an initial
segment of one new strip filling one outside side from an endpoint.
This follows directly from the historical spiral. Starting with one
square, the next strip starts at the last corner of the rectangle, covers
the entire adjacent outside side one square at a time, and ends at the
corner where the next strip starts. Starting after the seed, the numbers
of new squares in the complete strips are $1,2,2,3,3,4,4,\ldots$.
Consequently an unfilled next square $Q$ meets the
completed union in exactly its side on the old rectangle and, after the
first square of a strip, the touching side of its immediate predecessor
in the strip. These sides are adjacent. **Every old corner of $Q$ lies
on one of these sides.** No identification with a remote old name is
needed. In the two-side case the old square on the rectangle side of
the strip's predecessor is a neighbor of both that predecessor and
the old square beside $Q$. Both old squares beside $Q$ therefore
occur in the head's radius-two completed-square view.

With just one old side, the chosen half attaches on that side plus one
fresh corner. Its mate attaches on the diagonal plus another fresh
corner. With two old sides meeting at $b$ or $d$, the chosen half uses
both old sides and all three of their old names. Its mate uses the new
diagonal and a fresh corner. With two old sides meeting at $a$ or $c$,
the first half uses one old side and a fresh corner. Its mate uses the
diagonal and the other old side, with all three corners already present.
Thus every half meets the old union in either one whole side or a path
of two whole sides. Both are on the old selvage. This also proves that
testing for an old third by following the indicated old side reaches
every old third that must be reused. In a two-old-side closure the
previously absent third pair is created with the knot.

In a completed prefix there is no unpaired diagonal. The historical
theorem selects exactly one head and one next $Q$. The previous paragraph
provides a unique launch, including its payer. After this launch $Q$
is the only partial square, and its diagonal is the only unpaired one.
The completed-square roster is unchanged, so the sole possible launch
still refers to $Q$ and is now disabled by its written half. Exactly the
diagonal completion can occur next. The same diagonal rule completes
the initial single knot. Induction proves uniqueness at *every ternary
birth*, and completion of each successive square. With a scheduler that
may wait, the unique action stays enabled until it is taken. No maximal
weakly fair order can stall. The spiral visits every square once, so its
union is the stated weave, with each distinction in a single cycle of
six knots.

## A bound on the physical view

An axial launch can search for the first corner of $H$ within two
co-knotted steps of either paying endpoint. The paying side is on $H$
or shares a corner with $H$ when $Q$ has two old sides. That common corner
is reached in at most one step from the payer, and the first corner of a
completed square is joined to each of its other three corners. First
corners of neighboring completed squares are one physical step apart.
Thus the first corners of all squares in the historical radius-two view
are within four physical steps of the payer. One further step covers
all four corners of each such square. Checking its actual triangles and
shared side, or checking the incident triangles on a proposed paying
side, uses their local incident rows. The old corner on the other side
of $Q$, if present, is one axial incidence from the shared corner. The
partial target and a missing mate are likewise detected at the target,
even when the target's first corner is itself still absent. These
inspections fit inside eight co-knotted steps, including the rows needed
to confirm multiplicities. Equivalently, taking 17 alternating
name–written-knot incidences from an endpoint is a conservative bound.
The records of the search and the lifted offsets are transient
computations on the current view. There is no stored head, global
coordinate lookup, changing label or observation of birth order.

## Why every stage reads faithfully

Gluing one ternary knot along the one-side or two-side boundary path above
keeps the prefix a disc. It is a subcomplex of the uniformly split
integer squares used to verify the output. Every interior distinction
therefore holds its full six-knot cycle. In a two-side birth the middle
distinction closes at six. A written pair is shared at most twice.
These are also the even-patch hypotheses of the earlier faithfulness
corollary. [Even patches and faithfulness](../../../research/EVEN-BOUND-20261129-001/decision.md)

There is also a direct binary proof valid on the infinite union. Color
a name by the sum of its two residues modulo three. Every written knot
has all three colors. Any three names pairwise co-knotted in the full
weave are one elementary half: among the six offsets at a name two
neighbors are adjacent just when consecutive in the order
$u,w,v,-u,-w,-v$. If all three pairs occur in a finite prefix, the half
itself is present. Otherwise its three sides would enclose an omitted
elementary half in the disc. Thus every unwritten triple contains a
nonadjacent pair.

* Assigning a binary value to each entire color class, with both values
  used, realizes every mixed word on any three distinct colors. It gives
  exactly the six allowed words on a written knot.
* On a triple using just two colors, make the repeated color free at
  each of its names, fix the singleton's color to its requested bit, and
  fix the unused color to the opposite bit. With one color, make it free
  and fix the other two oppositely. Every word on such a triple extends.
  The same choices give full singleton and pair projections.
* On an unwritten triple of three colors, take two nonadjacent members.
  Assign their color classes 1 apart from those two members, assigned
  0. Assign the third class 0. Each written knot contains a 0 from the
  third class and cannot contain both of the two exceptions, so it also
  contains a 1. This realizes 000 on the selected triple. Complementing
  realizes 111.

The canonical relation check on $(a\lor b\lor c)\land
(\neg a\lor\neg b\lor\neg c)$ gives the six mixed words: it is nonempty,
constrained as a whole, and every projection forgetting one name is full.
Hence every written projection is exactly ternary NAE, every unwritten
triple has all eight words, and every pair and singleton is free. At an
all-old closure its previously unwritten triple changes from eight words
to six, as a held-third birth permits. The upper bound concerns the fixed
labelled law and these permitted births. It leaves the least number of
labels and the outcome for guards of radius two on bare names open.

## A uniform seed in the paying-pair model

Start with one written knot on three names, all carrying the physical
label $0=(0,0)$. Keep their labels unchanged throughout. Both special
offers below inspect only knots sharing an actual pair with this
monochrome knot.

1. While none of its pairs has a second knot, each of its three pairs
   offers a fresh name $D$ with label $(0,1)$.
2. Once just the pair $P$ has acquired such a knot, let $B$ be the seed
   name outside $P$. Each pair consisting of $B$ and one member of $P$
   offers a fresh name $F$ with label $(2,1)$. Call the chosen pair $J$.
   The presence of the two differently labelled outside names ends these
   special offers.

The name in $P\cap J$ is $C$, the name in $P\setminus J$ is $A$, and
$B$ is the name in $J\setminus P$. When reading a seed name in a local
view, give these roles the **effective** labels $A=0$, $B=u$, $C=w$.
These are computed from the current roster at each use. Every other
name uses its own physical label, with no change to a stored value.

Under this reading the first three knots are exactly $ABC$, $ACD$ and
$BCF$ at $A=(0,0), B=(1,0), C=(1,1), D=(0,1), F=(2,1)$. The first
two complete the origin square. The archived singleton direction is
east, and $BCF$ is exactly the old-side half of that east square. The
next ordinary completion on $BF$ therefore introduces $(2,0)$.
Each of the six initial choices is carried to any other by a permutation
of the three seed names; no seed name or pair had an outside priority.
Afterwards use the preceding theorem with the effective labels.

The seed can be recognized at arbitrary later stages. Two distinct
nonspecial names genuinely labelled $0$ have equal residues and
therefore never occur together in a written knot of the ordinary weave.
Thus an all-zero knot must have at least two seed names. For the three
physical seed pairs $AC,BC,AB$, the only possible third name outside the
seed has label $(0,1),(2,1),(0,2)$ respectively. The last case is the
half immediately below $AB$ with third at $(0,-1)$. All three labels
are distinct and nonzero. So the seed remains the unique monochrome
zero knot, and the outside names on $AC$ and $BC$ continue to recover
$P$ and $J$ without consulting any birth record.

For a formal induction, treat a name in a monochrome knot as having
undefined effective label until both of its differently tagged outside
knots are present. Disable ordinary offers through any purported half
with undefined labels. Initially and after the first birth every
existing knot contains seed names, so no ordinary move is then
enabled. After the second birth apply the ordinary theorem for one
step under the effective reading. The preceding incidence argument on
that extended weave proves recognition and the same effective labels
for the next prefix. This proves both the recognition invariant and
the unique ordinary continuation. Weak fairness permits any of the
three first pairs and either second pair. Once either choice is made
its alternatives at that phase are no longer enabled. Every permitted
choice has the same limit up to physical renaming.

Recognizing whether a particular raw-zero name lies in the monochrome
knot takes its incident triples. Reading the other knots sharing a
pair with that knot costs at most two co-knotted steps from that name.
Adding two to the radius-eight bound thus covers every seed-label
lookup, including ones near the outside of the ordinary view. The
previous proof of faithfulness applies to this same written roster.
An elementary NAE check concerns the ordinary binary names and does
not use their physical control labels.

The action site for the uniform bootstrap is an unordered physical
paying pair. Each eligible rooted pair specifies exactly one birth.
If instead a single seed name must deterministically select a pair
containing itself, the permutation fixing that name exchanges the two
possible first payers. That narrower syntax needs a separate first-move
convention. The original fixed labelled seed above already gives a
single enabled name under that syntax.

## Finite checks

The labelled replay checked the complete menu on 98 successive prefixes
through three rings and repeated each check under a physical renaming. It
reached 98 knots on 64 distinctions, with 36 already in a full six-knot
cycle. The prefixes exercised all four directions and both kinds of
two-side attachment. Direct binary enumeration checked 991 ternary
projections on the 12 prefixes with at most 12 distinctions.
[Labelled replay](../../../research/WEAVE-MEMORY-20261206-001/nine_labels/replay.py) · [Results](../../../research/WEAVE-MEMORY-20261206-001/nine_labels/checks.json)

The separate uniform-seed replay checked all six initial choices through
two rings. It found one ordinary action on each of 288 checked ordinary
prefixes. All six physical traces agreed after seed renaming. Each trace
reused the correct seed roles when three unrelated names also acquired
the stored zero label. The third outside name at a seed pair appeared
with the predicted label at 15 written knots. The replays use the full
roster to enumerate offers. The bounds of eight and ten on what each
individual offer needs follow from the locality proof above.
[Uniform-seed replay](../../../research/WEAVE-MEMORY-20261206-001/nine_labels/bootstrap.py) · [Results](../../../research/WEAVE-MEMORY-20261206-001/nine_labels/bootstrap_checks.json)
