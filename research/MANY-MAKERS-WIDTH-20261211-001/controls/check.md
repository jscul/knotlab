# Exact menu and proof-transfer controls

The replay conjoins the actual eight-name relations and eliminates spent names. It finds offers by testing the two corners of each input diagonal in the literal missing relation. The resulting menu components are complete, include every available name, and give an exact product of the projected **missing** relations. Transitions re-read the prospective relation and compare it with the simultaneous group update. On the controlled states, a second elimination starts over from the full written roster. `knotlab` confirms the starting 130-word relation. [Checker](check.py) · [Menu replay](menus.py)

## Label updates and the square bound

The audit covers 1,868 named pair choices in five physical states. It evaluates 222 distinct representatives after checking invariance under adjacent exchanges within each tracked group. Both a controlled history and an 11-knot tape drawn with seed 418 under the specified uniform-first-name law contribute states. On every alternative, an untouched menu retains its exact missing relation and each new menu belongs to the acting menu’s descendants. One additional replay exchanges two whole three-name groups at their different physical makers and transports two later inputs. Its literal missing relations and menus agree at both later stages after the exchange.

For every representative the replay computes the actual change in child weights, then checks the provisional decrement, the same-group correction and the separate square charge for newly released pairs. The six-knot control has nine input pairs which release two tracked triples at once. Omitting the two released pairs undercounts the actual increment in the square sum by exactly $1/2$. Omitting the same-group correction undercounts a child-weight change by about $0.565946$ on another choice. The audit includes reusing a released pair and checks the conditional expectation using the actual menu multiplicities. The coefficient root and drift values use 48-digit arithmetic. The finite menu lineage also passed the bag condition for every physical name, with largest bag size 48 and largest bag size 9 after the final exterior pins.

## Transfer from the actual pinned clauses

The legal control starts with a doubled five-knot chain, marks three makers, and adds three actual receivers of shared names from the marks. Retaining one old-chain link at each step and the six receiver links gives two suppressible vertices. The compact parity presentation is connected with six holders and eight shared names. Its minimum balanced cut on the three marks is three. A width-three resolution closure saturates without contradiction, and width four suffices. The sign transports include one complemented link and one unchanged link.

On the later nine- and ten-knot prefixes the replay solves the discarded portion via an attachment set by its actual parity demand. Those two prefixes use missing words with a homogeneous visible group. Strengthening to odd-only adds one local forbidden tuple in each case. Every surviving strengthened clause image belongs to its compact local parity relation, and every original clause image is either such an axiom or true. The checker transfers actual resolutions from the original clauses, including inferences at fixed pivots and inferences with a true premise after two names are identified. A separate exhaustive test of 10,584 local substitution cases includes 1,792 requiring a weakening to reach the original conclusion’s image. [Transfer replay](transfer.py)

| Knots at the reading | Original refutation lines | Width of that refutation | Transported lines | Transported width |
| --- | --- | --- | --- | --- |
| 8 | 237 | 6 | 57 | 4 |
| 9 | 247 | 6 | 57 | 4 |
| 10 | 257 | 6 | 57 | 4 |

Both explicit proofs for each row, the exterior pins, and the literal substitution are in the [results](results.json). The width-four minimum refers to the compact parity problem. The listed width-six values refer to explicit original refutations.

## Replay

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/MANY-MAKERS-WIDTH-20261211-001/controls/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools \
  .venv/bin/python -B research/MANY-MAKERS-WIDTH-20261211-001/controls/check.py
```

The [pilot](pilot.json) took 1.23 seconds and peaked at 52,524 KiB. The full replay took 8.26 seconds and peaked at 278,716 KiB under the 512 MiB cap. An early run hit the cap during larger alternative enumeration. The retained alternative census ends with nine knots, and the exact name-first tape continues through eleven. The asymptotic rates rely on the separate proofs.
