# Four intact issues: the collection, and why the two histories are one

**On both histories of the [frozen preparation](design.md) the four receiving issues U, P, Q, R form one separate part of 24 names, every issue mixed, total parity even, and one further exclusion: U and P are never odd together on the first history, U and Q never on the second.** All three frozen predictions about the collection held. The lists of signs come from an exact computation of every missing word, and the necessary part of each exclusion also has a short derivation from three computed facts. The receiving names, their eight payers, those payers' birth ranks and which payers were born together agree on the two histories. **But the two histories are one set of payments taken in two orders.** Independent payments are exchanged (no common payer, and neither spends a name the other issues), and names are then given by birth rank. The second history's final table is exactly the first history's with the AB and CD receivers collected in the other order: the same diagram node. So the difference is not a transferred choice. The same lineages carry the same restriction on both histories, and only the rank names they receive differ. Origins differ in exactly one place, the payers of births 11 to 14. As a result, the payers 74 and 80 of P descend from V's doubles on the first history and from the S,T crosses on the second. [Code](collect.py) · [Output](collect.json) · [Shared builder](prepare.py) · [Reordering check](reorder.py) · [Its output](reorder.json)

**Checked independently** ([note](review/internal.md)): holds with fixes, none a block, folded in below. The check matched 1,338 of the authors' numbers and case counts, across the result files of all three notes, with no disagreement, by methods sharing nothing with the authors' code, and proved the commutation of independent payments. Its fixes narrow the criterion for the excluded issue to the hypotheses the advisor gave with it and write in the three-issue baseline's hypotheses. They also replace "no table can hold it" with what is proved, and add the fourth kind of table, one further generation and the test of rank against lineage.

## The law and the inputs

The authors used the program's exact missing-word update ([the earlier implementation](../COMBINE-AGAIN-20261215-001/words.py)), and confirmed it against the law as stated for this study. A state is a table of missing words on the living names. A payment of two living names issues six fresh names, joins payers and fresh names by the rule that allows every odd word and both constant words on those eight names, and forgets the payers. So $(s,y)$ is missing afterwards exactly when $y$ is mixed and $(s,p)$ was missing for both payer fillings $p$ of parity $1+\pi(y)$. On the seed (eight names, the even words with two, four or six ones missing) and after its first two payments, $(1,2)$ and $(3,9)$, the plain statement and the implementation give the same missing words: 126, 1,920 and 27,900. No two missing words differ at exactly one name. For each of the 28, 66 and 120 pairs of living names, three tests give the same answer: some two missing words differ on exactly that pair, the implementation's menu offers it, and the payment leaves a missing word. The canonical K1–K3 check passes on the seed relation and on the joining rule on eight names. These are checks, not proofs.

The weighting is the frozen draw: a uniformly drawn eligible first name, then a uniformly drawn legal partner. A named pair $i,j$ costs $(1/N)(1/d_i+1/d_j)$, where $N$ counts the eligible names and $d$ the legal partners. Names are chronological: birth $k\ge1$ issues names $9+6(k-1)$ through $14+6(k-1)$, and the seed is birth 0. Both histories use one common matching of slots by these numbers.

The two odd tests behave as registered on a separate six whose missing words are the mixed words of one parity. The five-payment test refuses its fifth payment on the even six and passes on the odd six. The four-payment reader refuses its fourth payment on the even six and passes on the odd six. The tests read a sign; they do not choose one.

## The preparation, payment by payment

Every schedule is written from the history index alone before any table is computed (`prepare.preparation`), so no payment depends on an answer. The two schedules differ only at payments 11 to 14. All names are eligible at every step, so $N=8+4(j-1)$ at payment $j$, and no state stops. Every part is a complete menu: each name's legal partners are exactly the other names of its part (computation, at every one of the 81 states of each preparation, by the authors and by an independent check), so a pair in a part of size $c$ costs $2/[N(c-1)]$. In the table, "Parts before" lists part sizes with multiplicities, $c$ is the size of the payers' part, and "Origin pairs" counts the living pairs with the same two payer births; each has the same named price by symmetry within a birth. Named prices and part sizes are identical on the two histories at every payment. Steps 11 to 14 differ only in their pairs and origin counts.

