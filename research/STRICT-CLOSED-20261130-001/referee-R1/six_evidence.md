# Recount of the closed six-knot classes

The six-knot census, the stock-take control, and the built closing birth all reproduce. Starting from six named knots, assigning each knot's three holdings to shared distinctions, and removing duplicates under all knot relabellings gives 640 connected named patterns in six classes. Each row below represents one class. [Counts and raw partition results](six_counts.json)

| Pairs of knots sharing two distinctions | Named patterns | Allowed states | Strict partitions | Bound triples | Every law needed |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 10 | 102 | 2 | 0 | 0 |
| 0 | 60 | 86 | 1 | 0 | 0 |
| 1 | 180 | 94 | 2 | 2 | 2 |
| 2 | 180 | 118 | 4 | 0 | 0 |
| 2 | 90 | 98 | 0 | 0 | 0 |
| 3 | 120 | 126 | 4 | 4 | 4 |

For each class, the recount visits all 280 unordered partitions of its nine distinctions into three blocks of three and all 512 joint states. It checks every eligible partition for each reading being a function of a single knot and records the support and count of all eight words under the full laws and every individual deletion. All eligible partitions admit the six unequal words. A partition admits `000` exactly as many times as three distinctions, one from each block, can together be held once at each of the six knots. The direct state counts agree with this second check. The counts and every listed example match the frozen output, including the class identities. All six bound partitions passed K1–K3 in each choice of contact when the nine raw distinctions were forgotten. [Frozen results](../out/strict_closed.json) · [Canonical checks](six_canonical.json)

The stock-take's system has four strict partitions, all bound. Each of its 24 single-deletion checks adds two `000` states and two `111` states. The tested five-knot start has two strict partitions, each with all eight words and two states for each equal word. Adding `(2,4,5)` removes both states for each equal word in both partitions. Its parents supply one distinction each, `2` from `(0,1,2)`, `4` from `(4,6,8)`, and `5` from `(5,7,8)`. Both resulting triples require all six laws, including the closing birth. [Counts and deletion results](six_counts.json)

There are two inequivalent ways to obtain a five-knot precursor of the one-pair class by omitting a knot that can be restored from three separate parents. Omitting `(2,4,5)` or `(3,6,7)` takes one distinction from a parent in the pair when restored. Omitting `(4,6,8)` or `(5,7,8)` takes none from the pair. Relabellings within the completed class exchange the two choices of each kind. Each of the four supplied restorations gives two bound triples, both requiring the restoration. The experiment tested growth from the first kind. [Omissions, parents and state counts](six_counts.json)

## Credit and wording

- **Not a block, prior enumeration.** The earlier strict-majority check already counted all 432 inclusion-minimal six-law covers and exhibited the stock-take class. Its released JSON retains the count and one example. A fresh enumeration of the fixed-block families checks 397,593 candidate sets before enforcing the two-holder bound. It reproduces the older totals and assigns 324 of the minimal six-law covers to the one-pair class and 108 to the stock-take class. Counting distinct labellings of the bound partitions gives the same split. The six-knot study adds the class classification and its closing-birth comparison. [Earlier output](../../ONE-RULE-20261130-001/referee-R1/local_strict.json) · [Recount](six_counts.json)
- **Narrowing, completing birth.** In the decision's sentence beginning “The one closing birth that would supply the ingredient”, describe the tested `(2,4,5)` birth as taking one loose distinction each from three parents. The second possible kind of precursor prevents a uniqueness claim for that tested closure. [Decision](../decision.md)
- **Not a block, smallest family.** In the README, replace “Closed systems of three-place knots at six knots, as the smallest family” with “Six three-place knots, the smallest closed case with nine distinctions to read”. Make the same clarification in the decision's scaffold list. The shorter closed pattern `(0,1,2) (0,3,4) (1,3,5) (2,4,5)` has six distinctions. Nine distinctions with two holders each require 18 holdings, hence at least six three-place knots. [README](../README.md) · [Decision](../decision.md)
- **Not a block, evidence overlap.** The stock-take control's four triples were seen before freezing. The built control's two triples and all-law necessity follow from the one-pair class result after marking one of its laws as a birth. The five-knot precursor's word counts check what the marked birth changes. [Frozen predictions](../README.md)

## Replay

From the repository root, use one process at a time. The pilots cover the controls and a prefix of the structural and fixed-block enumerations. The full count took 0.27 seconds and peaked at 15,160 KiB. The canonical check took 0.15 seconds and peaked at 16,600 KiB.

```bash
ulimit -v 1572864
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python -B research/STRICT-CLOSED-20261130-001/referee-R1/six_recount.py --pilot
.venv/bin/python -B research/STRICT-CLOSED-20261130-001/referee-R1/six_recount.py
PYTHONPATH=tools .venv/bin/python -B research/STRICT-CLOSED-20261130-001/referee-R1/six_canonical.py --pilot
PYTHONPATH=tools .venv/bin/python -B research/STRICT-CLOSED-20261130-001/referee-R1/six_canonical.py
```

These checks cover finite unsigned not-all-equal systems and the stated three-place class size. Growth from the other kind of precursor and larger classes were outside this recount.
