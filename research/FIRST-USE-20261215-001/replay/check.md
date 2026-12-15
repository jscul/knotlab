# What the first outside use of the new six can cause

## Same seed, same surviving meetings

The seven preparations from the eight-name seed are `(1,2),(3,9),(4,10),(5,11),(15,21),(16,22),(17,18)`. No surviving old meeting is lost in these preparations. The last payment doubles two survivors of the six originally issued at rank 2. This leaves the old pair R = `(19,20)` and makes the six U = `45…50`. The full projected relation at that cut confirms the ordinary guard. U must be mixed, and R must be opposite whenever U has odd parity. The fixed total of their part couples this condition to the projected exterior.

The source at rank 8 is `e=(12,27)`. It issues E = `51…56`, detaches `(13,14)`, and loses the source meeting `(13,29)`. The first payment of U at rank 9 is `f=(45,51)`. It detaches the opposed old pair R. All three target meetings below were legal immediately before f and are lost at f on the actual tape.

| Changed payment at e | Source meeting (13,29) | Older exterior (19,29) at f | U survivor (19,48) at f | E survivor (19,56) at f |
| --- | --- | --- | --- | --- |
| Internal U double (46,47) | Saved | Saved | Saved | Saved |
| One R with one U, (20,46) | Saved | Already refused before f | Saved | Saved |
| Unrelated outside pair (34,40) | Saved | Lost at f again | Lost at f again | Lost at f again |

The `(20,46)` rival puts exactly the remaining R name, the five remaining U names and all of E in a separate part of twelve. The full literal factor requires both remaining U and E to be mixed and the twelve to have odd total. This verifies why the old exterior watch fails the matched-before test. The two other watches give genuine links under the very same payment `(45,51)`. The target costs 1/740 on the actual tape, 1/780 with the internal U rival and 1/220 with the R–U rival. The initial draw of e or either rival costs 1/630 at the same cut.

The full menu at e has 630 legal pairs. Exhausting the 629 alternatives gives 10 strict rivals for the older exterior watch, the 10 U doubles avoiding the later payer U1. For the U-survivor watch, six U doubles and four R–U payments work. For the E-survivor watch, all ten U doubles and five R–U payments work. In every case the successful rival preserves the source meeting and the later watch immediately before the unchanged f. Replacing f's paying partner by the older distinction `28` gives no successful e rival in any of the three watches. If e is simply withheld, the actual f cannot use `51`. The older substitute `(45,28)` can still go ahead and loses the older exterior watch.

## Accounting for the complete next draw

In all three panels the waiting payments retain their actual original inputs. Each unordered pair in a part of size \(s\) has probability \(2/[N(s-1)]\) with \(N\) the total eligible count. The counts and probabilities in each row are conditional on the specified actual cut. They include the detached pair and all other competing next payments. The named wait itself must first be drawn if the panel includes one.

| How the cut was reached | Whole menu | U against outside R and U | Full mass of those choices | Mass with a strict rival for the older exterior watch |
| --- | ---: | ---: | ---: | ---: |
| Immediately after e | 704 | 180 | 9/37 | 9/185 |
| After E crosses an older name, (52,30) | 862 | 204 | 102/451 | 0 |
| After E privately doubles, (52,53) | 862 | 204 | 102/451 | 30/451 |

In the first row the 36 strict older-watch choices all take a member of E. After the private double, 24 such choices take one of the four old E names and 36 take one of its new six (W=57…62). After the outside cross, the strict mass is zero for all three watches, including when f uses the new issue of that cross. Two further 629-rival comparisons start with the private double and then cross one of its two branches with an older distinction. Taking the other branch at f gives zero strict rivals for all the watched meetings in either order. Both such named targets cost 1/1080 on the actual tape.

## The two continuations are actual causal links

On the immediate tape, carry both surviving fives to their clean fourths. The rank-12 payment loses `(49,29)` after spending three more U names. The rank-15 payment loses `(55,29)` after three more E names. Both are in one sequence, with the same f rival `(34,40)` restoring each watch at its own target. Literal omission of f also works on that same later sequence. Every earlier e rival is exhausted for both targets, with zero passing the same-watch test. The rival of f and the other later steps use the same named inputs and issue slots wherever they are shared.

The separate redemption sequence pays `(19,20)` for a mixed even six, pays two disjoint doubles of it and then crosses their issues. This loses `(67,71)` at rank 13. Changing f to `(34,40)`, or literally withholding f, restores the watch at the same cross. There is also a direct bypass from e. The ten internal U doubles preserving f and its source watch also restore `(67,71)` on the whole subsequent actual tape. The redeemed-pair sequence therefore supports both links into this loss.

The private double provides two distinct tests of the second continuing group.

- With `f=(45,57)`, both U and the new issue (W) have continuing fives. Their later fourths occur in the same tape and both are saved by the one named f rival and by literal omission. No e rival bypasses f at either fourth. The redeemed R can also support a separate third loss, with ten e rivals able to bypass f at that third loss.
- With `f=(45,51)`, the paid outside name came from the old E remainder. Keep the U fourth, then pay E's `54,55` at ranks 14 and 15 with the specified outside helpers. The last one releases (W) as an independent mixed even six and loses `(57,29)`. The same f rival and literal omission each restore this meeting. No e rival bypasses f at either the U fourth or this release. A further opening in (W) then loses `(61,101)`. Changing only the rank-15 release to `(35,41)` restores both its own watch and that later watch. Changing f alone also restores the later watch.

These paths charge the chosen waits and every intervening payment. The conditional draw weights and each fixed input are in the replay record. The finite census covers one immediate cut, the two named one-payment waits and the additional branch controls. It supplies real successors and a difference between the two branches. Extension to all waiting stocks, or to an indefinitely continuing line under unrestricted draws, requires a separate argument.

## Reproduction

`first.py` checks each tested payment by literal projection of the original knot and by the native factored and physical parts engines. For a fixed suffix it enumerates both same-issuance and different-issuance rival classes. Every named payer, watch and retained input is held fixed; the remaining names from one issuance can be exchanged. The code charges the multiplicity of each class, including those with an unavailable watch, missing input or refused payment. For the next-draw census the same check partitions the U and exterior payers into classes before exhausting all source alternatives.

```sh
ulimit -v 2097152
python3 -B research/FIRST-USE-20261215-001/replay/first.py --output research/FIRST-USE-20261215-001/replay/results.json
```

[Complete results](results.json) · [Earlier proof of the first-crossing condition](../../OLDER-CAUSES-20261215-001/sizes/r_watch.md)

The named pilot took 0.50 seconds and the complete immediate 629-rival pilot took 0.30 seconds. The final run took 26.83 seconds with peak memory 139,508 KiB under the 2 GiB limit. It priced 16, 18 and 18 next-draw classes, covering 180, 204 and 204 distinct unordered first-U/outside pairs. Each class includes all 629 source alternatives. An independent sum from the saved counts reproduced every displayed global mass.
