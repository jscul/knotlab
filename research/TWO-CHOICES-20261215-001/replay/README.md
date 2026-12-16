# Independent exact payment replay

The pilot rebuilt the 20-name opening from the seed, replayed the CC
preparation in XY order and paid the first two C-side meetings. It checked
the complete compatibility menu against literal weight tables at each
pilot cut. The run took 0.09 seconds at 20,972 KiB. The full calculation
has at most 280 priced stages. Linear extrapolation from the nine pilot
stages allows a few seconds, with more time available for later tables.
The full run uses a 45-second limit and a 1-GiB address-space cap.

## Results

The three opening payments cost \(1/28\), \(1/66\) and \(1/120\).
The two named choices and then the named receivers \(q,p\) cost
\(1/190\), \(1/276\), \(1/378\) and \(1/496\) after that opening.
These four prices apply in order to all eight preparations.

| Earlier choices | Companion names left with the four receivers | Common exteriors for \(J\) | Combined ordered record at 36 |
| --- | ---: | ---: | ---: |
| CC | 0 | 0 | 0 |
| CO | 1 | 0 | 0 |
| OC | 1 | 0 | 0 |
| OO | 2 | 1,937,376 | 9/114032334868291840 |

Each single test costs \(1/80920840\) on every arm. Withholding the fourth
first-side payment allows the remaining record on every arm at
\(3/812447661225200\). Replacing it by the last source name and the second
name of its still living E issue allows the full-length record on every
arm at \(1/109192965668666880\). These are conditional prices from the
specified 36-name stage. The full positive price starting at the seed for
one specified OO choice order, the named receivers, and the combined
record is \(1/27625164935362914257453187072000\).

The common seven-payment record has positive price throughout. The same
last candidates, (50,81), are alive on each arm, with 64 eligible names at
that draw. They have degrees 11 and 5 and are refused on CC, CO and OC.
On OO they each have degree 41 and the anonymous final offer has six
matching slots. There is no stop. The X and Y issues are never used as
payers after their births in these prescribed histories.

Just before each choice, its partner can exchange with its marked
receiver precisely on the C arm at that choice. The actual two payers
change the relation when exchanged in all eight preparations. The after-
choice table consists of six mixed birth groups with odd combined parity.
The two receiver pairs lie in the same birth group. A common setting for
all four equal fillings must keep this group mixed even when all four
receiver letters are zero and when all four are one. Two remaining
companions are therefore necessary and can be made opposite. The other
groups can fit the total parity with a single shared setting. The two
one-companion arms have different choice identities and the same
obstruction. Each choice changes the joint offer with the other fixed to
O. This comparison supplies a common companion count that explains the
permission. It gives no independently controlled storage of both earlier
answers.

## Method

The earlier literal projector is applied from 1–8 through both receiving
payments. The complete resulting relation is compared with a product
conditional on the two issue parities at each exterior weight tuple.
Each internal payment updates the chosen family for both parities and
removes sectors whose local missing table becomes empty. Menus include
all pairs of groups. For a cross-family offer, a one-letter shift must
be supported by each family's two parity tables and the same corresponding
exterior-sector transition. The small literal menus and the parity
factorization agree on initial and pilot cuts. The two orderings match
under a single renaming that exchanges the X and Y issues by their
producers. Every other choice of interchangeable slots has the same
weight predicates and degrees.

Every exact price sums the two orientations with the actual eligible
population and partner counts. Each anonymous step checks all competing
groups before matching the registered origins. An independent slot
count gives 15, 6, 12 and 6 choices for a successful block. The E
substitute has five at its fourth step because one E slot was already
spent. The code records all per-step degrees, probabilities, slot counts
and departures. A prespecified named preparation has no multiplicity
and neither order is pooled with the other.

The final rerun took 0.07 seconds for the pilot and 0.72 seconds for the
full replay, at 20,716 and 24,700 KiB respectively.

~~~sh
timeout 25s prlimit --as=536870912 python3 -B research/TWO-CHOICES-20261215-001/replay/check.py --pilot
timeout 45s prlimit --as=1073741824 python3 -B research/TWO-CHOICES-20261215-001/replay/check.py
~~~

[Code](check.py) · [Pilot](pilot.json) · [Exact receipt](receipt.json)
