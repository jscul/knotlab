# Returns in every fair single-fresh history

Use the kinds, counts, advances, and meetings of the
[registered construction](../instrument.md). Write
$g_e=5+2e$, $X_0=B$, and $X_1=A$. The five seeds and every
before-and-after comparison below use the same counts. Names are those
actually written in the history being compared.

## The block set and its recorded producers

Let $F$ be the least closure of the seeds when every allowed template
occurrence can contribute. The [return arithmetic of the closed
study](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md)
determines $F$. The V first blocks are $V(2^n,0)$ with
consecutive gaps $2^n$. At $i=x=2^n$ the A/B arrivals occupy the distinct
counts $j=3x+2+6u$, $0\le u<x$. Each arrival is a continuing
stream or the A seed, and each opposite-kind partner is a first
block. The selected counts are
$z_n=(x,g_e x)$ with $e=n\bmod 2$. The selected product
advances to the next selected counts as the arriving input there.

In every fair history, the set of completed block labels is $F$.
Soundness follows by induction on completed producers. For the
converse, take a finite derivation in $F$. Once the inputs to its
last step have completed, its target is complete, already claimed,
or eligible to be claimed. In the last case eligibility persists
until some producer claims the target. Fairness of claims and of
finishing pending work then completes it. Apply this argument
from the seeds through the finite derivation. The rule supplies
one recorded producer per unseeded label, which may depend on the
history. The count of each return holds independently of these
producer choices.

For the frozen written pattern, condition on equal anchors $a=b=t$
and read a signal as made when all extensions give its name value
$1-t$. Denote the two meeting writes by $(c,f,d)$ and $(d,a,r)$.
Eliminating their private name $d$ gives the Horn rule from the
two input signals to $r$. If the first write is omitted, taking
$d=1-t$ completes the second for either value of $r$ and either
input word. The anchor-equal completion for an advance gives
the one-input Horn rule. Its middle write $(c,e,d)$ can be
omitted to remove that rule, since $d=1-t$ then satisfies its
retained last write. All private names are separate between
occurrences, so the local completions fit together for each
assignment to the signal names. The made readings are exactly
the least closure of the recorded rules after these omissions,
with the original seeds and any explicitly added facts. The
assignment that makes just this closure gives a common witness
for absence of every other signal reading.

Thus cutting a private knot with the original names held fixed
omits one recorded rule. A comparison that allows all rival
rules instead keeps every allowed occurrence except the specified
omission. The recorded-rule closure is included in that larger
closure whenever the added facts agree.

## What every history must write

The recorded producer of each A/B first block is its productive
meeting. Its predecessor of the same kind is absent even in $F$.
The recorded producer of each continuing A/B block is its advance.
The only candidate rival is the reverse meeting at a pulse.
That meeting already needs the new opposite-kind first block
there, whose only producer in turn needs the continuing block
complete. Neither claim can begin this pair. At a nonpulse
there is no V input. The seed needs no producer.

The other producers needed for the pulses are forced as well.

| Target in $F$ | Forced producer |
| --- | --- |
| H or G continuation | Its advance |
| V at positive $j$ | Its advance, since H is only at $j=0$ |
| Unseeded V at $j=0$ | The return from the unique guide test at half its $i$ |
| P first block at a guide, or its continuation | The meeting with G and V at the guide, or an advance after that |
| Q at the guide | The meeting with its tested product and P |
| R first block at a guide, or its continuation | The meeting with Q and G at the guide, or an advance after that |

P first occurs at the only G block on that fixed $i$, at
$j=g_e i$. Q can be made only at $j\ge g_e i$, so its guide
block has no available predecessor. R made there has constant
$j+g_e i$ along its advances. Each such stream meets its own
G guide only at its first block and H only at its return to
$j=0$. This also makes the returning R at any unseeded V first
block unique. The inequality $j\ge g_e i$ ensures that the
producers for this table never use a Q block at greater $j$.

In particular, at every selected $z_n$ put $Y$ for the arriving
A/B input and use V, Y, X, P, Q for the names at those counts
as in the [five-name reading](../without_the_pair.md). The
actual binary producers $V,Y\to X$ and $X,P\to Q$ are inevitable.
They share the very X completed by the first producer and used
by the second. The actual binary producer of P is $G,V\to P$ at
the same counts, with G distinct from the five measured names.
The other measured inputs V and Y are advanced or seeded.
Other writes may be interleaved with these producers. The first
potential rival for Q occurs at greater $j$, where Q has a made
predecessor and may also have a product input $X_e$.

Let $E$ consist of the A/B blocks and the targets and seeds of
the table, including Q at the guides. All their forced
producers use inputs in $E$. For the cuts below and repairs
with facts for original V pulses, the
all-rival closure is a subset of $F$. Every finite derivation
of a target in $E$ in that closure uses the forced producers
after removing circular detours. In particular a derivation
of a continuing A/B target by a reverse meeting would contain
a proof of its opposite-kind first block and hence of that
very target. Choose a shortest proof to exclude the detour.
No A/B block is added as a seed in these comparisons. The
other targets in $E$ have only their forced producers in $F$.
Applying the argument to the inputs gives equality on $E$
between the frozen and all-rival readings, for every fair
history. Repair by an added product fact is handled directly
below.

## Indispensable products, losses, and matched repairs

