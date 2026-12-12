# Physical births of two continuing families

Six writes from one eight-name knot produced a six-name missing factor of weights two and four. Seven more writes produced two new copies by releasing and spending two formerly joint pairs. Both children then grew on the same roster. The larger replay completed the seven-write construction in each of those children, leaving four separated grandchildren at once. [Frozen instrument](../instrument.md) · [Main results](results.json) · [Larger results](stress.json)

| Stage | Physical knots | Available names | Check |
| --- | ---: | ---: | --- |
| Seed | 1 | 8 | 130 allowed words, 126 missing, K1–K3 pass in `knotlab` |
| First seed write | 2 | 12 | All 4,096 words checked by SAT, with 1,920 missing |
| First six-name factor launched | 7 | 32 | An unused released pair and the new factor refuse to meet |
| Both child pairs spent | 14 | 60 | Child sixes `75–80` and `81–86` coexist and refuse a cross |
| Both children used | 16 | 68 | Each gives mixed groups of four and six with odd total weight |
| Both children complete the construction | 28 | 116 | Four six-name grandchildren coexist and refuse a cross between descents |

## Physical projection and release

The checker conjoins each literal eight-name knot and quantifies all names outside the measurement. It rebuilds the available set from names with one physical occurrence and projects from the unordered roster. On a proposed write it separately conjoins the new physical knot and forgets the inputs. The proposed factors were compared by equality of the full projected relation in a Boolean decision diagram. SAT independently checked every word in the first two readings and the constant-residue controls. The main run compared all 13,968 pair verdicts across the 16 physical prefixes. At the larger stages it compared the full relations, each actual write and the stated cross controls, and all 6,670 pair verdicts at the last stage. [Checker](check.py) · [Closed elimination code](../../LIVE-READING-20261211-001/replay/diagram.py)

For a fresh word of weight zero or six, the new knot admits three input choices. They cannot all be missing at a fixed old residue because the old missing words have fixed parity. Odd fresh weight admits the equal choices `00` and `11`. Nonconstant even fresh weight admits `01` and `10`. Thus a new word is missing exactly when both indicated input choices were missing with the same old residue. New missing words have the other total parity, so forgetting any one name leaves every word. In any nonempty new missing relation there is a residue with a whole mixed odd or mixed even set on the fresh six. Any pair of those six can differ in both names while keeping one of those weights. This always leaves a next offer.

The six-name factor has an even-weight mixed missing word set. Its first write gives mixed groups A of size four and B of size six, with odd total weight. The next two writes each take one name of A and one of B. The remainder of A has two names, which differ in every missing word. The following two writes each take one of the four surviving names of B and one of the six from the first cross. The remainder of B is a second mixed pair. The last two writes each spend one of the released pairs and produce a new six-name factor.

The release changes an actual offer on retained names. Pair `(43,56)` is offered immediately before the first release. Afterward its trial permits every word. Pair `(49,68)` does the same at the second release. After spending the pairs, `(75,81)` between the two children also permits every word. The reading on child `75–80` alone has all 64 words and fails K1 in `knotlab`. Fixing the other names to a word in their missing factors leaves exactly the 30 words of weights two and four missing on that child. This is a factor of the full missing relation. [Named trials](results.json)

## Deletions, source, and a control order

Separately omitting every physical knot at the first launch, the two-child launch and the two uses restored every word on each stage's fixed available list. There were 37 such omissions. The stress check tested all 28 separate omissions at the four-grandchild stage. The physical reader recovered the seed, first launch and two-child readings from the final roster when those earlier names were kept for measurement. A fixed input word `00`, `01`, `10` or `11` has respectively 33, 32, 32 or 33 choices on the six fresh names. Hence every old joint state extends across each later write. At the all-zero solution, flipping any single name gives weight one at each affected physical knot. The completed larger roster checked all 170 single flips. [Main results](results.json) · [Larger results](stress.json)

Another legal order always spends two names of the newest group. At 12 writes all 1,540 pairs on its 56 names are still offered. The exact missing relation contains the words in which every surviving group is mixed and the total has the required parity. This subfamily persists in the same order. The four-name residue is mixed in the subfamily, so neither setting of the two used inputs can make the old group constant. Any two names can therefore be changed together in some missing word of that subfamily. Since the missing words have fixed total parity, any exact product into two nonempty factors would give each factor fixed parity and refuse every pair across the factors. This order avoids such a split.

The unrestricted newest-group reading also admits constant residues among its missing words. One internal write followed by a cross gives groups of sizes six, three, five and six. Exact SAT rejects the word of group weights `(2,0,2,1)` and admits the word of weights `(1,0,2,2)` recorded in the check, despite their equal total parity. This distinguishes a condition that can retain a constant triple from a test that requires all the groups to remain mixed. These checks concern particular orders and their literal relations. The weighting claims are separate. [Controls](stress.json)

## Reproduction

Each run capped address space at 512 MiB. The pilot stopped at the initial six-name launch in 0.424 s with a peak of 32,856 KiB. The main replay stopped after both children opened in 1.989 s with a peak of 103,552 KiB. The larger replay continued through both sets of grandchildren in 7.968 s with a peak of 166,868 KiB. [Pilot](pilot.json) · [Main results](results.json) · [Larger results](stress.json)

```sh
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/EIGHT-MAKERS-20261211-001/literal/check.py --pilot
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/EIGHT-MAKERS-20261211-001/literal/check.py
prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B research/EIGHT-MAKERS-20261211-001/literal/check.py --stress
```
