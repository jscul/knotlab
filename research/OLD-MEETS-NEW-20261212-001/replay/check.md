# Old and new meetings in the three one-zero groups

The two measured tables identify the acting component on the 49-birth record. They recover the three groups of 3, 5 and 7 arms and predict which old names can meet a fresh name after spending `(4,79)`. All 202 surviving names agree with the physical replay. The independent physical-tree test agrees on all 924,176 triples in the acting component. [Frozen instrument](../instrument.md)

## Reading from the named measurements

The reader receives the whole named $(d,u)$ tables and the spent pair. In both tables each missing word contributes one unit. It uses $d<1/2$ to find the component containing the spent pair. Within it the transpositions with $d=0$ give classes of size two, five and six. It obtains $h$, the share of missing words preserved by flipping both letters, from the [two-count overlap rule](../../TWO-COUNTS-20261212-001/transfer/proof.md).

For each size, use the respective calibration $w=1,14/15,30/31$. The ratio $h_{ij}/(w_iw_j)$ is one for distinct classes belonging to the same arm. Group those classes, then compare the normalized entries between different arms. The row maximum gives the arms of the same one-zero table. The checker verifies that this grouping agrees in both directions. Three names can support the four common rows exactly when they use at most two arms or belong to three distinct one-zero tables. A survivor outside the acting component has no meeting with the new six. The comparisons concern the tested family, including the expanded arms below.

## Physical 49-birth check

The replay starts at the single knot and checks the 49 registered writes and the birth on `(4,79)` by actual conjunction and forgetting. Of 204 available names at the marked cut, 178 belong to the acting component and 26 to an independent component. After the birth, 108 of the 202 old survivors can meet a fresh name. The full measured relation after the birth verifies the whole list. In addition, 42 literal old–new trials cover all survivors through the actual transpositions with zero loss at that cut. The new six is also interchangeable. Every trial checks K1–K3.

The independent oracle uses the physical incidence tree of the replay. For a triple it finds the common node on the three paths, checks that each marked arm supports the simultaneous change of its exposed name and attachment, and tests all four local parity rows against a common setting of the other ports. It shares answers only among names held by the same physical knot. The six kinds of triple in the table each have a separate check using the four actual missing-word restrictions in the full decision diagram.

| Distinct arms | Distinct one-zero tables | Labelled triples | Common four rows |
| ---: | ---: | ---: | --- |
| 1 | 1 | 5,720 | Yes |
| 2 | 1 | 74,472 | Yes |
| 2 | 2 | 128,192 | Yes |
| 3 | 1 | 97,280 | No |
| 3 | 2 | 475,824 | No |
| 3 | 3 | 142,688 | Yes |

The shares $u(25,26)=5/6$ and $u(79,80)=31/36$ agree with the instrument. The ratios $h_{s,4}h_{s,166}/h_{4,166}$ are $1/3$ at $s=25$ and $4/27$ at $s=79$. All three quartet products still equal $196/6075$. The two literal old–new trials refuse `(25,303)` and admit `(166,303)`, with exchange shares $1/2$ and $12/31$, respectively. [Earlier fixture](../../TWO-COUNTS-20261212-001/reduced/control.md)

## Variations and controls

The $G_m$ choices `(2,2,3,3)` and `(2,3,2,3)` make two different 33-birth records. Each has two equally sized one-zero groups, with arm counts 3, 5 and 3 in the recipe order. Their measured quartet products are $392/5625$, $98/1875$ and $98/1875$. The quartet is ordinary. A marked correspondence obtained solely from the complete measured tables takes paid pair `(4,79)` to `(4,85)`. It preserves the predicted and physical permissions for all 138 survivors and the complete measured tables after the birth. A separate renumbering transports the recovered arms and every predicted permission.

Two smaller variations expand one arm to four mixed groups of five and one mixed six. Their 325 corresponding internal pairs have identical exact $d,u$ values. The calibrated zero probabilities at the attachment are $2/9$ and $2/11$, read from the free-pair unequal shares $7/9$ and $9/11$ in the same respective one-zero groups. The whole input tables reveal a boundary bias that these internal comparisons leave unresolved. All four variation births match their predicted survivor permissions. [Checker](check.py) · [Exact receipts](results.json)

## Reproduction

The 25-birth pilot including 88,560 triple checks took 0.81 s at 85,968 KiB peak RSS. The full run took 9.89 s at 449,880 KiB. Both used a 512 MiB address-space cap. An exploratory unordered reprojection of the large physical record reached the cap. The saved check uses sequential physical projection, direct old–new trials and the separate tree oracle. The constructions and the tested paid pairs are supplied.

```bash
checker=research/OLD-MEETS-NEW-20261212-001/replay/check.py
/usr/bin/time -f '%e s %M KiB' timeout 90s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot > /dev/null
/usr/bin/time -f '%e s %M KiB' timeout 120s prlimit --as=536870912 -- \
  env PYTHONPATH=tools .venv/bin/python -B "$checker" > "${checker%/*}/results.json"
```
