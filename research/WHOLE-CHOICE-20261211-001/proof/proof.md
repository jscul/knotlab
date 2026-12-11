# Which products inherit the whole binding?

**Theorem.** Fix either start of the unchanged growth rule and a power of two
$T\ge4$. Take any reachable finite stage with the specified earlier readings
through $H_T$ and its next target unclaimed. Supply the initial A and the
selected products at $1,2,4,\ldots,T/2$. Let $X$ be the new meeting
product at the current guide, $Y$ its arriving input, and $V$ its other
input. Write $W_j$ for the result of advancing the stream born at $X$
$j$ times. Count only completed products. [Design](../instrument.md)

| Reading | Complete list of matches at this stage |
| --- | --- |
| The extra distinction must be an actual input of the candidate | $X,W_1,W_2$, insofar as each is present |
| The extra distinction may be any completed output outside the earlier readings | $V\to X$, and $V\to W_j, X\to W_j$ for each present $W_j$ |
| Keep a match only if no matching extra distinction leads to it in the second reading | $X$ if present, otherwise no match |

Here $w\to c$ means that the specified whole binding holds with extra name
$w$ and candidate $c$. The earlier names are supplied as an unordered
set. The candidate and the common finishing name $a$ have the same letter
in both missing words. Every other displayed name has their opposite letter.
Thus the test can distinguish these places once $a$ and the earlier set
are given. It needs neither an order on the premises nor the names $X,Y,V$
used in the proof. An output used in another claim remains in the comparison.

**More general form.** For the classification itself, it is enough that
the last supplied product at $T/2$ is complete and no pulse with first
count greater than $T$ has begun. The preceding selected products are
ancestors of that last product. The comparison can include **every**
completed output outside the supplied set, including earlier H and R
outputs otherwise excluded by the two earlier readings. This holds even
before $H_T$ is complete. The vacancy and completion conditions in the
theorem are needed to score the selected H **advance** against its offer.

