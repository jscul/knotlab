# Chosen arrivals from unordered knots

Both laws replayed through the selected products at counts 4, 8 and 16 and the return at 32, from each of the five- and six-knot starts. The delayed positive-V schedule also reached the selected product at 32 and the return at 64 from both starts. Every written pair was offered at the previous prefix. At every prefix that admitted one interpretation, a separate enumeration from the writer's intended makers agreed with the entire offer menu. [Main results](results.json) · [Count-32 results](stress.json)

| Schedule at count 4 | Actual V | Chosen u | Five-knot start prefixes | Six-knot start prefixes |
| --- | --- | --- | ---: | ---: |
| Original | V(4,20) | A(4,20) | 577 | 578 |
| Guide V, early arrival | V(4,20) | A(3,17) | 565 | 566 |
| First positive V, early arrival | V(4,1) | A(3,17) | 573 | 574 |
| Late positive V, late arrival | V(4,32) | A(5,23) | 611 | 612 |

## Reading and comparison

The reader starts with the unordered triples and enumerates assignments of the initial roles. It follows the V makers through the return to H at the same first count, then follows the H makers to collect the earlier products actually used there, and includes the initial A. At fixed `a`, a completed two-knot write gives the implication from both inputs to the output when true denotes the bit opposite `a`. A pending first knot gives no implication. The reader supplies the names of `S` and tracks which of them each maker needs. With a unique maker this is the union of the two inputs' needed names, provided both are derivable. A supplied name starts with its singleton and other initial names are unforced. The test for a completed `u` uses membership outside `S`, inequality with `v`, and equality of the needed names with `S`. It uses no rule keyed by the role or counts of `u`. The supplied names are independent in this reading. Supplying only earlier selected products and the initial A cannot make H or V, and each selected product requires V. An eligible `u` is downstream of every supplied name, so putting it back into the measurement cannot force an earlier name. [Reader](reader.py) · [Frozen rule](../instrument.md)

For scoring, the writer separately enumerates the positive advances rooted at the previous selected product. Those advances agreed exactly with the reader's eligible names at every vacant count sampled. The other trial used a fresh `z` and compared forward closure after omitting each premise. It also checked whether any premise followed from the others. Since the fresh `z` has no uses, it cannot force a premise. There were 78,406 comparisons of completed candidates in the main run and 271,324 in the larger run. A physical solver projected the literal knots for samples at count 4 and `knotlab` read the resulting full word sets. [Checker](check.py) · [Named comparisons and projected words](results.json)

## Controls

- The original schedule wrote exactly the closed predecessor's physical triples. Both revised laws read all 1,155 original-schedule prefixes with the same assignments and makers. The positive-V law also offered the eligible choices before the old V guide. Independent enumeration agreed with its full menus in 1,110 of those prefixes, where the interpretation was unique. [Closed writer](../../PRODUCT-HELPER-20261211-001/referee/replay.py) · [Main results](results.json)
- The first positive choice proceeded while G and P at count 4 were absent. The zero-count return V passed the bare trial with the early `u`. Both actual laws refused the zero-count pair, and the positive-V law admitted the first positive pair. The bare trial also accepted selected arrivals with positive V advances before and after the guide, where the guide law's V requirement rules them out. An independent V advance finished while X was pending. The X finish stayed offered, and the extra V could not claim the reserved target. After the X finish, H advanced before G and P were written. H and Q used that same completed X. The later reader retained the original pair and the first advance used the chosen `u`. [Main results](results.json)
- With the old arrival A(4,20) still absent, the revised laws rejected the raw reverse claim using V(4,20) and the new B(4,20), and rejected the copy including its finish. Enabling the reverse on a copy offered the pair, created a pending or finished A(4,20), and displaced the ordinary advance that could have made it. A second X claim was refused during the pending and finished stages. The guide-early order at count 4 had only one candidate pair, so its second-claim control repeated that pair. Other orders used a distinct challenger. [Main results](results.json)
- The delayed run offered both V(4,32) with A(5,23) for the selected product and V(4,32) with B(4,32) for an ordinary off-guide meeting. Writing the latter preserved the selected offers. On `(a,S,u)`, the chosen arrival excluded `01110` and `10001`. The fresh trial on `(a,S,v,z)` excluded `011110` and `100001`. Both readings passed K1–K3. The trial for the ordinary off-guide ingredient and the trial for its completed output each excluded four words and failed K2. Thus the off-guide operation was available under the inherited rule and supplied no extra selected arrival in these comparisons. [Named physical readings](results.json)
- Retyping after shuffling the knots and permuting names preserved the exact union of offers, initial assignments, completed makers and pending claims. The renamed tests covered the first vacant and pending selected-product stages and each history's final stage. The main run scored 4,656 unordered prefixes and 4,476 full menus with unique interpretations. The stress run scored 2,503 prefixes and 2,458 such menus. These are finite checks of the sampled schedules. [Main results](results.json) · [Count-32 results](stress.json)

## Reproduction

The count-4 pilot took 0.665 s with a peak of 26,580 KiB. That run supported scaling by prefix count and the number of completed candidates tested against each V. The main run took 27.339 s with a peak of 28,404 KiB. The two count-32 histories took 35.762 s with a peak of 30,680 KiB. All three runs capped address space at 512 MiB. [Pilot](pilot.json) · [Main results](results.json) · [Count-32 results](stress.json)

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/CHOSEN-ARRIVALS-20261211-001/replay/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/CHOSEN-ARRIVALS-20261211-001/replay/check.py
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/CHOSEN-ARRIVALS-20261211-001/replay/check.py --stress
```