| # | Payment (first history) | Pair | Payer births | N | Parts before | c | Named | Origin pairs | Second history, where different |
|---:|---|---|---|---:|---|---:|---|---:|---|
| 1 | seed double | (1, 2) | (0, 0) | 8 | 8 | 8 | 1/28 | 28 |  |
| 2 | cross W | (3, 9) | (0, 1) | 12 | 12 | 12 | 1/66 | 36 |  |
| 3 | cross V | (4, 10) | (0, 1) | 16 | 16 | 16 | 1/120 | 25 |  |
| 4 | cross S | (5, 11) | (0, 1) | 20 | 20 | 20 | 1/190 | 16 |  |
| 5 | cross T | (6, 12) | (0, 1) | 24 | 24 | 24 | 1/276 | 9 |  |
| 6 | odd test W: double 1 | (15, 16) | (2, 2) | 28 | 2×2, 24 | 24 | 1/322 | 15 |  |
| 7 | odd test W: double 2 | (17, 18) | (2, 2) | 32 | 2×2, 28 | 28 | 1/432 | 6 |  |
| 8 | odd test W: double of the first issue | (39, 40) | (6, 6) | 36 | 2×2, 32 | 32 | 1/558 | 15 |  |
| 9 | odd test W: fifth with the first issue | (19, 41) | (2, 6) | 40 | 2×2, 36 | 36 | 1/700 | 8 |  |
| 10 | odd test W: second issue with the third | (45, 51) | (7, 8) | 44 | 2×2, 40 | 40 | 1/858 | 36 |  |
| 11 | birth A: V double 1 | (21, 22) | (3, 3) | 48 | 2×2, 18, 26 | 18 | 1/408 | 15 | ST cross 1 (27, 33), births (4, 5), 36 pairs |
| 12 | birth B: V double 2 | (23, 24) | (3, 3) | 52 | 2×2, 22, 26 | 22 | 1/546 | 6 | ST cross 2 (28, 34), births (4, 5), 25 pairs |
| 13 | birth C: ST cross 1 | (27, 33) | (4, 5) | 56 | 2×2, 26×2 | 26 | 1/700 | 36 | V double 1 (21, 22), births (3, 3), 15 pairs |
| 14 | birth D: ST cross 2 | (28, 34) | (4, 5) | 60 | 2×2, 26, 30 | 30 | 1/870 | 25 | V double 2 (23, 24), births (3, 3), 6 pairs |
| 15 | birth E: ST cross 3 | (29, 35) | (4, 5) | 64 | 2×2, 26, 34 | 34 | 1/1056 | 16 |  |
| 16 | birth F: ST cross 4 | (30, 36) | (4, 5) | 68 | 2×2, 26, 38 | 38 | 1/1258 | 9 |  |
| 17 | AB cross 1 | (69, 75) | (11, 12) | 72 | 2×4, 26, 38 | 38 | 1/1332 | 36 |  |
| 18 | AB cross 2 | (70, 76) | (11, 12) | 76 | 2×4, 26, 42 | 42 | 1/1558 | 25 |  |
| 19 | AB cross 3 | (71, 77) | (11, 12) | 80 | 2×4, 26, 46 | 46 | 1/1800 | 16 |  |
| 20 | odd test AB cross 1: double 1 | (105, 106) | (17, 17) | 84 | 2×4, 26, 50 | 50 | 1/2058 | 15 |  |
| 21 | double 2 | (107, 108) | (17, 17) | 88 | 2×4, 26, 54 | 54 | 1/2332 | 6 |  |
| 22 | double of the first issue | (123, 124) | (20, 20) | 92 | 2×4, 26, 58 | 58 | 1/2622 | 15 |  |
| 23 | fifth with the first issue | (109, 125) | (17, 20) | 96 | 2×4, 26, 62 | 62 | 1/2928 | 8 |  |
| 24 | second issue with the third | (129, 135) | (21, 22) | 100 | 2×4, 26, 66 | 66 | 1/3250 | 36 |  |
| 25 | odd test AB cross 2: double 1 | (111, 112) | (18, 18) | 104 | 2×4, 26×2, 44 | 44 | 1/2236 | 15 |  |
| 26 | double 2 | (113, 114) | (18, 18) | 108 | 2×4, 26×2, 48 | 48 | 1/2538 | 6 |  |
| 27 | double of the first issue | (153, 154) | (25, 25) | 112 | 2×4, 26×2, 52 | 52 | 1/2856 | 15 |  |
| 28 | fifth with the first issue | (115, 155) | (18, 25) | 116 | 2×4, 26×2, 56 | 56 | 1/3190 | 8 |  |
| 29 | second issue with the third | (159, 165) | (26, 27) | 120 | 2×4, 26×2, 60 | 60 | 1/3540 | 36 |  |
| 30 | odd test AB cross 3: double 1 | (117, 118) | (19, 19) | 124 | 2×4, 26×3, 38 | 38 | 1/2294 | 15 |  |
| 31 | double 2 | (119, 120) | (19, 19) | 128 | 2×4, 26×3, 42 | 42 | 1/2624 | 6 |  |
| 32 | double of the first issue | (183, 184) | (30, 30) | 132 | 2×4, 26×3, 46 | 46 | 1/2970 | 15 |  |
| 33 | fifth with the first issue | (121, 185) | (19, 30) | 136 | 2×4, 26×3, 50 | 50 | 1/3332 | 8 |  |
| 34 | second issue with the third | (189, 195) | (31, 32) | 140 | 2×4, 26×3, 54 | 54 | 1/3710 | 36 |  |
| 35 | AB double of A | (72, 73) | (11, 11) | 144 | 2×4, 26×4, 32 | 32 | 1/2232 | 3 |  |
| 36 | AB double of B | (78, 79) | (12, 12) | 148 | 2×4, 6, 26×4, 30 | 30 | 1/2146 | 3 |  |
| 37 | CD cross 1 | (81, 87) | (13, 14) | 152 | 2×4, 6×2, 26×4, 28 | 28 | 1/2052 | 36 |  |
| 38 | CD cross 2 | (82, 88) | (13, 14) | 156 | 2×4, 6×2, 26×4, 32 | 32 | 1/2418 | 25 |  |
| 39 | CD cross 3 | (83, 89) | (13, 14) | 160 | 2×4, 6×2, 26×4, 36 | 36 | 1/2800 | 16 |  |
| 40 | odd test CD cross 1: double 1 | (225, 226) | (37, 37) | 164 | 2×4, 6×2, 26×4, 40 | 40 | 1/3198 | 15 |  |
| 41 | double 2 | (227, 228) | (37, 37) | 168 | 2×4, 6×2, 26×4, 44 | 44 | 1/3612 | 6 |  |
| 42 | double of the first issue | (243, 244) | (40, 40) | 172 | 2×4, 6×2, 26×4, 48 | 48 | 1/4042 | 15 |  |
| 43 | fifth with the first issue | (229, 245) | (37, 40) | 176 | 2×4, 6×2, 26×4, 52 | 52 | 1/4488 | 8 |  |
| 44 | second issue with the third | (249, 255) | (41, 42) | 180 | 2×4, 6×2, 26×4, 56 | 56 | 1/4950 | 36 |  |
| 45 | odd test CD cross 2: double 1 | (231, 232) | (38, 38) | 184 | 2×4, 6×2, 26×5, 34 | 34 | 1/3036 | 15 |  |
| 46 | double 2 | (233, 234) | (38, 38) | 188 | 2×4, 6×2, 26×5, 38 | 38 | 1/3478 | 6 |  |
| 47 | double of the first issue | (273, 274) | (45, 45) | 192 | 2×4, 6×2, 26×5, 42 | 42 | 1/3936 | 15 |  |
| 48 | fifth with the first issue | (235, 275) | (38, 45) | 196 | 2×4, 6×2, 26×5, 46 | 46 | 1/4410 | 8 |  |
| 49 | second issue with the third | (279, 285) | (46, 47) | 200 | 2×4, 6×2, 26×5, 50 | 50 | 1/4900 | 36 |  |
| 50 | odd test CD cross 3: double 1 | (237, 238) | (39, 39) | 204 | 2×4, 6×2, 26×6, 28 | 28 | 1/2754 | 15 |  |
| 51 | double 2 | (239, 240) | (39, 39) | 208 | 2×4, 6×2, 26×6, 32 | 32 | 1/3224 | 6 |  |
| 52 | double of the first issue | (303, 304) | (50, 50) | 212 | 2×4, 6×2, 26×6, 36 | 36 | 1/3710 | 15 |  |
| 53 | fifth with the first issue | (241, 305) | (39, 50) | 216 | 2×4, 6×2, 26×6, 40 | 40 | 1/4212 | 8 |  |
| 54 | second issue with the third | (309, 315) | (51, 52) | 220 | 2×4, 6×2, 26×6, 44 | 44 | 1/4730 | 36 |  |
| 55 | CD double of C | (84, 85) | (13, 13) | 224 | 2×4, 6×2, 22, 26×7 | 22 | 1/2352 | 3 |  |
| 56 | CD double of D | (90, 91) | (14, 14) | 228 | 2×4, 6×3, 20, 26×7 | 20 | 1/2166 | 3 |  |
| 57 | EF cross 1 | (93, 99) | (15, 16) | 232 | 2×4, 6×4, 18, 26×7 | 18 | 1/1972 | 36 |  |
| 58 | EF cross 2 | (94, 100) | (15, 16) | 236 | 2×4, 6×4, 22, 26×7 | 22 | 1/2478 | 25 |  |
| 59 | EF cross 3 | (95, 101) | (15, 16) | 240 | 2×4, 6×4, 26×8 | 26 | 1/3000 | 16 |  |
| 60 | odd test EF cross 1: double 1 | (345, 346) | (57, 57) | 244 | 2×4, 6×4, 26×7, 30 | 30 | 1/3538 | 15 |  |
| 61 | double 2 | (347, 348) | (57, 57) | 248 | 2×4, 6×4, 26×7, 34 | 34 | 1/4092 | 6 |  |
| 62 | double of the first issue | (363, 364) | (60, 60) | 252 | 2×4, 6×4, 26×7, 38 | 38 | 1/4662 | 15 |  |
| 63 | fifth with the first issue | (349, 365) | (57, 60) | 256 | 2×4, 6×4, 26×7, 42 | 42 | 1/5248 | 8 |  |
| 64 | second issue with the third | (369, 375) | (61, 62) | 260 | 2×4, 6×4, 26×7, 46 | 46 | 1/5850 | 36 |  |
| 65 | odd test EF cross 2: double 1 | (351, 352) | (58, 58) | 264 | 2×4, 6×4, 24, 26×8 | 24 | 1/3036 | 15 |  |
| 66 | double 2 | (353, 354) | (58, 58) | 268 | 2×4, 6×4, 26×8, 28 | 28 | 1/3618 | 6 |  |
| 67 | double of the first issue | (393, 394) | (65, 65) | 272 | 2×4, 6×4, 26×8, 32 | 32 | 1/4216 | 15 |  |
| 68 | fifth with the first issue | (355, 395) | (58, 65) | 276 | 2×4, 6×4, 26×8, 36 | 36 | 1/4830 | 8 |  |
| 69 | second issue with the third | (399, 405) | (66, 67) | 280 | 2×4, 6×4, 26×8, 40 | 40 | 1/5460 | 36 |  |
| 70 | odd test EF cross 3: double 1 | (357, 358) | (59, 59) | 284 | 2×4, 6×4, 18, 26×9 | 18 | 1/2414 | 15 |  |
| 71 | double 2 | (359, 360) | (59, 59) | 288 | 2×4, 6×4, 22, 26×9 | 22 | 1/3024 | 6 |  |
| 72 | double of the first issue | (423, 424) | (70, 70) | 292 | 2×4, 6×4, 26×10 | 26 | 1/3650 | 15 |  |
| 73 | fifth with the first issue | (361, 425) | (59, 70) | 296 | 2×4, 6×4, 26×9, 30 | 30 | 1/4292 | 8 |  |
| 74 | second issue with the third | (429, 435) | (71, 72) | 300 | 2×4, 6×4, 26×9, 34 | 34 | 1/4950 | 36 |  |
| 75 | EF double of E | (96, 97) | (15, 15) | 304 | 2×4, 6×4, 12, 26×10 | 12 | 1/1672 | 3 |  |
| 76 | EF double of F | (102, 103) | (16, 16) | 308 | 2×4, 6×5, 10, 26×10 | 10 | 1/1386 | 3 |  |
| 77 | collect U | (25, 26) | (3, 3) | 312 | 2×4, 6×6, 8, 26×10 | 8 | 1/1092 | 1 |  |
| 78 | collect P | (74, 80) | (11, 12) | 316 | 2×4, 6×6, 12, 26×10 | 12 | 1/1738 | 1 |  |
| 79 | collect Q | (86, 92) | (13, 14) | 320 | 2×4, 6×6, 16, 26×10 | 16 | 1/2400 | 1 |  |
| 80 | collect R | (98, 104) | (15, 16) | 324 | 2×4, 6×6, 20, 26×10 | 20 | 1/3078 | 1 |  |

