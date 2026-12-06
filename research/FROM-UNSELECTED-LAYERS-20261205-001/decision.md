# Can free growth make and reuse two generations on a layer chosen first?

**None of the eight enrolled lower layers produced a verified two-generation transfer.** All eight made a four-distinction reading that excluded exactly two opposite words and passed the starting-knot and introducing-birth controls. Three freely repeated that exclusion. In all three, that same repeat also excluded both words even when the introducing birth was removed. This closed a necessary route to the intermediate reading. No final 96-birth window opened. [Registered design](preregistration.md)

## Where the eight histories stopped

The lower layers had 30 to 36 knots each. Deleting each of their 268 knots in turn released its layer's top binding. Each lower layer was chosen and sealed before any upper offer. The whole-stage check ran after each accepted birth. Each of the three marked repeats received its full 96-birth search for an intermediate reading. Each of the other five starts received its full 64-birth search for a repeat.

| Enrolled lower layer, in order | Lower knots | First exclusion | First repeat | Last accepted birth | Physical offers |
| --- | ---: | ---: | ---: | ---: | ---: |
| First | 36 | 10 | 30 | 126 | 438 |
| Second | 31 | 30 | 59 | 155 | 578 |
| Third | 34 | 24 | 25 | 121 | 456 |
| Fourth | 34 | 36 | — | 100 | 373 |
| Fifth | 34 | 8 | — | 72 | 208 |
| Sixth | 36 | 11 | — | 75 | 215 |
| Seventh | 33 | 48 | — | 112 | 369 |
| Eighth | 30 | 18 | — | 82 | 323 |

Across 2,960 offers, 843 births passed, 1,879 offers failed the registered check and 238 repeated an existing knot. After the three repeats, the reader examined 1,276 four-name readings across 288 accepted births. Nine readings went from 16 possible words to 14. Seven preserved every supporting original input with just the holder's value reversed on the reading. On 80 of the 288 births all required comparison histories used the pair actually drawn. On none of the 288 could the two original words still return under all three required deletions. [All-start summary](../../artifacts/FROM-UNSELECTED-LAYERS-20261205-001/FROM-UNSELECTED-LAYERS-20261205-001-E001_free/summary.json)

## What the repeat did

The introducing birth first made a distinction used in the initial exclusion. Removing that birth had restored both missing words. To keep that dependence available, the repeat had to leave at least one way for each word to return under this deletion. For the word to survive, some permitted state had to give the repeat's three distinctions a mixture of zeros and ones. The knot admits all six mixed triples and forbids both 000 and 111.

The table follows one missing word in each history. The opposite word gave the complementary triple values and identical counts. Each count is of complete assignments to all 27 original distinctions. The before and after columns use the deletion of the introducing birth throughout.

| History | Original word | Repeat birth and its three distinctions | Triple words before the repeat | Original inputs before → after |
| --- | --- | --- | --- | ---: |
| First enrolled layer | 0100 | 30 on (3,15,19) | 111 | 2 → 0 |
| Second enrolled layer | 0101 | 59 on (3,16,22) | 111 | 4 → 0 |
| Third enrolled layer | 0110 | 25 on (0,21,22) | 000 | 2 → 0 |
| Earlier layer that made a further reading at 51 | 0000 | 30 on (12,23,30) | 110 | 32 → 32 |
| Earlier layer that made a further reading at 99 | 0101 | 22 on (6,13,21) | 000, 010 | 86 → 40 |

For the third enrolled layer, birth 24 had excluded 0110 on (3,4,18,25). Removing introducing birth 20 restored it. Just before birth 25, every state restoring 0110 read 000 on (0,21,22). Birth 25 eliminated every one. Removing the starting knot instead left all 29 original inputs for that sign available across birth 25. The two deletions followed different histories even at adjacent births. In the earlier history leading to birth 51, the repeat eliminated the word after the first restricting birth was deleted, while all 32 original inputs released by deleting the introducing birth stayed available. [Signed tables and input counts](repeat_words.json) · [Replay on the five saved prefixes](repeat_words.py)

Later knots only add requirements. With the same birth deleted, any later state on the old names must satisfy those earlier requirements too. The first loss of a returning original word therefore bounds when it can mediate a new reading under that deletion. In these three histories the time to look was the repeat itself. The two historical comparisons show how the same knot rule can preserve that route. This is the literature's monotonicity of logical consequence applied to a specified deletion. [Stanford Encyclopedia of Philosophy, section 1](https://plato.stanford.edu/archives/spr2012/entries/logic-nonmonotonic/)

