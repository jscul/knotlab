# Exact arity controls

The four-name census finds **430 readings with a three-place realization and 312 requiring four places** under the once-measured criterion. The split test and independently formed physical joins agree on each of the three two-by-two splits. The controls also give a four-name reading that needs four places when each measured name occurs once and has a three-place realization when one measured name occurs twice.

## Complete four-name comparison

The census considers every truth mask on three and four names. It keeps the nonempty proper relations with every one-name erasure full, giving 34 ternary tables and 742 four-name tables. For each split, it evaluates all 1,156 ordered pairs of ternary tables on the four measured bits and both settings of one fresh hidden bit. Separately, it groups the missing words by identical nonempty right fibers. The split passes exactly when there are one or two distinct fibers and they are disjoint. This gives one or two rectangles, with disjoint sets on their left sides as well.

| Split | Ordered joins | Full joins | Distinct nontrivial joins | Split-test readings |
| --- | ---: | ---: | ---: | ---: |
| `01 / 23` | 1,156 | 72 | 278 | 278 |
| `02 / 13` | 1,156 | 72 | 278 | 278 |
| `03 / 12` | 1,156 | 72 | 278 | 278 |

All other joins pass K1–K3 on the measured relation. The 278-table sets are equal within each row of the table. Their union has 430 tables. For every one of the 742 readings the checker also builds the minimum-degree tree, recovers a physical table at each internal node, and literally reprojects the assembly. Selected local tables and measured projections pass the canonical `knotlab` check.

For a cut with missing rectangles $A_i\times B_i$, use the index $i$ on the left and $1-i$ on the right as the forbidden value of the shared bit. A word in one rectangle then forbids both values. For a single missing four-name word, omitting the flip gives all 16 allowed words instead of 15. The control covers a constant rectangle label as well as two nonempty labels.

## Larger controls

The checker minimizes the largest internal degree over all partitions at each rooted subtree. A subtree is eligible when its cut passes the rectangle test. The reconstruction labels the pieces of every cut from the chosen missing word, then makes the certified local patterns forbidden, with one endpoint flipped at each shared name. Literal projection uses the original measured bits and every assignment of the new hidden bits.

| Reading | Measured names | Minimum arity |
| --- | ---: | ---: |
| One missing word | 4 | 3 |
| Product of the missing factors `00,11` and `000,111` | 5 | 3 |
| Odd words and constants allowed | 5, 6, 8 | 5, 6, 8 |
| Pure parity | 4, 6, 8 | 3 |
| Even four-bit missing list with copies of its first bit | 5 through 8 | 3 |
| Weight-two four-bit missing list with copies of its first bit | 5 through 8 | 4 |

Two parallel hidden names between two four-place parity knots project to four-name even parity. Pinning one place at each of two four-place knots in a separate control gives four-name odd parity. Each projection has a ternary reconstruction. Conjoining two disconnected ternary parity relations on separate lists gives a six-name relation that fails K2. This differs from the connected realization of a product of *missing* factors in the table.

On the three-knot path with five distinct measured names, all 39,304 ordered choices of its ternary tables yield 2,514 distinct nontrivial K2 projections and 5,472 full compositions. This path is the unique trivalent tree shape at five leaves up to relabeling. Across all 17,204 admissible pair compressions of its nontrivial projections, the compressed four-name table admits a ternary reconstruction.

## A measured name used twice

On a three-knot path, measure the same bit `x` at both ends, with three other distinct measured bits and two hidden names. Of 39,304 ordered compositions, 26,880 have a nontrivial K2 projection. These give 240 distinct readings. For 48 of them all three once-measured splits fail. One such missing list, in order `x,a,b,c`, is

```text
0111 1001 1010 1100
```

Its two end tables on `(x,a,p)` and `(x,c,q)` both permit `000 001 011 101 110`. Its middle table on `(p,b,q)` permits `000 010 011 101 110`. All three tables and their exact projected reading pass the canonical test. Counting `x` once as an observed distinction and twice in the physical assembly is the change that allows this arity-three realization.

## Copying one letter in the missing list

Take the four-bit even words and the four-bit weight-two words as missing lists. To enlarge them, append exact copies of the first bit to each missing word. The lists keep eight and six words and differ only on the two constants. Grouping the copies first preserves the arity-three tree of the even list and gives an arity-four tree of the weight-two list.

The lower bound of four for the weight-two list persists at every number of copies. Prune a proposed trivalent tree down to one copy and the three other leaves. Its two-by-two split has one copy and one other variable on one side. If all copies are on that side, rows of left weight zero, one and two give three different nonempty fibers. If there are copies on both sides, both values of the common copied bit have two different nonempty fibers as the single other left bit varies. These fibers are separated by the copied bit on the right, giving four in total. Neither cut meets the two-rectangle condition.

At known coordinates, the all-zero membership query distinguishes the two lists. The uniform laws on distinct allowed words have total variation $2/(2^n-6)$, since their supports are nested and differ by two words. For $s$ independent samples the variation is $1-(1-2/(2^n-6))^s$. With a uniform hidden translation of the list, the probability of touching any forbidden word in $q$ membership queries is at most $8q/2^n$ along the algorithm's all-allowed transcript. Coupling both lists by the same translation gives this same bound on distinguishability. These calculations distinguish the explicit sparse input from either observation model.

## Reproduction

From the repository root, run the small pilot and then the full check. The address-space cap is 512 MiB. The pilot took 0.33 seconds at 15,744 KiB peak RSS. The full check took 2.14 seconds at 27,660 KiB peak RSS.

```bash
/usr/bin/time -f 'pilot %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools python3 -B research/ARITY-TEST-20261211-001/controls/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools python3 -B research/ARITY-TEST-20261211-001/controls/check.py
```

The [pilot](pilot.json) and [complete results](results.json) include the exact multiplicities, reconstructions and the repeated-name witness. These checks concern possible physical realizations of a reading.
