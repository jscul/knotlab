# Testing the record by its present part sizes

Both [physical histories](check.json) begin at the seed. They have 484 available names after three raw inputs. After a fourth zero and the delayed use they have 820. The first three results and the interim zero agree with the [prescribed connection test](../delayed_replay/check.md) on each corresponding input string.

| Free inputs | Sizes of the three markers | Both options physically available at the old read? | Paid reports |
| --- | --- | --- | --- |
| 1100 | 34, 26, 14 | Yes | 1001 |
| 0110 | 30, 26, 18 | Yes | 0100 |

At every aging birth the [checker](check.py) computes all single permissions from the full physical missing relation, selects a part by rank, tests the actual product formula and identifies the two groups by exchange. It uses one prescribed match in the comparison, checks each physical birth by conjoining and eliminating and compares its missing table independently. The three older markers are read after both additional aging intervals. The old response is read by its prefix, with no past report used to choose a branch. Both proposed inputs are physically legal and jointly refused. In addition to these two physical histories, direct arithmetic checks every one of the 4,096 binary inputs of length twelve. It compares the delayed recurrence at every shorter prefix and checks rank during every single marker update. The prefix bound uses all 136 cuts in the checked comparison [tables](../selection/check.json).

An initial two-round run took 6.57 s. The first extension reached the 1 GiB limit on repeated one-name elimination. Eliminating the same set in one pass took 4.53 s at two rounds with identical results. The full physical and arithmetic check then took 27.28 s and 355,332 KiB under the same limit. No history was dropped. Rerun from the root.

~~~sh
set -eo pipefail
part=research/COMBINE-CHOICES-20261212-001/ages
PYTHONPATH=tools OPENBLAS_NUM_THREADS=1 timeout 180s prlimit --as=1073741824 -- \
  .venv/bin/python -B "$part/check.py" | cmp - "$part/check.json"
~~~
