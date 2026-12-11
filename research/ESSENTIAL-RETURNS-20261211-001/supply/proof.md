# The product that makes the next return

This proof treats test 2 of the [registered design](../instrument.md) and its
[repair comparison](../rescue_design.md). The sign and implication reading come
from the [closed meeting study](../../MEET-STREAMS-20261210-001/proof.md).
We use “first block” for a made block whose predecessor of that kind is absent.
A pulse is a V stream, with first block at `(i,0)` in the registered medium.

## 1. Allowed states, including a missing knot

The counts are nonnegative integers. The moves and seeds are

| Kind | Advance | Seed | Main sign |
| --- | --- | --- | --- |
| H | (1,0) | (0,0) | 1 |
| V | (0,1) | (1,0) | 1 |
| A | (1,3) | (1,5) | 0 |
| B | (1,9) | none | 0 |
| G₀ | (3,15) | (1,5) | 0 |
| G₁ | (3,21) | (2,14) | 0 |
| Pₑ, Qₑ | (0,1) | none | 1 |
| Rₑ | (1,−5−2e) | none | 0 |

Here and below $e\in\{0,1\}$, $X_0=B$, and $X_1=A$. The ordered
meetings are

```text
(V,A → B), (V,B → A),
(Gₑ,V → Pₑ), (Xₑ,Pₑ → Qₑ), (Qₑ,Gₑ → Rₑ), (Rₑ,H → V).
```

Each advance has a private middle block with sign opposite its main kind.
At every meeting the second input and output have the same sign and the first
input has the other sign. The three links into and out of its inner blocks flip
sign, so the meeting's inner signs satisfy the original completion lemma.
In the converse assignment, give each block outside the forward closure its
one-colour status in the specified sign. Give the blocks in the closure
non-one-colour statuses, with odd place 1 for main blocks and odd place 2
for middle blocks. Every advance link between two such blocks joins
different odd places. Internal names of different meetings are disjoint.
The closed study's proof therefore reads the main and middle made blocks
as the least forward closure of the seeds.

For the damaged medium, remove just the internal knot $k_2=(p',q',r)$
from each chosen meeting instance. Keep its other internal knot, its three
links, and all the other physical knots. The same completion argument applies,
with the chosen instances omitted from the abstract forward rules for main
blocks. To see this, the only additional local status to complete has two
non-one-colour inputs and one-colour output. After a simultaneous colour
complement if needed, the exterior blocks are
`IN1=(0,1,0), IN2=(1,0,1), OUT=(1,1,1)`. Take the inner blocks
`x=(1,1,0), y=(1,0,0), z=(0,0,0)` in the notation of the closed study.
All three links and $k_1=(p',q,r')$ hold, and $k_2$ is one-colour.
The other statuses already had completions with both knots. For a cut of
$k_1$ use the global exchange of places 1 and 2 in the same proof. In
particular a single specified knot cut has an exact main-block reading.

This argument uses finite derivations for soundness and one global
completion of the exterior statuses for the converse. It applies on the
endless nonnegative counts and on finite restrictions retaining links and
meeting gadgets with their needed names.

## 2. Each return tests the product at one index

Write $g_e=5+2e$. The seeded $G_e$ blocks have $j=g_e i$ and
$i\equiv 1+e\pmod 3$, beginning at $i=1+e$. The only ways to make V
are its seed, its advances, and the meetings with H at $j=0$. A pulse
at $i$ therefore starts $P_e$ at $j=g_e i$ whenever $G_e$ is made there.
The only possible $Q_e$ blocks there have $j\ge g_e i$, since
$P_e,Q_e$ only increase $j$ at fixed $i$. Consequently $Q_e$ meets
$G_e$ only at $j=g_e i$, and this occurs exactly when $X_e$ is made at
that index. In a finite derivation of $Q_e(i,g_e i)$ there can be no
incoming $Q_e$ from a lower $j$. The resulting $R_e$ has its only
encounter with H at `(2i,0)`. Every unseeded pulse requires such a
derivation. Starting from $V(1,0)$, any pulse has $i=2^n$, since the
predecessor of an unseeded pulse at $i$ must have count $i/2<i$.

For A, label the stream with indices $j=3i+2+6a$ by its integer $a$.
For B use $j=9i+2-6b$ and integer $b$. The seed gives $A_0$. Advances
preserve these labels. At pulse $i=x$, where $x=2^n$, the two product
rules at the same $j$ exchange $A_u$ and $B_{x-u}$.
For $x>1$, if all preceding pulses were present, the arriving A labels
are $0\le a<x/2$, and the arriving B labels are $1\le b\le x/2$.
They occupy exactly the distinct indices
$j=3x+2+6u$, $0\le u<x$, with A on $u<x/2$ and B on $u\ge x/2$.
For $x=1$ the seed supplies just $A_0$, at $u=0$.

