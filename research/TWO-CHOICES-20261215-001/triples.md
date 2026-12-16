# What can be inferred from three fillings at a time?

**Standard statement.** Restrict each of two disjoint pairs of variables to 00 or 11 in the complement of the present Boolean relation. Every three of these four restrictions can share an assignment to the other variables without all four sharing one. Requiring two separately feasible internal records rules out the separation in this growth law.

**Nearest known result.** The [joint proof](../JOINT-PAYMENT-20261215-001/criterion.md) requires all four restrictions to overlap for the combined record. Its AA example lacks some individual fillings. Here we test for the four possible triple overlaps and distinguish the controls that fail *after* the two receiving payments. [Frozen questions](test.md) · [Structural argument](sections.md) · [Independent replay](census/README.md) · [Review](review/triples.md).

## One companion first

In the CO history use q=(15,16) and p=(17,18). For each pair abbreviate 00 by 0 and 11 by 1. Order the four trials 00,01,10,11 in that shortened notation. A 1 at a position in a four-entry list means that word is missing at exactly the same other letters as in the other three trials.

The required mixed five has one companion, 20. Its letter can exclude the first or last trial. It cannot protect both. With exterior parity adjusted the possible nonempty lists are 0111 and 1110. Only **two of the four triples** can work. Both single records are possible. Either opposite pair keeps the five mixed while the equal pair takes both values. The unmarked groups can fit total parity. This also follows in the independent [one-companion calculation](sections.md). A positive rival at this same opening uses (21,23), sparing p. Keep the three remaining letters of each affected group mixed and fit total parity with an untouched group. The failure here is in the triple premise alone.

## The reverse failure after three prior payments

From the seed pay (1,2), (3,4), (5,9) and choose q=(6,7), p=(10,15). Among the 20 living names form A=6–8, B=10–14, C=15–20, D=21–26. A word is missing exactly when its total is odd, B,C,D are mixed, and **if C is odd, A is mixed**. Indeed the first payment gives two mixed sixes at odd total. The second leaves four names in the first group whose mixing is required only when its new six C is odd. The third takes one of these four and one of B's old six. Requiring both reversed fillings then requires the five remaining B letters mixed and the three remaining A letters mixed just when C is odd. The new issue D must mix.

Varying the common letter on p toggles the parity of C. For one of the choices C is odd. Then q's two equal alternatives cannot both work since 8 has just one fixed letter. Yet **any chosen one of the four trials can be the only exception**.

| Omitted trial | Exterior names given 1, all other exterior names 0 | Missing entries |
| --- | --- | --- |
| 00 | 11,12,16,21,22 | 0111 |
| 01 | 11,12,16,17,21 | 1011 |
| 10 | 8,11,12,16,21 | 1101 |
| 11 | 8,11,12,16,17,21,22 | 1110 |

Both named payments are legal. Put ones elsewhere just on 11,12,16,21. Both opposite fillings on q keep A mixed, and both equal fillings on p then work, together. The **second** issue can pass its individual test. The **first** cannot. Passing it requires both equal fillings on q while both orientations of p are missing, either 00 and 11 or 01 and 10. Either way one orientation makes C odd.

A matched positive rival first pays (11,12), retaining p=(10,15) exactly. Put ones elsewhere just on 6,13,16,21,22. Both values of each equal pair keep B,C mixed, and A is already mixed. All four trials work together here. The [direct replay](witness.py) checks these 24 word memberships by reversing the joins down to the eight-name predicate. The first test fails even with the required legal rival available. [Another three-payment history](sections.md) gives the other single failure.

## Complete bounded comparison

We distinguish placements at a reached opening from actual free payments. Each named history is counted once for each ordered placement of two disjoint unordered pairs. Counts do not stand for probabilities.

| Prior payments | Histories | Ordered group tables | Group placements | Named placements with histories | Every three, no four | Of these, q then p legal | Also both single tests |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 420 | 0 | 0 | 0 |
| 1 | 28 | 1 | 9 | 83,160 | 0 | 0 | 0 |
| 2 | 1,848 | 3 | 108 | 20,180,160 | 0 | 0 | 0 |
| 3 | 221,760 | 16 | 1,580 | 6,446,563,200 | 23,950,080 | 23,950,080 | 0 |
| 4 | 42,134,400 | 123 | 26,487 | 2,686,320,806,400 | 49,451,109,120 | 6,317,740,800 | 0 |

Every exception had both equal fillings on each original pair separately before either paid. All had a positive first rival keeping the very same p. After three prior payments exactly 11,975,040 passed just the first individual test and the same number passed just the second. After four prior payments those counts were 3,158,870,400 each. The other 43,133,368,320 lacked a legal succession of both payments. Among all placements where both individual tests succeed and all four do not work, the number of achievable triples was always zero or two. The [complete counts](triples.json) include the positive cases and the partial failures. Absent counters denote zero.