Cut the first private meeting knot of the selected A-to-B or
B-to-A producer at $z_m$, with $x=2^m$. Every earlier pulse
and the pulse at $x$ remain. The selected product loses its
first block and the whole stream from that block. Exactly
$x-1$ other product first blocks at $i=x$ remain. At any
greater $i$, a missing A/B stream cannot start again even
with all rivals permitted. Away from a pulse it has only
the advance from its missing predecessor. At a pulse its
opposite-kind partner was a first block in $F$, so the
same-index pair still has no independent producer. This
conclusion also holds with any of the original later V first
blocks added as facts. More generally each original A/B first
block survives exactly when its productive meeting is intact, its
canonical A/B parent is made, and its V pulse is made. All
continuations of each such surviving stream are made through
the recorded advances.

The Q reading at $z_m$ is lost, and so is its R return. There
are no later pulses, hence no new unseeded first blocks at
$i>x$. The seeded H and G streams and previously made A/B
streams retain their continuations. Previously reached V
and P continue, including V and P at $i=x$. Earlier guide
Q readings and their continuations survive, as do their R streams.
If $m=0$,
the G₁ seed has $i=2>x$ and remains a seeded first block.

Following canonical A/B parents gives $m+1$ consecutive
selected product meetings from the seed to the missing
product. Every later selected parent descends from that
missing product, even when its template rivals are allowed.
Each member of the uncut A/B family makes a distinct first
block at every sufficiently large pulse, so the family
still witnesses every finite level of the closed study's
reading in every fair history.

An unselected productive cut removes the child and its
descendants under canonical A/B parentage. The selected
sequence never uses that branch. All original V pulses and
their guide tests survive. Continuing A/B blocks have
advance knots as their recorded producers in these histories.

- **Fix the next pulse.** Add the knot $(a,b,c)$ using the
  original name $c$ of $V(2x,0)$. This makes that V stream and
  its P at the guide. The arriving A/B input for the next
  selected test is still missing. No Q at that guide or
  V at $4x$ is made. The other $2x-1$ A/B arrivals at $2x$
  each make a new partner there. The same argument gives only the
  supplied pulses past $x$ if any finite set of original
  later V first blocks is added. This is an obstruction with
  all rivals permitted and therefore in every frozen history.
- **Fix the missing product.** Add $(a,b,c)$ on the original
  name of the product at $z_m$. Every finite proof in the
  original recorded rules now goes through by using the
  added fact whenever it needs the omitted rule. All
  original made block readings are restored, including
  consequences of auxiliary producers selected by that
  history.

Both repairs fix a name in the old written pattern. They
are constraint additions to that pattern. A new growth
run that disables an occurrence selects its own producers
and writes its own names. Its fair completed block set
would equal the all-rival closure for the changed template
list. Equality with the frozen reading on $E$ proves the
primary losses independently of such producer selection.

The two unavoidable meetings in the five-name reading have
different effects under a cut. Cutting $X,P\to Q$ at the
guide preserves X and all other product first blocks at
$i=x$, while losing the Q test there and every later pulse.
In that cut, adding the original next V fact restores the
later pulses because the selected A/B input at $2x$ still
arrives from X. The cut Q at $z_m$ remains absent, even with
all rivals. The P producer is likewise required for the
guide Q test, since no predecessor of P or Q can provide a
guide block.

## Auxiliary Q and the competing-producer controls

At a guide with a surviving pulse, all its P readings
survive. For each originally written Q at $j>g_e i$ the
frozen reading follows its one recorded producer. With an
advance it is made exactly when its Q predecessor is made.
With a meeting it is made exactly when the $X_e$ input
survives and that meeting is intact. At a guide without a
surviving pulse, there is no P or Q. These rules also apply
at externally restored V pulses.

After a single selected product cut at $i=x$ with no
additional facts, the other product inputs at that $i$
survive. There is no higher candidate Q meeting for $m=0,1$,
so Q is absent there. For $m\ge 2$, all rivals would recover
the Q stream from $j=g_e x+6$. In a frozen history Q
recovers from the smallest $j>g_e x$ at which a Q meeting
was recorded, if any. From that first surviving block all
larger-$j$ Q blocks survive, because all relevant product
inputs higher in $j$ survive. If the history used advances
at all the higher candidate meetings, Q never recovers.
None of these readings recovers the guide block.

At $i=4$ the guide Q₀ is at $j=20$. Q₀ at $j=26$ can
be written by its advance from $j=25$, or by its meeting
with P₀ and B at $j=26$. B there comes from the earlier
product at $(2,8)$. The inputs for both producers can be
completed before claiming Q₀ at $(4,26)$, using a finite
prefix. Both choices can be extended to fair histories.
After the same selected product cut at $(4,20)$, Q₀ at
$(4,26)$ survives in the meeting history and is lost in
the advance history. All readings at the guide and all
primary losses agree. As an unrelated omission, cut the
meeting at $(4,26)$ in the history that wrote it. Only that
unrelated Q producer is directly lost and the pulse chain
survives. With rivals permitted its Q output survives via
the advance. An unrelated advance cut at Q₀ at $(4,21)$
also leaves every guide test and pulse in every fair history.

For a rival that affects the pulses themselves, use the
[closed equal-gap control](../../ESSENTIAL-RETURNS-20261211-001/supply/proof.md#5-controls-on-the-supplied-choices).
In that sample B at $(3,17)$ has two producers. It can
advance from B at $(2,8)$, or be made where A and V meet
at $(3,17)$. The inputs for the meeting are available via
V at $(3,13)$ and A formed at $(2,14)$, independently
of B at $(3,17)$. Delay its advance for a finite number
of writes and select its meeting. After cutting the first
private knot of that recorded meeting, the frozen reading
loses B at $(3,17)$, its guide Q, and the return at $i=4$.
All later pulses are lost. With its competing advance
permitted, the very same abstract meeting omission
preserves B there and every pulse. In the fair history
that selects the advance first, that meeting is never
written. This is the apparent dependence excluded for
the alternating doubling products by the proof with all
rivals.
