# Eight is the maximum width of a minimal missing word

This proves the [registered width comparison](../width_design.md) for
the intact single-fresh assemblies. For any finite choice of observed
signal names, a word is missing if it does not extend to an assignment
of the entire written medium. It is minimally missing if forgetting any
one of its letters gives an extendible word.

## Signal projection

Fix $a=t$, $b=1-t$, and call a signal true when its value differs from
$t$. A seed triple on $(a,b)$ is satisfied for either value of its
signal. In an advance $(a,b,e),(c,e,d),(d,a,r)$, set $e=t$ and
$d=1-t$. These choices work for any input $c$ and output $r$. In a
meeting $(c,f,d),(d,a,r)$, if both inputs are true, the first knot
forces $d=t$ and the second forces the output true. If at least one
input equals $t$, setting $d=1-t$ satisfies both knots for either output.
Thus the exact projected rules at these fixed anchors are the binary
implications from the meetings actually written. The private names
are specific to each occurrence, so these local extensions combine
in the endless assembly.

Every meeting implication also holds when $a=b=t$. Any signal
assignment admitted with equal anchors satisfies all the binary
implications and therefore extends with $a=t,b=1-t$, by the preceding
completions. Consequently the full signal projection is the union
of the two unequal-anchor readings. For a given choice of $t$, take
the least set of true signals closed under the binary implications
and containing the observed true letters. The word extends exactly
when this closure contains no observed false letter. Necessity comes
from the implications and sufficiency comes from making just this
closure true and completing the private names.

These statements also allow the particular cuts used below.
Omitting the first meeting knot frees $d$ to be $1-t$. Omitting
the last permits either output once the input knot is satisfied.
Each omission erases the meeting implication. Advance and seed
omissions leave the unequal-anchor signal projection of their
individual occurrences unrestricted.

## Bound for every intact fair history

Each written binary rule uses signal names at one common pair of counts.
No unequal-anchor rule carries truth between different counts.
The [closed return arithmetic](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md)
describes which targets can be reached. Every fair history completes
these targets, since each has a finite derivation and an occurrence
with ready inputs can wait only until the target is claimed, then
fairly completed. The producer choices at fixed counts have the
following possibilities.

- At $j=0$, H and a returning R can produce V. The H and R inputs
  have no binary producers at those counts. H is seeded or advanced,
  and R is made by a meeting only at a guide with $j>0$.
- At $j>0$ away from a guide with a pulse, any V is advanced. There can
  be one written product meeting and one binary producer of Q.
  The reverse product meeting into the arriving A/B block needs
  the partner which in turn needs that arriving block completed.
  The arriving block thus precedes the partner and the reverse
  meeting is absent from the record. P at such an index
  is advanced, and an off-guide Q can have either a meeting or an
  advance as its producer. An R first block requires its guide.
- At a guide with a pulse, put Y for the arriving A/B block and X
  for the new partner tested by that guide. V, Y, and G have no
  binary producers, since V and G arrive by advances or seeds
  and the reverse into Y needs the new partner X. Each of
  X, P, Q, and R has no made predecessor of its own kind at
  this index. P begins at the only G block on its fixed $i$, and
  Q needs P at that $j$ or greater. An R from another guide of
  the same kind has a different value of $j+g_e i$, which its
  advances preserve. The guide's actual binary rules are therefore
  \[
    V,Y\to X,\qquad G,V\to P,\qquad
    X,P\to Q,\qquad Q,G\to R.
  \]
  A fixed $i$ has at most one kind of reached guide by the
  two guide residues. At a guide without a pulse there is
  no P, Q, or R producer.

Every signal reached from a set of true observations can therefore
be reached from at most three of those observations. For $j=0$ a
binary conclusion needs at most H and R. Away from the guide the
only two-step dependence can run from the product into Q, with
support $V,Y,P$. If Q's producer is an advance its only possible
truth source at these fixed anchors is an observation of Q itself.

