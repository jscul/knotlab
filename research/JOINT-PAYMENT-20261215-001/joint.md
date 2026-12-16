# A payment that needs two earlier possibilities together

**Standard statement.** Under repeated existential joins of the odd-or-constant eight-variable relation, take two disjoint pairs of inputs, making two groups of six. Test each group with the same four internal joins. The concatenated record has positive probability exactly when all four combinations of equal input letters on the original pairs are missing at one setting of the other original letters. For the matched alternatives here every single test has the same positive probability, yet only one allows the last join of the combined test.

**Nearest known results.** [The earlier joint calculation](../READ-THE-NEXT-SIX-20261212-001/criterion/proof.md) tests all orientations of disjoint pairs, leaving their individual parities open. [One freely completed test](../FREE-PERMISSION-20261215-001/routes.md) requires odd support on one issue. The new comparison requires **both** odd supports on a common setting and proves what a completed record reveals. [First freeze](design.md) · [Proof](criterion.md) · [Independent replay](replay/README.md) · [Referee](review/joint.md)

## The example

Use the [original preparation](../FREE-PERMISSION-20261215-001/certificate.md) from one knot. The eight-name primitive allows all odd words and both constants. Its nonempty complement has weights 2,4,6. Flipping a single letter therefore always leaves that complement. Every seven letters have an allowed completion, and all zero is allowed. These are K1–K3. We reproduced the [finite knotlab check](../EIGHT-MAKERS-20261211-001/seed/primitive.json) with the [original command](../EIGHT-MAKERS-20261211-001/seed/primitive.py). Every successful payment keeps the all-zero assignment allowed and has nonempty missing words of a single total parity, giving the same three checks.

Among 40 names, focus on a four A and a six B. Missing words must contain both letters in each group and have odd total on these ten. Thirty other names remain present. Take the **same** two A parents (43,44) second. First meet either the other two A names (41,42), called AA, or two B names (52,53), called BB. The earlier pair produces C. The same second pair produces U.

- **AA.** If both pairs must allow both 00 and 11 among missing words, one required choice puts four zeros on A. That is impossible. Each pair alone can have both fillings by keeping the other pair opposite.
- **BB.** Keep 41,42 opposite. On 51,54,55,56 put 0011. Fix the other 30 letters at any one missing setting of their independent parts. The two old pairs can now each have 00 or 11 in **all four combinations**, since neither group can become constant and both changes preserve parity. There are 12 good settings on these six surviving letters. With all 36 exterior letters counted, there are 2,659,737,600.

Both earlier exchanges preserve the opening. After the two payments, **the entire set of immediate offers agrees** up to one renaming. Each opening has complete parts of sizes 18, 6 and 24. This does not make the missing relations identical. They have different counts, and even the numbers of earlier settings giving a single successful alternative can differ. Thus this is a test of what the payments require, not a demonstration that every other statistic was matched.

## What is paid

For each of C and U in turn, spend two pairs from it, producing E and F. Meet one remaining name with an E. Meet the final name with an F. No outside name contributes to the record. The following is one replay of the two blocks, with fresh issues numbered consecutively from 69.

| Source | First pair | Second pair | Third pair | Last pair |
| --- | --- | --- | --- | --- |
| C | 57,58 | 59,60 | 61,69 | 62,75 |
| U | 63,64 | 65,66 | 67,93 | 68,99 |

The trial in either block can be paid precisely when that source has odd support in the missing words at a compatible exterior. Each odd source in turn requires both equal old fillings. In a terminal missing word each family has kept a record of its own initial parity through its total parity and the number of payments. Undoing both blocks forces all their required fillings on **the same earlier exterior**. Switching settings between blocks cannot supply the fourth combination. The [full derivation](criterion.md) proves necessity and sufficiency, including the first seven common payments and the identical eighth inputs. It applies to disjoint old pairs at any finite reachable stage under this same law with these prescribed disjoint tests.

**One meeting makes the difference.** Delay (62,75) until the first three U payments have already occurred, identifying all issues by their producers. The last U name and all six candidates from its second output are then alive and can meet on both histories. Taking the delayed payment leaves all six legal on BB and none on AA. Omitting it lets U finish on both. Replacing it with (62,70), using one of the five unused E names, also lets U finish on both at the same number of payments. This rival does not force C odd. At even entrance it can retain the required even F and reverse the last C letter together with one E letter, leaving the other E letters mixed. The issue that paid matters.

## Prices of the observed orders

The observer sees the births C,U and then only the unordered pair of origins at each payment. The eight pairs are CC, CC, C1, C2, UU, UU, U5, U6, with numbers denoting the new issues in growth order. Each block includes \(15\cdot6\cdot12\cdot6=6480\) choices of slots. No individual name or failed proposal is visible. All prices below start with the 48-name history supplied. No later role is reserved.