At fixed $i=x$, the only rules that make A or B are the
two product meetings at each $j$. With V present, the least closure
makes the partner of the arriving stream and adds nothing at an index with
neither type arriving. Two rules pointing back to one another cannot make
either of their inputs in a finite derivation with no arrival. No link
can carry A or B from a greater $i$ to a smaller one. The new B labels
are $x/2 < b\le x$ and the new A labels are $x/2\le a<x$
when $x>1$. The pulse at $x=1$ makes just $B_1$. Thus every new partner is
a first block. This proves the incoming label claim by induction and
excludes any earlier or same-index alternative creation of a new partner.

There is just one seeded guide at each power of two, because
$2^n\equiv 1\pmod 3$ for even $n$ and $2\pmod 3$ for odd $n$.
For even $n$, $u=(x-1)/3$ at $j=5x$ is in the A arrivals, including
the seeded arrival at $n=0$. For odd $n$, $u=(2x-1)/3\ge x/2$ at
$j=7x$ is in the B arrivals. In each case the guide tests the new
partner, B or A respectively. This gives the pulse at $2x$, establishing
all powers of two and no others. Their consecutive gaps are $2^n$.

## 3. Unbounded ancestry and individual cuts

Let $z_n=(2^n,g_e2^n)$ with $e=n\bmod 2$. From an even $n$ the B
product advances by $(1,9)$ to $z_{n+1}$, since $5x+9x=7(2x)$.
From an odd $n$ the A product advances by $(1,3)$, since
$7x+3x=5(2x)$. Each selected new partner is the next selected
arrival. The first selected arrival comes from the A seed. Following the
canonical A/B parents of the selected product at $z_n$ gives $n+1$
productive steps.
There are no other pulse indices between $i=2^n$ and $i=2^{n+1}$.

The exactness argument also gives an arbitrary deletion rule. Use the
uncut streams and their first blocks as labels. After any set of product
meeting cuts of the specified physical knot, the made set is a subset of
the uncut made set. At the uncut first block of an unseeded A or B stream
its predecessor of that kind is absent even in the uncut medium. Its
first block can occur in the cut medium if and only if its unique
productive instance is intact, its canonical arriving partner is made,
and the pulse is present. A missing first block cannot be recovered at a
greater $i$. Away from a pulse only the predecessor can contribute.
At a greater pulse on that stream, its other-type partner in the uncut
medium was new there, with no made predecessor. Thus a finite proof
could only alternate the two same-index product rules, with no premise
that starts the pair. These statements still apply if some uncut V
pulses are externally seeded. The new seeds were already made in the
uncut medium, so the same subset reasoning holds.

The following controls are consequences of this rule.

- **One selected instance.** Cut the productive instance at $z_m$,
  with $x=2^m$. All pulses through $x$ survive. Its tested partner
  is lost, no $R_e$ starts there, and hence no pulse at $2x$ or
  greater survives. All $x-1$ other product first blocks at $i=x$
  are made. There are zero new unseeded first blocks at $i>x$.
  This follows for A and B from their only possible birth rule, for
  V, P and Q from the pulse bound, for R from its required guide
  test, and for H and G because their only first blocks are seeded.
  If $m=0$, the fixed $G_1$ seed at $i=2>x$ is a seeded first
  block. P still starts at $i=x$. Q has no first block there for
  $m=0,1$, and for $m\ge2$ its first block is six counts higher
  in $j$ than the guide's block. This Q does not make an R. Already
  made A/B streams continue for unbounded $i$. The old V, P, and
  any Q continue for unbounded $j$. If $u_*$ is the selected arrival
  label, exactly $x-1-u_*$ product first blocks have $i=x$ and $j$
  greater than the selected index's $j$.
- **Reverse instance at the same index.** The reverse rule only
  outputs the arriving stream, which already holds by its predecessor
  or seed. Its cut changes no main made block.
- **Productive instance at a different index.** Its cut loses the
  child and exactly its descendant A/B streams under canonical parentage.
  Every selected arrival has the preceding selected product as its
  parent, so none of those descendants is selected and every pulse
  survives. Even cutting all product instances outside the selected
  sequence leaves the pulses and the selected A/B products.
