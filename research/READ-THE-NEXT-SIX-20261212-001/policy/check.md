# Physical checks of the shorter rule

[Rule](proof.md) · [Frozen comparison](../instrument.md) · [Code](check.py) · [Histories, probes and controls](results.json) · [Additional code](control.py) · [Old rival and fourteen-name counts](control.json)

The chooser receives just a Boolean function on the available names and the correspondence from anonymous names to the function's input positions. It sees neither the earlier knots nor their order. To find interchangeable names it compares the two restrictions 01 and 10 as functions on the remaining names. For each pair of classes, including within one class, it tests one representative for a common exterior admitting both opposite orientations in the missing list. All the corresponding pairs have the same answer by symmetry. It constructs the components and reads the fixed preference before every draw.

For the separate test of a proposed family of disjoint pairs, take the intersection of the missing words with the result of flipping the first pair, then do the same to the intersection with the second and so on. The result is nonempty precisely when every combination of the flips is present at a common word. This predicts joint permission **before** writing. To check the answer directly the [physical engine](../../CHOICE-FROM-CHOICE-20261212-001/replay/check.py) conjoins the eight-name allowed relation and hides the two inputs at each birth. It checks K1, K2 by parity and K3 by the all-zero assignment. A failed proposal must be a refusal on two available names.

## Choosing among ties

Use the least and greatest joint input names in a fixed numbering as opposite tie breaks, then independent numbered draws among ties using Python Random with seeds 9001, 9043, 9119 and 9199. The preference itself returns the whole set. Each history has six opening births and four further rounds of three births. The tests also replace the visible names with fresh randomly ordered numbers (seed 7361) and check equality of the entire answer up to that renaming, including on the unrestricted records. The [other replay](../replay/check.md) changes the decision diagram order as a separate control.

| Beyond the seed | Preferred offers at each step | Checked outcome |
| --- | --- | --- |
| 1–6 | 28, 36, 25, 16, 9, 2 | All six histories reach an independent six |
| 7–12 | 15, 6, 24 twice | Two renewals each |
| 13–18 | 15, 6, 24 twice | The two held-out rounds also return |
| After 18 | 15 | Another round is ready |

All 108 actual births passed with no fallback. The 24 resolutions each had six incompatible disjoint rivals in the preferred set. The checker tries one such rival individually and in both orders with the resolution. In the 18 consecutive comparisons, postponing the earlier birth restored permission for the two later offers together in both orders. The postponed birth then failed with both its names still present.

**An earlier rival can stay available too.** In the first history X uses (43,45) while (44,55) is its rival. With X held aside the next preparations spend (51,52) and (53,54). Both earlier pairs still have their inputs, and they are still individually legal and jointly refused. The new competition is between (55,63) and (56,69). This checks the difference between disappearance by use and refusal on intact inputs.

## All offers inside the fourteen

Before the first resolution, projecting the full missing list to the relevant fourteen gives exactly 5,640 words. The additional code compares all 16,384 entries with the derived formula. All 91 individual pairs can meet. Of the 3,003 unordered choices of two disjoint pairs, exactly **792 fail together**. The remaining 2,211 work.

For an independent count classify pairs by which of the two sixes change parity. The three nonzero changes are a residual with the first six, a residual with the second, or one from each six. Two disjoint trials fail together just when they have different nonzero changes. The four combinations would then require all four joint parities, but 11 is missing. Otherwise one can choose a starting parity avoiding 11, and enough unmarked letters remain in both sixes to keep them mixed. The three counts are 72, 360 and 360. Thus the complete one-at-a-time offer list on these same fourteen fails to distinguish joint outcomes.

## Without the preference

Start four more histories from the eight-name seed. At each step select uniformly from **all** legal unordered pairs, using the same four seeds for eight births each. At every pre-birth stage take a disjoint triple by shuffling the full offer list with a separate draw (seed 95341, restarted per history) and taking the first disjoint choices. Predict the result for the first proposal, the first two and all three. Check each by the physical calculation forward and backward.

| Family size | Predicted legal together | Predicted refusal | Disagreements |
| ---: | ---: | ---: | ---: |
| 1 | 32 | 0 | 0 |
| 2 | 30 | 2 | 0 |
| 3 | 28 | 4 | 0 |

These 96 checks exercise the exact proof. They estimate no frequency. In particular the [almost-sure statement](random.md) uses a different weighting and a conditional argument.

## Reproduction

The pilot through the first resolution took 0.22 seconds with 48,744 KiB peak. A full run (six longer histories plus four shorter ones) took 10.93 seconds and 123,020 KiB. A repeat gave identical receipts. The second program's initial reversal and table check took 0.20 seconds. The full count took 0.20 seconds and 48,100 KiB. Both stayed under the 512 MiB address-space cap. In the source checkout run

    set -o pipefail
    here=research/READ-THE-NEXT-SIX-20261212-001/policy
    for checker in check control
    do
      timeout 150s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$here/$checker.py" --pilot >/dev/null
    done
    timeout 150s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$here/check.py" | cmp - "$here/results.json"
    timeout 20s prlimit --as=536870912 -- env PYTHONPATH=tools .venv/bin/python -B "$here/control.py" | cmp - "$here/control.json"