After payment 80 there are 328 living names in parts 2×4, 6×6, 24 and 26×10. The odd-test rows after the first of each block omit the block name. The registered five-payment test on a six $X$ doubles $X$ twice to give two issues, doubles the first, pays the fifth name of $X$ with the next name of the first issue, then pays the first names of the second and third issues.

## What each stage leaves

All statements in this section rest on the exact tables of `collect.json` (computation), read through weights per birth with random tests of symmetry inside each birth, through projections onto group parities, or through every missing word on a few named names.

* **After the opening (payment 5).** W, V, S, T form one part of 24, each mixed, with all eight sign lists of odd total. The pairs (7, 8) and (13, 14) are separate opposed pairs.
* **After the odd test on W (payment 10).** The whole residue of the test, the 26 names 20, 42–44, 46–50, 52–68, is exactly one part. V, S, T form a separate part of 18, each mixed, with sign lists 000, 011, 101, 110 (even total). The tables of the two histories are identical through here and differ from payment 11 on.
* **Each pair conversion (payments 17–36, 37–56, 57–76).** The two survivors carry the joint parity of their two sources: before the three crosses take the parity relation of the rest with $\pi(A),\pi(B)$; after the 20 payments take it with $x+y$. In every case the second is exactly the first, read through $t=\pi(A)+\pi(B)$, with the condition that both orientations of the first cross survive, so that $\pi(A)$ and $\pi(B)$ can toggle together. On the S,T-derived pairs that condition removes nothing. On the V-derived pair (AB on the first history, CD on the second) it removes exactly the entries where V's two remaining names are equal and $t=0$. Each conversion clears three separate parts of 26 (the odd-test residues) and two separate mixed even sixes (the doubles).
* **Before collection (after payment 76).** The eight final payers 25, 26 · 74, 80 · 86, 92 · 98, 104 form one separate part, and the rest of the table is one factor, identical on the two histories. Its 96 missing words are exactly these: with pair sums $s_V, s_{AB}, s_{CD}, s_{EF}$,
  $$s_V+s_{AB}+s_{CD}+s_{EF}=0,\qquad s_V=1\ \text{or}\ s_{AB}=1\quad(\text{first history}),\qquad s_V=1\ \text{or}\ s_{CD}=1\quad(\text{second}).$$
  The factor depends only on the four pair sums.
