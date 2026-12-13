# One setting, all requests

[The proof](proof.md) gives an exact description of the subsets of the two initial requests and the next $n$ pairs of requests. The two initial requests conflict. Two successive requests on the same side conflict. These conditions together exclude exactly the impossible subsets. This test checks the strongest positive claim. At a fixed length, one **single missing word**, without changing the rest of the pattern across proposed subsets, witnesses every permitted subset by independent changes of its requested pairs.

Start from $(1,2),(3,9),(4,10),(5,11)$ on the original eight names. Make the four common writes of each round, postponing all the requests. No later preparation ever needs an input of a request. At each length use the [physical checker](one_word.py) to conjoin and forget the original relation at every birth, then compare two entire Boolean functions with the resulting missing list at fixed settings of all letters outside the trial pairs. Nothing in the outside setting is fed to the law.

* At the proof's setting the third $G$ letter and every unused fourth letter are zero. The two initial $G$ marks cannot both vanish. An odd marked double output requires a one at the preceding mark of its own side. The total marked parity is even.
* At the advisor's setting the same held letters are one. Hold an odd mixed word on the untouched last six to restore the total. The corresponding pair constraints exclude both ones at the initial $G$ and require a zero at the earlier mark for an odd double. All trial pairs start at $00$.

For each setting the first comparison checks equality with the entire stated list on all marked inputs. The second fixes each trial pair's sum at that of the base word, and tests equality with the subsets avoiding adjacent requests when read in order from the last left request back to the first, then forward along the right. Each permitted subset brings along all its own subsets, giving all simultaneous orientations needed to pay. The [general proof](proof.md) excludes the other subsets at **every** exterior, a conclusion that cannot follow from testing just these two settings.

| Rounds after the initial fork | Available names with requests postponed | Missing rows at either exterior | Permitted subsets | All subsets |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 24 | 6 | 3 | 4 |
| 2 | 56 | 486 | 21 | 64 |
| 3 | 72 | 4,374 | 55 | 256 |
| 6 | 120 | 3,188,646 | 987 | 16,384 |
| 12 | 216 | 1,694,577,218,886 | 317,811 | 67,108,864 |

These are exact counts by equality of the represented Boolean functions. They are not millions of individually run histories. The subset counts also follow by deciding whether to omit the last request or take it and omit its neighbor. The initial values for an empty list and a single position are one and two. [Both complete settings from zero through twelve rounds](one_word.json)

## A shorter unequal start

The [reviewer's second start](../review/relay.md) uses $(1,2),(3,9),(4,15),(5,21)$. The competing births are $(6,10)$ and $(7,27)$. The actual outcomes have 48,434,400 and 50,220,000 missing words respectively. No renaming could turn one into the other. Make the same four births $(11,28),(29,16),(12,13),(30,31)$ on each side. Their outputs start with $39,45,51,57$ respectively. The two trials are $(51,39)$ and $(57,45)$. Only the second works after the first decision, only the first after the second decision. On the next turn those roles reverse.

The [direct replay](five_six.py) follows both histories through eight paid reversals each. At each stage, holding all earlier decisions fixed, withhold just the latest one and keep all four subsequent writes. The same two trials now work together, in either order. [Actual pairs and receipts](five_six.json) · [A separate unequal control](asymmetric.md)

## Reproduction

From the repository root, with a 512 MiB address-space cap:

~~~sh
set -eo pipefail
part=research/WHICH-CHOICE-20261212-001/opposed
export PYTHONPATH=tools
timeout 55s prlimit --as=536870912 -- .venv/bin/python -B "$part/one_word.py" 12 | cmp - "$part/one_word.json"
timeout 60s prlimit --as=536870912 -- .venv/bin/python -B "$part/five_six.py" 8 | cmp - "$part/five_six.json"
~~~

The first pilot through two rounds took 0.21 s. Through twelve it took 4.27 s at 81,484 KiB. The single-reversal pilot took 0.25 s and the eight-reversal replay took 2.54 s at 49,396 KiB.