**Nearest previous result.** The positive binding ending in $X$ was known,
as was a counterexample to choosing among unused products by testing individual
inputs. The theorem classifies every endpoint and every successful extra
distinction for the wider test while the next H target is vacant.
[Earlier binding](../../CANDIDATE-BINDINGS-20261211-001/extra.md#the-inference-itself-is-a-binding)
· [Earlier counterexample](../../UNUSED-PRODUCTS-20261211-001/decision.md)

## Reading a whole binding on the actual writes

Fix a letter of $a$ and call its opposite true. A completed occurrence
with distinct inputs $u,v$ and output $r$ contributes exactly
$u\land v\Rightarrow r$ after its private name is forgotten. A pending
claim adds no restriction on the primary names. The other original common
name can take the letter opposite $a$, freeing all starting thirds.
Choosing it equal to $a$ only adds seed requirements. Thus a word on the
observed primary names is allowed precisely when closing its true names under
the actual completed implications reaches none of its false names. Each
completed output has one recorded maker, and its inputs were physically
present before it. [Exact physical reading](../../PRODUCT-HELPER-20261211-001/logic/proof.md#old-assignments-and-the-exact-relation)

Let $C(D)$ denote this least closure from a set $D$ of true names. For
distinct premises $M$ and a distinct candidate $c$, the exact two-word
exclusion is equivalent to

$$
c\in C(M),\qquad c\notin C(M\setminus\{s\})\quad\text{for each }s\in M.
$$

The missing words require the first condition. Giving one premise and the
conclusion false with all other premises true requires each second condition.
Conversely, the second condition prevents any premise from being derived
from the others, since that would restore the full derivation of $c$.
Each indispensable premise occurs in the derivation of $c$ and precedes
it in the physical writes. Giving $c$ true therefore cannot force a false
premise. The least closure now witnesses every word except the indicated
one at each sign of $a$. The relation is nonempty and forgetting any
one name permits every remaining word. This proves K1–K3 for the displayed
relations. Each name also has a finite change at the same solution of the
physical system. [Finite-change witnesses](../../PRODUCT-HELPER-20261211-001/logic/proof.md#finite-changes-at-one-solution)

## What the earlier products alone can force

Put $k=T/2$, write $A_*$ for the initial A, and let
$S=\{A_*,X_1,X_2,\ldots,X_k\}$, where the subscripts double.
An A/B stream begins at its seed or at its unique productive meeting.
Its first advance after a meeting uses the new product and its arriving
parent. Every later advance uses the two previous names of that same stream.
At a later pulse the reverse meeting cannot supply an arrival. Its other
input is the new product whose birth already requires that arrival.
At each selected count $p>1$ the arrival comes from advancing
$X_{p/2}$. The first arrival is $A_*$.
[Productive meetings](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md#2-each-return-tests-the-product-at-one-index)
· [Actual producers](../../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse)

Consequently $C(S)$ consists of $A_*$, the supplied $X_p$, and every
present advance on the stream born at each $X_p$. No V can start an
additional meeting. The seed $A_*$ needs a separate seed helper for its
own first advance. Every kind outside A/B requires a name outside A/B to
start. A positive advance of $X_1$ needs $A_*,X_1$. A positive advance
of $X_p$ needs $X_p$ and its arriving parent, with each later advance
depending on the first. By induction the precise earlier requirements for
**every** such advance are $A_*,X_1,\ldots,X_p$. The supplied $X_p$
themselves are independent because the V of their producing meetings is
absent from this closure. Only positive advances of $X_k$ require all of
$S$. In particular $Y$, when present at the current guide, requires all of $S$.

Pulse counts double. A pulse beyond $T$ would require its H terminal and
therefore a completed $H_{T+1}$. This proves the more general hypothesis
whenever that target is pending or absent, including before $H_T$ has
arrived. The only pulse strictly after $k$ that can be present under this
hypothesis is $T$. The stream born at $X_k$ has one possible arrival
there, $Y$. The guide requires the **new** kind of A/B for a meeting
with P. Its arriving kind is the opposite. This distinction excludes an
otherwise plausible competitor.
[Two supplies at each pulse](../../PRODUCT-HELPER-20261211-001/supply/proof.md#the-two-supplies-at-every-pulse)

## Adding one observed name

For a match, $w,c$ must both be outside $C(S)$. A name already forced
by $S$ cannot supply the additional indispensable premise or be a
conclusion that depends on it. For $w\notin C(S)$, examine which actual
outputs in $C(S\cup\{w\})$ could need every member of $S$ as well
as $w$. The following cases use only the registered advances and meetings.
[Growth rule](../../PRODUCT-HELPER-20261211-001/instrument.md)

**A V as the extra distinction.** With one nonseed V and $S$, there is no
second V, H, or G to advance it or start P. At its counts there is at most
one productive A/B meeting. It can extend the true names by the new product
and the available advances of that product. The first such advance uses the
same arrival again. All these conclusions use at most the earlier names
required by that arrival. The only possible arrival using all of $S$ is
$Y$ at $T$, by the pulse argument. This gives exactly $w=V$ and
the conclusions $X,W_1,W_2,\ldots$ as present. For the five-seed
maker-input comparison the initial V is an exception to the single-V
advance argument. With $A_*$ it can advance through the first guide and
derive the already supplied $X_1$, so $X_1$ fails indispensability.
In the six-knot start this seed needs E for its first advance.

**An A or B as the extra distinction.** There is still no V, so there is no
new true meeting output. The streams whose first products are in $S$
already have all their present advances in $C(S)$. On a different stream
with no name in $C(S)$, one later name alone cannot supply the two
consecutive names needed to advance. Giving its first product can start
advances if its actual arriving parent is in $C(S)$. Further advances
need only that same support and the given product. The one case needing
all of $S$ is again the arrival $Y$ at $T$. Here $w=X$, giving
every present $W_j$. The original A stream has just its seed in $C(S)$.
Giving its first advance can continue it with $A_*$ alone. This stream,
past its seed, supplies none of the arriving parents of the selected
products. These cases also exhaust uses of an added A/B name as an advance
helper, since the only other first products given are the selected ones,
whose arrivals are already in $C(S)$.

**A P as the extra distinction.** A single P cannot advance with no other
P or G present. It can meet one true A/B of the required kind at its own
counts, making Q. The first advance of that Q uses the same P. Every
following Q advance uses two earlier Q names, and no G is present to
start R. All these new consequences therefore require at most the earlier
names used by that one A/B. At $k$ the new $X_k$ is given outright.
At smaller pulse counts it is unavailable to an earlier carrier. At the
only later pulse, $T$, the full-requirement arrival $Y$ has the wrong
kind for the only P family there. Thus these meetings yield no full match,
including when the actual guide Q has already been written.

**The remaining kinds.** With one H there is no R for a return or interior
advance. Any H moves using an A/B helper require its actual meeting birth.
The available helpers in $C(S)$ are among the supplied $X_p$ and
therefore leave $A_*$ dispensable. A solitary Q or R has none of the
distinct inputs required to advance or to meet another kind in $C(S)$.
A G has no other G, V or Q. In the five-knot start giving the initial
$G_0$, or in the six-knot start giving E, can enable the original
A stream to advance using $A_*$. Its later members need just that seed
pair. With the other seed names still false this creates no V or additional
meeting, and does not supply a missing parent on a selected stream. These
seed cases are permitted when the probe is a maker input. The comparison
between completed outputs already excludes original thirds.

In the two surviving cases every advertised conclusion does need all the
premises. Without any member of $S$ the actual carry falls short of $Y$.
Giving the current V enables no earlier selected meeting, and giving the
current $X$ cannot supply its arriving parent. Without the extra name,
$C(S)$ contains neither $X$ nor any $W_j$. With all premises the
actual makers give the positive derivations just listed. The two-word lemma
proves the exact projections at both signs, of width $m+4$ for $T=2^m$.
If $X$ is still pending or absent, neither an arrow to it nor any of its
advances exists.

## Maker inputs, ancestry, and legal competing offers

For $X$ the successful actual input is $V$. For $W_1$, whose maker
reads $X,Y$, it is $X$. For $W_2$, whose maker reads $W_1,X$,
it is again $X$. Every $W_j$ with $j\ge3$ has just
$W_{j-1},W_{j-2}$ as its actual inputs. Neither witnesses the whole
binding to that $W_j$, although each is itself the end of such a binding
when every completed output is available as an extra name. This distinguishes
testing a binding on one immediate input from reading all pairs.

The two inputs of $X$ have separate makers. The arrival at $T\ge4$ is
an A/B advance and the current V is an advance along V at the guide.
In the maker of $W_1$, $Y$ is a direct input of $X$. In the maker of
$W_2$, $X$ is a direct input of $W_1$. Rejecting such pairs after the full maker test leaves
precisely $X$. Keeping maker matches with no matching strict producer
ancestor has the same effect. Both rivals already have $X$ as a direct
input. The direct structural test alone also accepts the ordinary guide
Q whenever it is complete. Its makers $X,P$ both used the guide V and
neither used the other. Q fails the wider binding.

When every ordered pair of completed outputs may be queried, $V$ has no
incoming binding. $X$ has the one incoming binding from $V$. Every
present $W_j$ has an incoming binding from $X$, which is itself a match.
Discarding endpoints with a matching source in the **original** list
therefore retains exactly $X$. This last test can forget all maker inputs
once the earlier requirements and the completed-output set are given.

In either version of the start, the first completed return fixes the seed
roles before these comparisons. Indeed the earliest permitted last product
is $X_2$, whose making V already required that return. The supply proof
gives $X$ as the
only possible helper of $H_T$ at this count. When present it is offered
with $H_T$ throughout the stated vacancy. Its first advance is also
legal on the saved prefix, since its two inputs $X,Y$ are complete and
the first new target on that stream is vacant. Completing this advance
gives an explicit additional maker match while leaving the H offer in
place. The same two writes remain available during the unfinished Q claim
on $X,P$, whose target is different. Further advances of $X$ can
likewise be scheduled before the H claim. The separate advance of the
arriving $Y$ uses two names already in $C(S)$ and cannot be a full
match. Each finite prefix used as a counterexample admits fair continuation.
[Offer agreement](../../CANDIDATE-BINDINGS-20261211-001/saved/proof.md#offer-agreement-and-order-limits)
· [Physical offers and fair continuation](../../PRODUCT-HELPER-20261211-001/supply/proof.md#disjoint-offers-and-the-physical-order)

**The vacancy has a physical control.** Take a stage with $X$ offered for
the advance. Write its claim with $H_T$ and leave it pending. The two
stages have identical completed outputs, maker inputs and ancestry. Every old
assignment extends through the new private distinction, so every ordered
comparison has the same answer as before. The H target is now claimed
and the old pair ceases to be offered. Detecting this change requires
information beyond these completed-output bindings. If $H_T$ has yet to
complete, its return V and hence $X$ are absent. In that case the
classification gives an empty list for the advance.

**Scope.** The earlier requirements and the completed-output set suffice
for the classification under the more general hypotheses. The case analysis
included every possible kind at either place $w,c$. None of the resulting
$V,X,W_j$ belongs to the earlier H and R observations or the earlier selected
products. Excluding those earlier lists thus gives exactly the registered
comparison. Locating those lists and testing the current vacancy are separate
questions. All statements apply to the two specified growth rules and
arbitrary legal interleavings satisfying the stated conditions.
