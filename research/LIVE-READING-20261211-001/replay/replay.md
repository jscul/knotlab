# Physical replay of recurring choices

The same six-name rule produced an accepted and a refused pair with isomorphic marked views and equal co-knotted step counts in three successive rounds of one history. Each round actually wrote the accepted pair, followed by a second cross use that recovered the configuration for the next round. Between the rounds, the replay spent every older available name except one reserved pair, which made the next comparison group. [Frozen instrument](../instrument.md) · [Main results](results.json) · [Third round](stress.json)

| Radius | Steps for either pair | Knots before the choice | Names read | Accepted pair | Refused pair | Older names used after renewal |
| ---: | ---: | ---: | ---: | --- | --- | ---: |
| 1 | 9 | 17 | 38 | `11,43` | `11,67` | 32 |
| 3 | 13 | 56 | 116 | `71,183` | `71,223` | 110 |
| 6 | 19 | 146 | 296 | `227,519` | `227,583` | 290 |

## Allowed words on the physical names

An independent SAT projection enumerated the full readings at the first four stages. The missing word counts were 30 on six names, then 96 on eight, 252 on ten and 384 on twelve. Consuming one surviving pair yielded 1,152 missing words on fourteen names. Using one name from each surviving pair instead yielded every word. `knotlab` confirmed K1–K3 on the first two positive readings and returned `[false, true, true]` on that refused trial. Permuting names and shuffling the four-knot record preserved all 4,096 words with their original verdicts. [Main results](results.json)

For the longer histories, a Boolean decision diagram projected the conjunction of the original six-name factors. The replay checked each proposed birth by comparing opposite input corners of the current missing words, then conjoined a literal new knot and quantified its two inputs. A separate elimination pass over the unordered physical roster recovered exactly that relation at the comparison stages and tested each alternate physical trial. Fresh trials were kept outside the written history. The accepted trials passed K1–K3 by direct forgetting, one name at a time. Every word extended in the refused trials. [Physical checker](check.py) · [Elimination code](diagram.py)

At the first long comparison the exact missing count was 15,335,424. The actual two uses led to 12,386,304 and 18,874,368 missing words. Each count also matched the independent product formula below. Across the two main comparisons and their two renewals, deleting any one of the 150 individual physical knots under test restored every word on the fixed set of observed names for that stage. At radius 6 the first, middle and last physical knots were separately omitted before and after the two uses, with the same result. In all three rounds, splitting either shared input of the second use restored every word. Each renewed reading preserved the earlier projection when its names were kept for measurement after the two uses. [Main omissions](results.json) · [Third-round omissions](stress.json)

Every old joint state extends across a birth. When the two input values sum to zero or one, four new zeros suffice. When they sum to two, choose one new one. For an omission at the newest knot, the old reading projects freely after forgetting its two inputs. For an earlier omission, free projection at the previous stage allows both inputs to be chosen to extend the four fresh bits. The six-name rule admits at least one input assignment for each fresh word. These facts give the induction behind the deletion controls. Splitting one input leaves a free alias in the newest knot, so the two choices for that alias give consecutive weights and at least one is allowed.

## What repeats

After the first use and two crosses, the missing words have two independent pairs of weight one. The other groups, `C` and `D`, each have four names. One group has weight two and the other has odd weight. Spending either surviving pair creates `X`, a four-name group with weight two in every missing word.

Each prolongation consumes the two newest names of one group and leaves the other two as a residue. For `X`, every residue has weight one and every new group has weight two. The elongated `D` reading has three allowed forms among its missing words.

| C | D residues | Current D group |
| --- | --- | --- |
| Odd weight | All odd | Weight two |
| Weight two | All odd | Odd weight |
| Weight two | Exactly one even | Weight two |

For `L` prolongations of each group, `p` other pairs of weight one and `g` other four-name groups of weight two, put `F = 2^(p+2L) · 6^(g+1)`. The comparison has `F(96+36L)` missing words. A cross on `C` and the current `D` group keeps only the sectors with all D residues odd and gives `252F` missing words. The second cross gives `384F` and restores the initial form with new groups. A cross on `C` and the current `X` group is refused because flipping one X name changes its weight from two to one or three.

The replay prolonged each group by `2R+4` for radius `R`. The two pair separations were exactly `2R+7` co-knotted steps. For each pair it kept all knots incident on names within `R` steps, including their boundary names. Matching the two chains in their prolongation order supplied a proposed bijection. The physical incidence check verified that it preserved both marked names, the names within the radius, full physical incidences and the number of occurrences of every visible name. The same recurrence supplies the continuation for arbitrary radii. Spending older pairs or whole four-name groups between rounds uses each old name in finitely many rounds when the construction is continued. [Checker](check.py)

Every name in the witness can flip by itself at the common all-zero solution. A flip gives weight one at each affected physical knot. This argument applies to the continuing witness as well as the finite prefixes. The readings in the table are finite observations of that witness. If every name is eventually spent, the full infinite roster has no single-occurrence names left to read.

## Reproduction

The radius-zero pilot took 0.842 s and peaked at 49,104 KiB. The two-round run took 5.265 s and peaked at 133,172 KiB. Extending to radius 6 took 13.166 s total and peaked at 354,116 KiB. That history ended with 293 physical knots. The commands cap address space at 512 MiB. [Pilot](pilot.json) · [Main results](results.json) · [Third round](stress.json)

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/LIVE-READING-20261211-001/replay/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/LIVE-READING-20261211-001/replay/check.py
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/LIVE-READING-20261211-001/replay/check.py --stress
```
