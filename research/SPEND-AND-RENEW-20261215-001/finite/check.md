# Full spending and a checked restart

[Frozen checks](limits.md) · [Replayer](restart.py) · [Main results](results.json) · [One-payment controls](single-cross.json)

The same fixed eight-name law admits two successive causal links at four family services, followed by a restart in a newly independent six and two more four-service links. On these links all six names issued by the earlier loss are spent strictly before the later loss. The stated alternatives keep the earlier watch and the later watch, with every other payment on its original named pair. An omission would instead leave the first retirement payment without its named inputs.

## Actual tape and rivals

The six seed payments `(1,2) (3,9) (4,10) (5,11) (6,12) (7,8)` release the independent mixed even six `39…44`. Three disjoint doubles inside it give `S,T,D`. Three more inside `S` give `A,B,C`. Pay `A1×T1` to release `D` at birth 13. Pay all six of this payment's issue in three disjoint doubles, giving `A′,B′,C′`. At 17 pay `B1×A′1`, releasing `C`. Spend all six names from birth 17 the same way, giving `A″,B″,C″`. At 21 pay `B′1×A″1`, releasing `C′`.

The strengthened continuation first spends all six from birth 21 by three private doubles, in the daughter separate from `C′`. It then pays `(88,56)` and `(112,68)` in that same daughter. Both are lossless. Restart the seven-payment opening inside `C′=99…104` to reach birth 33. The BDD checks the complete pre-payment missing relation at 13 and 33, with one matching of all 30 names by their five issuing groups and the same paid roles. It also checks that the actual released six is independent and exactly mixed even after each watched loss. When birth 21 alone changes, the entrance to the restart still contains every mixed odd word at one fixed exterior. The same seven payments then keep the watched meeting at the restart.

| Birth | Paid pair | Watch lost | One rival preserving that watch and the next one |
| --- | --- | --- | --- |
| 13 | `(63,51)` | `(57,54)` | `(52,53)` |
| 17 | `(69,87)` | `(75,70)` | `(64,55)` |
| 21 | `(93,111)` | `(99,94)` | `(64,55)` |
| 33 | `(183,171)` | `(177,174)` | `(172,173)` |
| 37 | `(189,207)` | `(195,190)` | `(184,175)` |

Without the two added payments, the restarted losses are 31, 35 and 39. With them those losses are 33, 37 and 41. Each changed replay begins at the actual pre-source history.

## How specifically did the restart depend on birth 21?

The birth-17 part has 40 names, so there are 779 pairs other than the actual payer. The counts below exhaust those alternatives for the same later watch. Restoring the later watch requires it to be offered both immediately before and immediately after the later payment. The stronger count additionally requires restoration of the designated birth-17 watch immediately after the changed birth. Each candidate keeps the intervening named inputs, including the newly added tests where present.

| Extra lossless payments after birth 21 | Later watch birth | Restore later | Restore both |
| --- | --- | ---: | ---: |
| None | 31 | 360 | 170 |
| `(88,56)` | 32 | 10 | 10 |
| `(112,68)` | 32 | 289 | 111 |
| Both | 33 | 0 | 0 |

The full missing-word check also verifies one surviving strong replacement at 17 in each one-payment case, `(94,95)` for the first payment alone and `(52,53)` for the second alone.

With both payments, 398 of the 779 alternatives legally replay through birth 33 but lose its watch again. 144 meet a missing input and 237 meet a refused payment. The original spare-cross alternative `(64,55)` is one of the legal replays that loses the watch again. None of the 275 birth-5 alternatives or 434 birth-13 alternatives bypasses birth 21 into birth 33 either. Births 5, 13 and 17 are all the earlier actual losses before 21 on this prefix. There is still a shortcut by changing a **lossless** preparation. Change the double `(85,86)` at 16 to `(64,55)` and keep every later payment including both added draws. The complete missing-word check gives a full odd section at the restart entrance at one exterior and restores the watch at 33. The exclusion at 33 covers older losses on this tape.

Two further named controls distinguish the two effects of birth 17. Substituting `(69,64)` still loses `(75,70)` at 17 but keeps `(99,94)` at 21. Substituting `(87,64)` keeps `(75,70)` at 17 but still loses `(99,94)` at 21. Every intervening payment is legal on both replays.

## Prices

Under the uniform eligible first name followed by uniform legal partner, a particular pair in an acting part of size `c` costs `2/[v(c−1)]` given the next service in a family with `v` available names. A family here starts with a source's whole prepayment part and keeps all of its daughters. The ordered list sums no different explanations of the same payment. Waiting for any next family service is almost surely finite. During outside-only work the size `v` stays fixed, and the next family-service chance is `v/(N+4j)` after `j` such draws from global size `N`. The reported product is the probability of the specified family choices, allowing arbitrary interspersed outside draws. The JSON also gives the generally smaller probability of the named consecutive global tape, using the global eligible count in each row.

| Named continuation | Acting part sizes `c` | Family sizes `v` | Exact family price |
| --- | --- | --- | --- |
| First opening from its even six | `6,10,14,18,22,26,30` | same | `1/306917176190625` |
| 13 to 17, repeated at 33 to 37 | `28,32,36,40` | `34,38,42,46` | `1/178241062545` |
| 17 to 21, repeated at 37 to 41 | `38,42,46,50` | `44,48,52,56` | `1/1285758714240` |
| 21 to 31, ordinary restart | `48,52,56,6,10,14,18,22,26,30` | `54,58,…,90` | `1/64066265559310888406360953125` |
| 21 to 33, strengthened restart | `48,52,56,60,64,6,10,14,18,22,26,30` | `54,58,…,98` | `1/548423313820356591791439755349234375` |

The extra pays `(88,56)` and `(112,68)` occur at global sizes 104 and 108, with respective global chances `1/3068` and `1/3402`. All detached sixes remain in each applicable family denominator. These prices establish positive probability of each finite prescribed sequence. They do not bound the sum of competing four-service paths or prove indefinite survival under unrestricted draws.

## Verification scope

The physical census uses the origin of each presently available name only to reduce replacements that permute untouched siblings. Every such permutation fixes the actual source pair, the source and target watches, and all named later pays. The replayer accounts for its full multiplicity. The dedicated BDD instead keeps the complete global truth relation and changes literal original names. It checks the named decisive positives, the added-payment fixed-rival negative, and the nonloss bypass. No unresolved physical word blocks occur in the recorded tables. Additional targeted exclusions include zero birth-13 alternatives saving the birth-21 watch (434 checked) and zero birth-21 alternatives saving the first restarted relay watch (1,224 checked).

Reproduce from the repository root by running `python3 -B research/SPEND-AND-RENEW-20261215-001/finite/restart.py --output research/SPEND-AND-RENEW-20261215-001/finite/results.json` under a 2 GiB address limit. Use `--variant first --variant second` with `single-cross.json` as the output for the one-payment comparison. The relay pilot took 0.10 seconds and 24,168 KiB. The main check took 7.32 seconds and 74,108 KiB. The two one-payment cases took 6.26 seconds and 77,408 KiB. An optional sweep over every older loss against every later watch hit the 90-second cap without a final result. The default output gives the completed predeclared comparisons.
