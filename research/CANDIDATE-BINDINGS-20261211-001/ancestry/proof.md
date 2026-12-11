# A finite ancestry can leave two completed products interchangeable

This is the same-guide challenge of the
[registered comparison](../instrument.md). It concerns the
allowed words on a specified observation of the actual written
roster. Both starts of the
[product-helper rule](../../PRODUCT-HELPER-20261211-001/instrument.md)
are covered.

## A stage with both candidates completed

Let $T\ge4$ be a power of two. At its selected guide use
$V_T$ for the common V signal, $Y_T$ for the arriving A/B
signal, and $G_T$ for the guide signal. The two actual
meetings have the completed outputs

\[
                 V_T,Y_T\to X_T,\qquad V_T,G_T\to P_T .
\]

The two targets are distinct and initially unclaimed, so
each can be made before the other. Their two private
names and their fresh output names are distinct. Stop
after both are complete and before the next H advance
is claimed. If X finishes first, its H offer can wait
while P's two writes are made. If P finishes first,
H is still waiting for X. Both are finite legal
extensions and admit fair continuations by the
[physical-pair fairness proof](../../PRODUCT-HELPER-20261211-001/reading/proof.md#fair-histories-in-either-version).

The indicated readings can be unique by this stage.
The first return supplies the role witnesses of the
[unordered reader](../../PRODUCT-HELPER-20261211-001/reading/proof.md#eventual-identification-of-the-original-roles).
In the five-seed start make the initial guide advances
early to include whichever of them the first returns
have not yet needed. Both advances use only completed
seeds. This leaves the actual required first-guide
meetings and H advance as the remaining witnesses,
which precede V at 4. This choice costs only a finite
delay of other offers. In the resulting unique reading,
the unordered reader offers $\{H_T,X_T\}$.
The pair $\{H_T,P_T\}$ has neither the H helper
condition nor a permitted meeting, and P's own
advance instead uses G. The latter pair is refused.
Thus the comparison scores against the union of
actual offers, without discarding a competing
interpretation.

## The observed ancestry and its limit

Keep the names and membership of the two preceding
[tables $B(T/2), B(T)$](../../RELATION-RETURNS-20261211-001/whole.md)
and the entire joint set of allowed words. Also keep
the two candidate names and $r\ge1$ generations of
their producers. One generation keeps both
physical knots of a completed producer, its private
name and both completed inputs. Count a common
input and every other overlapping name only once.
Put $m=2(r-1)$ and impose

\[
                           m<T/4.
\]

Use $p=T/2$ and $q=T/4$. Write $y_j,g_j,v_j$ for
the signals respectively $j$ advances before the
current $Y_T,G_T,V_T$ along their own continuing
streams. The subscript here counts advances
backward from this guide. In particular the
candidate inputs are $y_0,g_0,v_0$ in this notation.
These temporary subscripts count advances in the
proof and are not part of the observation.

All three observed sequences are ordinary advances
using the two immediately preceding signals of
their own kind. For $r=1$ just the three inputs at
offset zero are visible. For $r>1$ the observed
public signals are exactly offsets $0,1,\ldots,m$.
The observed advance producers have outputs at
offsets $0,1,\ldots,m-2$. Both of the oldest two
signals are inputs at the boundary of the
observation. This follows by induction, since
expansion at offset j reads the offsets $j+1,j+2$.
In each arm every included producer contributes
exactly its own private name as well.

The Y signal is a continuing product from the
selected guide at $p$. Its oldest observed first
count is $T-m>p$. The G signal advances by 3 in
first count, so its oldest observed first count
is $T-3m>q$. The last earlier guide with this G
kind is $q$. The V signal advances in its second
count. The observed V sequence is still strictly
past the initial V at its first count $T$. No
observed producer in these sequences is a seed
advance, the first advance of a meeting product,
or the return that starts V. The two arms are of
different kinds and are disjoint from each other,
from the shared V sequence and from the two earlier
tables, apart from the common finishing name a.
Each uses the very same observed V sequence in the
candidate meeting.

## Exactness on the joined allowed states

Fix either value $s$ of a and call a signal true
when it differs from $s$. For a test of extension
we may take b opposite a, and may take E equal to
a in the six-knot start. Neither hidden name is
an input to any exposed producer. The relations on
the seed signals under these choices impose the
fewest restrictions. Changing E to false can only
relax an unobserved first advance. Other choices
of b add seed restrictions. Thus all allowed
observed words can be tested using these choices
for the hidden names, at both signs of a.
If $a=b$ is imposed separately, all seeds are
true. Every completed signal is then true by
induction along its own producer, and each
exposed private name equals a. This sector
is invariant under the exchange as well.

Eliminate the unobserved private names using the
[physical implication proof](../../PRODUCT-HELPER-20261211-001/logic/proof.md).
At every completed producer the resulting signal
condition is that two true inputs force a true
output. A pending claim with its private name
unobserved has no projected condition. Check
each exposed private name against its two actual
knots. Its two inputs, output and a are observed
as well, so this check has no unobserved inputs.
If the checks pass, it remains only to ask whether
the least closure of the observed true signals
forces any observed false signal. Necessity
follows from the implications. For sufficiency
use just that closure for the true signals and
then complete each unobserved private name.

Separate the **common observation** consisting of
the earlier B scopes and the exposed V sequence
with its private names. It can have additional
constraints between the B scopes and V.
For example the earlier observed return interiors
together with H can supply the common V.
The proof keeps the entire common observation
fixed, including those constraints.
It is independent of the two arms in the
direction needed for the closure test:

1. No observed Y or G in the two arms, nor
   either candidate output, is an ancestor of a
   signal in the common observation. Every signal
   in the two B lists is H at an earlier endpoint
   or appears in the supply to $H_T$. In that
   supply the selected products are at guides
   through $p$, and their arriving signals stop
   at their own guides. The R continuations
   after $p$ use just their own predecessors
   and the first guide inputs at $p$. Thus the
   selected A/B continuation after $p$ does
   not enter the supply. Guide ancestors of
   the same kind as the current G stop at
   $q$: the intervening guide at $p$ uses the
   other kind. The V sequence going into the
   candidates has as its start the return
   combining $H_T$ and terminal R from $p$.
   Its ancestors introduce no Y after $p$ or
   same-kind G after $q$. This proves the claim
   for the exposed V's two input names as well.
   Given truths in either arm therefore cannot
   force an additional false name in the common
   observation.
2. The Y and G signals older than their observed
   sequences supply no forced truth across the
   boundary. The unobserved initial A is false
   in least closure at unequal anchors. Each
   selected product's first advance needs its
   unobserved arriving carrier. Giving earlier
   products their B letters does not start
   those carrier advances. By induction all
   earlier arriving carriers stay false, so
   the initial continuation of $X_p$ leading
   up to the observed Y arm cannot be forced.
   Later observed Y cannot act on an earlier
   block of that continuation. The G seed
   also stays false and its copies before the
   G observation cannot start. The oldest
   observed signal of either arm has no usable
   previous pair unless given directly. The
   next oldest, when observed, still has one
   earlier unobserved input that stays false.
   Thus the boundary signals of both arms
   can be true only when the observation
   supplies them. A reverse same-index product
   meeting into an arriving carrier is absent
   from the actual written roster, since its
   input would require that arriving carrier
   to be complete first.

All other observed Y and G productions use just
their two displayed predecessors. To reach an
observed arm signal in least closure, one can
therefore use only its given truths, its displayed
advance producers, and, for a candidate itself,
its displayed meeting with the common V.
The two sets of resulting conditions are the
same after swapping $y_j$ and $g_j$ at
every offset and swapping X and P. No omitted
producer enters one arm from the other.
The observed private names are also swapped:
the name for each displayed Y advance is
exchanged with that of its corresponding G
advance, and the two candidate private names
are exchanged. Every local test on the
exposed physical knots is then identical.
Common V names and all their private names
stay fixed. These conditions characterize
extension from the whole joined observation,
so the exchange preserves its exact allowed
words, including constraints whose effects
come through hidden names outside the two
exposed histories.

The exchange fixes the membership of both
earlier B lists. It exchanges the two grouped
production histories, preserves all shared
names and preserves the actual written
pair of knots of every included producer.
It fixes the letter of a, so it works at
both values of the common finishing name.
Neither a chronology nor an advance or
meeting tag is used. The argument holds
for either order of completing X and P.

## What the bound excludes

For every fixed r, powers of two T eventually
satisfy the strict bound. For each such T
there are two candidates that the entire
specified observation can exchange while the
actual pair decisions differ. Hence no rule
invariant under renaming can make the actual
choice from these two earlier tables and any
fixed number of actual production generations.
The bound concerns production ancestry. It does not bound
the neighborhood of the common
finishing distinction.

For a fixed small T, following the actual
producers farther can expose a different
part of the supply. For example at $T=4$
the current Y is the second advance of
$X_2$. Its producer reads $X_2$ itself as
helper, and $X_2$ is in $B(4)$. The
current G's first advance instead reads
initial names outside that B list. This
already prevents the same grouped-history
exchange for two generations at this small
T. At the bound's equality the oldest G
input is at the earlier same-kind guide
$q$. Its contribution to an earlier
R supply must then be considered. The
strict-depth proof above makes no
symmetry claim at that equality.
