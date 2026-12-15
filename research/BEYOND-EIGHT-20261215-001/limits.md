# How qualitative recovery can fail

Use the [same two questions](inverse.md), with one common renaming throughout. Within a given signature a renaming moving a marked pair need not move that pair's **effect** correctly. Separately one can ask for the unnamed relation, or the probabilities of observations with no marked pair. Those are different tests.

## A failure inside one known law, with every name eligible

Use an eight-place rule missing just weights \(0,2,6,8\). Start with it once, then spend names 1,2 in the same rule, issuing 9 through 14. For the proof call the old six A and the new six B. No membership is given to the reader. The missing words are obtained by choosing **one background letter for each six independently and reversing just one of the twelve letters**. The [two-input identity](forecast.md) proves this directly. Either the old six is constant and the new six has one exception or vice versa.

There are four backgrounds and twelve choices of exception, all distinct. Two backgrounds differ in at least six positions. Hence reversing a pair can only keep the word missing by moving its one exception to the other position of the pair. Two separate successes require the exception in both pairs. At an overlap put it at their common name. The joint change cancels there, produces three exceptions and leaves H. Disjoint pairs cannot work separately at one word. Thus **every** S is true and **exactly** the overlaps give I. Every permutation agrees with both tests. All 66 offers are genuine.

Within either six exchanges preserve H. Across the sixes there are two different-background choices times ten exception positions outside the pair where the exchanged letters differ and the exchange loses the word. With the exception in the marked pair the letters either coincide or the exchange moves the exception. Thus the two effects are 0 and \(20/48=5/12\). There are 8 and 24 missing disagreements so the allowed counts are 2,040 and 2,024. Swapping 4 and 9 takes the marked pair (3,4) to (3,9), matching all inputs and failing both outputs. This uses one actual opening seen twice with a different correspondence. It does not hypothesize that two anonymous initial laws are different.

**Update.** Pay (3,4). At the old pair only opposite missing fillings work. The remaining four of A, six of B and six just issued must each be constant, independently. No pair has S. Pay (3,9) instead. The two surviving fives are constant. When their values agree, the two possible hidden exceptional positions give opposite fillings and the new six is constant. When they disagree the fillings are equal and the new six has one exception. All 15 pairs in the new six and no others have S. These successors cannot be matched even by a new renaming. The extra payment exists on the second branch alone. Under free choice at the one-payment opening the probability of that branch is \(36/66\), identical in both descriptions of the opening.

In the latter successor there are \(2\cdot 2+2\cdot 12=28\) missing words. No reversal involving a name of either five remains inside H. This makes the ten old names interchangeable to the two questions, although within and between the fives the values \((d,C)\) are \((0,32768)\) and \((6/7,32744)\). This was the [initial challenge](design.md). The first-payment failure is stronger because it precedes any loss of eligibility. [Literal replay](checks/literal.json) · [Family, update checks and bounded comparison](cases/proof.md)

## A different source of ambiguity, the sign

A change of one letter convention commutes with every reversal and preserves both readings. At the [earlier prepared seed](../COMMON-SETTING-20261215-001/audit/inverse.md) the convention changed one marked exchange effect from zero to 1/63. There are also **reached** examples with perfectly symmetric primitive rules and no convention change at comparison.

Take one four-name seed allowing only even or only odd words. Its missing parity h is respectively 1 or 0. Make two identical O6 additions in both systems. Pay (1,2), issuing 5 through 8, then (3,5), issuing 9 through 12. After the first payment the four issued letters must mix and total missing parity is \(1+h\). In the second payment both orientations of the hidden pair must be missing. Thus the remaining triple of the first issue must already mix. The four just issued must also mix. The new total parity is h. In symbols H consists of
\[
  (a,B,U)=(x_4,\ (x_6,x_7,x_8),\ (x_9,x_{10},x_{11},x_{12})),\qquad
  B,U\text{ mixed},\quad a+p(B)+p(U)=h .
\]
Here p counts ones modulo two. There are \(6\cdot14=84\) words. All pairs can reverse on some word by choosing the unused letters in each affected group to avoid making that group constant in either setting. For two selected letters of the triple take opposite values. All pairs are eligible for O6. Changing a alone bijects the two missing sets and commutes with both tests. Hence the **identity on names** already matches all readings. The bijection of words proves equality of observations, it is not an allowed recoding of the target. The opposite total parities preclude even an anonymous matching of H.

For j in B an exchange with a loses the word when j alone differs in its triple and \(p(U)\ne h\). Write \(r_h\) for the number of mixed fours with parity different from h. It is 8 at h=0 and 6 at h=1. There are two choices of exceptional letter, giving \(d=2r_h/84\). For a disagreement at that pair, when j is exceptional one needs parity different from h and otherwise parity h. Subtract \(2r_h+4(14-r_h)\) from 128. The results are

| Missing parity | Exchange fraction | Allowed disagreements |
| --- | ---: | ---: |
| 0 | 4/21 | 88 |
| 1 | 1/7 | 84 |

This is an **across-seed** failure. One seed uses the excluded pure odd rule. The single decoder on the positive family never needs to be told which of its seeds was used. Merely losing the sign does not always change the numbers. Pure parity seeds on four names themselves give identical S, I, d and C at opposite missing parities. The mixed groups in this example make that sign visible to exchanges.

## What is settled

The first obstruction is failure under a specified matching even if the law is known. The second distinguishes unnamed relations across laws. A [separate observation calculation](forecast.md) distinguishes anonymous continuations across seeds. The small fixed-law census asks the weaker question of matching the relation under *some* renaming. Neither that census nor a marked counterexample proves a general theorem on anonymous forecasts for other fixed rules.

[Independent review](audit/limits.md) · [Checks](checks/literal.py)