For the two actual next payments the probability of every three working with no full setting is zero at cuts 0 through 2, **9/4,370** at cut 3 and **1,741/1,211,364** at cut 4. These are unconditional probabilities from the seed. Fresh second payers count in the denominator. No competitor is excluded. The stricter event has probability zero. No history stopped. The windows overlap.

## What extends beyond the count

Here is a stronger way to read the [proof](sections.md). If both individual records can finish, just **one** simultaneous triple containing 0000 and 1111 and either of 0011 and 1100 implies that the four fillings have a common setting somewhere. The converse is immediate. This implication uses the structural description of finite openings reached by the unchanged law. A proof finding a new exterior need not preserve the original triple's exterior.

If the two pairs are in different independent parts, combine the separate alternatives. Otherwise consider the four terminal branches in the admitted representation. On a branch that permits either alignment of a leaf with its attachment, one can reverse that alignment for one pair member throughout a single-test witness for the other pair. This converts the opposite orientations on the first pair to equal orientations with one common new exterior. If no such branch exists, any possible local obstruction at the untested filling would need equal letters at two places carrying different letters. This is impossible. The [referee](review/triples.md) checks the link signs and the cases with intermediate sites. Without the structural premise the abstract eight-letter control in the proof defeats the implication: fixing one setting can forbid exactly one of the four trials even though both single records and a positive rival are possible.

## Why this exhausts the bound

[Exact search](triples.py) · [Independent calculation](census/README.md). As in the [full-draw proof](../JOINT-PAYMENT-20261215-001/loss.md), indistinguishable slots from the same issue can be represented by their count of ones. Mark both pairs before compressing the other slots. At an opening with size vector n let H denote membership in the set of missing weight tuples. Remove the four marked slots from the group capacities. If q and p contribute vectors a and b respectively when their two slots are both one, each surviving tuple u gives the list
\[
 H(u),\quad H(u+b),\quad H(u+a),\quad H(u+a+b).
\]
Even when a and b coincide all positions are retained. Slots in each surviving group can be fixed once for every occurrence of u. An intersection of three such sets therefore uses one unchanged exterior. With no common four, the raw condition requires the four distinct three-entry patterns. An artificial list with exactly those patterns passes, losing one pattern fails, and adding a common four defeats strict separation.

For each q form two sets of surviving tuples by requiring both opposite or both equal fillings. These correspond to entrance parities 0 and 1 for its mixed issue. Apply the same operation to p within each set. Call the four nonemptiness answers \(K_{00},K_{01},K_{10},K_{11}\). Any one permits both payments. The first single record requires \(K_{10}\) or \(K_{11}\), the second \(K_{01}\) or \(K_{11}\). The combined record requires \(K_{11}\), also checked by direct four-way intersection. If there is a full rival for this type of p, permutations within each birth carry its p to the very same slots. Under strict separation its first pair must differ from q.

At each table multiply q's named multiplicity by the sum of its two ordered draw prices. For p compute the whole next menu by the same projection, including old-new and new-new competitors. Sum products of prefix and two-draw probabilities separately from integer multiplicities. Verify both menus normalize and every old pair's permission agrees with the four intersections. Merge histories only with identical ordered surviving group sizes and identical missing predicates. The total named placements equal the number of histories times \(\binom{8+4k}{2}\binom{6+4k}{2}\) at every cut k.

The [reconciliation](check_triples.py) compares 130 named counts and probabilities, as well as all five cuts, group counts, controls, fresh competition and stops. A fresh compilation reproduced both pilot receipts and the full independent receipt byte for byte.

The pilot through cut 2 used 118 group placements in 0.02 seconds and 14,112 KiB. At most 16 tables times 100 placements times sevenfold bit length suggested about two seconds through cut 3. It took 0.04 seconds for 1,580 additional placements. At most 123 tables times 225 placements at the next bit length suggested under six seconds through cut 4. The whole run took 0.62 seconds and 16,980 KiB peak. No case was cut.

~~~sh
r=research/TWO-CHOICES-20261215-001
prlimit --as=268435456 -- python3 -B "$r/witness.py"
prlimit --as=805306368 -- python3 -B "$r/triples.py" 2
prlimit --as=805306368 -- python3 -B "$r/triples.py" 3
prlimit --as=805306368 -- python3 -B "$r/triples.py" 4 | cmp - "$r/triples.json"
python3 -B "$r/check_triples.py"
~~~
