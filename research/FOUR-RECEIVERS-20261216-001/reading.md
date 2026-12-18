# The paid readings on four intact issues

**On copies of the two collected cuts, reading U and then P is refused at P's last trial on the first history and pays on the second. Reading U and then Q does the reverse, and reading U and then R pays on both.** Each individual reader also pays alone on its own copy on both histories. The same last pair is tried on both histories, alive and at the same population. The histories first differ in permission just after the U reader, before any payment in P or Q (names matched by birth rank; matched by lineage, U then P on the first history and U then Q on the second agree in every menu, permission and price at every step). Every price below is exact and counts every competitor in the whole population. Rows that may interleave with outside draws are priced separately from rows that must be consecutive. The challenges added before the freeze all came out as predicted. The second history is the first with independent payments taken in another order and renamed by birth rank ([collection](collection.md#one-history-in-two-orders)). So each contrast below is also a contrast inside one history: reading U with the issue of V's doubled lineage, against reading U with another issue. [Code](read.py) · [Output](read.json) · [Challenge code](challenges.py) · [Challenge output](challenges.json) · [Collection](collection.md)

**Checked independently** ([note](review/internal.md)): holds with fixes, none a block, folded in below. The check recomputed every price, refusal and record chance here by its own methods with no disagreement. The fixes say which naming each difference uses, and why outside draws leave the family alone. The reader's hypotheses, as stated by the referee of the study that introduced it, are added and checked against the schedules here.

## The readings

