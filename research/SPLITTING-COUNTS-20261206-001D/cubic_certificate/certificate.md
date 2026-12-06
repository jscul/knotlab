# Balanced splitting in the two cubic rosters

The supplemental bounds for the minimum balanced splitting count are
**34–45 at round 12** and **159–210 at round 28**. The original analysis
gave 17–70 and 25–362. Round 28 therefore requires at least 114 more
removals than round 12. The calculation uses the same written knots and
the original cap. The exact minima remain open.

## Two deletion witnesses

The three integer labels of a knot in the published construction are
nonnegative and sum to at most the round $t$. The knot introduces three
distinctions. A distinction is held by its introducing knot and by the
knot obtained by increasing one label by one, if that knot exists.
At the last round the three introduced distinctions are loose.
The labels certify the physical incidence after growth.
[Cubic construction, section 2](../../../proofs/CUBIC-FROM-A-KNOT-20261117-001/CUBIC-FROM-A-KNOT-20261117-001-P001_local_growth/proof.md)

Take the knots whose first label is at least $k$. Remove every distinction
shared across this choice. A removed distinction has holders with first
labels $k-1$ and $k$. Its other two labels sum to at most $t-k$.
This gives exactly $\binom{t-k+2}{2}$ removals. All three distinctions
introduced by each chosen knot remain, since increasing a label keeps the
knot in the chosen group. This accounts for $3\binom{t-k+3}{3}$
surviving distinctions on that side.

| Round | Original distinctions | Cap | $k$ | Removed | Surviving component sizes |
| ---: | ---: | ---: | ---: | ---: | --- |
| 12 | 1,365 | 910 | 4 | 45 | 825, 495 |
| 28 | 13,485 | 8,990 | 9 | 210 | 8,655, 4,620 |

The checker derives the labels from first occurrences and shared identities
in the registered ordered rows. It compares every shared and loose
incidence to the stated construction, checks the observed incidence hash
and independently counts the components by walking the surviving written
knots. Every surviving distinction in a row remains joined to every other
survivor in that row. The round-12 register has 1, 36, 198 and 220 knots
of arities 3, 4, 5 and 6. Round 28 has 1, 84, 1,134 and 3,276.
The listed deletions witness upper bounds.
[Checker](check.py) · [Physical deletion lists](witnesses.json)

From the repository root, replay both deletion lists with
`python3 -B research/SPLITTING-COUNTS-20261206-001D/cubic_certificate/check.py`.

## Lower bound

Let $M=\binom{t+3}{3}$ be the number of knots. There are $3M$ physical
distinctions and the cap is $2M$. After any feasible removal of
$d$ distinctions, collect the surviving components into two groups of at
most $2M$ distinctions each. To see that this is possible, let $s=3M-d$.
If $s\leq 2M$, one group suffices. Otherwise, use any component of size
between $s-2M$ and $2M$ as one group. If all components are smaller than
$s-2M$, add whole components until their sum reaches $s-2M$. That sum is
below $2(s-2M)\leq 2M$ and its complement also fits.

Every holder with a surviving distinction belongs to one group, since the
survivors in a single written knot are mutually joined. Assign a holder
with no survivors either group. Every distinction shared between opposite
holder groups has been removed. Write $h\leq M/2$ for the number of
holders in the smaller holder group. The larger holder group introduced
$3(M-h)$ distinct physical names. At most $2M$ of them survive, so
$d\geq M-3h$.

Consider the section consisting of the holders with first label $t-m$.
Their other labels form $T_m=\{(b,c): b,c\geq0,\ b+c\leq m\}$, of size
$N_m=(m+1)(m+2)/2$. Suppose $x$ are in the chosen group. Let $q$ count
the shared distinctions within this section whose holders are in opposite
groups. Then

$$
q\ \geq\ f_m(x)=\min\{j\geq0:j(j+1)/2\geq\min(x,N_m-x)\}.
$$

For the proof, reflect the two group labels by $(b,c)\mapsto(m-c,m-b)$
to fill the index set $\{0,\ldots,m\}^2$. The reflection duplicates every
pair counted by $q$. At most one group has a full row, since by reflection
it also has a full column and that column meets each row. Choose a group
with no full row. It occupies $r$ rows and, by reflection, $r$ columns.
Each of these rows and columns has at least one change of group, giving
$2q\geq2r$. The group occupies at most $r^2$ entries, with at most $r$
fixed by reflection. In the original $T_m$ it therefore occupies at most
$r(r+1)/2$ entries. The smaller group in $T_m$ has at most this many as
well.

Between $T_m$ and $T_{m-1}$ each pair of equal $(b,c)$ labels in the
common domain has exactly one shared distinction. If the counts are $x$
and $y$, then at most $m+1$ of the $x$ entries can be outside that domain.
At least

$$
g_m(x,y)=\max(0,\ y-x,\ x-(m+1)-y)
$$

physical shared distinctions between the two sections must be removed.
All within-section and between-section contributions count disjoint
physical distinctions.

Let $F_m(h,x)$ be the minimum sum of these integer lower bounds over
sections $T_0,\ldots,T_m$ containing $h$ holders of the chosen group,
with $x$ in the last section. Start at $F_0(0,0)=F_0(1,1)=0$ with other
entries infinite. The recurrence for $m\geq1$ is

$$
F_m(h,x)= f_m(x)+\min_{0\leq y\leq N_{m-1}}
    \bigl(F_{m-1}(h-x,y)+g_m(x,y)\bigr).
$$

Minimizing $\max(M-3h,\min_x F_t(h,x))$ over $0\leq h\leq M/2$ gives
34 at round 12 and 159 at round 28. The calculation retains only how many
holders belong to each group in each section. The cost of a particular
placement within a section can be higher than its lower bound. Achieving
the full bound would require placements compatible between all sections
that leave both groups within the balance cap.

The integer checker compares the within-section inequality against all
1,098 group assignments through $m=3$, and its fast transfer against the
literal recurrence through rounds 3 and 6. A second implementation
computed both registered answers by taking separate minima for
$y<x-(m+1)$, $x-(m+1)\leq y\leq x$ and $y>x$. Running the retained
checker for both registered rounds takes about 1.5 seconds.
[Integer recurrence](slices.py)