| Event | AA | BB |
| --- | ---: | ---: |
| C alone | 3/62808200 | 3/62808200 |
| U alone from the same start | 3/62808200 | 3/62808200 |
| First seven in the registered order | 1/444179590400 | 3/7141041107200 |
| All eight | **0** | **9/3120634963846400** |
| Withhold the fourth C payment and complete U | 3/114031151153920 | 3/114031151153920 |
| Delay the fourth C payment until just before the U trial | 0 | 9/49831613054263040 |
| Same length, substitute another C payment | 1/12999551231546880 | 1/12999551231546880 |

These are separate trials, not events to add. At each step sum the two ordered probabilities of a named pair, \((1/d_i+1/d_j)/N_+\), for its current legal partner counts and eligible population. All names are eligible here. In the first four payments the acting payers have 17,21,25,29 partners. The next four on BB have 11,15,19,23. The first completed test has changed the competition. On AA the corresponding counts are 5,9,13, then 11 and 5 on different parts. The last pair is refused even though both names have other partners. In particular
\[
 P_{\rm BB}={3\over62808200}\cdot{15\over352}\cdot{1\over85}\cdot{1\over57}\cdot{3\over437}.
\]
Squaring the single price would be wrong. Every alternative payment contributes to competition. At each step, reach probability times one minus the indicated conditional price gives the mass of first departure there. Those disjoint masses plus success sum to one. A new mixed six always has sibling offers, so no stop contributes. We do not sum over other chronological records. Each exact named preparation from 40 costs \(1/(180\cdot286)\). The named BB preparation followed by this anonymous record has probability \(1/17850031993201408000\) from 40. The earlier preparation of the 40 is supplied. A legal history need have no appreciable frequency.

## What is actually learned

The zero survives all permutations of slots in a birth. It even survives **pooling the two sixes together**, provided the twelve stay distinguished from the 36 older names. Working backwards, the eight payments require four independent triples of input letters, each with all fillings of one parity. Every proper subset of a triple is unrestricted. For an original six to avoid both constant words in every filling it needs an entire triple of each parity. So both true sixes were odd. [The alias proof](criterion.md) concerns support. The prices above use the separate birth records. Pooling a source with older names instead admits an older substitute from the independent 24 on AA.

The completed payment certifies the specified joint condition even though the process never tests an assigned letter or counts missing settings. The chosen AA control already forbids the all-zero and all-one choices on A separately. These two examples alone would not distinguish four separately sought settings from one common setting. The general backward argument establishes the common setting. The comparison also leaves open whether two independently varied earlier inputs can be combined. We chose the opening, the rival and which record to examine. A free draw can produce the whole record. No mechanism has been shown to seek it out.

## Reproduction and scope of the finite sums

[Price calculation](prices.py) · [Every step](prices.txt) · [Independent receipt](replay/check.json). For each of the 64 settings on the six local older names, the calculation tests the four old fillings at each parity pair and uses the [earlier internal projection](../FREE-PERMISSION-20261215-001/prices.py) separately on each new family. At a supported parity pair, two changes within a family require a reversible pair of its own table. One change in each family requires a single change between the two parity tables of each and a common older setting. A change involving one older letter similarly uses old settings differing exactly on that letter. Two older changes keep the two parities fixed. This is exhaustive because at any supported choice the three lists can be combined freely. Any two surviving slots within one issue remain interchangeable. The other 30 names supply 291 pairs and all 30 eligible names, with no cross to the acting part. No competitor is selected by counting exterior settings.

The four-step pilot took 0.02 seconds and 13,224 KiB. For 62 transitions we allowed four seconds. The first run took 0.03 seconds. Including the equal-length control gave 78 steps, projected under one second and observed at 0.03 seconds and 13,068 KiB. A replay from the seed, using a separate implementation, matched the eligible counts, total offers, candidate degrees, conditional prices, prefix masses and final probabilities at all 78 steps, including the refusals. Run from the root with assertions enabled.

~~~sh
r=research/JOINT-PAYMENT-20261215-001
prlimit --as=536870912 -- python3 -B "$r/prices.py" --pilot
prlimit --as=536870912 -- python3 -B "$r/prices.py" | cmp - "$r/prices.txt"
prlimit --as=1073741824 -- python3 -B "$r/replay/check.py" | cmp - "$r/replay/check.json"
~~~

**From the seed.** The named eight-payment route to 40 itself costs \(1/(28\cdot66\cdot120\cdot190\cdot276\cdot14\cdot16\cdot90)=1/234442543104000\). The first five menus are complete, the next two named payments use independent pairs, and the last uses an independent six with 36 living names. Thus the particular BB preparation all the way from the seed followed by the tested anonymous continuation costs \(1/4184806894973900129993490432000000\). This deliberately narrow event includes the earlier names prescribed in the replay. It does not estimate how often growth can realize joint compatibility by any route.
