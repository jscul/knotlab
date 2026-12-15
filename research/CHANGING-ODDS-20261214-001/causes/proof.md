# Two private choices change the chances after the same offered birth

**Standard statement.** Four reachable starts have the same complete menu on
36 matched names. Two privately varied choices have a joint effect on the
probability that an unrestricted next birth separates an old meeting, and
on the probability that the following unrestricted birth separates a meeting
involving a surviving name from the first birth. Changing the first birth to
a legal rival with a shared payer changes those second probabilities.

**Nearest known result.** The earlier [two-contribution example](../../SELF-ORGANIZE-20261214-001/proof/joins.md)
established joint control of a specific offer after 18 prescribed births.
Here the measurement is a probability over every legal draw. The earlier
cut controls the whole current menu. The underlying rule and its
[two-letter test](../../EIGHT-MAKERS-20261211-001/proof/identities.md) are the same.

## Seven actual births from the seed

The seed pays (1,2), then (3,4), issuing the sixes 9–14 and 15–20. In the
first six pay (9,10), then (11,12) for A or (11,21) for B. In the second
six pay (15,16), then (17,18) or (17,33). Each choice spends names grown
in its own six. Fix one choice per family. All six interleavings of their
four births preserving each family's order are legal, including the orders
in which either family finishes before the other starts. The entire named
relation after those four births is identical in the six orders. The physical
check covers all 24 cases. The seventh birth
pays (13,19). Under a B choice the matching exchanges 12 with 21 in the
first family or 18 with 33 in the second. From here both draws are free.
The 36 available distinctions in each history offer all 630 pairs.

Draw an eligible name uniformly, then a legal partner uniformly. At either
draw an unordered pair in a complete part of size $s$, among $N$ eligible
names, has probability $2/[N(s-1)]$. A draw scores once if it separates
two unspent names that could meet immediately before that draw. The second
measurement on the receipt requires one survivor from the first draw's new
six and one survivor older than that draw. A separate measurement requires
the second payment itself to spend exactly one member of the first receipt
with an older name, and to separate any two survivors. The latter survivors
can be any two names available before the second payment.

All probabilities below include outside work. The last column is
$P_{AA}-P_{AB}-P_{BA}+P_{BB}$. Each event in this table is invariant
under renaming the history and its issued names together.

| Event | AA | AB or BA | BB | Mixed difference |
|---|---:|---:|---:|---:|
| First draw separates an old meeting | 4/5 | 163/210 | 473/630 | −1/630 |
| Second draw separates an old meeting | 8023/18837 | 80341169/191666475 | 3422412041/8279991720 | 1016881/1118917800 |
| Both draws separate an old meeting | 3208/12075 | 311563/1263735 | 1181134/5169825 | 11372/10758825 |
| Second draw separates a first-receipt name from an older name | 223/585 | 3202403/8333325 | 12661007/32727240 | −3589/6949800 |
| First draw separates an old meeting and the second separates a first-receipt name from an older name | 116/525 | 163369/769230 | 640117/3146850 | −367/935550 |
| Second draw pays a first-receipt name with an older name and separates an old meeting | 1043/10725 | 821306/8333325 | 678763/6818175 | −23416/74999925 |

The first row counts 504, 489, 489 and 473 of the 630 equally weighted pairs.
Exactly one matched pair has a nonzero mixed difference in its individual
first-draw score. It is (14,20), the other unspent original name from each
contribution. In AA it separates no old meeting. In AB, BA and BB the
**same pair** (22,34) loses its offer. Names 22 and 34 come from the first
birth inside each private six. This verifies joint dependence of a single
consequence of the join. Before the seventh birth all four menus are also
complete, on 32 names, and every one of the 496 draws has score zero. At the
checked cuts from 8 through 18 the part sizes already differ.
[All 13 cuts](prefixes.json) · [Full two-draw probabilities](seven.json)

## Change the payment and keep the weighting

Both (14,20) and the rival (14,5) have probability $1/630$ in every
start. The private choices change what this draw does. Its selection
probability is the same across the four histories. The rival uses an
unspent seed name in place of a name contributed
by the second private family. It preserves the meeting of 22 and 34 in AA
and AB, and separates that meeting in BA and BB. Draw two is completely
free in each row below. Its first receipt is 51–56 in every comparison.

