# A released pair and an early double on the same physical record

Two legal orders of fifteen eight-name knots end with identical physical names, identical knot incidences and the same allowed relation on the entire list of available names. At two nested doubles, one order uses the pair after four single uses of its maker. The other spends it immediately after that maker is born. Each maker is outside the component of possible seeds. At both early doubles each input has several available partners.

## Physical writes and offers

The seed `S` uses two names to write `U`. One name from each writes `X1`. Its four single children take the other inputs twice from `S` and twice from `U`. Its two remaining names write `D1`. Inside `D1`'s new six, a double writes `U2`, a single from each writes `X2`, and four single children of `X2` take their other inputs once from `D1` and three times from `U2`. The remaining pair writes `D2`. At each level the alternate order puts its `D` before the four singles and keeps every physical name in the same knot. Each chronological prefix has a constrained, nonempty allowed relation with full one-name erasures.

The checker reads the menus from the exact missing relation at each stage. A pair is offered when two missing words agree elsewhere and differ on both proposed inputs. This is the [physical completion test](../../EIGHT-MAKERS-20261211-001/proof/identities.md). Each step also conjoins its actual eight-place knot and quantifies the two spent names to check the resulting physical binding.

| Maker | Reserved pair | Partners per name before the four singles | Partners per name after the fourth | Other offers then | Chance that the pair acts next |
| --- | --- | --- | ---: | ---: | ---: |
| `X1` | `19,20` | 15, 19, 23, 27 | 1 | 435 | 1/16 |
| `X2` | `61,62` | 13, 15, 19, 23 | 1 | 713 | 1/30 |

The last column uses the stated uniform eligible first name followed by a uniform legal partner. At the late writes there are 32 and 60 eligible first names respectively, with each released name offering just the other. At the early writes the first menu of each row still applies, and the chances for these same pairs are 1/120 and 1/286. At either late release an explicitly disjoint alternative write also passes all K1–K3 checks. The sole partner becomes certain conditional on touching one of the two names.

## Conditional states

For each release, fix the rest of the available list to the exterior part of a missing word. The raw physical solver gives `00,11` for the pair. With that same context and the actual new knot present, the physical projection on the fresh six is exactly odd-or-constant, with 34 allowed words. One bit change in the exterior context gives all four pair words and all 64 fresh-six words in both examples. Quantifying the exterior instead of pinning it gives these same full readings.

An exact count over **every** context gives only the equality and full pair tables after each late release. The equality counts are 265,974,048 of $2^{30}$ contexts at `X1` and 7,860,235,289,886,720 of $2^{58}$ at `X2`. Both early doubles have a context yielding the same equality reading. Both also admit a context with pair reading `01,10`, giving the 32 even words on the fresh six. Exact counts of the five early pair tables are in the JSON.

Separating either one of the two shared names into two hidden copies makes all 64 fresh words possible at either late equality context. The canonical `knotlab` check verifies K1–K3 on the six-name conditional tables and verifies the loss of K1 after either split. For the two-name interface the checker applies the three allowed-state conditions directly. The canonical CLI requires two loops plus a contact.

## Order erasure and the failed control

The erased reader receives only the physical name sets. It counts orders by prefix subsets, allowing a new knot exactly when it has two names already present. A full intermediate reading would stay full on all later writes, since any six fresh bits at an eight-place knot can be extended by its two inputs. The final binding is constrained, so those orders have K1 at every prefix. The same completion test gives K2 by induction from the one-knot start, since every successor's missing words have fixed parity. The all-zero state gives K3.

There are 2,851,200 compatible orders on the fifteen-knot record. The possible seeds are `S,U`. Both `X1→D1` and `X2→D2` are recognized after renaming and shuffling. Each has orders with all singles first and with its double first. Deleting both shared names at the first double separates an eight-knot younger side. The younger side of the second is just `D2`, strictly contained in the first. A legal extra double takes `6,7` from `S` and gives a third possible seed. Both recognized cuts and their younger sides persist in this extension.

The legal eight-knot control changes the other input of the first and fourth single children of `X1` to a name made by `D1`. The four singles and the double still exist in the erased record. Two singles now descend from the double, and none of the 80 compatible orders places all four singles first. The reader rejects the double after renaming and shuffling. Cutting its two direct shared names leaves a connected physical record in this control.

## Reproduction

Run from the repository root with PySAT in the virtual environment. The address-space cap is 512 MiB. The one-level pilot took 0.34 s and 38,880 KiB peak RSS. The full run took 1.52 s and 178,100 KiB peak RSS.

```bash
/usr/bin/time -f 'pilot %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/TIMELY-RELEASES-20261211-001/controls/check.py --pilot
/usr/bin/time -f 'full %e s %M KiB' timeout 90s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/TIMELY-RELEASES-20261211-001/controls/check.py
```

The [pilot results](pilot.json) and [full results](results.json) include both orders, the physical name sets, complete partner lists for the tested releases, pinned contexts and their exact allowed words. The supplied orders verify finite possibilities and the loss of actual timing under erasure.