- **Arbitrarily late removal of a whole kind.** If either A-to-B
  or B-to-A is cut at all but finitely many indices, the first missing
  selected instance stops the pulses. There are infinitely many
  selected instances of each kind, and the original seed knots and
  their streams survive the intervention.

In the uncut medium, every A and B stream is the arriving input at
every sufficiently large pulse. It makes a distinct new partner at
each, since the new labels are outside the earlier ranges. The family
of A/B streams thus witnesses every finite level of the
[closed level definition](../../LADDER-20261210-001/proof.md).
In particular the particular A/B products needed for the pulse sequence
belong to this family. Removing a selected occurrence eliminates both
its direct product and the later pulses that would have enabled its
further products. The claim is about the made blocks in this supplied
medium and its stipulated reading.

## 4. Repair by the next pulse or by the missing product

Let a selected cut at $z_m$ remain in place. Add any set of originally
made V pulses past $x=2^m$ as seeds. Such seeds still give a subset of
the original main-block closure. The missing $z_m$ product cannot
reappear, by the first-block and no-recovery argument above. At
every greater selected index, the canonical arrival descends from
this missing product. Therefore the selected guide test at every
supplied pulse past $x$ fails, and there is no new derived pulse
past $x$. In particular, adding $V(2x,0)$ alone does not yield
$V(4x,0)$. With any finite consecutive run of supplied pulses the
last pulse is the last one supplied.

Instead add the lost A or B first block at $z_m$ as the only extra
seed. In every original finite proof, replace any use of the cut rule
with this seed. This proves that the original made blocks are restored. The
restored closure cannot exceed the original because the seed was
made in it. The exterior-block completion argument then recovers
all original primary made readings. The reduced gadget retains
its altered allowed states.

## 5. Controls on the supplied choices

**Guide spacing.** Give G₀ and G₁ the primitive advances `(1,5)`
and `(1,7)` from their original seeds. The guide tests still work
only at the original residues, since all A/B blocks have
$j\equiv3i+2\pmod 6$. At a guide index with the wrong residue,
Q can first occur above the guide and never make R. This change
preserves every A, B and V block in the conclusion, including
after the selected cut or its repairs.

**Equal gaps.** Keep the two product rules, the A seed and A/B
advances. Read H at $j=6i-5$ from `H(1,1)` with advance
`(1,6)`. Use G₀ at $j=6i-1$ on positive odd $i$ (seed
`(1,5)`) and G₁ at $j=6i+2$ on positive even $i$ (seed
`(2,14)`), both advancing `(2,12)`. Use R₀ advancing `(1,2)`
and R₁ advancing `(1,-1)`. The other advances and the seed
`V(1,0)` stay as before. The sign proof with middle blocks still
applies. Only the selected guide can return at each $i$, and it
returns to H at $i+1$. The alternating A/B derivation guarantees
all these pulses, because the product made at a guide advances to
the other guide at $i+1$ and the V there reaches it. V streams start
at `(1,0)` and `(i,6i-5)` for every $i\ge2$.

Already at $i=3$, the selected A-to-B meeting at `(3,17)` is
redundant. A₀ met V at `(2,8)` and produced B there, which advances
to `(3,17)` directly. Cutting just the selected meeting at
`(3,17)` leaves the entire main-block closure, including every
later V stream. In addition every fixed A stream has smaller $j$ than
the first block of V for all sufficiently large $i$, so it has only finitely
many product first blocks resting on it here. The same bound holds
for its meetings with P, which starts at a higher $j$ than V. A V
stream has finitely many A/B encounters at its fixed $i$ and at most
one P first block resting on it. P, Q, and R each have at most one
stream resting on them. The children of B, G, and H have kinds
among A, V, P, Q and R. Every stream is therefore of level at most 2
in this equal-gap sample.

## 6. Bounded checks

The [closure check](check_supply.py) compares direct least-closure
propagation with the formula for every main first block, the selected
parent sequence, and the cut and seed controls. The
[recorded checks](check_results.json) use $i<W$ for $W=65,129,257$,
and $j<9W+3$. All advances
preserve or increase $i$. In these checks every made H, G, R, A,
or B block has $j\le 9i+2$, by the seeds, same-index meetings, and
their advances. V, P, and Q only increase $j$ until they meet
those kinds. The chosen bounds on $j$ thus retain the needed
blocks for these finite restrictions. The comparison reached all
nine pulses through $i=256$, selected cuts through $i=64$, and
256 V first blocks in the equal-gap sample.
