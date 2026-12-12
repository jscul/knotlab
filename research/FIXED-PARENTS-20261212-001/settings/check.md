# Which settings change the future of the same six?

The complete missing list after two crosses is a proper subset of the list after either order of the two doubles. This holds with **every available name fixed**, even in the control where all measured meetings agree. A word missing in a full list is a combination of all available values ruled out by the written knots. All 64 words on B in isolation remain possible.

[What was fixed](../instrument.md) · [Proof of the formulas](../criterion/proof.md) · [Direct meeting checks](../replay/check.md) · [Code](check.py) · [Exact counts](results.json)

## Counting the settings at birth five

Call the parity on the original six Q at a fixed earlier setting $s$. Write $b,c,d,e$ for the parities on groups B,C,D,E in order of birth, and $r$ for the parity on 49 and 50. Each output must contain both letters. At birth five, $r+b+c+d+e=1+s$ modulo two. In both tables one can therefore count settings of the names outside B by choosing 49,50 and the words on C,D,E, then testing the required parity on B. For the doubles let $u$ refer to the output made within Q and $v$ to the one made within A.

- After the crosses require $r=1$ or $c=0$, and require $s=1$ or $b=0$.
- After the doubles allow $v=0$ as a further way to satisfy the first requirement, and $u=0$ as a further way to satisfy the second.

The program computes the full physical projection and independently constructs the two formulas as Boolean functions at all original settings. It requires exact equality, then checks the setting counts again by grouping words by their number of ones. At a setting counted in the even column exactly 30 mixed words on B are missing. At a setting in the odd column exactly 32 words are missing.

| Original parity | Births four and five | Settings with even B | Settings with odd B |
| --- | --- | ---: | ---: |
| Even | Two crosses | 353,520 | 0 |
| Even | Two doubles | 411,120 | 169,200 |
| Odd | Two crosses | 353,776 | 353,520 |
| Odd | Two doubles | 415,216 | 411,120 |

Counts are per single supporting original exterior. The first preparation has 21,449,520 such settings, all even. The control has 24,909,120 even and 12,052,800 odd. At **every** complete setting outside B supported by two of the new histories, all mixed B words of the same parity occur in both. The difference lies in which settings are supported.

For a concrete check give the earlier exterior ones precisely at 14,20,26,32,37,38. Among 49,50 and C,D,E put ones precisely at 49,57,63,64,69,70. Then B must be odd. All 32 such words on B give missing words of the full list after either order of doubles. The crosses give none. This is the advisor's proposed test. It also rejects the reversed inclusion.

## What the later trial sees

The four crossings of Q with A give exactly the same named missing table at five. In each preparation, compare this table against both double orders. Strict inclusion persists at every one of cuts five through nine along the prescribed later births. For the last trial on 81 and 87, check the [four required words together](../../UNTOUCHED-GROUPS-20261212-001/tensor_replay/check.md) just before spending 55 and 77. The count equals 21,600 times the number of settings with odd B. In the earlier-cross preparation the count per single original setting is zero after the crosses and 3,654,720,000 after the doubles. These count sets of four words, without a probability weighting.

## What else follows from the same lists

This is a check on a proof consequence. It uses the lists at five without adding any histories to the six replays. Restrict the missing words to those where the output made within Q is odd, applying the restriction to the same named six in both records. At an original even setting the two remaining lists agree and are nonempty. At an odd setting they still differ. Requiring both D and E odd gives the same nonempty list in all six orders, within each preparation. The [proof](../criterion/proof.md) explains how legal births can impose these restrictions.

In the double orders, count full missing words by $b$ and $u$. Rows and columns run from even to odd. At one original even setting the matrix is

$$
\begin{pmatrix}
6,919,200 & 5,414,400 \\
5,414,400 & 0
\end{pmatrix}.
$$

At one original odd setting the bottom right count is 5,775,360. Thus the two groups can each be odd, but only at the even entrance do the two options exclude each other. The counts concern missing combinations. They impose no restriction on the allowed reading of B alone.

## Reproduction

A pilot through birth five for the first preparation took 0.56 seconds. The full check took 3.57 seconds and 88,364 KiB peak under a 512 MiB address-space limit. Run in the source repository.

    set -o pipefail
    here=research/FIXED-PARENTS-20261212-001/settings
    timeout 60s prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$here/check.py" --pilot > /dev/null
    timeout 60s prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$here/check.py" | cmp - "$here/results.json"