* **After collection (payment 80).** U = 465–470, P = 471–476, Q = 477–482 and R = 483–488 form exactly one part of 24. The rest of the table is one factor, identical on the two histories, and the factor also equals the one before collection. A word on the 24 is missing exactly when every issue is mixed and its sign list is in the list below. All 2,401 weight vectors were tested.

Every part has one fixed total parity: the four opposed pairs are odd, and the ten residues, six even sixes and the receiving part are even. One explicit missing word of the final table gives every one of these parts its sign at a single common setting. This is the "one common older setting" of the design.

## Which receiving issues can be odd together

| History | Allowed sign lists (u, p, q, r) | Excluded among even lists |
|---|---|---|
| First (V doubles first) | 0000, 0011, 0101, 0110, 1001, 1010 | 1100, 1111 |
| Second (V doubles after two S,T crosses) | 0000, 0011, 0101, 0110, 1001, 1100 | 1010, 1111 |

The full lists are an exhaustive computation over all 2,401 weight vectors. The two-filling rule also predicts them from the 96 payer words before collection. A mixed issue of sign $u$ needs both payer fillings with sum $1+u$, and since the payer factor depends only on pair sums the predicted and computed lists agree on both histories.

**Why the exclusion holds (a derivation from three computed facts).** Write $\pi$ for parity and $s$ for the sum of a pair. (1) After the W test, $\pi(V)+\pi(S)+\pi(T)=0$ (computation). (2) After V's two doubles, at each exterior, $s_V+\pi(A)+\pi(B)=\pi(V)$ and ($s_V=1$ or $\pi(A)=0$ or $\pi(B)=0$); this is the first two payments of the [four-payment calculation](../WHOLE-CHOICES-20261216-001/receivers.md#what-a-paid-observation-distinguishes). (3) A cross between A and B needs both orientations of its payers, which flips one letter of each and toggles $\pi(A),\pi(B)$ together. The guard then becomes $s_V=1$ or $\pi(A)+\pi(B)=1$. (4) Parity bookkeeping through the three crosses and the two doubles gives $x+y=t+1+r_1+r_2+r_3$, given that both doubles issue even sixes (computation: on both preparations each of the six doubles issues a separate mixed even six; also on a separate bed in reading.md). The three odd tests force $r_j=1$, so $s_{AB}=x+y=t$. (5) The four S,T crosses leave two opposed pairs, so $\pi(S)+\pi(T)=\pi(C)+\pi(D)+\pi(E)+\pi(F)$, and their conversions give $s_{CD}=\pi(C)+\pi(D)$ and $s_{EF}=\pi(E)+\pi(F)$. Together, $s_V+s_{AB}+s_{CD}+s_{EF}=0$ and ($s_V=1$ or $s_{AB}=1$). (6) Collection gives $u=1+s_V$ and $p=1+s_{AB}$, so U and P are never odd together and the total is even. On the second history the roles of AB and CD exchange. This derives the necessary conditions from three computed facts: step (1); the even doubles; and that each five-payment test leaves exactly the entries in which its issue is odd and separates its residue. That nothing more is excluded, and so that each issue can be odd, rests on the computation.