## Closest later births

- **The second layer, birth 91.** The freely drawn knot (10,20,41) excluded 0001 and 1110 on (1,41,10,16). All 30 supporting original inputs per word survived with 41 reversed on the reading, and every required comparison used the drawn pair (10,41). Removing the starting knot restored neither word. Removing the first restriction alone, or both restrictions together, restored 19 inputs per sign. Removing the introducing birth restored eight. All those restorations remained possible when the old exclusion was reimposed, so they did not require it.
- **The third layer, birth 121.** The freely drawn knot (7,35,44) excluded 0111 and 1000 on (3,4,18,44). Both supporting original inputs per word survived. Removing starting knot (4,13,21) restored two inputs per word, and reimposing just the old exclusion eliminated all of them. These were the two remaining originals per sign of the 29 available under that deletion at birth 24. Removing the introducing birth, or the two restricting births together, restored neither final word. The comparison that removed the introducing birth had also stopped accepting the actual pairs at birth 42.

We traced the difference to when the two holders were born. On the second layer, the missing word 0101 under the joint deletion already forced (10,12) to 00. Birth 54 on (10,12,41) therefore forced 41 to one on that word. To return through 0101 at birth 91, the lost target needed 41 to be zero. Even the 20 original inputs still supporting 0101 just before 91 could not supply that combination. On the third layer, the removed starting knot allowed (6,35) to read 10 on the old word. Birth 55 on (6,35,44) left 44 free on that word. At 121 the deletion allowed (7,35,44) to read 101, where the intact case with the target values had required 111. The earlier restriction can matter to a later use only if the old word and the needed holder value can coexist under the specified deletion. [Whole-input examples and both signs](calibration/closest.md)

The matched fresh pair was required at the first intermediate reading that passed the preceding signed and payment checks. None reached it here. The registered implementation recovered the two earlier qualifying intermediate readings, at 51 and 99, along with their matched pairs. It also recovered the successful further use at 114. [Source controls](source/calibration.json) · [Later-use calibration](transfer/calibration.json)

The positive result from the previously selected reading still stands. The present sample measures forming the entire sequence after enrolling the lower layer. It gives no estimate of later reuse conditional on a qualified intermediate reading. [Earlier freely drawn two-generation use](../FREE-TWO-GENERATION-20261205-001/decision.md)

An independent implementation regenerated the lower layers and the physical offers, replayed the first marks and payment histories, verified the literal deletion witnesses, and checked all nine candidate relations with the native knot test. The upper runner's first import attempt stopped before issuing any offer. The entry point was corrected and the original sealed seeds supplied every draw. The advisor was unavailable at design time. Separate archive calibration and independent replay checked the implemented criteria. [Independent decision](independent/decision.md) · [Independent receipt](independent/referee.json) · [Execution note](execution.md)

## Which repeats were available at those exact growth points?

After all eight histories were sealed, we examined the single stage immediately before each of the three observed repeats. For each unwritten triple containing a pair already held, we asked whether it would repeat the original exclusion with the first restricting birth removed. We then checked whether each old word could still return after deleting the starting knot or the introducing birth separately. Every candidate passing the repeat condition received the full physical stage check. A fresh third cannot repeat an exclusion on old names at this step. It can always take the opposite value of one member of its pair, extending the old assignment. The same census recovered the two successful historical repeats.

| Saved stage | Gate-legal repeats | Also preserve both required deletions | Such repeats using the actual drawn pair |
| --- | ---: | ---: | ---: |
| First layer, before 30 | 166 | 24 | 0 |
| Second layer, before 59 | 6 | 3 | 0 |
| Third layer, before 25 | 50 | 13 | 1 |

The last entry was (0,21,28). Growth actually drew pair (0,21) and third 22. The same pair already supported third 28 at that moment. The three counts in the middle column concern distinct triples at fixed stages. A triple reachable through several distinct held pairs has several ways to be offered under the registered weighting. This calculation issued no fresh random offers. [Complete offer census](repeat_offers/result.json) · [Independent census and signed examples](independent/repeat_offers_referee.json)

