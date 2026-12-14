# Which choice mattered on the return through births 49, 50 and 53?

Changing the paid pair at 35 restores all 64 meetings lost at 49 for **30 of 90 rivals**. Another 35 replay the same history without restoring any. The other 25 cannot make birth 36 on the prescribed names. The successful rivals all make a payment that loses no meeting of old survivors. At 49, even another losing payment can restore a meeting lost at 50 or 53. At 50, only payments that lose no meeting can restore the loss at 53 on this tape. [Exact results](results.json)

## Two interventions and one physical tape

The original 35 pays $(201,207)$ in a whole part of size 14. A rival is one of its other $\binom{14}{2}-1=90$ unordered legal pairs, including the 24 sharing one payer. Issue the **same six named outputs**, slot by slot. Keep each later actual payment, its two names, its order and its outputs. End at the first payment requiring an absent name or two present names which are now in different parts. A designated watch can itself be absent while the replay continues. Credit a later loss only for an actual pair of old survivors that can meet both before and after that same payment on the replay. Each source comparison changes just one payment. The literal control omits that payment and all six outputs, keeping every other payment. The unchanged-pair control restores zero throughout. The switched test in the earlier sampling study draws one uniform rival. Here we enumerate all of them. [Original comparison](../../KEPT-CHANGES-20261214-001/referee-R1/switched.py) · [Named physical source tape](../../PAYING-TWENTY-TWO-20261214-001/reaches/second/check.md)

These denominators give different answers on the same physical history.

| Source → target | All rivals | Replay through target | Any actual lost meeting restored | Specified watch restored | Restored under literal omission |
| --- | ---: | ---: | ---: | ---: | --- |
| 35 → 49 | 90 | 65 | 30 | 30 | 64 of 64 |
| 35 → 50 | 90 | 65 | 0 | 0 | 0 of 180 |
| 35 → 53 | 90 | 65 | 0 | 0 | 0 of 20 |
| 49 → 50 | 629 | 560 | 429 | 340 | 144 of 180 |
| 49 → 53 | 629 | 434 | 246 | 246 | 20 of 20 |
| 50 → 53 | 702 | 560 | 436 | 436 | 20 of 20 |

The specified watches, in target order, are $(223,274),(239,279),(283,310)$. At 50, switching 49 to $(222,239)$ leaves the specified watch absent. Yet 174 other actual losses return, including all 36 joining a name of 49's six to one of $279,\ldots,284$. For example, $(279,297)$ can meet after the switch and is absent when 49 is omitted. In all, 426 rivals restore a meeting involving 49's six at 50. Those meetings distinguish matching actual birth outputs from omitting a birth. The raw eight-name replay checks the example directly. [Raw named checks](raw.json)

At 35, the 30 successes come from payments inside either original six. There are 59 rivals that themselves lose a meeting. None restores 49. At 49, 75 of the 98 losing rivals restore a meeting at 50 and 57 of them restore one at 53. At 50 none of the 251 losing rivals restores 53. These control counts use the original named payers and a single switch in each comparison. A losing rival can still use a name needed later. Such a case remains in the starting denominator. [Counts by rival loss and replay outcome](results.json)

For 49 one fixed rival simultaneously restores at least one actual lost meeting at **both** targets for 246 of 629 choices. Requiring both specified watches gives 225. With independent uniform rival draws at the three different sources, the three successive links on this fixed physical tape pass the any-meeting test with probability $(30/90)(429/629)(436/702)=2398/16983$. The three specified watches give $4360/38961$. These fractions weight the comparison choices only. The physical tape has its own cost. Conditional on the actual 35, its 13 named family services to just before 49 have probability $1/88691323281491913056337232344375$ under uniform eligible first name then uniform partner. All 18 named family services through 53 have probability $1/5982648080035993073950963200978351747565546875$. Each specified pair in a part of size $s$ in a family of size $N$ costs $2/[N(s-1)]$. [Named draw probabilities](../../PAYING-TWENTY-TWO-20261214-001/reaches/second/results.json)

## Why the 30 positive rivals agree throughout this use of the pair

