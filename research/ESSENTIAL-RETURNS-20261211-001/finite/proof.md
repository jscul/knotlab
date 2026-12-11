# What the five seed knots can supply

The [finite-start test](../finite_design.md) uses test 2 of the
[instrument](../instrument.md). The [amendment](../finite_amendment.md)
extends the links while keeping the seeds, advance counts and ordered
meetings fixed. A completed addition writes one whole family of physical
not-all-equal knots. An intact primary block is *made* when its three
distinctions are forced mixed in every allowed state. The question is
whether one can supply the families from the five actual seed knots, with
the same made blocks as the already supplied medium and with the same
readings after interventions on the recorded physical knots.

The original templates and the signed exactness test are given in the
closed [meeting study](../../MEET-STREAMS-20261210-001/proof.md). The
[three-level study](../../LADDER-20261210-001/finding.md) gives the reading
of a made first block. The [return proof](../supply/proof.md) identifies
the relevant products and the fixed-medium readings after a cut.

## The original families fail even with fresh targets

Write `L(U,W)` for the three knots that use `U` in one place and `W` in the
other two. If `W` is mixed with majority `b` and odd place `k`, the link
requires exactly `U[k]=1−b`. If `W` is constant `b`, the link requires `U`
constant `1−b`.

Use `V(1,5)=011` and `A(1,5)=100` for the first product. The original first
input link forces the shared first distinction `p` to 0: `p=1` forces
`q=r=0` via the links at places 1 and 2, which violates the link at place 0.
The other input forces `p=1` by complementing the argument. A fresh output
cannot resolve this conflict. In the actual five-seed start these input
words can coexist. Carry `011` from the V seed along each of its first five
advances, taking every block in the links to have that same mixed word.
The independent A seed gives `100`. The only way to supply the relevant V
blocks at positive second count is by these advances since H only occurs
at second count 0. Any other conservative completed addition preserves this
witness on all names already written. So there is no conservative supply
order through the first product using the original templates.

Reuse can also eliminate an assignment on three already made blocks. The
first product admits `(V,A,B)=(011,001,100)` with `(x,y,z)=(001,001,101)`,
but its reverse rejects `(V,B,A)=(011,100,001)` by the same conflict on
`p`. An old source and a reused target with
complementary mixed words obstruct the original two-link advance. By
contrast any word on the source extends to a fresh target through those two
links. For a mixed source, repeat its word. For a constant source, take the
opposite constant on the middle block and repeat the original constant on
the target. If a mixed output is desired from a constant source, one may
use a mixed middle block and repeat its word at the output.

| Original family | Assignments with an extension |
| --- | --- |
| Advance, reused mixed source and target | 30 of 36. The six rejected pairs are complements |
| Advance, fresh target | All 8 source words |
| Meeting, reused mixed inputs and target | 168 of 216 |
| Meeting, fresh target | 62 of 64 input pairs. The rejected pairs are `011,100` and `100,011` |

Each of the 62 extendible pairs allows a mixed output. The two failures
are among the 36 pairs of mixed input words. Checking that every supplied
block separately has its six mixed words therefore cannot serve as an
old-assignment check. [Literal completion and seed replay](check.json).

## The amended families preserve the old assignments

On mixed words a link permits staying put or changing the majority at a
different odd place. For the same majority and different odd places use
two changes via the third place. To reach the complement, visit both other
odd places in succession and return in three changes. Two links cannot
reach the complement. A word may stay put for any extra links. A constant
source can first move to one of the three mixed words of opposite majority.
Choose one that is not the complement of the chosen mixed destination,
which is then reachable in two more links. A constant destination forces
all its predecessors constant, alternating letters along the links.

These facts give the full projected relations below. A notation such as
`U=v` in the table means all three letters of `U` equal `v`.

| Amended family | Output mixed | Output constant `v` |
| --- | --- | --- |
| Advance, four links | Every input word extends | Exactly when `U=v` |
| Meeting, three links into each private input and one to the output | Every input pair extends | Exactly when `I=1−v` or `J=v` |

For the meeting, use private inputs `x=(p,q,r)`, `y=(p,q′,r′)` and
private output `z=(p′,q′,r′)`. Its two private knots are
`k₁=(p′,q,r′)` and `k₂=(p′,q′,r)`. If the primary output is mixed,
choose the same mixed word for all three private blocks, taking its letter
at the primary output's odd place opposite that output's majority. The
two private knots and final link hold. Both input chains can reach that
private word. If the primary output is constant `v`, its link forces
`z=1−v` and the private knots force `q=r=v`. Choosing `p=v` makes
`x=v` and leaves `y` mixed, and choosing `p=1−v` does the reverse with
`y=1−v`. These are the only possibilities. The three input links give the
two stated exterior conditions, and the other input chain can always
reach a mixed word. Comparing all 64 advance assignments and 512 meeting
assignments with the physical knots gives precisely these tables, including
all 36 and all 216 mixed assignments respectively. [Replay](check.json).

