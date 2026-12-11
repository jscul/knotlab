# Review of the unused-product comparison

Both scans find the offered product in each saved comparison. Finishing one extra advance makes the original-thirds scan choose a refused product at every tested count. The all-names scan ties at 4 and chooses the refused product at 8 and 16. The separate pending Q claim shows that the unused list can even omit the only product offered with H. [Frozen comparison](../instrument.md) · [Literal results](results.json)

## Replay and scoring

I used the closed product-helper writer to reconstruct the saved prefix and matched the earlier measured names. I inferred the candidate lists from incidence and checked them against the writer's independent completion and use records. For each new claim and finish I checked its actual pair on the immediately preceding raw knots. The unordered reader found one interpretation at each measured prefix and supplied the offers only for scoring. The candidate test used signed clauses for each literal not-all-equal knot and queried both signs with the same probe. The replay also transported names by a fixed permutation and reversed the order of the triple listings. This is a separate implementation within the study, with the inherited writer and scoring reader. [Checker](check.py) · [Writer](../../PRODUCT-HELPER-20261211-001/referee/replay.py) · [Scoring reader](../../PRODUCT-HELPER-20261211-001/finite/reader.py)

A made distinction occurs first in its finishing knot. Later uses as an input add occurrences. A pending private distinction can also occur once, but its sole knot is a claim and contains no finishing distinction. Excluding the bootstrap and the given old list, the once-occurring names whose sole knot contains a are exactly the finished, unused candidates. The other name besides a in that knot leads to the corresponding claim and its two inputs. This matched the ledger at every checked stage.

Before the claim that makes X, the four candidates are the arriving signal, V at this guide, the current G, and the saved advance (A(2,8)). The claim uses the first two and no X appears yet. The finish adds X, giving three candidates and three pair comparisons. In both scans X is the sole passing side against every rival at all six saved stages. The next advance uses the same arriving signal as X's maker and that signal's own previous advance input. Its pending claim retains the three candidates and all their probe answers. Its finish adds the fourth candidate and gives six comparisons. The actual H offer remains with X throughout these last three stages. [All stages and pair results](results.json)

## Where the extra advance changes the choice

Call the new advance output C. It shares X's arriving input Y. In each X versus C comparison Y is excluded on both sides. C retains the previous signal from Y's stream, and setting the initial A opposite a forces this older input under the given old premises. At 4, X's remaining input V is still free. In the all-names scan the preceding terminal R is a feasible probe and forces V opposite a, so both sides pass. In the original-thirds scan that probe is absent and C is the sole passing side. At 8 and 16, the two previously measured interiors of the preceding return and the old H are already sufficient to force V. It fails the prior-freedom test. C is then the sole passing side under either scan. C also wins its comparisons with G and the saved advance, so whenever it beats X it is the outright wrong choice for the whole list. [Individual and pair outputs](results.json)

| Return count | Added advance C | Whole list, original thirds | Whole list, all names | Individually passing inputs of X and C, original thirds | Individually passing inputs of X and C, all names |
| --- | --- | --- | --- | --- | --- |
| 4 | (A(5,23)) | Chooses C | Tie between X and C, no choice | 1 and 2 | 2 and 2 |
| 8 | (B(9,65)) | Chooses C | Chooses C | 1 and 2 | 1 and 2 |
| 16 | (A(17,83)) | Chooses C | Chooses C | 1 and 2 | 1 and 2 |

At count 4 in the five-knot start, the raw distinction numbers for Y, V and C's other input are 87, 125 and 85. The probes are initial A at 5 for input 85 and terminal R at 79 for V. The six-knot start gives 88, 126 and 86 with probes 5 and 80. Feasibility, prior freedom and the forced letter for these probes all pass at both values of a. The data keep the exact witness lists for every input. Counting inputs without removing overlap still gives a false match for C. Requiring exactly one qualifying input in the original-thirds scan singles out X at all six expanded stages. The other two candidates have zero and C has two. This is a control on these menus. [Recorded probes](results.json)

## Separate unfinished Q claim at 4

I branched from the saved choice before the extra advance. The raw reader permits both writes making P, followed by the claim on X and P for Q. I stopped before the Q finish. Here A is the saved advance (A(2,8)). [Partial claim record](results.json)

| Stage | Knots in the five- and six-knot starts | Unused outputs | Actual H partner |
| --- | --- | --- | --- |
| Saved choice | 129 and 130 | G, X, A | X |
| P claimed | 130 and 131 | X, A | X |
| P finished | 131 and 132 | X, P, A | X |
| Q claimed | 132 and 133 | A | X |

In the five-knot start the P writes are `(127,125,130)` and `(130,1,131)`. The Q claim is `(129,131,132)`. It spends X at 129 and P at 131. Its once-occurring private name 132 has no finish. The reader offers the Q finish pair `{132,1}` and still offers the H pair `{77,129}`. The corresponding six-knot offers are `{133,1}` and `{78,130}` after claim `(130,132,133)`. This final list has one candidate, no pair comparison and no licensed choice. The offered X is outside the list in both starts. Earlier states still extend across the Q claim, so the reduction in the list comes from using both inputs, even before the named output Q is made.

There is also a false match before Q is claimed. In the all-names scan P passes against A by the terminal-R probe on V. Against X that same V is shared and therefore excluded, and P's G input has no qualifying probe. X remains the sole winner across both rivals. The original-thirds scan gives P zero passing inputs. This distinguishes a false match in an individual pair from an incorrect choice across the whole list. [Per-pair and individual records](results.json)

## Persistence and scope

I checked the persistence proof for fixed O, tested input and candidate pair. The fresh-name extension argument preserves every query on the old names. If the tested input is false in the old least completion, a later output can be set opposite a at its finish while keeping that input false. A later private distinction opposite a can only rule out two positive inputs. Whenever that private probe is feasible, the least primary completion also avoids those two positives and retains the old false input. Both arguments include a pending claim and are valid at either letter of a. Thus adding probes cannot change the old comparison. The replay confirms the same scores against the saved rival after C is added. Changes in the full menu use the new rival's own input set or the disappearance of previously unused names. The proof keeps the role interpretation and the queried earlier names fixed. [Persistence proof](../persistence.md) · [Stage comparison](results.json)

These controls reject the stated comparison as a chooser on all unused products of these prefixes. The unfinished claim gives a separate limitation of the candidate definition itself. The finite checks leave open other readings or menus, other rules, and the behavior under growth orders beyond the recorded forks. The pilot took 0.16 seconds. The full check took 1.69 seconds with a 512 MiB address-space cap and a 25,404 KiB peak.

```sh
prlimit --as=536870912 .venv/bin/python -B research/UNUSED-PRODUCTS-20261211-001/referee/check.py --pilot
prlimit --as=536870912 .venv/bin/python -B research/UNUSED-PRODUCTS-20261211-001/referee/check.py
```
