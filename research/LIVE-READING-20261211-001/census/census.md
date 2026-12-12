# Exact census through the first refusal and its successor

The first refusal is possible with four physical knots. All 133 pairs tested on the reached representatives with fewer than four knots are offered. At four knots, three of the seven records have all pairs offered, and four have refusals alongside offers. The census checks every pair on each reached record through five knots. [Frozen comparison](../instrument.md) · [Exact results](results.json)

## Symmetric primitives

A permutation-invariant binary relation is specified by the weights it excludes. Complementation pairs weight (k) with weight (r-k). I enumerated all 42 such choices for arities one through six, including the empty and full tables, and checked the three conditions on literal allowed words. Acceptance at the seed agrees with taking a nonempty set of excluded weights with no two consecutive. The two formal two-name cases have too few names for the canonical checker and have no width gain. [Primitive census](results.json)

| Arity | Excluded weight sets passing the three tests at the seed | Continue at the first meeting |
| --- | --- | --- |
| 1 | None | None |
| 2 | ({1}), ({0,2}) | None |
| 3 | ({0,3}) | None |
| 4 | ({0,4}), ({2}), ({1,3}), ({0,2,4}) | Both parity relations |
| 5 | ({0,5}), ({1,4}) | None |
| 6 | ({0,6}), ({1,5}), ({2,4}), ({3}), ({0,3,6}), ({1,3,5}), ({0,2,4,6}) | ({2,4}) and both parity relations |

Any birth changes the number of available names by (r-4). For a parity primitive, the old equation and the new equation both prescribe the parity of the same two shared names. They are compatible exactly when the parity of all remaining names is the sum of the two equation constants modulo two. Either required parity on two binary names is realizable, so every pair is offered. Arity four has no gain, and arity five has no first meeting. The six-name relation excluding weights two and four is the first candidate in this census with both a gain and an actual refusal.

## Reached six-name records

Each shared name identifies its two physical knots. The number of shared names for every pair of physical knots, together with six places per knot, determines the entire record up to renaming. The remaining names each occur in just one knot. I enumerated all permutations of the physical knots to identify equivalent records and explored every reached representative. Within a record, names available from the same maker can be exchanged while fixing the rest. One trial for each pair of makers, allowing both inputs to have one maker, therefore accounts for every pair. [Checker](check.py)

| Physical knots before trial | Records up to renaming | Maker classes tested | Pairs offered | Pairs refused | Records with a refusal | Reached records at next size |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 15 | 0 | 0 | 1 |
| 2 | 1 | 3 | 28 | 0 | 0 | 2 |
| 3 | 2 | 12 | 90 | 0 | 0 | 7 |
| 4 | 7 | 65 | 354 | 108 | 4 | 25 |
| 5 | 25 | 342 | 1,287 | 988 | 21 | 106 |

Counts for pairs sum over one representative of each record. They do not assign a weighting to orders. Every refusal in this range comes from a full projected table. Every trial passed K2 and K3. The decisions on the 106 reached six-knot records are outside this census. [Exact record and trial data](results.json)

## Literal projections and controls

For each trial I assigned the literal shared names in every way. At each assignment I intersected the visible allowed words of the physical knots, then took the union over the hidden assignments. I independently composed the previous available-name table with just the fresh primitive, then forgot the two inputs. These matched on every compared word set. Literal SAT using one exclusion clause per forbidden physical word verified the named sequence, all its final pair classes, and an earliest refusal from a different reached record. The primitive census and representative first meetings also agreed with the canonical `knotlab` check. [Checker](check.py) · [Signed tables](results.json)

Starting with `(0,1,2,3,4,5)`, the writes using `(0,1)`, `(2,6)` and `(3,7)` exclude exactly 96, 252 and 384 words respectively. They gain two available names at each step. In the resulting four-knot record, `(4,5)` is offered and `(4,8)` is refused. The latter trial allows all 16,384 words. The record also offers `(10,14)`, a pair from two different makers. A second four-knot record with a refusal consists of `(0,1,2,3,4,5)`, `(0,1,6,7,8,9)`, `(2,3,10,11,12,13)`, and `(4,6,14,15,16,17)`. There the refused pair `(5,10)` likewise allows every word on its proposed list.

I tested 2,436 single-knot omissions across the 423 representative trials, including refusals. Every omission gave the full relation on the same measured names. On each of the three designated writes, splitting either shared input into distinct hidden names also freed the fixed list. The three proper-projection controls allowed all 128, 512 and 2,048 words respectively. Literal SAT confirmed the designated omissions and splits. The results hold the measured names fixed when a knot is omitted. A new choice made from the resulting physical record would use the newly computed available names. [Physical controls](results.json)

At the common all-zero assignment every physical knot is satisfied. A single name can flip by itself, since each affected knot then has weight one. This gives the source witness for the measured distinctions on these records. The finite census establishes its earliest refusal and the checked interventions. It does not quantify over all future orders or evaluate the proposed limit on reading nearby knots. [Proof of the general statements](../proof/proof.md)

The pilot took 0.08 seconds. The full replay took 17.86 seconds and peaked at 30,784 KiB under a 384 MiB address-space cap. The exact signed masks of the named examples are included in the results. Each mask's bit index is the binary assignment read in the declared low-bit-first order. The census keeps counts and digests on the remaining tables.

```sh
prlimit --as=402653184 .venv/bin/python -B research/LIVE-READING-20261211-001/census/check.py --pilot
prlimit --as=402653184 .venv/bin/python -B research/LIVE-READING-20261211-001/census/check.py > research/LIVE-READING-20261211-001/census/results.json
```