All primary names written so far are present in actual knots. Induct from
the five seeds. Each new family uses only already made inputs, so the
projected relation forces its output mixed. For every old allowed state,
the old inputs are mixed. If the output is old, it too is mixed and the
extension keeps its exact word. If it is new, choose any of its mixed
words. The table supplies private values for the family, leaving every
old name, including previous private names, fixed. Thus each completed
addition projects to exactly its old relation. There is also no restriction
between the primary mixed words of a completed stage. Start with any such
choices for its seed blocks and extend through each written family.

The amendment adds two links to each original chain, preserving the
constant-letter parity. This is the smallest parity-preserving extension
of the one-link meeting input and two-link advance chains that reaches
every mixed word by each chain alone. An advance writes 12 knots, adds
nine private distinctions and adds three primary distinctions if its
target is new. A meeting writes 23 knots, adds 18 private distinctions
and adds three primary distinctions if its target is new. The before and
after statements are about these whole families.

## Conservation at every individual writing fails

The old primary blocks of a completed amended stage admit every joint
choice of mixed words. Every physical knot of the next family is
independently essential over the other knots of that family and this old
stage. For an advance, to violate only the knot at place `k` in a selected link,
choose a mixed target word `W` whose odd place is `k`, and a mixed source
word `U` of the same majority with a different odd place. That link fails
exactly at `k`. Repeat `U` in all blocks before the link and `W` in all
blocks after it. The two exterior words are mixed whether or not the
target is already supplied.

For a meeting, to violate a single knot of an input
chain, use the preceding witness on that chain. Repeat its target word
on the other input chain, on all three private blocks and on the primary
output. For a knot of the output link use the witness there, repeating
the link's source word everywhere else. For `k₂`, use `x=001`, `y=011`,
`z=111` and primary output `001`. This gives `p′=q′=r=1` in `k₂`, with
`k₁` mixed and all input and output links satisfied by repeating the
corresponding input words along both chains. Interchange places 1 and 2
for `k₁`. This again uses mixed words on all three primary blocks.

A fresh advance has 12 knots and 12 new names, with at least two new
names in its first knot. A reused advance adds only nine names. A
meeting has 23 knots and at most 21 new names. Thus every order has some
knot written using only names already present. Since that knot is
independently essential, the step rejects an allowed assignment on those
names. Every partial writing still preserves the projection onto the
names present before the family began because the complete family does.
This failure at individual writes leaves each physical knot's own
six-word reading intact. In particular,
conservation of old assignments, the register of actually written knots,
and its closure under implied knots are different checks. The fresh output
of an advance from a seed is already implied without explicitly writing
its own triple as a knot. Writing that implication as an independent
constraint would change a later deletion test.

## Fair supply and what gets read after deletion

The input and output addresses are `(kind,i,j)`. The supplied kind is part
of the name resolution: the two seeds at `(1,5)` stay distinct. On writing
an advance, add its fixed pair of counts and keep a nonnegative result.
On writing a meeting, require both ordered input tags at the same counts.
One meeting's private names are never used by another, including its
reverse. The intended shared distinctions of `x,y,z` are exactly `p`
between the two inputs and `q′,r′` between `y,z`. The index lookup reads
neither bit assignments nor a list of future returns. Each supplied
primary address can offer finitely many occurrences from the templates.
For example, a queue that appends newly eligible occurrences and writes
each at most once is fair without provisioning any future distinctions.
Before tagging, part-preserving renamings can exchange any of the five
disjoint seed triples. A unique assignment of their distinct roles cannot
be recovered by a rule invariant under those exchanges. The tags carry
that additional information alongside the physical knots.

Let `F` be the least primary closure from the five seeds in the fixed
medium. Every published primary block in the construction belongs to `F`
by induction. Conversely every member of `F` has a finite derivation.
Once its premises have been published, the occurrence remains eligible
until written, including when its output already exists. Fairness and
induction on the derivation give every member of `F`. Every occurrence
with all inputs in `F` is eventually written for the same reason. The
choice of order and of the fresh names changes neither this roster of
occurrences nor their primary identities. The fair union can be infinite.
Every finite stage has only finitely many distinctions and physical knots.

Freeze this intact union before a cut. For a meeting whose primary
output is constant `v`, omitting `k₂` allows `x=(v,v,1−v)`,
`y=(v,1−v,1−v)`, `z=(1−v,1−v,1−v)`. Either exterior input word can
reach its mixed private block using the three input links. Interchanging
places 1 and 2 handles omitting `k₁`. Mixed primary outputs still admit
the intact witness. Thus each full private-knot cut makes that meeting's
projected exterior relation free, identically to omitting its whole
occurrence for primary readings. If only the ban on the constant word
`1−v` of that private knot is removed, the local release applies only to
the primary constant `v`. Indeed when no intact input alternative holds,
the private constant of the opposite letter is the only way to keep both
private input blocks mixed. The unaffected polarity cannot be released by
that same omission.