| Earlier growth | Parts after (14,20) / after (14,5) | Chance of separating a first-receipt name from an older survivor after (14,20) / after (14,5) | Chance of paying one first-receipt name and separating old survivors after (14,20) / after (14,5) |
|---|---|---|---|
| AA | 40 / 40 | 10/13 / 213/260 | 12/65 / 27/130 |
| AB | 12 + 28 / 40 | 19/45 / 125/156 | 2/15 / 14/65 |
| BA | 12 + 28 / 12 + 28 | 19/45 / 89/180 | 2/15 / 1/6 |
| BB | 12 + 12 + 16 / 12 + 28 | 0 / 253/540 | 0 / 8/45 |

The mixed difference for join minus rival is $-118/1755$ in the
surviving-receipt test and $-10/117$ in the receipt-spending test. In AA
both alternatives leave every pair on 40 names offered. Their difference is
already $-1/20$ on the former test and $-3/130$ on the latter. Every
separation counted at draw two is a new loss. The table distinguishes the
choice of first birth within a fixed history from its interaction with the
two private contributions. The unconditional table above also includes all
628 other first choices. [Physical replay and permits](rival.json)

The first-receipt event allows which older name loses its offer to vary.
To test a stronger reading fix one receipt slot, one matched older name,
and require their meeting to be offered just before draw two in all eight
cases (four histories by two alternative first births). Compare (14,20)
with every shared-payer rival, 68 actual pairs in 16 matched classes.
For ten classes at least one old name meets this entry requirement. The
96 qualifying comparisons of a class and an old name all have zero mixed
join-minus-rival difference on losing **that one meeting**. Spending either
particular watched name counts as a failure of the event. This exclusion
covers the two draws from this seven-birth cut and these rivals. [All qualifying watches](physical.json)

## Exact count and checks

An unspent name occurs only in its issuing knot, or only in the seed for an
original name. Permuting the unspent members of one issue therefore preserves
the physical relation. After a birth this remains true of each issue's
unspent members, including the six just issued. In a single history it
suffices to take one representative per pair of issue groups. For a matched
calculation refine the groups by the four physical issues to which the
corresponding name belongs. A cross represents the product of the group
sizes, and a double represents the number of unordered pairs in its group.
Compute each actual successor and count the total weight of the eligible
second classes separately in that successor. Each first- and second-draw
mass sums to one.

The [factor calculation](prefixes.py) uses the two-completion law and
computes children of the paying part. Two old names lose an offer exactly
when they were in this part and appear in different children. The
[physical calculation](audit_rival.py) independently conjoins each primitive
and hides its two actual paid names. It tests for a missing word and its
two-letter flip in that relation. It builds partner counts and looks for
actual lost offers, without using the factor representation or its parts.
The 51 joint first classes refine 34, 35, 35 and 36 physical classes
respectively. Both calculations give the same whole probability table.
They use two earlier implementations in the same repository. This is
independent computation inside this study.

The pilot for one cut took 0.11 s. All 13 one-step cuts took 0.31 s and the
full two-step factor calculation took 0.55 s. One primitive rival pilot took
0.10 s. Both rivals in all four starts took 0.56 s. The complete independent
two-draw reconstruction took 12.33 s and used 150,956 KiB under a 512 MiB
cap. The scripts require standard Python and the cited repository files.
From this directory run

```sh
(ulimit -v 393216 && python3 -B prefixes.py {6..18} --output prefixes.json)
(ulimit -v 393216 && python3 -B prefixes.py 7 --next --output seven.json)
(ulimit -v 393216 && python3 -B audit_rival.py --output rival.json)
(ulimit -v 524288 && python3 -B audit_rival.py --all --output physical.json)
python3 -B check.py
```

These are finite unconditional continuations from four chosen starts.
The first seven operations, the matched choices and the event measured are
supplied. No rule selects a helpful pair after a start. No evidence here
determines whether a fixed loss continues indefinitely under free draws.