## The frozen predictions

| Prediction (design.md) | Result | Deciding number |
|---|---|---|
| U and P cannot be odd together on the first preparation | **Held** | 0 of 6 allowed lists have u = p = 1 |
| U and Q cannot be odd together on the second | **Held** | 0 of 6 allowed lists have u = q = 1 |
| Each issue can be odd on either | **Held** | u, p, q, r are odd in 2, 2, 3, 3 of the 6 lists on the first history and in 2, 3, 2, 3 on the second |
| All 24 mixed by birth, even total and just one extra exclusion | **Held** | the even lists lose exactly {1100, 1111} and {1010, 1111} |
| Alive and eligible together before the four payments | **Held** | the eight payers are one part of 8 among N = 312 eligible names |
| Identical complete living exteriors and no other names in the receiver part | **Held** | the same factor outside a part of exactly 24 |

The opposite pairs are open on each history: U and P can be odd together on the second, and U and Q on the first. Exchanging the whole issues P and Q maps the first list exactly onto the second. The predictions held. The next two sections limit what they show.

## Are the receiving names and their earlier payers the same?

**By birth rank, yes; by lineage, no.** For three intact issues that make up a whole separate part, in growth from one original eight with two payers and six fresh names at every payment (every rule has eight places and every part has an even number of names; [referee report](../WHOLE-CHOICES-20261216-001/referee-R2/report.md), F2), the condition of [the three-issue theorem](../WHOLE-CHOICES-20261216-001/transfer.md) is the earlier birth of each payer of each receiving pair, and whether a pair's two payers share a birth. All of these hypotheses hold on both histories here: all 21 final parts are even (computation). By rank names both histories have the following:

| Receiver | Names | Payers | Payer births | Born together |
|---|---|---|---|---|
| U | 465–470 | 25, 26 | V, V (3, 3) | yes |
| P | 471–476 | 74, 80 | A, B (11, 12) | no |
| Q | 477–482 | 86, 92 | C, D (13, 14) | no |
| R | 483–488 | 98, 104 | E, F (15, 16) | no |

The living names are identical at collection and before it. The full menus are identical at every state except after payments 11, 12 and 13, where different names have been spent. The named price and the part sizes are identical at every one of the 80 payments. The factor outside the eight payers is identical before collection, and the factor outside the 24 receivers is identical at collection; it is the same factor.

**The histories differ in origin at exactly one place: the payers of births 11 to 14.**

| Birth | First names | First history | Second history |
|---|---|---|---|
| 11 (A) | 69–74 | (21, 22), births V, V | (27, 33), births S, T |
| 12 (B) | 75–80 | (23, 24), births V, V | (28, 34), births S, T |
| 13 (C) | 81–86 | (27, 33), births S, T | (21, 22), births V, V |
| 14 (D) | 87–92 | (28, 34), births S, T | (23, 24), births V, V |

Every other birth, 1 to 10 and 15 to 80, has the same payers on both. This is the registered earlier question: "which of two particular pairs of groups was created by spending four members of V". Because rank names follow the order, the names 74 and 80 belong to V's lineage on the first history and to the S,T lineage on the second. The same names do not mean the same parents.

## One history in two orders

The advisor pointed this out after the first results. Every point below was then checked by the authors' own computation ([reorder.py](reorder.py), [reorder.json](reorder.json)) and again by an independent check ([note](review/internal.md)).

