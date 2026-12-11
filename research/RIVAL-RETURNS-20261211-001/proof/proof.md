# When an earlier arrival does the same work

**Theorem.** Replacing the arrival at the fourth guide by its previous
advance preserves both subsequent hidden-product readings. This holds
whether the first advance of the new product keeps the old arrival as
helper or uses the replacement. Each individual creation and each use on
H remains indispensable. A single omission in the incoming stream exposes
the difference between the two continuations. [Design](../instrument.md)
· [Original hidden-product theorem](../../PRODUCT-HELPER-20261211-001/hidden/proof.md)

At count 4, call the true guide V, the true arriving A/B $Y$, the earlier
arrival $L$, the meeting product $X$, and its first advance $F$. The
five-knot start has V = 125, $Y=87$ and $L=85$. The other start uses
the corresponding signal names. The following implications specify the
only changes. Each represents its own claim and finish on the original
names.

| Copy | Creation of $X$ | First advance $F$ |
| --- | --- | --- |
| A, original | $V,Y\Rightarrow X$ | $X,Y\Rightarrow F$ |
| B, meeting changed | $V,L\Rightarrow X$ | $X,Y\Rightarrow F$ |
| C, meeting and helper changed | $V,L\Rightarrow X$ | $X,L\Rightarrow F$ |

The original law offers $V,Y$ and refuses $V,L$. The tables below concern
the allowed words on the frozen copies. In B the recorded helper of $F$
is still $Y$ even though the modified meeting uses $L$.
[Original offer and alternatives](../../BEFORE-MEETING-20261211-001/proof/proof.md)

## Positive advances in a least completion

