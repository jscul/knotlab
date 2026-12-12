# Which part of the choice survives in the earlier binding?

I enumerated all physical assignments, including those that violate exactly one knot. This gives each projection and its result under every one-knot omission without using the prediction about signs. For each carried reading I then calculated the next projection from just that reading and the newest knot, explicitly trying both values of the hidden letter. The comparison starts at the single knot. [Code](controls.py) · [Exact words and offers](controls.json)

| Which rule | All eligible readings, by number of knots | Still reachable from the first reading | Width along the history |
| --- | --- | --- | --- |
| Four, require every reading | 1, 1, 3, 3, 9 | 1, 1, 2, 2, 4 | 4, 6, 7, 9, 10 |
| Four, require some reading | 1, 1, 3, 4, 5 | 1, 1, 2, 2, 0 | 4, 6, 7, 8, 9 |
| Three, require some reading | 1, 1, 3, 4, 4, 4 | 1, 1, 2, 4, 4, 4 | 3, 4, 4, 4, 4, 5 |

**A decision the inherited readings cannot give.** After writing 0123, 0456, 2578, the two inherited readings agree that 1 and 4 are opposite in their missing words. A third reading made possible by the same knots puts them together. Requiring every reading therefore refuses this meeting. Even carrying *all* readings obtained by the stated elimination at each step would incorrectly allow it. In the actual rule all six available names can then take one-input births. A single inherited reading suffices for the calculation **after** the choice. It cannot always authorize that choice.

**Interventions.** At the next stage of the first history, omitting the second knot admits the formerly refused meeting of 1 with 8. The existing meeting of 1 with 9 remains possible. At four knots of the three-name history, omitting the first knot instead removes the offer of 5 with 6. Recompute the lists at the changed stage. The two tested names and their own knots remain in place. These changes to the physical menu differ from holding a list fixed while testing its omitted knots.

**What remains if every used input is forgotten?** In the four-name example just after the first meeting, all 64 words on the six available names extend. The three genuine bindings of width seven each retain one spent name. In all three samples the projections on the available names alone stay free after the first meeting. In fact the first meeting closes a chain of shared names. All later knots stay joined through shared names. Hiding every shared name therefore leaves one component with a closed chain. The [extension argument](proof/readings.md#when-a-word-fails) gives every word at every later stage. This is a limit on what these particular rules transmit to names free for the next birth.

The three-knot pilot took 0.19 s, the full check 2.19 s with less than 17 MiB resident and a 384 MiB address-space cap. The canonical test checked 38 distinct ordered missing-word tables, including the two physical arities. From the project root use the following command, or add `--pilot` and omit the comparison.

```sh
D=research/WORD-GROWTH-20261211-001
prlimit --as=402653184 env PYTHONPATH=tools .venv/bin/python -B "$D/controls.py" | cmp - "$D/controls.json"
```