Write $P=(151,152)$ and call the two original sixes $A=201,\ldots,206$ and $B=207,\ldots,212$. Just before 35 both sixes must be mixed. Their parities $a,b$ cannot both be odd, and $p(P)+a+b=0$ modulo two. This follows by reversing the two disjoint doubles on a mixed-even six. When $a=b=1$, the paid pairs in both doubles have equal letters, and $P$ has even parity. A constant old word then occurs in one backward completion. All other mixed configurations at the stated total permit both completions of each double. [Original marked fourteen and its return](../../PAYING-TWENTY-TWO-20261214-001/reaches/second/check.md)

* Any of the 36 payments crossing $A,B$ toggles $a,b$ together in its two completions. They must differ, so $P$ separates as an independent opposite pair. Its redemption gives the same independent mixed-even six $Q=219,\ldots,224$ in every case. The actual payment is one of these 36. The other 35 cannot restore any old meeting within the descendants of $Q$, for as long as their comparison lasts.
* Each of the 25 rivals using a name of $P$ makes the actual redemption $(151,152)$ at birth 36 unavailable.
* For each of the 30 rivals doubling inside $A$ or $B$, redemption is legal. Suppose it doubled inside $A$. Fix the rival's matched output six to a mixed even word, so its two spent bits in $A$ are opposite in both lifts. Fix $B$ at a mixed even word. For odd $Q$, choose the remaining four $A$ bits mixed of odd parity, making $a=b=0$. Both equal assignments on the redeemed $P$ work. For even $Q$, choose the remaining four mixed of even parity, so $a=1,b=0$ and both opposite assignments on $P$ work. Thus each parity has one fixed exterior supporting **every mixed word** of $Q$ at that parity. The omitted 35 has these same two full slices, obtained directly by fixing mixed $A,B$ at the indicated parities. Interchanging $A,B$ proves the other case.

More generally, compare any subsequent tape using only $Q$ and names descended from it. Through each reverse payment the parity of all the local names changes by one, independently of its two reverse orientations. Testing a two-name local meeting preserves total parity. At a fixed final assignment all the required completions therefore use a **single** original parity of $Q$. Within that parity only mixed $Q$ words are possible, and the whole mixed slice is already available at one fixed exterior in both comparisons. This proves identical local payment and meeting tests for each of the 30 switches and the literal omission along every such local tape. Work in other independent seed families can be interleaved. Work changing the exterior that supports these readings requires a new check. This explains why all 30 restore exactly the literal losses at 49 and none of the actual losses at 50 or 53. With 35 literally omitted, 49 in fact loses no old meeting at all. At 50 that replay loses 264 meetings, including all 180 that were lost on the actual tape. [Full path comparison](results.json)

## The two cuts and the price being tested

Use the rate convention in which a part of size $s$ receives services at rate $s$. One unordered pair in it has rate $2/(s-1)$. Divide a rate by the current family size to obtain the probability at its next service. Immediately after 35 the whole family has size **18** and the tested exterior part is the pair $P$. At birth 36 this pair redeems. Only **after birth 48**, before the payment at 49, does the tested exterior part have size **36**, in a family of size 70. The other actual parts there have sizes 2, 16 and 16. The original six of 35 is still in its original sixteen. [Cut reconstruction](results.json)

| Rival at 35 | Number | Ending rate immediately after 35 | Ending rate just before 49 |
| --- | ---: | ---: | ---: |
| Both names in $P$ | 1 | 2 | Ended at 36 |
| One name of $P$ and an actual payer | 4 | $28/3$ | Ended at 36 |
| One name of $P$ and a surviving name of $A,B$ | 20 | $32/3$ | Ended at 36 |
| No name of $P$, one actual payer | 20 | 2 | 2 |
| No name of $P$, no actual payer | 45 | $58/15$ | $58/15$ |

In the last two rows only a missing rival-only payer ends the comparison on the next draw. Two such names in the sixteen have total rate $4-2/15$. If the rival uses one $P$ name and an $A$ name, the old $a$ changes in its two lifts, forcing $b=0$ and separating $B$ as a mixed-even six. The five surviving $B$ names in the actual sixteen are consequently apart on the replay from either eleven or ten other common names there. These 55 or 50 additional illegal pairs have both inputs present. The case using $B$ is symmetric. The average immediate ending rate over all 90 is $140/27$, with $5/9$ from missing uses in $P$, $127/45$ from missing uses elsewhere, and $244/135$ from both-present illegal payments elsewhere. The ending probability at the next family service is $70/243$. Just before 49 the mean over the 65 compatible rivals is $214/65$, all from absent payers outside the 36. The next-family-service probability is $107/2275$. At both cuts the literal first-use rate for 35's six is 10. As a direct control $(213,214)$ immediately after 35 is legal in every switch and absent on literal omission. [Exact rate census](results.json)