We checked this one possible substitution in the paid histories through the saved birth 24. For original word 0110, the following counts refer to whole assignments of the 27 original distinctions. Complementation gives the same numbers for 1001.

| History at 25 | Before the repeat | Observed (0,21,22) | Available (0,21,28) |
| --- | ---: | ---: | ---: |
| First restriction at 24 removed | 2 | 0 | 0 |
| Starting knot (4,13,21) removed | 29 | 29 | 29 |
| Introducing birth 20 removed | 2 | 0 | 2 |

In the last row, every restored state of 0110 gave (0,21,22) the values 000 and gave (0,21,28) the values 001. The two original inputs were the same before and after the alternative. Reversing all three values gives 111 and 110 for the other sign. The physical history and all four active comparison histories could write (0,21,28) on exactly (0,21) and pass the whole-stage check. The lower deletion used its registered substitute for an earlier pair at birth 7. At 25 the original pair was held in every active comparison. When the repeat was skipped, deleting it alone left zero originals and deleting it together with 24 returned two per sign. This establishes a legal one-step alternative. Its subsequent growth and reuse are open. [Signed paid comparison](same_pair/result.json) · [Independent paid replay](independent/same_pair_referee.json)

## Final report as sent

2026-12-05 16:19 PST

**None of the eight independently grown lower layers produced a complete two-generation witness. We did find the exact birth where the same drawn pair could have kept the earlier dependence alive.**

| Scope | Verdict | Evidence |
|---|---|---|
| Eight layers chosen before upper growth | No witness | Eight first readings, three repeats, zero qualifying intermediate readings |
| The three repeats | Obstruction identified | Both words stayed impossible even after deleting the birth that had introduced a participating distinction |
| Later free reuse | No window opened | All 288 births after the repeats were checked. None reached the intermediate fresh-pair test |
| G18 Comparing growth laws | A growth choice isolated | One lawful change of the third distinction preserved the required dependence |

On the third layer, birth 24 ruled out `0110` and `1001`. Deleting birth 20, which had introduced one of the distinctions used at 24, brought each word back on two complete original inputs. At birth 25, growth drew pair **(0,21)** and third **22**. Every state restoring `0110` then read `000` on that triple. The new knot ruled them all out. [Eight-history result](https://github.com/jscul/knotlab/blob/main/research/FROM-UNSELECTED-LAYERS-20261205-001/decision.md)

**The same pair could legally have drawn 28.** Those exact states read `001` on (0,21,28), so both original inputs survived. The complementary word survived on both of its inputs too. This choice still repeated the exclusion made at 24, and every active comparison could pay for that step on (0,21). It was the only alternative on the actually drawn pair across the three repeat points that preserved both required deletions. We checked this one step on the saved prefix. Its later use remains open. [Independent paid replay](https://github.com/jscul/knotlab/blob/main/research/FROM-UNSELECTED-LAYERS-20261205-001/independent/same_pair_referee.json)

The closest actual later use came at birth 121. Deleting the starting knot returned two original inputs per word, and reimposing just the old exclusion removed both. Deleting birth 20 still released neither word. [Signed near misses](https://github.com/jscul/knotlab/blob/main/research/FROM-UNSELECTED-LAYERS-20261205-001/calibration/closest.md)

**Next step:** Continue with **#1** as a separate test. The eight-start search reached its registered **STOP**.

| # | Direction | Payoff | Concreteness | First step → stop when | Status |
|---|---|---|---|---|---|
| 1 | Let growth choose freely from birth 24 | 3/3 | 3/3 | Keep the first 24 births fixed and leave pair and third free → one verified transfer or eight continuations | Recommended |
| 2 | Follow a second original reading on the same eight histories | 3/3 | 2/3 | Mark it in birth order → one qualified intermediate or all eight recorded ends | Alternative |

**Corrections:** None to prior results. After a runner import was fixed before the first upper offer, independent replay verified all 2,960 offers and 843 accepted births.

**Goals:** G18 now has both a free transfer from a previously identified reading and an explanation for why the three new repeats lost a necessary dependence.

**Assumptions:** The offer weighting gave an existing third distinction a nine-in-ten preference.

**Scaffolds:** A402 fixes the first eligible reading, the first repeat and the length of each search window.

**Basket:** #1 is B383. #2 is B384.