To read any assembled family of templates, still including all written
names after a cut, take the primary least closure `C` from its intact
families and seeds. Its members are forced mixed by the projected
relations. To show that every other primary word may be constant, assign
to every other block the constant of its registered sign. An intact
advance has equal exterior signs. At an intact meeting the sign of the
first input is opposite the output and the second input has the output
sign. Any rule whose output is outside `C` has an input outside `C`,
so the assignment meets the exact table. Inside `C` choose arbitrary
mixed words. Independent private completions then satisfy the full
medium, also for any simultaneous set of full private-knot cuts.
Complementation gives the other constant at each block outside `C`.

When growing with reuse, the cut fixed medium and the cut grown medium
have the same primary closure on the grown roster. The argument also allows
new seed knots on formerly made primaries. Indeed the cut closure with
such seed repairs is contained in `F`. Every finite proof in that cut
closure uses only occurrences whose inputs were in `F` before the cut.
All of them were written and all used occurrences survive. Conversely,
the grown medium uses only occurrences of the fixed medium. This matches
the selected, reverse, unrelated and repaired interventions without
regrowing or using a cut to decide which physical families were supplied.
It is an equality of made readings. For a proper prefix a family required
by a particular finite derivation may still be unwritten.

Every physical knot uses one distinction of each of the three places.
For any requested mixed word on a primary triple, hold its two opposite
letters uniform in their parts and fill the third part accordingly. This
gives all six mixed words in the same way before and after every cut. A
lost triple therefore gains both constant words, changing its K1–K3
reading from a binding six-word relation to a free eight-word relation.
Each distinction occurs in finitely many physical knots. At the common
split solution with parts `0,0,1`, any distinction in part 0 or 1 can
flip alone. For a part-2 distinction, flip it and set to 1 every part-0
distinction that shares a physical knot with it. The finite edit preserves
all the knots and provides the finite-change source witness. The two
relations were also checked through `knotlab check`.

## Controls on availability

Requiring a fresh target after amending still supplies exactly `F` in
every fair order. In the derivation induction an eligible occurrence
whose target was published in the meantime has already met the goal of
that one step. It can, however, omit a meeting needed for the fixed
medium's post-cut reading. For example take the selected cut at `(4,20)`
that loses `B(4,20)`. Before the cut, give priority to the advances from
`Q₀(4,20)` through `Q₀(4,26)`. The finite delay is consistent with a fair
order. The fresh-target rule skips the other writer `B,P₀ → Q₀` at
`(4,26)`, since its target is now old. After the cut, `B(4,26)` still
follows its earlier stream and `P₀(4,26)` still follows the pulse and
guide. The fixed cut medium still makes `Q₀(4,26)` from them. The recorded
fresh-target medium loses it, since its earlier `Q₀` supply is cut and
there is no eligible carrier at an intermediate second count. The reverse
of the first product requires its B output while producing the A seed
already present at the start. The fresh-target rule therefore has no
physical reverse occurrence at that index for the deletion control.
Keeping reuse preserves both comparisons.

At `(1,0)`, V is supplied and A is absent. Publishing an unconstrained
A as a placeholder lets the amended meeting extend but leaves `B(1,0)`
free. Giving the placeholder a copy of V's mixedness makes `B(1,0)` mixed
and yields a spurious made block. Thus assignment conservativity alone
cannot replace the availability test at both distinct supplied inputs.
Similarly an old target that merely has names need not already be made.
An old constant target with both inputs mixed is rejected even by the
amended intact meeting. Availability for growth refers to intact completed
additions. The interventions are subsequent changes of constraints on a
fixed recorded roster.

## Evidence and scope

The proof is a conservative source construction and a uniform theorem
over the amended templates. The fresh-output and individual-write failures
are exact obstructions. The elementary mechanism behind the extension is
the literature's composition of binary relations: the third power of
the mixed-word link relation is the full relation, while the second misses
complements. This identifies the extra links that discharge compatibility
and leaves the supplied interpretation of addresses untouched.

The diagnostic tables enumerate private words directly. The bounded replay
supplies actual knots separately, compares the FIFO, LIFO and seeded
shuffled orders to a fixed-domain closure, then checks the allowed states
of every written primary triple by solving the physical constraints
under each specified intervention. It also checks every missing single
knot witness in the two isolated families. These are V1 checks by the
same task through separate enumeration and solving. The first run at
inclusive bounds `(2,14)` took 0.11 seconds. The run at `(8,30)` took
1.74 seconds with 26,048 KiB peak resident memory under a 256 MiB virtual
memory cap. At those larger bounds all three orders wrote 284 occurrences
on 281 primary blocks from five seeds, with 3,710 physical knots including
the seeds. [Checker](replay.py) · [Result](check.json).

The five tagged seeds, count rules, nonnegative domain, split into parts,
fixed ordered templates, fresh names and eligibility of whole families
are supplied. Order and choice of fresh names are immaterial under the
stated fairness condition. The extension is a finite-start result under
that supplied law, with no bound on eventual names. On a fixed finite
roster the number of distinct triples is finite. The replay and proof
supply no split, tags or meeting law from an untagged start and establish
no registered single-knot birth.
