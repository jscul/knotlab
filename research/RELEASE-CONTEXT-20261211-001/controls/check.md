# Exact letter counts at a released pair

Start with the eight-place odd-or-constant seed on `0–7`. Spend `(0,1)`
in a double introducing `8–13`. Then spend `(2,8)`, `(3,9)`, `(4,10)`
and `(5,11)` in that order. Each write supplies six fresh names, allocated
consecutively from 14. All six projected prefixes pass K1–K3.

There are 28 names available after the fourth single, including the
released pair `(12,13)`. Exactly 14,776,320 of the $2^{26}$ assignments
to the other names force equality. All four values are possible at each
of the remaining 52,332,544 contexts. One independent check retains
`(12,13,6)`, fixes the other available names, and gives the original
physical clauses after substituting those pins to `knotlab`. The
six allowed words in that order are `000,001,011,101,110,111`, and the
projected reading passes K1–K3. [Raw counts and pins](results.json)

## The weighting changes the observable

A forcing context contributes two distinct allowed exterior words, while
a free context contributes four. Thus uniform held letters force with
probability $7215/32768$, while uniform distinct allowed exterior words
force with probability $7215/58321$. The physical routes count every
complete solution, or multiply each completion by the reciprocal of the
number of available extensions. There are 32 extensions with mixed
inputs and 33 with equal inputs. Multiplying by 1,056 per birth makes the
successive weights integer, including a factor of 33 for mixed inputs
and 32 for equal inputs.

| Letter weighting | Probability that the sampled context forces | Probability of equality given a free context |
| --- | ---: | ---: |
| Uniform distinct allowed exterior words | 0.123712 | 0.500000 |
| Uniform complete assignments at release | 0.200572 | 0.384339 |
| Successive uniform completions | 0.200465 | 0.384258 |
| Uniform complete assignments through two writes in a disjoint factor | 0.197391 | 0.386781 |
| Uniform complete assignments through the write that spends the pair | 0.203609 | 0.391646 |

In every row the observation is the same six-knot exterior. In the two
later-cutoff rows, future values are summed over. The reported successive
sampling probabilities and distance distributions on that earlier
exterior agree exactly across all three cutoffs. The decision diagram
counts agree with a separate enumeration
of all 1,024 assignments of the shared names, grouping exterior words
by the number of ones at each holder. Multiplication by the binomial
counts recovers the totals for distinct words. This enumeration also
checks the complete-assignment cutoff that spends the pair by
multiplying earlier solution counts by 33 or 32.

Among free contexts, uniform complete assignments favor equal pair
values in 18,778,132 contexts, mixed values in 33,554,400, and tie in 12.
Successive sampling favors equality in the same 18,778,132 contexts
and favors mixed values in the other 33,554,412. For a concrete pair
of contexts, hold just `14,20,26,32` at one and every other held name
at zero. Equality has probability $65/67$ under uniform complete
assignments and $33/34$ under successive sampling. Changing only name
`6` to one leaves all four pair values possible and changes these
probabilities to $1/33$ and $2/67$. Uniform distinct words give $1/2$
at both settings. These are conditional preferences among possible
values at a single context. The unconditioned pair sign means are
$7215/58321$, $1117793/71438437$ and $1/65$ for the first three rows of
the table, respectively. All three are positive. The two physical
weightings favor mixed values when this particular fixture is restricted
to all of its free contexts.

## Exact minimum changes

From the projected missing set, form successive Hamming neighborhoods
by forgetting one chosen name and taking the union over choices.
This gives full distance counts under each weighting. Direct enumeration
of physical assignments and shortest changes on exterior words agrees at
each of one, two and three knots. At the release, the minimal number of
changes to force the pair from a given context is between zero and six.
For any exterior word its distance to the missing set is exactly that
context distance plus one if the pair is equal. The checker verifies the
identity at every radius, and the saved results give counts by distance.

The six holders in the release fixture each give a one-holder test.
Pinning its exterior names all to either one value makes every resulting
exterior word possible. Along the paired chain, take each endpoint and
disjoint pairs of neighboring interior holders. Either choice of constant
at each of the two interior holders rules out a missing word independently
of all the other values. Pinning just one such interior holder does leave
some missing words. We also check all earlier input values at each
participating nonseed holder. There is an allowed fresh tuple realizing
its required pins in every case. Whenever $k$ of these tests hold on
disjoint names, the exact distance is at least $k$.

At every one of seven writes in the paired chain through eight knots
and seven in the release history followed by the two disjoint writes,
the exterior distance never decreases along a physical assignment.
This compares the old and new distances at the same assignment over
their union, using the actual written knot. The context distance to
forcing `(12,13)` is also nondecreasing in the two writes after release
that keep it available.

For the one-write comparison, any later missing word must give an old
missing word for every input pair the new knot allows at those fresh
letters. If the fresh letters agree with the sampled ones, use the sampled
input pair. Otherwise K2 allows one sampled input to be kept, so the cost
of any change to the other input is at most the cost already paid on
fresh letters. If the watched pair stays available, the same comparison
ignores its two letters on both lists.

In the six-knot pure odd-parity control, the projected exterior is a full
parity class. Every allowed word has distance one, and every setting of
the other names constrains the pair.

## Replay and bounds

From the repository root, run

```bash
set -o pipefail
/usr/bin/time -f 'pilot %e s %M KiB' timeout 45s prlimit --as=536870912 -- \
  .venv/bin/python -B research/RELEASE-CONTEXT-20261211-001/controls/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 100s prlimit --as=536870912 -- \
  .venv/bin/python -B research/RELEASE-CONTEXT-20261211-001/controls/check.py \
  | cmp - research/RELEASE-CONTEXT-20261211-001/controls/results.json
```

The two-knot pilot took 0.04 seconds and about 16 MiB peak resident
memory. The full run took 1.89 seconds and about 138 MiB. All histories
and later cutoffs are fixed finite fixtures. The asymptotic bounds and
their interpretation for an infinite fixed order have separate proof.
[Finite evidence](results.json) · [General bound](../freedom.md)