The reader is the registered four-payment odd test. It doubles the issue twice, pays its fifth name with the first name of the first new issue, then tries its sixth with the first name of the second. It works on an issue exactly when that issue can be odd. Its hypotheses, as the independent referee of the study that introduced it states them ([decision record](../ANCESTRAL-USE-20261215-001/decision.md#after-the-referee)): the six must be an intact issue; the rest of the state is arbitrary and may tie the six's parity to other names; and no payment between the reader's four payments may use a name of the six or of the reader's own births. A completed reader leaves exactly those settings of the other names at which the six admitted an odd word. So it selects among the settings of the rest, which is why a second reading on the same copy can differ from a reading on a fresh copy. These hypotheses hold in every reading of this note (checked against the schedules). Each reader acts on an issue whose six names are all living: U, P, Q or R at collection, the second issue after the U reader, the newest issue in the AB-last control, and U and the V-derived issue in the free-sign rows. Each reader's four payments are consecutive in its schedule (`prepare.Plan.reader`), so no payment comes between them. In the family prices, the outside draws allowed between payments lie in other parts and so never use those names. Each reading starts from a fresh copy of the collected table, at 328 eligible names. The family is the 24 receiving names with all their descendants. The family price of a pair is $(1/n_f)(1/d_i+1/d_j)$ with $n_f$ the family's eligible names. Because the receiving part is a separate factor and outside payments leave it unchanged (a payment of two names in different parts is never legal, so no outside payment touches the family's parts; proof in `review/internal.md`, "Parts never join"), this is the price of the same local record when outside draws may come between its payments. The remaining step, that the family is served again with probability one, is cited from [the issue-size study](../ISSUE-SIZE-20261216-001/outputs.md) and was not rechecked.

| # | Pair | N | Family $n_f$ | First history: $c$, named, family | Second history: $c$, named, family | Origin pairs |
|---:|---|---:|---:|---|---|---:|
| 1 | U double 1 (465, 466) | 328 | 24 | 24, 1/3772, 1/276 | same | 15 |
| 2 | U double 2 (467, 468) | 332 | 28 | 28, 1/4482, 1/378 | same | 6 |
| 3 | U fifth with first (469, 489) | 336 | 32 | 32, 1/5208, 1/496 | same | 12 |
| 4 | U sixth with second (470, 495) | 340 | 36 | 36, 1/5950, 1/630 | same | 6 |
| 5 | P double 1 (471, 472) | 344 | 40 | 6, **1/860**, 1/100 | 12, **1/1892**, 1/220 | 15 |
| 6 | P double 2 (473, 474) | 348 | 44 | 10, 1/1566, 1/198 | 16, 1/2610, 1/330 | 6 |
| 7 | P fifth with first (475, 513) | 352 | 48 | 14, 1/2288, 1/312 | 20, 1/3344, 1/456 | 12 |
| 8 | P sixth with second (476, 519) | 356 | 52 | **refused**: 476 has 11 partners, 519 has 5, in different parts | 24, 1/4094, 1/598 | 6 |

U then Q is the same table with P and Q exchanged and the two histories exchanged. Its trial (482, 519) pays on the first history at 1/4094 and is refused on the second. U then R pays on both histories at exactly the prices of the paying column. A single reader on its own copy pays on both histories at the prices of rows 1 to 4, with its own names.

| Record from the collected cut | First history | Second history |
|---|---|---|
| Any single reader, consecutive global draws | 1/523,879,588,310,400 | same |
| Any single reader, with origins | 1/80,845,615,480 | same |
| Any single reader, family draws (interleaving allowed) | 1/32,600,413,440 | same |
| U then P, consecutive global | **0** | 1/35,416,629,157,640,057,803,542,528,000 |
| U then P, with origins | 0 | 9/7,591,012,765,269,216,778,880 |
| U then P, family draws | 0 | 1/645,395,235,813,199,872,000 |
| U then Q, all three prices | the second history's U then P prices | **0** |
| U then R, all three prices | the paying U then P prices | the same |

Multiplying by the preparation's price of about $4.0003\times10^{-264}$ gives the consecutive price from the seed, about $1.13\times10^{-292}$ for a paying two-reader record. These are prices of exact schedules. Arrival at the same tables by any other route was not counted (not run). The local family prices are the only prices here that allow other draws to come between the payments.

## Where the permissions first differ

The menus are identical at collection and through the first three payments of the U reader. They first differ just after its fourth payment. Reading U odd leaves, on the first history, $p=0$ and $q\ne r$: P is a separate mixed even six and Q, R share a part of 12. On the second history it leaves $q=0$ and $p\ne r$: Q is separate and P, R share a part of 12. The reader's remainder, 22 names, is a separate part on both. Before any P or Q payment, the offers that differ are:

| Next pair | First history | Second history |
|---|---|---|
| a cross between P and R | refused | 1/1892 (36 origin pairs) |
| a cross between Q and R | 1/1892 | refused |
| a double inside P | 1/860 | 1/1892 |
| a double inside Q | 1/1892 | 1/860 |

So there is a different earlier permission, by an unregistered cross, and the registered paid last trial is refused at payment 8. The first registered named price that differs is payment 5, P's first double (names matched by birth rank; matched by lineage, U then P on the first history and U then Q on the second agree in every menu, permission and price at every step). The difference is in which pairs can pay, so it shows in named prices without reading any letter.

## The conversion identity

**Exact on a separate bed (computation).** Take mixed A = 3–8 and B = 9–14 with $\pi(A)+\pi(B)=1+z_1+z_2$ on an outside pair $z_1, z_2$. Pay the three crosses (3, 9), (4, 10), (5, 11) and the two doubles (6, 7), (12, 13), with no odd test. The resulting table is missing exactly when the three cross issues and both doubles are mixed, both doubles are even, and
$$t=x+y+1+r_1+r_2+r_3\pmod 2,$$
with $t=\pi(A)+\pi(B)$, $x=8$ and $y=14$. All 4,000 missing weight vectors match, and every other vector is allowed. The parity bookkeeping in [the collection](collection.md#which-receiving-issues-can-be-odd-together) proves the identity once the doubles are known to be even. In the full preparation the three odd tests force $r_j=1$, so the survivors' sum is $t$. On every pair conversion of both histories the survivors carry exactly the joint parity of their two sources, with the condition that both orientations of the first cross survive (collection, "What each stage leaves").

**On a bed of the V-derived pair (computation).** Start from mixed V = 3–8 with $\pi(V)=1+z_1+z_2$. Double V twice to make A and B, convert them, then collect U from V's last two names and P from the two survivors.

* With all three odd tests, the sign lists on $(z_1, z_2, u, p)$ are 0001, 0010, 0100, 1000, 1101 and 1110. So $u+p=\pi(V)$, and U and P are never odd together.
* With the first cross sign left free, the 12 lists on $(z_1, z_2, u, p, r_1)$ include $u=p=1$, for example 00110.
* With no test, there are 48 lists.

## One sign left free on the V-derived pair: the refusal is lost

The first cross issue of the V-derived pair (AB on the first history, CD on the second) is left untested in two ways. "Skip" omits its five-payment test. "Replace" spends it with five payments that read no sign: three doubles of its pairs, a cross of the first two new issues and a double of the third. Replacing keeps the population at collection at 328.

| History, mode | Payments before collection | Population at collection | Receiving part | Allowed lists on (u, p, q, r) | Reading | Its last trial |
|---|---:|---:|---:|---|---|---|
| First, skip | 71 | 308 | 30 (6 more names) | 12 lists | U then P pays | 1/3864 |
| First, replace | 76 | 328 | 50 (26 more) | 12 lists | U then P pays | 1/7654 |
| Second, skip | 71 | 308 | 30 | 12 lists | U then Q pays | 1/3864 |
| Second, replace | 76 | 328 | 50 | 12 lists | U then Q pays | 1/7654 |

**The prediction held:** with one sign free the earlier refusal is lost, in both modes on both histories. The free issue's descendants then sit in the receiving part, so the four signs no longer have even total. The S,T remnant pairs are competitors throughout every price here, because they are counted in $N$.

## AB collected last; the newest issue read; two global draws

Collect in the order U, Q, R, P on both histories, so that the AB pair's issue P is the newest. The collection costs the same as the registered order, about $4.0003\times10^{-264}$ named. The sign lists are as before. Read P, the newest issue, with the four-payment reader before any further payment. Its four prices are 1/3772, 1/4482, 1/5208 and 1/5950 on both histories, product 1/523,879,588,310,400. This reader uses only the newest-birth mark.

**Parts of the remaining three (prediction held).** On the first history U is a separate mixed even six, and Q, R share a part of 12 with $q\ne r$: sizes 6 and 12. On the second history U, Q, R form one part of 18 with exactly one odd. The cut has 344 eligible names.

**The two-draw record.** Over the next two global draws, the record is whether both payers of draw two were issued at draw one. No older mark is used. Every legal first pair was priced, grouped by its part and the births of its two payers, with two representatives of each class required to agree. After the first draw the second costs $\sum 2/[N'(c'-1)]$ over the 15 pairs inside the new issue. Here $N'=348$ and $c'$ is the new issue's part size; every pair inside it is offered.

| First draw, part of size $c$ | Pairs | New issue's part $c'$ | Contribution, first history | Contribution, second history |
|---|---:|---:|---|---|
| opposed pair, 2 | 4 | 6 | 1/2494 | 1/2494 |
| separate even six, 6 | 105 (first) / 90 (second) | 10 | 35/29928 | 5/4988 |
| Q, R part of 12 (first only) | 66 | 16 | 1/4988 | — |
| exactly-one part of 18, a cross (second only) | 108 | 16 | — | 9/42398 |
| exactly-one part of 18, a double (second only) | 45 | 22 | — | 75/1187144 |
| reader remainder, 22 | 231 | 26 | 11/49880 | 11/49880 |
| odd-test residues, 26: double of the three-name remnant | 30 | 6 | 3/24940 | 3/24940 |
| odd-test residues, 26: other pairs | 690 | 28 | 23/44892 | 23/44892 |
| odd-test residues, 26: other pairs | 2530 | 30 | 253/144652 | 253/144652 |
| **Record chance** | | | **331/75690** | **1658057/387305730** |

**The prediction of different unconditional chances held:** the first history exceeds the second by **41/445179**. The first history collected as U, AB, EF, CD ends at the same diagram node as the second history collected as U, CD, EF, AB, before and after its newest issue is read (`reorder.json`). So 41/445179 is also the difference, inside the first history alone, between collecting AB last and collecting CD last and reading that newest issue. The difference comes only from the receiving family, because every other part is the same factor on both. Either outcome of the record has positive probability on both histories, so one observation of it does not decide between them. This is a price from the matched cut, conditional on reaching it. The cut itself costs the collection price above times the reader's 1/523,879,588,310,400, and that is kept separate.

## Assumptions and scaffolds

* **Scaffold: the readers and their order.** U then P, U then Q and U then R are registered choices. "Skip" and "replace" are the authors' two ways of leaving a sign free. The design fixes only that one sign is left free on the V-derived pair, and both ways give the same verdict.
* **Scaffold: the collection order U, Q, R, P** for the newest-issue control, as the design asks.
* **Default: the family for local prices.** It is the 24 receiving names and all their descendants. Parts split off from it stay in it.
* **Default: classes of first pairs.** The record's sum groups pairs by part and payer births, which assumes symmetry inside each birth. Two representatives per class must agree, and they did.

## Compute and reproduction

The readings took 2.2 s and 331 MB. The challenges took 84 to 94 s over two runs and 2.2 GB peak, mostly the two-draw sum. One first draw and its menu took under 0.2 s in a timed pilot, and about 400 classes were estimated at under two minutes. All runs were under an 8 GiB address cap.

```sh
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/read.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/challenges.py
```