* **The schedules (check).** Take the first history's payments in this order: 1–10, 13, 14, 11, 12, 15, 16, then 37–56, 17–36, 57–77, 79, 78, 80. Rename every issued name by its new birth rank. The result is exactly the second schedule. Each of the 405 pairs of payments whose order is exchanged has no payer in common, and neither spends a name the other issues (independent check, `replay/four_reorder.py`). Two such payments commute in the exact update, legality included (proof in `review/internal.md`, "Commutation"). So the second history's whole table is the first's under this renaming (proof), and the diagram comparison in `reorder.py` checks the same identity on the whole table (computation).
* **One table (check).** In one run, the first history collected as U, CD, AB, EF ends at the same diagram node as the second history collected as registered, and the reverse also holds. With the newest-issue orders of [the readings](reading.md#ab-collected-last-the-newest-issue-read-two-global-draws), the first history collected as U, AB, EF, CD and the second as U, CD, EF, AB also end at one node, before and after the newest issue is read.
* **Already at payment 16 (check).** With the columns A, B exchanged for C, D, the second history's 448 parity vectors on (25, 26, A to F, 31, 32, 37, 38) are exactly the first history's.
* **Where the guard becomes a parity condition (check).** At the first cross of the V-derived pair the guard "the two names of V equal implies A and B not both odd" becomes "the two names of V equal implies the joint parity of A and B is odd". Read through the joint parity, this removes exactly the entries with the two names of V equal and joint parity 0, from payment 16 to 17 on the first history and from 36 to 37 on the second, and adds none (computation, `reorder.json`, key "where the guard becomes a parity condition (entries removed at the first cross)"; 16 entries on each history, independent check). Nothing else changes there.

So the restriction is fixed once V's two doubles are paid: whichever pair they create holds the guard with 25, 26. The conversions and the collection carry that pair to whichever rank name it is given. The earlier "choice" is the order of payments that do not depend on each other. The table with every name matched to the payment that issued it is the same for both orders (proof in `review/internal.md`), so the order of independent payments is carried only by the birth-rank names. [Pooling all receivers](controls.md#other-explanations) is the other side of this. Without birth ranks the two collected states cannot be told apart.

**What the order does change (computation; raised by the advisor before the turnover test).** The statement above concerns the table. It does not concern the histories or the weighting. The two histories are different sequences, and that shows without rank names: payment 11 pays two names born together on the first history and names of two births on the second. Under the frozen draw the two registered orders have the same chance, payment by payment (table above). Not every order of these independent payments does. Keep the four S,T crosses in order and place V's two doubles anywhere among the six earlier payments. Ten of the fifteen placements have the registered chance over payments 11 to 16. The four with one double after the fourth cross have 37/33 times it. The one with both doubles after it has 37/29 times it, with payments 15 and 16 at 1/928 and 1/1122 against 1/1056 and 1/1258. The fourth cross sets the two leftover pairs of S and T apart from the part that holds V, so a double of V paid after it competes in a part four names smaller. Independent payments commute in the table; their prices need not. ([Code](orders.py) · [Output](orders.json))

**What stands without the second history.**

* One part of four intact issues can hold a restriction that is not symmetric in the issues: on the first history six sign lists, with U never odd together with P (computation).
* On that history P, Q and R each have two payers from two different births, none born together, yet only P is never odd with U. So the births of the receiving payers and their co-birth do not give the role. The births of those births' payers do: both of P's come from V's doubles, and Q's and R's from the S,T crosses (computation).
* The paid readings show the role. After U is read odd, a double inside P costs 1/860 against 1/1892 inside Q or R, and U then P is refused at its last trial (computation).

The advisor proposes that four intact issues in one part allow exactly four kinds of sign table, read from the incidence tree. In order the kinds are: one block on all four (odd total, 8 lists); one holder with a two-place block to each issue (even total less 1111, 7 lists); one holder with two-place blocks to two issues and a three-place block to the other two (6 lists, this study); and two holders joined by a two-place block, two issues each (exactly one odd, 4 lists). Given the site rules of `receivers.md`, the trees with four terminals are exactly the four listed (enumeration in `review/internal.md`). Those rules are: one incidence per intact receiver, other holders of degree at least three, a block of degree d with target d − 1, and holders and blocks alternating. They were not re-derived here for four issues, so "exactly four kinds" is conditional on them. Only the third table changes when issues are exchanged: the other three are unchanged by every exchange, and the third only by the four exchanges that keep its excluded pair together, since those must fix its two excluded lists 1100 and 1111 (proof). Under the three-issue baseline's hypotheses (previous section) the two three-issue tables are symmetric, so three intact issues making up a whole part cannot show this.

All four kinds are attained:

* W, V, S, T after payment 5 (8 lists; computation).
* The seed paid in four doubles (7 lists, 0000 to 1100; computation and independent check). The second kind also occurs with V's payers from two births: U, P, Q doubles of V, R from the S,T lineage (independent check).
* This study (6 lists).
* The fourth kind (independent check, `replay/four_kinds.py` and `replay/four_sat_eighth.py`). After the opening, pay the opposed pair 7, 8 to issue a separate mixed even six E. Double E on its last pair to issue Y, double Y on its last pair to issue Z, and read Z odd. Then collect E's first two pairs and Y's first two pairs. The four make one part of exactly 24 with exactly one odd (lists 1000, 0100, 0010, 0001), whether Z is read by the five-payment test or by the four-payment reader.

**Which issue is excluded with U (checks, not a theorem).** The advisor's proposed criterion, for schedules in which exactly one receiving pair (U's) consists of two names of one birth V and V's own payers come from two births: in the graph of births with one link per spent name, remove V. The excluded issue is the receiver left unlinked to the other two, and if all three stay linked the four are not one part. It predicted all five cases below and eight further schedules (independent check). Without its hypothesis it fails: with U, P, Q all doubles of V and R from the S,T lineage, the four make one part of 24 with seven lists (even total less 1111) and no issue is excluded with U, although every receiver is left unlinked (independent check). The advisor gave the criterion together with this hypothesis (standing fact of 2026-12-16 in `docs/ADVISOR_HIVEMIND.md`, item (c)). The first version of this note dropped the hypothesis and stated the criterion as if it held for every schedule; that was wrong.

| Schedule | Excluded with U | Status |
|---|---|---|
| First history | P | registered |
| Second history | Q | registered |
| V's doubles as E, F | R (lists 0000, 0011, 0101, 0110, 1010, 1100) | unregistered check |
| V's doubles split between the first two pairs | no part of 24: U a separate even six, P, Q, R one part of 18 with lists 000, 011, 101, 110; U's reader refused at its fourth payment | unregistered check |
| Q and R from V's doubled lineage, P from C, D | P (lists 0000, 0011, 0101, 0110, 1001, 1010) | unregistered check |

The last row corrects an earlier draft of this note. That draft said the excluded issue is the one whose payers descend from V's doubles; here two issues descend from them and the excluded one is the third. At one further conversion generation in both lineages (112 payments; independent check, `replay/four_deeper.py`), the rank-named ancestry of P and Q agrees through the second generation back and first differs at the third. The reordering still exchanges the roles: P is never odd with U on one history and Q on the other. Beyond that depth, that no fixed number of generations decides the role is a conjecture.

## Where this stops

