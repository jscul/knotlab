# A selected product reading repairs the next one

This is comparison 3 of the [registered study](../instrument.md).
It uses the actual completed producers of the
[five-seed rule and its six-knot comparison](../../PRODUCT-HELPER-20261211-001/instrument.md).
All changes below are omissions and added tables on the frozen
written names. The comparisons leave future offers untested.

## Observations and projected conditions

Let $T$ range over $1,2,4,8,\ldots$. At each selected guide $p$,
write $V_p$ for the V signal at that guide, $Y_p$ for its arriving
A or B input, and $X_p$ for its new product. The original A seed
is $Y_1$. Write $R(p,t)$ for the R signal $t$ advances past the
guide of $p$, as in the
[preceding hidden-product reading](../../PRODUCT-HELPER-20261211-001/hidden/proof.md).
Define the list $S^X_T$ as follows.

- For $T\le4$, use $Y_1$ and all guide V signals from 1 through $T$.
- For $T\ge8$, use the prior hidden reading's $S_T$. The list
  consists of H(1), $Y_1$, $V_1,V_2,V_4$, and the first two
  available interior R signals for each $p<T$. There are none
  for $p=1$, one for $p=2$, and two for each remaining $p$.

These lists are nested. Every listed signal completes before
$X_T$. In particular the interior R signals and H(1) belong to
the preceding H supplies that must complete before V reaches
the guide of $T$. The selected products are introduced in
order of increasing $T$, since each selected arrival needs
the preceding selected product. This holds in every fair
history of either start by the
[supply and forced-producer proof](../../PRODUCT-HELPER-20261211-001/supply/proof.md).

Fix $a=s$ and call a signal true when its physical value differs
from $s$. The [projection of the physical rules](../../PRODUCT-HELPER-20261211-001/logic/proof.md)
gives one binary implication per completed producer. Give
$b$ the opposite value to $a$ and, if present, give E the
value of $a$. These choices give the fewest imposed conditions
on the signals. A word extends exactly when the least closure
of its true observations contains none of its prescribed
false observations. The other choices of b or E only add
constraints for the same fixed a. Assigning the closure and
then completing each private name gives sufficiency on the
entire frozen roster.

On $S^X_T$ and $X_T$ the exact condition for fixed a is

\[
                  A_T:\quad S^X_T\text{ all true}\ \longrightarrow\ X_T.
\]

Here is why there are no additional conditions. No G seed
is observed and no written rule can start its advance
chain without that seed. Each guide R start needs G.
Thus the first interior R requires an unobserved false
R start, and the second interior R still needs that
same start as a helper. Neither measured interior
can become true unless directly observed true. When both
interiors are true, they can propagate to the end of a
return of length at least four. H(1) requires the
unobserved H seed. V at the guide of 1 requires the
unobserved V seed to be derived by its advances. V at
the guide of 2 would need the first terminal R, with
no interior R available for that return. V at the guide
of 4 would need the second terminal R, whose advance
still lacks the R start even when its one interior is
supplied. The seed $Y_1$ is free in this unequal-anchor
sector. Thus every member of $S^X_T$ is an independent
observation in the least closure.

Each selected $X_p$ has its unique actual producer from
$Y_p,V_p$. To reach $Y_{2p}$, its first advance uses both
$X_p$ and the old $Y_p$. Further advances use successive
blocks of that continuing stream. The reverse product
meeting cannot write the arriving block in the actual
history, because its supposed new input depends on that
same arriving block. Consequently a derivation of $X_T$
from observations without supplying $X_T$ must use the
full selected ancestry. It needs $Y_1$ and every
early observed guide V. For $T\ge8$ it also needs
V at the guide of $T$. The first block of this V needs
H(T), whose only producer chain uses H(1), all earlier
guide products, and all measured interior H helpers.
Each measured interior R does occur in one of those
H advances. Hence every member of $S^X_T$ is required.

