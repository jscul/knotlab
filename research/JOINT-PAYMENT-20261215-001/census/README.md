# Independent free-payment census

The timed cuts zero through three produced 1, 1, 3 and 16 ordered weight
tables and 3, 18, 180 and 2,378 grouped two-draw choices. They took 0.03
seconds at 12,204 KiB peak resident memory. Cut five has at most 20 times
21 times the 16 cut-three tables before merging. Its per-table numerical
work might be tens of times larger than at cut three. The estimate for the
complete bounded census is under a minute. The separate 40-name control
has only one prescribed opening with at most 36 payer types on fewer than
six million exterior weight settings per projection. Budget up to a
minute for it as well. The complete run has a 120-second limit and a
1-GiB address-space cap.

## Results

| Free payments before the two observed draws | New loss, swap changes relation | Inherited absence, swap preserves relation | Inherited absence, swap changes relation |
| ---: | ---: | ---: | ---: |
| 0–2 | 0 | 0 | 0 |
| 3 | 83/24035 | 0 | 0 |
| 4 | 266597/52997175 | 890/2119887 | 110921/15142050 |
| 5 | 26759537603/5793566375520 | 57566065687/35066322799200 | 47031855593/2922193566600 |

The mass of a new loss under a preserving swap is zero at each of the six
cuts. The census includes 3, 18, 180, 2,378, 35,643 and 574,104 grouped
two-draw choices in order. All cuts have reach one and zero stop mass.
There is zero gain among second draws on old names. Every loss has a
same-part rival disjoint from both pairs that retains \(R\) for the same
named second pair. The receipt includes both kinds of fresh second draw,
all four old transitions by swap status, and joint rival flags.

The first witness comes after (1,2), (3,4), (5,9). Pay (6,15), then
(7,8). The pair (10,11) was a legal first alternative and would
have kept \(R\) for (7,8). The registered 40-name control also loses
\(R\) on the prescribed continuation and its (52,53) alternative keeps
it. The registered five-payment inherited control has \(R\) absent before
and after its first observed draw, which preserves the relation.

## Exact calculation

Each birth group remains invariant under permutations of its surviving
names. The input stores all missing weight tuples as sorted mixed-radix
indices, with no word multiplicity in the predicate. Projecting a payer
type accumulates a four-bit mask of the missing hidden fillings at each
unmarked weight tuple. A fresh weight is admitted to the missing table
exactly when every old filling allowed by the primitive is already
missing in that mask. Pair support and the status of each transposition
are computed separately by querying shifted weight tuples in the parent.
For each legal first draw the replay checks the implied fresh parity
support against the projected table. It projects the actual second issue
again on every loss and checks even-only support.

For two payers from one group there are \(\binom{s}{2}\) named choices.
For two different groups there are \(s_i s_j\). Degrees count all live
partners in each group. The price of one unordered named pair is
\((1/d_i+1/d_j)/N_+\), including both orders with \(N_+\) eligible names.
All prices are exact integers over a common denominator at each draw.
The code adds equal ordered weight-table states only with the sum of their
incoming probabilities. Both payers of an old second draw survive the
first. The same two original group roles therefore give the pretest for
their same named slots at the earlier cut. For rivals, available slots are
computed after reserving both \(q\) names and, for disjointness, also both
original \(p\) names. Rival mask 15 means all four tests passed. No rival
multiplies the mass of the observed loss.

An independent direct evaluation for the named witnesses fixes every
unmarked old letter, extracts all sixteen fillings of the four marked
names, and tries each fresh weight by the primitive. Weight symmetry
gives the same answer for every full unmarked word of a tested weight.
If a preserving first pair gave an old equal-section witness for \(q\)
while \(p\) was opposite, swapping \(p\) would give the other opposite
completion at both settings of \(q\). A fresh mixed even word would then
keep an equal section for \(q\). A loss under a preserving swap would
have to lack all those opposite witnesses. The census ends at five free
payments, with no conclusion about later cuts.

The finished census and both named controls took 3.68 seconds with
222,636 KiB peak resident memory. Compile without disabling assertions.

~~~sh
cd research/JOINT-PAYMENT-20261215-001/census
g++ -std=c++23 -Wall -Wextra -Wpedantic -O2 $(python3-config --includes) check.cpp $(python3-config --embed --ldflags) -o .check-bin
timeout 30s prlimit --as=536870912 ./.check-bin 3
timeout 120s prlimit --as=1073741824 ./.check-bin 5 --controls
~~~

[Replay code](check.cpp) · [Pilot](pilot.txt) · [Full exact receipt](receipt.txt)