The frozen stop is a common-parent distinction on four untouched issues, or the first step that does not fit. Every registered step fits: all 160 preparation payments pay as scheduled, and every frozen prediction holds. Under the registered matching by birth rank, the distinction has common parents. Under the matching that follows lineages it does not. The first place where the two histories part is payment 11. There the second history pays an S,T cross where the first pays V's double, and that exchange commutes with payments 13 and 14. The authors read this as follows: the registered preparation gives a distinction of rank names, not a transferred choice, because the table with every name matched to the payment that issued it is the same for both orders (proof in `review/internal.md`), so the order of independent payments is carried only by the birth-rank names. Whether a preparation could ever qualify needs a matching that does not come from the order. One example would be lineages fixed before the earlier payments, with which lineage V's doubles feed varied separately from where they fall in the order. An independent check ran this test (`replay/four_nine.py`). V's doubles were placed at ranks A,B, C,D or E,F, and independently converted as the first, second or third pair. In all nine runs the four receivers make one part of 24, and the issue never odd with U is the one fed by V's doubles, whatever their place in the order.

## Price of the preparation

On both histories the 80 named prices multiply to the same value, about $4.0003\times10^{-264}$. With origin multiplicities the product is about $2.9092\times10^{-179}$, also the same on both histories. The exact fractions are in `collect.json`. Payments 11 to 14 have origin counts 15, 6, 36, 25 on the first history and 36, 25, 15, 6 on the second, at the same named prices, so the two origin products agree. These are prices of one exact consecutive schedule from the seed. They bound the probability of reaching the collected cut from below. Arrival by any other route was not counted (not run).

## The pilot's assertions

The earlier thread's `collection.py` was read but not imported, and every number here comes from new code. Its assertions were all confirmed:

* the five-payment test refuses on an even six and passes on an odd six;
* every living name is eligible at every payment;
* every scheduled payment pays except the registered trials;
* the eight payers form one part, and so do the 24 receivers;
* the outside factor is unique and identical on the two histories;
* the sign lists are the even lists without $u=p=1$ and without $u=q=1$;
* the single reads, U then P, U then Q and U then R behave as listed in [the readings](reading.md);
* with one cross sign left free the reading pays.

Its preparation price, `1/2499842655…`, agrees with the one here.

## Assumptions and scaffolds

* **Scaffold: the schedule.** The whole preparation is supplied by hand, as frozen in design.md: the doubling of the seed, the four crosses, the odd tests, the two orders of the six earlier payments, the conversions and the collection order. Every result here concerns these two supplied histories. Four unregistered schedules were run only as checks: V's doubles as E, F; V's doubles split between two pairs; two receivers from V's doubled lineage; and the seed paid in four doubles. The independent check supplied and ran further schedules of its own (the fourth kind, the failure outside the hypothesis, one generation deeper and the nine runs of rank against lineage); each result concerns those schedules only.
* **Scaffold: the readers.** The five-payment test on W and the cross issues, and the four-payment reader, are chosen readers. The five-payment test passed on W, so the four-payment test was not needed there.
* **Scaffold: the matching.** Chronological names and one common matching of slots, as frozen. This matching is what makes the two histories differ: under the matching that follows lineages, which exchanges the whole issues P and Q, the two tables are one table (see "One history in two orders").
* **Default: the sense of "same parents".** It is read first as in transfer.md, by rank-named payers, their births and their co-birth, and then by lineage. The two readings disagree here, and both are reported.
* **Default: symmetry inside a birth.** The unspent names of one birth are interchangeable in every table here. The update reads the letters exposed at a rule only through their sum and through whether all of them are equal ([reduction](../BEYOND-EIGHT-20261215-001/reduction/proof.md#which-exterior-words-are-missing)). Origin prices use this symmetry, and the code also tests it on random assignments.

## Use of the advisor

The advisor was consulted once, after the first results, and asked for counterexamples. It raised the reordering, the four kinds of table, the criterion for the excluded issue with its hypothesis, two schedules outside the design and the four doubles of the seed. All of these came from hand derivation, with no run. The authors checked each one used above by their own computation in `reorder.py`, and an independent check then reran them ([note](review/internal.md)). The reordering holds, and the commutation behind it is proved. The criterion held on all 13 schedules run within its hypothesis and fails without it. All four kinds of table are attained, and "exactly four" is conditional on the site rules of `receivers.md`. One further generation was run and still exchanges the roles; beyond it, the claim about generations is a conjecture. The advisor also flagged as untrustworthy the earlier draft's sentence on descent from V's doubles, which the two-receiver schedule then refuted.

A second consultation, by the coordinator before the turnover test, said that "a difference of naming only" is right for the tables and too strong for the histories and the draw, and predicted the fifteen chances by hand. The coordinator's run confirmed every number (`orders.py`), and the result is stated under "One history in two orders".

## Compute and reproduction

A pilot of one history took 0.95 s. The full run took 6.7 s and 572 MB peak, and the reordering checks 6.8 s and 688 MB, both under an 8 GiB address cap. The check of the fifteen placements took 0.2 s. Run from the repository root, the second after the first:

```sh
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/collect.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/reorder.py
prlimit --as=8589934592 .venv/bin/python -B research/FOUR-RECEIVERS-20261216-001/orders.py
```