Fix the finishing letter $a$. Call the opposite letter true. The
two not-all-equal knots of a completed occurrence on $u,v$ and fresh
output $r$ give exactly the implication $u\land v\Rightarrow r$ after
its private name is forgotten. Omitting either knot removes that one
implication. A partial observation on primary names extends at fixed $a$
precisely when closing its true inputs under these implications reaches
none of its false names. One may take the other initial common letter
opposite $a$ when it is hidden. Fixing it equal to $a$ instead adds the
same original seed facts to all copies.
[Projection from the physical knots](../../PRODUCT-HELPER-20261211-001/logic/proof.md#old-assignments-and-the-exact-relation)

Write $B_0$ for one selected meeting product and $B_1,\ldots,B_s$ for
successive positive advances of its stream, up through the later of the
two proposed inputs. Each has one recorded producer. $B_1$ needs $B_0$
and its helper. $B_2$ needs $B_1,B_0$. Each subsequent $B_j$ needs
$B_{j-1},B_{j-2}$. These are facts about actual making inputs in either
start. [Selected streams](../../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse)

In any least completion with no $B_1,\ldots,B_s$ given as true, either
all those names occur or none do, provided the implications for
$B_2,\ldots,B_s$ are intact. Indeed, derivation of a later member needs
the preceding one, all the way back to $B_1$. Deriving $B_1$ already
required $B_0$, so the two together derive $B_2$, then every remaining
member. This proof works for either choice of the helper in the first
advance. If that first implication is missing, none of the positive
members is derived. The assertion is about least completions under these
observations. A freely assigned positive letter on a later member can
separate it from an earlier one.

**Repeated substitutions.** At any number of selected meetings in a
finite ordinary or interleaved record, take two distinct, already
available positive advances of the *same incoming stream*. Replace one
by the other in the meeting, and independently keep or redirect its use
in the first advance of the new product. Keep all other incidences.
Hide all positive names through the later proposed input in each affected
incoming stream. Common omissions away from the implications for
$B_2,\ldots,B_s$ of these segments are permitted, including corresponding
omissions of the modified meetings or first advances. There are no
additional producers or imposed facts inside those segments.

For any set of true observed primary names, form its least closure in the
original copy. At every altered antecedent its two possible names have
identical membership by the preceding argument. This closure therefore
satisfies all the modified implications, so it contains the modified
least closure. In the modified copy the same argument about positive
advances applies, including when its first helper has changed. Its
least closure satisfies the original implications, giving the reverse
inclusion. This proves equality of the whole least closure for each
admitted input. Every projection onto the remaining primary names agrees,
including after $a$ is forgotten. The proof works when substitutions
occur at consecutive doublings.

This sufficient condition is local to the unobserved incoming segments.
For any particular choice of observed facts and omissions, equality of
the two *whole least closures* holds exactly when each closure is closed
under the other copy's changed implications. A cut inside a segment, an
observed positive advance, an added producer or an observation of a private
name requires a new check. A failure of whole-closure equality can still
be invisible on a particular projected list.

## The readings and their necessary writes

At target $T=2^m$, the original earlier list $S_T$ contains $H_1$, the
initial A, the guide V at 1, 2 and 4 insofar as they occur through $T$,
and the first two available interior R of each preceding return. Append
$U=H_{T+1}$, the first interior $D$ of the current return, and
$W=H_{T+2}$. The original fixed-$a$ reading has just two conditions,

$$
  \bigwedge S_T\Rightarrow U,\qquad U\land D\Rightarrow W .
$$

None of the hidden incoming positive advances is measured here. Creation
of each selected product, its H use, and its Q use are all outside the
protected continuations $B_2,\ldots,B_s$. Thus the repeated-substitution
theorem transfers the original reading and each registered omission.
Omitting either knot making any selected product through $T$, or either
knot using it for its H advance, removes the first condition. Omitting
either knot using that product to make Q retains both conditions. The
interior R observations already supply the H uses and, in the longer
intervals, the terminal R. They do not require that Q use.
[Original dependence proof](../../PRODUCT-HELPER-20261211-001/hidden/proof.md#forgetting-a-and-testing-each-physical-omission)

After forgetting $a$, the intact list excludes exactly the two words in
which all of $S_T$ and $W$ share one letter, and $U,D$ share its
opposite. With only the second condition left, every word extends for
some choice of $a$. In the constrained case the missing words disagree
everywhere, so the relation is nonempty and every proper projection
is free. At the common solution $a=0,b=1$, all signals zero and all
privates one, each measured primary signal can still flip alone in the
modified copies. Each new claim has two distinct signal inputs, and a
finish already has opposite old letters. Thus the displayed finite
readings also retain their sources.

| Target | Width | Allowed words, intact or after either Q-use omission | Allowed words, after either creation or H-use omission |
| ---: | ---: | ---: | ---: |
| 4 | 9 | 510 | 512 |
| 8 | 11 | 2,046 | 2,048 |
| 16 | 13 | 8,190 | 8,192 |
| 32 | 15 | 32,766 | 32,768 |

These counts are the same in A, B and C, in both starts. The general
count is $2^{2m+5}-2$ in the intact reading. It holds on any original
finite prefix containing the required signals and their writes, followed
by the stated substitutions. No fairness assumption is needed for the
comparison on an available record.

## Cutting a carry that the new meeting bypasses

At 4 the preceding selected product is $X_2$, with positive advances
$L=B_1$, $Y=B_2$. Remove either physical knot making $Y$. Then $L$
can still be derived from the earlier supplies, but $Y$ cannot. With
all original earlier observations true, the consequences are as follows.

| Copy | Hidden reading at 4 | Hidden reading at 8, 16 and every later doubling |
| --- | --- | --- |
| A | All words | All words |
| B | Original two words missing | All words |
| C | Original two words missing | Original two words missing |

In A the lost $Y$ prevents $X$ from being derived. H can no longer
pass its first advance from 4. In B the new meeting derives $X$ from
$V,L$ and H can take that first advance. This suffices at 4. The first
advance of the new product still requires $Y$, so the arriving A/B at 8
has no supply. The selected product there and its H advance are lost.
In C the new product and its first advance both have their actual
required inputs. Every later selected arrival and H advance can again
be derived from its earlier observations. In each surviving case the
two missing words stay impossible by those derivations. Deleting a knot
only enlarges the previous projection, proving the exact retained table.
In the cases of loss, $U$ cannot be derived unless given. None of the
formerly independent earlier observations gains a condition after a
deletion, so only $U\land D\Rightarrow W$ remains at fixed $a$.

Omitting either knot making $L$ instead removes *both* incoming advances
in the least reading. Every copy loses $X$ and its needed H advance.
All hidden words then extend at 4 and later. The single omission at $Y$
with two consecutive target readings distinguishes A, B and C while
keeping the product and both incoming carries hidden.

The same distinction holds at any selected $p\ge4$ if the original last
incoming advance is replaced by a strictly earlier positive advance on
that same stream. Cut the implication for the original last advance.
The earlier substitute still has its entire supply. A meeting-only
change preserves the target-$p$ reading but leaves the outgoing stream
without its first advance. Changing the first helper too supplies the
whole outgoing stream. The argument persists through later substitutions
of the stated kind. An interval with no positive advance available
cannot supply even an earlier positive substitute at the following meeting.

## Distinctions that show which helper did the work

With $X$ hidden, read just $a,V$, one incoming carry, and the first
outgoing advance $F$. The entries count all allowed words.

| Copy | Observe $Y$ | Observe $L$ |
| --- | ---: | ---: |
| A | 14 | 16 |
| B | 16 | 16 |
| C | 16 | 14 |

From $V,Y$ alone the earlier $L$ cannot be derived. From $V,L$ alone
the later $Y$ also needs its unobserved parent $X_2$. In each matching
column of A or C the given pair makes $X$ and then $F$. Exactly 0110
and 1001 are missing, in the stated order. In B the meeting needs $L$
and the next advance needs $Y$. Neither observation supplies both.
When the given pair cannot force $F$, the least completion realizes the
false output, and giving $F$ true cannot force its older inputs. This
gives every word in the other entries.

For a longer comparison start the earlier list afresh at $H_4,V$ and
just one of $Y,L$. Supply the first two interiors of each interval at
4 and later preceding the target, and append the same $U,D,W$ as above.
The widths are 8 and 10 at the two tested targets.

| Copy | At 8 from $Y$ | At 8 from $L$ | At 16 from $Y$ | At 16 from $L$ |
| --- | ---: | ---: | ---: | ---: |
| A | 254 | 256 | 1,022 | 1,024 |
| B | 256 | 256 | 1,024 | 1,024 |
| C | 256 | 254 | 1,024 | 1,022 |

In A from $Y$, or C from $L$, both $X$ and $F$ follow.
$H_4$ and the measured interiors continue H, regenerate later pulses,
and suffice to derive the next selected products. Every named earlier
premise is necessary. The induction needs $H_4$ for the H advances,
the measured V and carry for the first productive meeting, and each
measured interior for its own H use. The unseen G seeds still prevent
the first R at each guide from being forced. $H_4$ cannot be recovered
from the restart inputs, and the earlier terminal R needed to regenerate
the supplied V is unavailable. Neither named carry can be regenerated
from the other without its earlier selection. These facts also give the
same independence of the earlier list and of $D$ as in the original
proof. In B, even when $L$ makes $X$ and the first H advance possible,
the missing $Y$ prevents $F$ and the subsequent selected arrival. In
each unsuccessful column at least one of creation and carry fails,
leaving only the second condition and hence a free reading after $a$
is forgotten.

**Changing V instead.** Replace only the actual guide V of $X$ at 4 by
its preceding V advance and keep the original observed list. It still
supplies the *old* V directly. Neither the preceding V nor its start at
this pulse can be derived. The terminal R at 4 needed for the return
still lacks its R start at 2, despite the one measured interior from 2.
Thus $X$ cannot be derived and the full hidden word set is free at 4
and all later targets. This is the measured-guide control. At a later
pulse where no positive V advance is observed, the positive-advance
lemma also applies to two existing positive members of that V stream
when it is only that meeting input which changes.

**Limit of the substitution.** Both modified records can preserve the
downstream dependence of the hidden products on their formation and H
use. To realize either copy as growth, a law would have to offer the
different pair, identify the resulting product, and determine the helper
and actual later offers consistently. The registered law already fixes
the true arrival by its count and the first advance helper by its actual
producer. The equivalences of projected words supply neither change.