At the guide, X and P each require at most two observations.
For Q, using both their producers takes only $V,Y,G$, since
they share V. Using one producer and one observed input takes at
most three observations. For R, observed Q suffices with G.
Otherwise derive Q through X and P. If X is observed, R follows
from $G,X,P$ when P is also observed, or $G,X,V$ when P comes
from its producer. If X is derived through V and Y, R follows
from $G,V,Y$. These three observations imply P through the
intact $G,V\to P$, even if an original derivation used P as
an observation. This last reduction is why the bound has been
proved for the intact assembly.

If a word fails for $a=t$, one observed false letter is forced by
at most three of its true letters. These at most four letters
already fail for that choice of $a$. If the whole word is missing,
take the union of such sets for $t=0$ and $t=1$. This gives a
missing subword with at most eight letters, since neither
unequal-anchor reading admits it. A minimally missing word has
at most eight letters. Equivalently, any proper signal relation
on more than eight observed names has a constrained proper
projection.

## Realization at the first two selected returns

At the selected counts $(1,5)$ and $(2,14)$ take the four recorded
signal names V, Y, G, and Q at each, in that order. These names
are all distinct and present in every fair history. At each
index, the guide rules above have precisely one effect on these
four names at fixed unequal anchors. True V, Y, and G force
true Q. None of the three inputs has a binary producer. If any
input is false, the least binary closure with just the observed
true names leaves at least one of X or P false. It lets Q take
either observed value, through the extension rule above.
R is outside the measured set and gives no new implication
between the observed names.

In truth bits the only missing local word is `1110`. In physical
letters this is `1110` when $a=0$, and `0001` when $a=1$.
The binary implications at the two observed indices are
independent. Thus one anchor choice fails only if one of the two
observed quadruples is `1110`, and the other choice fails only if
one is `0001`. The full eight-name reading contains exactly
254 words, excluding `0001 1110` and `1110 0001`. The exclusions
are complements. When one letter is forgotten, any assignment of
the other seven has two completions differing only in that letter,
so at least one is allowed. Every proper projection is free.
The relation is proper and nonempty, and these are K1–K3.

For the finite-change source condition, take the same full
assignment for all eight names: $a=b=0$, every signal and every
advance e equal to 1, every private d equal to 0. This satisfies
each original seed, advance and meeting knot. Either a or b
can be flipped alone. For any one observed signal, flip it and a
together. The first advance knots and the seed knots then have
unequal anchors. Every last knot has $d=0,a=1$. The advance
middle knots have $e=1,d=0$. In any meeting's first knot its
distinct inputs cannot both be the one changed signal. With
$d=0$ and at least one input still 1 every such knot holds.
This gives one common solution from which each measured name
can change by a finite modification of the endless assignment.

## Cuts with the old names held fixed

| Omission | Exact eight-name reading |
| --- | --- |
| One private knot of the X, P, or Q meeting at either measured guide | All 256 words |
| An unrelated meeting, such as the selected product at $(4,20)$ | Same 254 words |
| A private knot of the advance from B at $(1,5)$ to B at $(2,14)$ | Same 254 words |

The first cut removes one of the three required implications for
the local four-name exclusion. The other guide is then the only
possible obstruction for an unequal-anchor choice, and its
two forbidden words for the two choices differ. At least one
choice admits every full word. An unrelated meeting at a
different pair of counts cannot affect either local implication.
Even cutting the local producer of R leaves the same 254 words
because its output is unobserved and makes no further binary
conclusion at those counts. The original advance between the
two measured counts is the forced A/B continuation in every
fair history. Its unequal-anchor signal projection is already
free, so omitting it leaves the exact eight-name relation
unchanged. These cuts freeze the original written names and
the remaining producers. With equal anchors, cutting that
advance loses B and the guide test at $(2,14)$. The pulse
at $i=2$ remains, and the return to $i=4$ is lost.