Conversely, all members of $S^X_T$ suffice. For $T\le4$
the observed V signals and $Y_1$ carry the selected
ancestry directly. For later $T$, use H(1) and the
early product inputs to start the H chain. The measured
interiors give the required H helpers. At each $p\ge4$
that precedes $T$, the two first interiors also regenerate
terminal R. That R and H(2p) give V(2p,0). H(2p) is
its first advance helper, so successive advances give
$V_{2p}$ at its guide. The selected ancestry and H
continuation therefore reach $X_T$. If $X_T$ itself
is supplied it cannot force any otherwise free member
of $S^X_T$, by the actual producers just described.
This gives the claimed exact projection.

## Restoration with the finishing name exposed

The reading on $(a,S^X_T,X_T)$ excludes exactly the two
complementary words in which all the S letters
differ from a and $X_T$ equals a. It has widths
4, 5, 6, 10, 12 and so on for $T=1,2,4,8,16,\ldots$.
It is nonempty and all proper projections are free:
the two missing words differ at every name.
The [finite-change witness](../../PRODUCT-HELPER-20261211-001/logic/proof.md#finite-changes-at-one-solution)
applies to a as well as every observed signal.

Take a later selected product $X_U$, $U>T$. Omit either
physical knot of the actual producer of $X_T$.
Its conditional implication is removed, as the
physical projection proof shows for each of the two
writes. The earlier reading now has every word.
The later reading does too: none of its observed
names can stand in for the hidden $X_T$, and the
selected arrival at the next guide, and each
successive one, needs that missing product.
No unobserved producer can substitute in the
actual frozen roster.

Add the entire original earlier table on
$(a,S^X_T,X_T)$. In a released later word
all members of $S^X_U$ are true relative to
its given a. Nesting gives all of $S^X_T$.
The added table now forces $X_T$ true.
Earlier producers remain present, so $Y_T$
is still derivable from those observations.
The first advance of $X_T$ has its required
helper, and the sufficiency proof for $S^X_U$
resumes using $X_T$ at the omitted production.
It forces $X_U$, excluding the released word.
The same argument holds for its complement and
for arbitrarily far later selected products.
All originally allowed later words still extend,
since every intact assignment already satisfies
the earlier table. The repair is exact.
This result retains a in both tables.

## The reading with both shared names hidden

Use these three original signals at $(2,8)$:

| Symbol | Signal |
| --- | --- |
| $v$ | V at $(2,8)$ |
| $c$ | The continuing A at $(2,8)$ |
| $r$ | The new off-branch B at $(2,8)$ |

They carry the actual separate implication
\[
                          D:\quad v,c\longrightarrow r.
\]
The B target has no preceding B block: its
predecessor would have negative second count.
Its meeting is forced. The reverse meeting
cannot produce the arriving A in a legal history,
since it would await this B, whose sole producer
awaits A. The actual A producer advances the
initial A with its seed helper, G₀ in the
five-seed start or E in the six-knot comparison.

Read $S^X_T,X_T,v,c,r$ for $T\ge2$. At fixed a,
the exact conditions are $A_T$ and D. To see
the separation from the previous support proof,
the first A advance has its hidden helper false.
Thus c stays false unless observed. The first
block of V at 2 still lacks the terminal R of 1.
There is no earlier observed V at 2 below v.
Thus v stays false unless observed. Even when
v is observed true, its next advance requires
the unobserved predecessor at $(2,7)$. It cannot
supply the guide V at $(2,14)$. The only new
observed conclusion at $(2,8)$ is r from v
and c. The B at $(2,8)$ and its descendants
are off the selected ancestry, by the
[canonical branch proof](../../PRODUCT-HELPER-20261211-001/supply/proof.md#cuts-and-repairs).
They cannot supply a selected Y or X. The
unobserved G seeds and the absence of the
earliest R terminals are unchanged, so the
guide V reconstruction and the H support
conditions for $A_T$ are unchanged.
These facts also rule out cross-conditions
from observing $X_T$ or r as true.

The full reading therefore excludes just

\[
 S^X_T=1-s,\qquad X_T=s,\qquad v=c=s,\qquad r=1-s
 \quad (s=0,1).
\]

In this notation $S^X_T=1-s$ means each of its
letters has that value. For a equal to $s$
the displayed word violates $A_T$, and for
a equal to $1-s$ it violates D. The two
implications have disjoint observed names,
so these are the only failures at both
anchor choices. Widths from $T=2$ are
7, 8, 12, 14 and so on. Nonemptiness,
full proper projections and the finite-change
source test hold as above, now on signal
names alone.

With either physical cut in the production
of $X_T$, $A_T$ and every later $A_U$ disappear.
One implication D alone allows every
measured word after forgetting a. In a
released later word the retained D rules
out a equal to $1-s$, so any surviving
extension has $a=s$. Reinstating just
the earlier signal table forces $X_T=1-s$:
the measured earlier inputs and the three
shared off-branch letters already have
the other letters of the forbidden earlier
word. The repair with a exposed now gives
the same derivation of $X_U$ at the forced
value of a. This rules out each released
word without fixing any letter or adding
a producer. As before the allowed later
words are all retained.

The off-branch meeting eventually completes
in every fair history, by its forced producer
and fair supply. For a chain starting at
$T=2$, it can complete before $X_2$ in either
start: advance the initial A once, run V at
2 through $(2,8)$, finish their meeting, and
then advance V to the guide. These finitely
many permissible choices extend fairly.
Fairness alone allows the off-branch meeting
to wait past $X_2$ and later selected products.
In any fair history a suffix of the selected
products occurs strictly after its completion.
The same chain holds on that suffix.
When the meeting finishes before $X_2$, the
readings of widths 7, 8 and 12 already
give two chronological transitions with
one identical width-8 intermediate.
For each transition the new output was
introduced later and the old output is
hidden in the new reading.

## Controls and the remaining context

Restoring a proper projection of either
earlier table imposes no constraint. The
released later words remain. Restoring the
physical write instead reinstates the
original allowed states. An added knot
$(a,b,X_T)$ on the old product cannot
restore these readings: the released word
still has an extension with unequal a,b.
As an irrelevant actual omission, cut
either write of the guide Q use of $X_T$
in the later roster. Both readings keep
their missing words. In the projection G
is hidden and the observed interiors
supply all R tails used to reconstruct V.

The shared off-branch occurrence remains
in the background even though the shared
names are absent from the tables. If that
occurrence is also cut, the earlier signal
table can still force the physical letter
$X_T=1-s$ on the displayed later word.
But a can now be $1-s$. In that sector all
S letters are false and $X_U=s$ is true.
The least closure then extends the later
word. The intact D supplies the required
choice of relative letter in this repair.

There is also a failure without the earlier
selected producers. For $T\ge2$, omit each
selected product producer up through and
including $X_T$, keeping even the off-branch
occurrence. Restore the earlier table alone.
On the released later word it makes $X_T$
true relative to a, while the earlier
ancestors are still missing. In particular
$Y_T$ depends on $X_{T/2}$, whose producer
was cut. The first advance of $X_T$ reads
$Y_T$ as its helper and cannot proceed.
For example in the transition from 2 to 4
set $a=0$, set $Y_1,V_1,V_2,V_4,X_2$ to 1,
and $X_4$ to 0. With both selected births
$X_1,X_2$ cut, $Y_2$ and hence $Y_4$ stay
false in the least closure. Use $v=c=0,r=1$
if reading the signals alone. This is a
model of the repaired table that still
extends the released later word. The
argument extends to every farther selected
product. Keeping the rest of the earlier
selected ancestry is therefore a real
condition of the single-production repair,
and removing the entire earlier derivation
cannot improve it. For $T=1$ the single
selected-production test already covers
all selected products through that count.
