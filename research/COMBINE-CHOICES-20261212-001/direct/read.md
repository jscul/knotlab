# Finding the waiting sixes without the replay's names

**Blind check.** Give the [reader](read.py) only the exact Boolean function of the missing words on the live names. It has no roster of earlier births, correspondence, bit string, or indicated old group. It determines the width from the support and uses the known schedule to bound the current comparison number. The replay identities enter only after it returns its sets. This tests identification of the old sources on the two actual routes. It does not enumerate the rule's other possible matches.

| Current names | What the program found on each history |
|---:|---|
| 400 | Both groups for report one |
| 600 | Both groups for each of the first two reports |
| 724 | Both groups for each of the first three reports |
| 776 | All six groups still identified just before the return |
| 948 | Only the disabled group for report one, both groups for reports two and three |

At 776 the reader returned the six names starting at 20792 and the six starting at 20926 for the first report. On **1100** their groups had sizes 22 and 24. The first was separate, the second able to deliver. On **0110** the sizes were 20 and 26, with the second separate. All six names of every reported terminal set agreed with the birth records. After the payment, the used group's identifying condition had disappeared on each route. [All readings](read.json) · [Physical receipts and controls](../direct_replay/check.md)

## Independent calculation

The Boolean diagram has an order of variables for efficient storage. The following passes do not rely on it to assign roles.

1. Compute the finest product on disjoint sets by recursion. For a nonconstant predicate branching on a name, peel off every identical whole factor of the two nonempty restrictions at that name. The rest with that name is one factor. Indeed any further independent factor would occur in both restrictions, since both are nonempty. If one restriction is empty, the forced name forms a factor and the others are those of the nonempty restriction. Omitted names are free. This induction also proves uniqueness. Re-multiply and compare the entire function. The largest factor is the continuing part. Its local factors are connected by possible two-name flips when the total is imposed. A product splitting any such flip across two factors would allow changing just one bit, contrary to fixed total. The same argument applies inside each separate part.
2. To implement the [parity removal test](identify.md) efficiently, try forgetting a single name of the largest part. Accept a resulting predicate only when imposing its known total gives the original exactly, each factor is bounded by $L=8k+22$, and there are $q$ complete ordinary mixed sixes with $5q>L$. On these cuts there are free letters before imposing the total, so some projection works. The threshold proof recovers the *same* predicate from the original for every qualifying choice. This tests the lift, without taking on trust that the tried name was free.
3. Among the full factors look for the waiting lengths and exact exchange classes. In the continuing part a waiting group starts with a two-place class, contains the designated number of fours, and ends with a class of six. Its separate counterpart has fours and a six. The incoming prepared three or four is distinct. In these inventories the shorter guards cannot supply the required widths. Compare the recovered terminal sets with the actual corresponding births. Repeat on the prepared cut as well as the four completed cuts.

The first two-comparison pilot took 2.88 s. Both full histories and ten readings took 34.01 s and 98,072 KiB under 1 GiB. The [primitive check](../../READ-THE-NEXT-SIX-20261212-001/primitive.json) also reproduced exactly from the 126 forbidden rows with the canonical checker. Run the source check from the repository root.

~~~sh
set -eo pipefail
part=research/COMBINE-CHOICES-20261212-001/direct
PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 timeout 200s prlimit --as=1073741824 -- \
  .venv/bin/python -B "$part/read.py" | cmp - "$part/read.json"
~~~
