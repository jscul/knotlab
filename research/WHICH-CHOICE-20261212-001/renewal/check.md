# Physical replay of the interruptions

The replay starts with the literal eight-name constraint. Each birth conjoins a new copy on its two named inputs and six fresh names, then forgets the inputs. All assertions about whether a write succeeds use the resulting whole allowed relation. At each accepted write the replay checks K1–K3. A refused final proposal retains both inputs and fails K1. [Checker](check.py) · [Inherited physical writer](../../CHOICE-FROM-CHOICE-20261212-001/replay/check.py) · [Analytic comparison](proof.md)

Number the seed 1–8 and start successive fresh blocks at 9, 15, 21 and so on. Write (1,2), (3,9), (4,10), (5,11), (6,12), (7,8), obtaining the independent mixed-even six 39–44. Write (39,40) and (41,42). The predecessor P = (43,45) releases Q, the six names 51–56. Its fresh block 57–62 keeps those identities when P is postponed across later writes. The checker verifies each six as the product of its exact 30-word list with the projection on all remaining names.

| Design | Three pairs used in order | New trials X and Y |
|---|---|---|
| Spend the final original pair | (51,52), (53,54), (55,56) | (75,63), (76,69) |
| Spend two names of the first output | (51,52), (63,64), (53,54) | (55,69), (56,75) |

For each design the seven proper subsets of {P, X, Y}, including the empty one, were possible. All three possible last writes completing the set were refused. For every reachable subset the checker compared the full named allowed relations across its possible last writes, covering both orders of X and Y when P was withheld. Taking P before or after the preparations also gave identical whole relations. After P, the first design released the predicted old six on either resolution. In the second design X released the old six and Y separated the exact ten-name factor with a mixed four and a mixed six of odd total parity. [Results](results.json)

With P withheld, one literal earlier exterior selects each entrance parity. Pin 44 and 45 to zero and put 11000 on 46–50. The bit at 43 then equals the parity of Q. At each cut the checker compared every projected named local missing word with the formula in the proof. Each cell below gives the even-entrance and odd-entrance counts in that order. The Boolean functions were compared on the stated name matching.

| Design | Before the two trials | After X | After Y |
|---|---:|---:|---:|
| Spend the final original pair | 86,400 / 119,160 | 837,000 / 1,729,800 | 837,000 / 1,729,800 |
| Spend two names of the first output | 83,328 / 115,072 | 781,200 / 1,614,480 | 803,520 / 1,726,080 |

Two further seed replays used lengths (3,4,3,4) and (4,3,4,3), including the asymmetric design on the latter's third round. In both, all 31 proper subsets of the three selected earlier decisions and two final trials were possible. All five possible last writes completing the set were refused. In each run 45 matched comparisons verified that different orders for a successful subset had identical whole named relations. This is a finite control for the separate arbitrary-length proof. [Named requests](results.json) · [Repetition argument](proof.md#matched-postponement-and-repetition)

In the asymmetric replay, common names 70–74 could all be zero after Y, and that setting was excluded after X. This projects the two actual outcomes onto the same five old survivors. The single-design pilot took 0.18 seconds and 43,448 KiB. The final full check took 0.77 seconds and 45,308 KiB. Both ran under a 768 MiB address-space cap.

~~~bash
checker=research/WHICH-CHOICE-20261212-001/renewal/check.py
timeout 55s prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B "$checker" --pilot
timeout 55s prlimit --as=805306368 -- env PYTHONPATH=tools .venv/bin/python -B "$checker" | cmp - "${checker%/*}/results.json"
~~~
