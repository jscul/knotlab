# Independent census of common fillings

The pilot ran the fixed one-companion and same-second-parent controls,
then complete cuts zero through two. It covered 1, 1 and 3 ordered
birth-group tables with 1, 9 and 108 grouped placements. It took 0.04
seconds at 15,704 KiB peak resident memory. Cut four can have at most
3 times 10 times 15 ordered tables before thinning and merging, with
up to 225 grouped placements each. The per-placement scan can also
have a larger count table. Allocating 20 times the pilot cost per
placement gives an upper working estimate of about 12 minutes under
that deliberately loose table bound. At the observed smaller
representative counts a second timing at cut three is needed before
deciding how much compute to use at cut four. The next pilot has a
30-second wall limit and a 512 MiB address-space cap.

The cut-three pilot took 0.06 seconds at 15,628 KiB and covered 16
tables and 1,580 placements at that cut. There can now be at most
16 times 10 or 160 distinct cut-four tables, with at most 225 grouped
placements each. Allowing a further factor of ten in per-placement
cost gives a projection of about 14 seconds. The full calculation is
limited to 45 seconds and 1 GiB.

## Results

| Prior payments | Named histories | Ordered tables | Grouped placements | Named placements |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 420 |
| 1 | 28 | 1 | 9 | 83,160 |
| 2 | 1,848 | 3 | 108 | 20,180,160 |
| 3 | 221,760 | 16 | 1,580 | 6,446,563,200 |
| 4 | 42,134,400 | 123 | 26,487 | 2,686,320,806,400 |

Every-three without all four first occurs at cut three. No such
placement at any checked cut passes both post-payment single tests.

| Prior payments | Raw separation | Raw and two legal payments | Raw and both single tests | Raw and rival | Mass of raw and legal with rival |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0–2 | 0 | 0 | 0 | 0 | 0 |
| 3 | 23,950,080 | 23,950,080 | 0 | 23,950,080 | 9/4370 |
| 4 | 49,451,109,120 | 6,317,740,800 | 0 | 49,451,109,120 | 1741/1211364 |

All raw placements admit both equal-filling tests before the payments.
Among the raw placements that pay both pairs, half pass only the
first-issue test and half pass only the second-issue test. The count
for each side is 11,975,040 at cut three and 3,158,870,400 at cut four.
The remaining raw placements at cut four refuse the second pair.
The unconditional masses of an all-four case, including both draws
and their competitors, are 5/22, 3/8, 499/1045, 105113/192280 and
63668376313/107266282200 at cuts zero through four. The mass of a
fully matched raw case is zero at each cut. Each cut has reach one
and zero stop mass.

After the one-companion control's five payments, the actual masks are
0, 7 and 14. Both pairs pay and both single tests work separately.
The registered rival supplies mask 15 with the identical second pair.
Both histories reach the same eighth trial with (50,81) alive. The
trial succeeds on the rival alone.

A raw example at cut three starts with (1,2), (3,4), (5,9). Take
(6,7), then (10,15). Masks 7, 11, 13 and 14 occur, and 15 is absent.
The joint parity support is (0,0) and (0,1), so only the second issue
passes its single test after both payments. With (6,11) as first pair,
the identical (10,15) can pay with all four parity sectors. The receipt
also gives raw examples with the reverse single-test outcome and with
outright refusal of the second pair at cut four.

## Method and limits

The C++ scan starts with missing weights 2, 4 and 6 and applies the
primitive directly. A surviving weight tuple and fresh weight are
missing exactly when none of the four candidate hidden fillings
makes both the old relation and the primitive true. The same
calculation uses an unmarked tuple and all sixteen named fillings to
score each \(q,p\) placement. The four equal settings give one mask at
that tuple. All missing-weight tables are invariant under permutation
within each living birth group, giving exact coverage even when marks
share a group. Old names from separate parts remain in the global
scan. Exact ordered tensors are merged by adding their named history
counts and incoming draw weights.

A joint parity sector requires both corresponding fillings of \(q\)
and both of \(p\) at the one unmarked tuple. As a separate check, the
named controls and raw examples are replayed with sequential literal
projection, which agrees on the absent or present sectors. Every
resulting exterior admits either all or none of the mixed words in a
parity sector. A literal local replay of the known four-payment test
confirms three payments at either entrance parity, with a fourth
payment only at odd entrance. When an odd first-issue sector exists,
the seventh prefix keeps the trial names alive and the eighth trial
requires the joint odd sector. For a rival we choose any full-mask
first role compatible with the same reserved second-pair slots. The
first pairs may overlap. The abstract mask controls accept four
distinct triple masks, reject removal of one, and classify a full mask
as supporting every three without being a raw separation.

Group slot counts use unordered distinct slots for each pair and are
multiplied in the order \(q\) then \(p\). The second count is formed
after reserving \(q\)'s slots. Python computes exact probabilities
from every actual partner count and eligible population, including
draws with fresh second payers. The sum of the old, mixed and fresh
second-draw weights and stop weights equals the incoming reach at
each complete cut. The histogram in the receipt gives the observed
mask sets by named placement count. No cuts beyond four were run.

The full replay took about 1.2 seconds and peaked near 16 MiB.

~~~sh
cd research/TWO-CHOICES-20261215-001/census
g++ -std=c++23 -Wall -Wextra -Wpedantic -O2 enumerate.cpp -o .enumerate
timeout 30s prlimit --as=536870912 python3 -B price.py 2
timeout 30s prlimit --as=536870912 python3 -B price.py 3
timeout 45s prlimit --as=1073741824 python3 -B price.py 4
~~~

[Literal scan](enumerate.cpp) · [Exact pricing](price.py) · [Receipt](receipt.json)
