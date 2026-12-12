# What changes at the same setting?

The single exchange of 42 and 47 keeps every available name at birth four. It changes **which settings** of the other available letters can occur in a missing word alongside the reused group B. We can measure this without drawing further histories. [Instrument](../instrument.md) · [Physical checks](../replay/check.md)

## Hold the earlier setting fixed

First fix all available letters from before the original six Q, at any setting supporting its missing words of parity $s$. The preparation with earlier crosses admits only $s=0$. The one with earlier doubles also admits $s=1$. This is a statement about each setting individually. We never combine two settings to make one witness.

At birth four the remaining internal letters are 44, the three names 48–50 left of A, and the sixes B, C and D. Call their words $j,R,B,C,D$. Write $M$ for containing both letters and $p$ for parity. The [earlier calculation](../../UNTOUCHED-GROUPS-20261212-001/criterion/proof.md#earliest-event-and-exact-control) gives the exact baseline missing list
$$
 M(B)M(C)M(D),\qquad M(R)\text{ or }p(C)=0,\qquad
 s=1\text{ or }p(B)=0,\qquad
 j+p(R)+p(B)+p(C)+p(D)=s .
$$
For the changed matching replace just $s=1$ or $p(B)=0$ by $s=1$ or $p(D)=0$. The two internal relations at this cut agree under exchanging B and D. The check verifies equivalence of the **full relations**, including all earlier settings, by substitution on the decision diagrams.

Hold $s$ fixed and ask how many assignments to $j,R,C,D$ accompany each parity of B. Every such setting supports all 30 mixed even or all 32 odd words of B. The bit $j$ is determined when the other parities are chosen. The number of choices of $R,C$ is $6(62)+2(30)=432$. There are 62 choices of D, or 30 when required even.

| Entrance | Prefix | Settings with B even | Settings with B odd |
| --- | --- | ---: | ---: |
| Even | Original | 26,784 | 0 |
| Even | Changed | 12,960 | 12,960 |
| Odd | Either | 26,784 | 26,784 |

In the even case the two lists share 12,960 settings, all with B even. The change removes 13,824 old settings and adds 12,960 settings with B odd. **No shared setting changes the parity of B.** The total number of missing words agrees since $13,824(30)=12,960(32)$. At the odd entrance the named lists themselves agree.

## The same later four pairs

The [earlier four-word calculation](../../UNTOUCHED-GROUPS-20261212-001/tensor_replay/check.md) now applies to B alone. The fourth local birth spends (55,71) and we watch (75,81), representing every one of the 36 meetings by permutation of the unspent groups. Each setting with B even contributes zero complete sets of four missing words. Each with B odd contributes 21,600. In the even-entrance comparison the exchange therefore raises the number from zero to $12,960(21,600)=279,936,000$ at the same **original** setting.

The [two projection counts](../../UNTOUCHED-GROUPS-20261212-001/tensors/proof.md) on the earlier side of birth eight give a lower bound of 234,420,480 on this last count after the exchange. That already certifies survival. Before the exchange the interval contains zero and requires the joint check. The exact count agrees with the two independent physical projections at births seven and eight. The numbers count witnesses, never probabilities of drawing anything.

[Code](check.py) · [Exact results](results.json). The check fixes all 64 words of B separately, compares the surviving sets of other assignments, then checks the later counts both at individual earlier settings and over every earlier exterior combined with its actual multiplicity. The intermediate exterior is retained throughout the two-flip test. For the control on the full table the two calculations agree before and after spending the pair. The pilot at cut four took 0.52 seconds and the full run took 1.22 seconds, under 85 MiB with a 512 MiB cap. Run in the source repository.

    set -o pipefail
    here=research/LOSS-DEPENDENCE-20261212-001/settings
    timeout 60s prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$here/check.py" --pilot > /dev/null
    timeout 60s prlimit --as=536870912 -- env OPENBLAS_NUM_THREADS=1 .venv/bin/python -B "$here/check.py" | cmp - "$here/results.json"
