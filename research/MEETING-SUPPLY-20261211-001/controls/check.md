# Exact checks on connected meetings

The eight-place knot permits odd weight and the two constants. Read each old
record by trying both values of every twice-used name, retaining an available
word if some physical assignment works. The resulting tables agree word for
word with a second read that eliminates the shared names by decision diagram.
The decision diagram also checks K1–K3 by forgetting each available distinction
in turn. [Prior projection code](../../LIVE-READING-20261211-001/replay/diagram.py)

For each proposed set, fix the outside letters and ask whether the old missing
word count reaches $2^{|S|-1}$. Every missing word in these records shares
one total parity. To exhaust the sets, remove one selected bit, determined by
that parity, and intersect the tables for the two fillings of each other
selected bit. Count the surviving sets by size. Literal grouping of missing
words by their outside letters independently gives the same verdicts for all
4,330 nonsingleton subsets at the seed and after one birth, and for a
representative of each extremal type in both second-birth records.

| Old record | Missing words | Sets that can meet | Largest set and its maker counts | Labeled minimal failures |
| --- | ---: | ---: | --- | --- |
| Seed | 126 | 238 of 247 | 6 | Eight of size seven |
| One birth | 1,920 | 3,250 of 4,083 | 8 from 4+4 | 72 of size six, all 5+1 |
| Second birth within one six | 28,704 | 36,301 of 65,519 | 10 from 2+4+4 | 144 of size five, 120 of size six |
| Second birth across the two sixes | 27,900 | 38,532 of 65,519 | 10 from 3+3+4 | 112 of size five, 60 of size six |

Every pair is offered in all four rows. Physically writing and projecting all
28 first choices verifies that each is legal and is a renaming of the one-birth
row. On that row, the 30 same-maker and 36 different-maker second choices
also all pass K1–K3 and reduce to the two listed records by explicit name
bijections on their physical knots.

After one birth the same-sized selections `(2,3,4,5,6,8)` and `(2,3,4,5,8,9)`
both have all 15 pairs offered. The best fixed outside word for the first
selection leaves only 31 missing words of the required 32. The second attains
all 32 with outside names `(6,7,10,11,12,13)` fixed to `101000` in that
order. After a same-maker second birth the five names `(4,5,6,8,14)` already
fail, with at most 15 of the required 16. After a different-maker second
birth the whole five-name group `(3,4,5,6,7)` likewise reaches only 15.
[All counts, maker occupancies and named samples](results.json)

## Actual later knots

For one maximum selection in each row, grow three explicit arrangements of
the two-input writes, joining in ascending order, descending order, and two
balanced parts at each division. Every written prefix passes K1–K3 under
physical projection, before any observation pins. The new knots form one
connected part through fresh shared names. Its only names from the old
record are the selected original names. Pin five mixed loose letters at
each unfinished write and all six at the last. The earlier missing class
persists on the current representatives with these pins, and the new
component alone exposes exactly that class on the original names. The
four maximum readings have 32, 128, 512 and 512 allowed words.

All 18 successive pair orders on `(2,3,8,9)` after one birth pass. A fixed
arbitrary renaming matches all 1,920 old missing words and all 3,250 passing
sets, and preserves the chosen continuation's eight-word reading on its exact
renamed inputs. Changing one final pin while keeping the loose outputs mixed
turns the missing exterior word into an allowed word. Omitting any one of
the five later knots in the matched six-name meeting frees its original
six-name reading. For three original names `(2,3,8)`, `knotlab` independently
checks the raw later knot clauses and pins with all fresh names quantified
away. Two choices of old outside word give the even and odd four-word
relations, respectively, both with K1–K3.

Four further cross writes after the first birth give separate mixed factors
on `(6,7)` and `(12,13)` in the missing relation. Spend each pair by one
legal write. Its fresh six is a separate missing factor of weights two
and four. The two new writes give separate components of later knots and
admit a common exterior missing word with both fresh sixes pinned to mixed
even words. All 52 immediate attempts to cross the two factors at those
three stages produce the full allowed relation and fail K1.

## Four letters with varied tables

For letters `0,1,2,3`, let the missing words satisfy
$d=a+(b\mathbin{\mathrm{XOR}}c)\bmod4$, using the two bits of each letter
for XOR. The 64 missing and 192 allowed words each pass K1–K3. Joining
`(b,c)` and `(a,d)` separately can expose the missing relation exactly.
Write $t=b\mathbin{\mathrm{XOR}}c$ and $u=d-a\bmod4$, then spend $t,u$
in a new table $w=u-t+z\bmod4$. The local tables and all three projected
prefixes pass K1–K3. Those prefixes have 48, 12 and 12 allowed words.
With both final names $z,w$ fixed to zero, the later knots alone expose
exactly the original 64 missing words.

For the partition `(a,b)` and `(c,d)`, the 16 left pairs have eight distinct
sets of right completions. Conditional on one hidden letter, the two local
relations admit a Cartesian product of left and right pairs. Enumerating all
intersections of right-completion sets shows any such product has at most
eight of the 64 required words. At least eight hidden letters are necessary
even for arbitrary local relations. Eight suffice by assigning one hidden
letter to each distinct completion set. The proposed one-letter joining
with four values therefore fails, even with nondeterministic local tables.

## Replay and bounds

From the repository root, with the repository's Python environment and
`knotlab` dependencies available, run

```bash
prlimit --as=536870912 -- .venv/bin/python -B research/MEETING-SUPPLY-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- .venv/bin/python -B research/MEETING-SUPPLY-20261211-001/controls/check.py \
  | cmp - research/MEETING-SUPPLY-20261211-001/controls/results.json
```

The capped pilot took 0.48 seconds and about 25 MiB peak resident memory.
The full run took 5.30 seconds and about 62 MiB peak resident memory.
The numerical census covers the seed and two births. The larger hand-built
records check particular orders, the original names, and the separated
factors. The test concerns possible meetings. The general criterion and
probability claims have separate proof obligations. [Criterion](../criterion.md)
