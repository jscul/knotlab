# Independent permission and full-relation replay

The pilot priced all three matched rivals, both stronger
openings, their registered (7,33) control, and the (45,33)
substitute. It compared complete missing relations and checked
the resulting menus. The run took 0.04 seconds at 17,004 KiB.
Adding the other two controls calls for at most four more
small affine comparisons, so a one-second estimate has
adequate margin. The full run is limited to 30 seconds and
384 MiB of address space.

## Two surviving R names and intact U

The three matched alternatives share a named prefix price
\(1/42134400\) and a prefix origin price \(3/836\). At the
24-name decision they all cost \(1/276\) by name.

| Earlier alternative | Its origin price | (16,6), named / origin | (14,6), named / origin |
| --- | ---: | ---: | ---: |
| (13,5) from R | 2/69 | 0 / 0 | 1/294 / 1/98 |
| (15,5) from U | 2/23 | 1/350 / 3/70 | 0 / 0 |
| (21,5) outside substitute | 2/23 | 1/378 / 1/21 | 1/378 / 1/63 |

After the R, U and outside alternatives the parts have sizes
(22,6), (26,2) and (28). All 28 names are eligible. The
first two alternatives have different remaining birth-group
size lists, so a size-only description can distinguish the
preparations. The outside substitute gives both offers. These
are tests on fresh copies at each cut, leaving the identical
later candidates alive on all arms.

The relevant general form of the missing relation is
\(M(U)B(z,\pi(R)+\pi(U))[M(R)\lor\pi(U)=0]\), where \(z\)
contains all outsiders and \(M\) means mixed. The first
double gives this form because drawing both old equal fillings
needs the four R letters themselves to mix. An outsider-only
payment changes \(B\) while preserving the form. A single
R payment projects \(B\) through the two old fillings and
shortens the R mixing condition. These statements use the
same setting of all survivors in both fillings. This proves
the form without a special earlier history or an absence of
intervening outside work.

At two remaining R names, another R single cannot vary its
outgoing letter while keeping a one-name remainder mixed,
so the successor has U even. U then forms its own fixed-even
part. If U instead pays a single, any constant R would
require U even in both of the old fillings, although those
fillings toggle one U letter. Thus R is mixed and its two
names form a fixed-odd part. An isolated part can permanently
lose outside offers, so any subsequent touch of the affected
group uses two of that group. The calculation proves an
implication when the stated touch occurs.

For a specified outsider, the prerequisite for a cross to
either group is a one-letter outside change that shifts the
parity index of \(B\) at a fixed setting of its other names.
For an R single fit the parity by keeping U even. For a U
single keep R opposite and the unchanged U letters mixed.
This gives the same possible outsider partners for each of
the two R and six U names. When the first touch of the union
is an external single, its R and U shares are \(1/4\) and
\(3/4\). The shares also hold after summing over disjoint
prefixes of unrelated payments before that first touch.
The calculation conditions on an external single being
first, rather than including a double or a cross between R
and U. At the matched 24-name cut the two next-draw external
masses are \(8/69\) and \(8/23\). At each stronger cut
before (6,27) they are \(4/45\) and \(4/15\).

## Equal group counts with different parent assignments

Both eight-payment prefixes have named price
\(1/1373598860046336000\) and origin price \(5/350487984\).
The live names, chronological issue ages, sizes of the living
groups and both original double flags agree. Which original
double supplied issue 27–32 differs. When the double on
15–16 is first, the later (6,27) spends from its output and
isolates (19,20). In the other order it spends from the other
double's output. This parent assignment explains the difference
while using less than the complete earlier history. The
origin tape preserves the parent assignment, even where the
earlier prices match.

| Later test | Double on 15–16 first | Double on 21–22 first |
| --- | ---: | ---: |
| Direct (12,19) by name / origin | 0 / 0 | 1/740 / 3/370 |
| Registered (7,33), or registered (7,39) | 0 / 0 | 0 / 0 |
| Repair (45,33) or substitute (45,39), by name / origin | 1/700 / 9/175 | 1/740 / 9/185 |
| (12,19) after (45,33) | 0 / 0 | 0 / 0 |
| (12,19) after (45,39) | 0 / 0 | 1/902 / 3/451 |

The registered 7 controls both refuse because (7,8) is already
a separate part. They write no issue. After the paid (45,33)
control, both earlier double outputs have been used and
the full missing relations agree under the identity on live
names. After the equal-length (45,39) substitute the full
relations differ. The offered literal positive branch
through (45,39) and then the trial costs
\(1/916849767103728353280000\) from the initial eight.
The corresponding complete origin price is
\(9/1949530996336\). All prefixes and conditional prices,
including offered trial prices with their slot multiplicities,
are in the receipt. Every tested cut has zero stop mass.

## Verification

Backward whole-parity queries give each named permission and
the complete-part menus. An independent affine calculation
also computes the full missing relation. Each spent pair is
undone with a free orientation bit, using the parity of its
issued six to determine the other bit. For each original or
issued group, elimination tests whether any orientation can
make it constant. At a fixed vector of surviving group
parities, this gives an exact set of allowed weights for
each group. The product of those sets denotes every missing
word in that parity sector. Comparing the products over
every sector tests equality of the full relations, and a
differing row supplies a named witness. The receipt preserves
such witnesses before the stronger control and after the
paid substitute. The affine sectors also reproduce the
backward menus at the comparison cuts.

The full run took 0.05 seconds at 17,020 KiB peak resident
memory.

~~~sh
timeout 30s prlimit --as=402653184 python3 -B research/HIDDEN-PARITY-20261215-001/replay/check.py --pilot
timeout 30s prlimit --as=402653184 python3 -B research/HIDDEN-PARITY-20261215-001/replay/check.py
~~~

[Replay](check.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
