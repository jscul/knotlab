# Fair physical pairs preserve the returns

Use the [registered shared-helper rule](../instrument.md). A core
assignment chooses the order of the two common names and assigns
the six remaining core names to e and the five initial roles.
There are $2\cdot 6!$ possible core assignments.

The parsing lemma gives a unique parse for each valid core
assignment, and says that a parse after any new write restricts
to the parse at every earlier stage after six knots. In
particular the older inputs and the fresh output of a written
knot are fixed by the pattern. In a fixed parse, two complete
signals can be the inputs of at most one meeting occurrence.
The list of meeting templates has distinct unordered input-kind
pairs, and the two signal labels already determine the counts.
A signal and e give only its advance, and a pending d and a
give only the finish of that pending claim. The names playing
these roles are disjoint in the parse.

## No stop and fair existence

The initial rule offers at least one pair at every size below six. Each
later reachable pattern has a valid parse because the union
offers a pair only when some current parse permits its write.
Take any valid parse of a finite pattern. The H stream starts
from its seed at `(0,0)` and advances by `(1,0)`.
Use its largest completed $i$. Its successor either has a
pending claim, whose finish is offered, or is unclaimed, whose
first advance write is offered. Thus a finite reachable
pattern always has a legal write.

A physical pair can be used at most once after six knots.
If it were used twice, parse the pattern containing both
writes. The restriction property would give a single typed
reading of the two uses. An advance or meeting pair can
claim its target only once, and a finish pair can finish
only its one claim. These three cases have disjoint input
roles. This rules out duplicate use even when the set of
valid assignments changes between the writes.

To construct a fair order, rank names externally by their
birth, with an arbitrary order for the initial names. Order
pairs by their larger rank and then their smaller rank. A
pair has finitely many predecessors. At each step after
six take the least currently offered pair. Any continuously
offered pair must be taken, since every step while it waits
uses a smaller pair and each such pair can be used only
once. This constructs a fair history from any finite valid
prefix. The rank is a choice of fair order for this existence
proof. The offer rule still reads only the present triples.

## Transfer to the typed construction

In any infinite physical history the nonempty sets of valid
core assignments are nested and finite. Their intersection
is nonempty and is reached after the last finite elimination.
Choose any assignment in the intersection for the proof.
Every physical write is legal in that typed reading. Its
input pair determines its operation there. In particular a
write taken on that pair under the union rule completes
that very operation in this reading.

In the surviving reading, a pending claim has a completion
pair offered until the claim finishes. The pair is
continuously offered in the physical union during that time.
Fairness therefore finishes every claim. Once the inputs for
an occurrence are complete, its first pair stays offered
unless some occurrence claims or completes its target. If
the target remains unclaimed, fairness of physical pairs
forces the first write. If some other producer claims it,
fairness finishes that claim. Thus every label in the least
typed closure completes, by induction on a finite derivation.
Conversely each completed signal uses earlier completed
inputs of an allowed template. The two sets of block labels
coincide. Every candidate used in this argument is valid
throughout the original history, so claims made under
temporary alternate readings cannot obstruct this completion
argument.

With the anchors fixed to a common value $t$, the helper
knot forces $e=1-t$. The two advance writes then imply that
a signal different from $t$ makes its successor different
from $t$. If the input equals $t$, setting $d=1-t$ permits
either successor value. At a meeting the two inputs both
different from $t$ require $d=t$ and so force the output
different from $t$. For any other input pair, $d=1-t$
permits either output. These completions combine even
with one shared e, since each d is private. They give exactly
the prior forward-rule reading on primary triples. Omitting
the first private meeting knot allows $d=1-t$ regardless of
the inputs. Omitting its last knot leaves the output value
unrestricted by that producer. Either physical omission
therefore removes the corresponding meeting implication
while all other written names and rules stay in place.

The [closed arithmetic and rival comparison](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md)
and the [forced-producer proof](../../FRESH-RETURNS-20261211-001/supply/proof.md)
now apply. In particular a competitor cannot claim a selected
A/B first block: its advance predecessor is absent, and its
productive meeting is the only producer at those counts.
The guide Q test also has no advance predecessor, because
its P starts at the guide and only increases $j$. The
return at $2i$ therefore requires the selected product at $i$,
for every $i=2^n$, and the consecutive selected products
form an ancestry of unbounded length. The optional producers
of Q at greater $j$ still cannot substitute for the guide test.
All original A/B streams have infinitely many new partners
in the uncut reading. A selected product cut stops the
later pulses even with all template rivals allowed. The
canonical producers give the same primary losses for the
frozen record, including the off-branch comparison. Fixing
only the next V does not restore the next selected product
or the following pulse. Fixing the old missing product name
restores the recorded primary readings. These last statements
are interventions on the written constraints, with the old
names retained.

## Roles become unique along every fair history

Work in any surviving assignment of a fair physical history.
The initial H and V advances must both start. Their targets
are respectively H at `(1,0)` and V at `(1,1)`, each of
which has a unique producer. The two physical first pairs
lie among the six core names other than the anchors. They
share e and have different other names. In any core
assignment no two seed signals are inputs to a meeting:
the only seed labels at equal counts are A and G₀, which
are not a meeting pair. Thus every valid assignment seeing
both first pairs identifies their shared name as e. Any
finished claim pins a as the common name used with its
pending d. This pins b as the other common name.

The following forced operations then resolve the five seed
roles. The claim and finish of a meeting together identify
its completed output name in the parse.

1. V after five advances from its seed meets each of the
   A and G₀ seeds at `(1,5)`. Both meetings are forced:
   B has no predecessor of its kind there, and P₀ has no
   predecessor at the guide. In another valid assignment
   both pairs are still meetings, since e and a are already
   identified. Their two seed inputs must be at the same
   counts as their common input. Among seed labels only
   A and G₀ share counts, so these are the two seeds in
   some order. V is the only kind that can meet both A and G₀.
   Its advances preserve its kind, identifying the V seed.
2. The outputs of those two meetings are B and P₀, whichever
   of the two seed assignments to A and G₀ is tried. These
   outputs meet to produce Q₀. The compulsory next meeting
   of that very Q₀ with the G₀ seed is legal only with G₀
   in that role. This identifies G₀ and then A.
3. The R₀ output of that meeting advances once, from
   `(1,5)` to `(2,0)`. Its physical partner at the return
   there is H after two advances from its seed. The only
   meeting with R₀ there needs H, identifying this seed.
   The remaining seed is G₁.

All of these writes occur in every fair history, since the
typed comparison forces them and they have finite proofs.
Once present they certify that all valid assignments agree.
The available rule still considers all assignments to read
the present. It can determine the one surviving assignment
from that present after a finite event in each fair history.

There is no uniform bound on the number of knots before
identification. Follow just one seed's unary advances for
an arbitrarily long finite prefix. With a, b, and e fixed,
any permutation of the five seed roles still reads the
same prefix. Each seed direction admits arbitrarily many
advances and the lone chain claims distinct targets of
its kind. This prefix has a fair continuation by the
existence argument. Weak fairness permits each finite delay.