Test the old **exterior** price before assigning a fee to any new loss. Write $u_s=U_s/C$, where $C=6949564$. Let $\kappa_{\rm out}$ be the rate at which an actual payment outside the selected part ends the comparison. Give a compatible local payment the usual continuing charge $\sum_i u_{c_i}$ on its actual daughters of sizes $c_i$. An incompatible payment costs zero. Other outside payments leave this account in place. The available amount minus the charge, in units of $C$ per local service, is

$$
\frac{s+\kappa_{\rm out}}{s}\,u_s
-\mathbb E_{\text{uniform local pair}}\!\left[{\bf1}_{\rm compatible}\sum_i u_{c_i}\right].
$$

At $s=2$ the sole local payment gives a six and is compatible for 65 of 90 rivals. The mean $\kappa_{\rm out}$ is $125/27$. At $s=36$, all 630 local pairs are compatible on all 65 surviving switches. Exactly 528 leave a forty, 99 leave 2 and 38, and three leave 6 and 34. The mean ordinary continuation charge is $2899915213/72970422$ at this second cut. [Actual prices](../../PAYING-TWENTY-TWO-20261214-001/price/prices.txt) · [Exterior service inequality](../../PAYING-TWENTY-TWO-20261214-001/price/extend.md)

| Tested exterior at actual cut | Switched mean slack given compatibility | Literal slack using its generic ending rate 8 | Literal slack using the actual next ending rate 10 |
| --- | ---: | ---: | ---: |
| Pair just after 35 | $-388280/46909557\approx-0.00828$ | $375000/1737391\approx0.21584$ | $2675195/3474782\approx0.76989$ |
| Thirty-six just before 49 | $-2128031057/4743077430\approx-0.44866$ | $310783355/72970422\approx4.25903$ | $456724199/72970422\approx6.25903$ |

Thus the previously reported $-0.449$ and $+4.259$ apply to the prepared thirty-six. The former already fails on continuing charges alone. In the thirty-six all 99 losing choices restore all 64 old meetings each for the 30 within-six rivals and the literal omission. For the 35 other compatible switches none does. Conditional on the next service of the thirty-six and on a compatible uniform rival, the chance of a restoring choice is $33/455$. At the next service of the whole family the contribution from that part is $594/15925$. A different allowance can exploit which rival was drawn and whether the tested part can still transmit. This one failed inequality establishes no switched survival probability. [Original correction being localized](../../../docs/CORRECTIONS.md#2026-12-14--the-rival-pair-test-ends-at-a-rate-that-depends-on-the-rival)

## Reproduction

The checker reads only the named tape and the ordinary price file as numeric inputs. It identifies the new and spent names afresh, recomputes each changed history from the seed, and checks every retained prefix by reconstructing the parts from the entire physical incidence list independently of the one-payment table update. It checks all 630 actual choices at the thirty-six and the changed losing alternatives against the physical reconstruction for a representative of each original role. A separate SAT query on the raw named holders verifies all retained payments and the designated before/after watches on six representative runs. All integer counts and weights above are exact. [Enumeration](check.py) · [Independent raw controls](raw.py)

Run from the repository root. The three-rival-per-source pilot took 0.31 seconds. The full run took 3.04 seconds and 24,212 KiB peak resident memory. The raw-check pilot took 0.94 seconds, the six full histories 4.46 seconds and 42,220 KiB. Each cap was 512 MiB.

~~~sh
set -eo pipefail
part=research/PRODUCTIVE-CHOICES-20261214-001/switch
prlimit --as=536870912 -- timeout 40s .venv/bin/python -B "$part/check.py" | cmp - "$part/results.json"
prlimit --as=536870912 -- timeout 30s .venv/bin/python -B "$part/raw.py" | cmp - "$part/raw.json"
~~~
