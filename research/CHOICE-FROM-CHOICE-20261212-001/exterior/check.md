# One setting for all three pairs of offers

The initial offer X is still pending. The next two, Y and Z, have already been prepared. Fix **the same values on all 130 other available names** throughout this check. On the six remaining names there are 64 candidate words. We find 13 missing words at the even entrance and 14 at the odd entrance, for either choice of side. This is a calculation on conditional lists. The [complete physical replay](../replay/check.md) retains all the other names in the legality test.

## A literal check

[Code](check.py) · [Raw words, fixed names and complete groups of flips](results.json) · [Proof](../criterion/proof.md)

Start with the seven physical knots of each [original preparation](../../MEETINGS-AND-RETURNS-20261212-001/partners/proof.md). Adjoin the 26 prescribed preparatory knots with X withheld. For each of the resulting 33 knots, explicitly forbid the 126 eight-letter words excluded by the [checked primitive](../primitive.json). A satisfiability check tries to fill the 66 spent names anew at each word on the six trial inputs, with every other available value fixed. The code checks each successful assignment against all 33 original relations. This calculation uses neither the reduced parity formula nor the projected physical relation to classify a candidate word.

The earlier exterior ones are 14,20,26,32,37,38 for the even entrance, and 20,25,26,31,32,37,38 for the odd entrance available in the control. All remaining old exterior names are zero. Use both entrances in the control and the even one in the first preparation. Follow both possible branches at each. Each of the six runs checks all 64 words.

The replay reserves names 123–128 for X. This separate check numbers actual births consecutively while X is pending. Thus X has the same inputs in both calculations, (81,87) or (105,111). Here the two later offers use (159,165) and (183,189). Adding six to each later name gives the corresponding reserved numbering. The [instrument](../instrument.md) matches them by the birth and the position within it.

## Why 13 and 14

In the order X,Y,Z, write the two inputs of each trial as one pair of letters. Use the other letters given in the receipts. Each group of five preparatory births has opposite surviving letters of A, mixed even C and mixed odd E. Each group of four preparatory births has last old letter zero, the last three of P mixed even and W mixed even. At a pending trial the last five letters of both S and T are mixed even. Where S supplies the second preparation, T is mixed even.

The two-input entries seen in the missing words are 00, 01 and 10. The first means even source parity. Either of the others means odd source parity. The [two conditional lists](../criterion/proof.md) fix the parity of the number of nonzero entries. For three pending trials this is the original entrance parity.

| Number of nonzero entries | Number of words | Entrance |
| ---: | ---: | --- |
| 0 | 1 | Even |
| 1 | 6 | Odd |
| 2 | 12 | Even |
| 3 | 8 | Odd |

At even entrance, put 00 at the omitted trial and choose 01 or 10 independently at the other two. This gives each requested pair of trials all four combinations it needs, at the same outside setting. No entry can flip from 00 to 11 in this list. All three trials together would need **eight** combinations with no 00. At odd entrance all eight occur. Interchanging the predicted lists is rejected on all six checks.

A common outside setting does not mean that one six-letter word witnesses every individual offer. The checker separately intersects the three sets of words that support just one flip and tests closure under all independent flips. The two tests need not agree by definition. At this setting both give zero in the even list and eight in the odd list. The [general argument](../criterion/proof.md) excludes the third birth at every exterior in the first preparation.

## Reproduction

The pilot on one branch and one even setting took 0.04 seconds. All six cases took 0.07 seconds with 20,916 KiB peak under a 512 MiB address-space limit. In the source repository run

    set -o pipefail
    here=research/CHOICE-FROM-CHOICE-20261212-001/exterior
    timeout 40s prlimit --as=536870912 -- .venv/bin/python -B "$here/check.py" --pilot > /dev/null
    timeout 40s prlimit --as=536870912 -- .venv/bin/python -B "$here/check.py" | cmp - "$here/results.json"
