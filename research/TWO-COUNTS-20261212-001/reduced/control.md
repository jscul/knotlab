# Checking which old names may meet a new one

**Claim checked.** From two measured shares on every pair, infer whether an old name may meet a fresh one whenever some pair among that old name and the two spent names has unequal share different from one half. The [proof](../transfer/vanishing.md) leaves open one type of obstruction in the remaining case. We tested its explicit prediction and the limit of a simpler comparison under the [fixed controls](controls.md).

## Direct three-name test

[The predictor](triples.py) takes the named measurements, obtains the pair flip shares from [the overlap rule](../orientation/check.py), then finds the four branches of every four-place table requiring two ones. Compare the entire unordered set of partitions, including which names occur together, with the actual descriptions. Independently, a triple $i,j,k$ admits all four orientations of one parity at a common exterior precisely when

$$H\cap F_{ij}H\cap F_{ik}H\cap F_{jk}H\ne\varnothing,$$

where $F$ flips the indicated two letters. The script checks that literal intersection over the entire missing list. It tests each unordered triple once, since which two of its three names are marked as spent makes no difference to this permission.

| Unequal share on the three pairs | Permission | Refusal detected at a four-place table | Other refusal |
| --- | ---: | ---: | ---: |
| At least one differs from half | 550,990 | 166,398 | 0 |
| All three equal half | 572,610 | 35,954 | 490,264 |

All 4,547 partitions agreed, across 5,399 descriptions with up to fourteen names. All 717,388 decisions in the first row agree. None of the refusals detected by the four-place test were false. The 490,264 remaining refusals occur at the other type of table, requiring exactly one zero, by [the normalization](normal.md). The table does not say that this second type cannot be read. These [1,816,216 triples](triples.jsonl) belong to an enlarged family covering the physical ones. The counts do not describe an order of growth or frequencies in it.

## Two physical replays

The [tree transfer](marked.py) verifies legality at every step. The [separate replay](replay.py) uses the listed pairs on the original relation, conjoining each knot and forgetting exactly its spent pair. It checks the resulting measurements and also attempts the births themselves. [Exact histories, measurements and outcomes](marked.json).

* In the [nine-birth example](../review/permission.md#a-physical-disjoint-path-refusal), proposals $(15,22)$ and $(39,46)$ each have exchange loss $17/62$. Take either and the other has loss $1/2$ and is refused. After taking $(15,22)$, new name 63 can meet 16 (exchange loss $3/62$) and cannot meet 39 (loss $1/2$). This verifies both advisor predictions.
* In the [49-birth example](../transfer/vanishing.md#a-quartet-tie-on-an-actual-one-zero-table) there are 204 available names. On $4,25,79,166$ all six unequal shares are one half and all three products of simultaneous flip shares are $196/6075$. Spend $(4,79)$. New name 303 cannot meet 25 (exchange loss $1/2$) and can meet 166 (loss $12/31$). Comparing the three products loses this distinction. Even the six **individual** flip shares here are not all equal. There is no collision of entire measured patterns in this example.

## Reproduction

From this directory, the nine-birth pilot and both tree replays took 0.02 and 0.20 seconds. The separate pilot and both physical replays took 0.16 and 0.73 seconds, peaking at 57,760 KiB. The three-name pilot through ten took 0.12 seconds and the full comparison through fourteen took 9.18 seconds, peaking at 15,756 KiB.

~~~bash
set -eo pipefail
timeout 50s prlimit --as=536870912 -- python3 -B marked.py | cmp - marked.json
timeout 90s prlimit --as=805306368 -- ../../../.venv/bin/python -B replay.py
timeout 100s prlimit --as=536870912 -- python3 -B triples.py 14 | cmp - triples.jsonl
~~~
