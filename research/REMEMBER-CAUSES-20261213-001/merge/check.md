# Physical checks of the sixteen-row histories

The [checker](check.py) starts from the actual eight-name seed and checks its 256 assignments against the odd-or-constant relation and its K1–K3 verdict. For every retained birth it conjoins the physical eight-name relation, forgets the two inputs, and compares the resulting allowed table with the complement of the two-completion calculation. The omission skips exactly the indicated birth; every subsequent pair and every fresh label stays at its original slot. Tests of equality compare the complete allowed functions on the same named roster in a common decision diagram.

From the first seed payment, the two marked highs in the two-bit histories have the following fixed slots, inputs and surviving watches.

| Slot | Paid physical input pair | Watched meeting refused after payment |
| ---: | --- | --- |
| 19 | $(93,90)$ | $(91,111)$ |
| 35 | $(189,186)$ | $(187,207)$ |
| 43, final | $(27,3)$ | $(177,171)$ |

All eight individual omissions and all four double omissions kept every intervening birth legal. Each queried meeting was possible immediately before its own loss in all tapes. The final fresh six 261–266 admitted its internal test in every tape and could not meet the first terminal name of the final watch. At slots 26, 42 and 43, every actual history had exactly the same named whole relation as the first.

| History | Actual final watch | Omit slot 19 | Omit slot 35 | Omit both |
| --- | ---: | ---: | ---: | ---: |
| 00 | 0 | 0 | 0 | 0 |
| 01 | 0 | 0 | 1 | 1 |
| 10 | 0 | 1 | 0 | 1 |
| 11 | 0 | 1 | 1 | 1 |

Just before the last payment in **each positive omission**, restrict the complete missing table in turn to the four combinations in which each of $(27,3)$ and $(177,171)$ takes one of its two opposite orientations. Intersect the four restrictions before forgetting the restored input pair of each withheld high. Then intersect the resulting tables over the positive cases in all four histories, including the double omissions. The intersection is nonempty. Thus all common physical names can have one setting across those cases as well as across the four completion rows in each. The restored high inputs can be fitted to the particular omission. On the negative tapes the post-payment meeting was refused for every exterior.

For a second opening, pay $(1,2),(3,9),(4,10),(5,11),(6,12),(7,8)$ to release the independent mixed-even six 39–44, then double $(39,40)$. The four survivors become the spare and the new six is the root input. In each two-bit history slots 25 and 41 spent $(129,126)$ and $(225,222)$, losing $(127,147)$ and $(223,243)$. In slot 49 the final $(63,41)$ lost $(213,207)$. The same four answer columns and the same common-exterior conclusion held. The complete named states coincided at slots 32, 48 and 49.

In the first marked stage at the seed opening the two alternatives after slot 19 consume the following pairs. All receipt names agree, as do the last four rows.

| Row | Bit zero | Bit one | Eligible names | Acting part | All legal unordered pairs |
| ---: | --- | --- | ---: | ---: | ---: |
| 20 | $(94,106)$ | $(100,106)$ | 84 | 28 | 1,034 |
| 21 | $(100,101)$ | $(94,95)$ | 88 | 32 | 1,152 |
| 22 | $(95,107)$ | $(101,107)$ | 92 | 36 | 1,286 |
| 23 | $(129,130)$ | $(129,130)$ | 96 | 40 | 1,436 |
| 24 | $(131,132)$ | $(131,132)$ | 100 | 44 | 1,602 |
| 25 | $(141,147)$ | $(141,147)$ | 104 | 48 | 1,784 |
| 26 | $(133,142)$ | $(133,142)$ | 108 | 52 | 1,982 |

The menu columns were read from the complete named missing relation independently for both histories. After slot 22 the available names were identical but the named relations differed. After slot 26 they were identical by name. The symmetry and equality proof for all stages, with the nineteen-row alternative, is in the [analytic account](proof.md).

The one-bit seed pilot took 1.46 seconds. All sixteen two-bit tapes took 10.97 seconds with 70,372 KiB peak resident memory. The separate-six one-bit pilot took 1.70 seconds and its two-bit run took 12.15 seconds with 73,844 KiB. The two menu histories took 0.74 seconds with 47,680 KiB. Each invocation had a 512 MiB cap. Run from the repository root.

    PYTHONPATH=tools .venv/bin/python -B research/REMEMBER-CAUSES-20261213-001/merge/check.py
    PYTHONPATH=tools .venv/bin/python -B research/REMEMBER-CAUSES-20261213-001/merge/check.py --even-restart
    PYTHONPATH=tools .venv/bin/python -B research/REMEMBER-CAUSES-20261213-001/merge/check.py --menus
