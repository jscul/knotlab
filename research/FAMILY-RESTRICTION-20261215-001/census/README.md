# Independent census of a common final birth

The pilot checked the named one-payment projection, both four-payment
controls and complete one- through three-payment layers. It handled
1, 3 and 18 grouped single tapes and 67 grouped matched comparisons
through three, in 0.04 seconds at 14,664 KiB peak resident memory.
The last layer has at most ten next ways per grouped prefix. Allowing
ten times as many matched rows and tens of times more projection work
gives a conservative full estimate under 20 seconds. The full run is
limited to 45 seconds and 1 GiB of address space.

## Bounded result

No suppression occurred, even if a tape was required to work only
at odd entrance. Every legal odd-entrance tape through four
payments ends with all 62 mixed words on its final issue. The
ordinary four-payment control yields exactly the 30 mixed even
words at even entrance and all 62 at odd entrance. The substitute
yields all 62 at either entrance. Thus there is a copy response
and an always-positive response in the class.

| Payments | Named tapes legal at odd entrance | Named tapes legal at both | Grouped tapes legal at both | Ordered named comparisons | Both replace all six |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 15 | 15 | 1 | 0 | 0 |
| 2 | 675 | 675 | 3 | 4,320 | 0 |
| 3 | 61,425 | 61,425 | 18 | 1,179,360 | 0 |
| 4 | 9,398,025 | 8,680,905 | 155 | 323,667,360 | 542,160 |

The grouped comparison counts are 0, 3, 64 and 1,112. There are
23 grouped comparisons with complete replacement on both sides
at length four. The earlier lengths yield none. There are
1,144,800 unequal readings at length four, including 64,800
that replace all six on both sides. In all unequal cases one
alternative copies and the other makes the output positive at
both entrances. No candidate supplies the required suppression,
with or without complete replacement.

For example, in local names starting at 1–6, pay (1,2), (3,4),
then (7,13) or (7,8), and finally (5,6) on both. The first
alternative copies and the second is always positive. Both spend
every original name and issue the last six on the same literal
pair. Both alternatives give all mixed words on the final issue
at odd entrance. The changed partners arose in different births
on the first alternative and the same birth on the second.

## Coverage

Each old exterior fixes the entrance parity of the intact six.
The two missing tables at this entrance are therefore the mixed
even or mixed odd words. The local calculation uses a tensor of
exact counts by birth group. For every full surviving weight
tuple and fresh weight it tries all four actual hidden
fillings against the old relation and the primitive. It compares
the first projection with explicit named words. The complete
weight set of an output is the full set of its possible words up
to arbitrary permutations of that issue's slots. No eligibility
test depends on any assigned word.

A common prefix uses one unordered pair per payment. At the one
changed step the count selects a common payer and two distinct
ordered partner slots. Both legal alternatives issue the same
chronological names. The entire suffix draws from the intersection
of actual surviving names, carrying the same pairs on both paths.
Assignments to slots in the same birth have identical weight
transitions, and their exact multiplicities are multiplied.
This preserves which changed partner remains alive on the
opposite path. Such a partner can never pay in the common suffix.
If it started in the original six, complete replacement of both
is impossible. The census tests this fact without discarding those
comparisons from the weaker screen.

The comparison counts order the two alternatives and leave the
two payers at each individual meeting unordered. For example,
at length two there are \(6\cdot5\cdot4\) ordered changes at the
first payment and \(\binom92\) possible shared final pairs. All
4,320 pass the stated legality filter. At length four the
ordered legal comparison counts by changed payment are 44,431,200,
102,124,800 and 177,111,360. The receipt gives counts before
screening for output and marks complete replacement separately.
These are configuration counts. No candidate required a
full-draw price or a further reach and transfer test. The result
exhausts the prescribed bound and gives no claim beyond four
payments.

The finished capped run took 0.52 seconds with 26,992 KiB peak
resident memory.

~~~sh
timeout 30s prlimit --as=536870912 python3 -B research/FAMILY-RESTRICTION-20261215-001/census/census.py 3
timeout 45s prlimit --as=1073741824 python3 -B research/FAMILY-RESTRICTION-20261215-001/census/census.py 4
~~~

[Census code](census.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
